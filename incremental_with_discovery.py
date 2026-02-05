#!/usr/bin/env python3
"""
Incremental Scraper WITH Automatic Domain Discovery
- Discovers new Avature domains every run
- Appends new jobs (never removes)
- Fixed CSV export
"""

import json
import os
import time
import csv
from datetime import datetime
from avature_scraper import AvatureScraper, load_domains_from_file
from enhanced_discovery import EnhancedAvatureDiscovery
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class IncrementalScraperWithDiscovery(AvatureScraper):
    """Scraper that discovers new domains AND appends jobs"""

    def __init__(self, previous_results_file='avature_jobs.json', **kwargs):
        super().__init__(**kwargs)
        self.previous_results_file = previous_results_file
        self.previous_jobs = {}
        self.previous_urls = set()
        self.load_previous_results()

    def load_previous_results(self):
        """Load previous scrape results with safety backup"""
        if os.path.exists(self.previous_results_file):
            try:
                # Create safety backup
                file_size = os.path.getsize(self.previous_results_file)
                if file_size > 1000:
                    backup_file = f"{self.previous_results_file}.safety_backup"
                    import shutil
                    shutil.copy2(self.previous_results_file, backup_file)
                    logger.info(f"✓ Safety backup created: {backup_file}")

                with open(self.previous_results_file, 'r') as f:
                    data = json.load(f)
                    previous_jobs_list = data.get('jobs', [])

                    for job in previous_jobs_list:
                        url = job.get('url')
                        if url:
                            self.previous_jobs[url] = job
                            self.previous_urls.add(url)

                logger.info(f"Loaded {len(self.previous_jobs)} jobs from previous scrape")

            except Exception as e:
                logger.warning(f"Could not load previous results: {e}")
        else:
            logger.info(f"No previous results found")

    def discover_new_domains(self, known_domains):
        """Discover new Avature domains"""
        logger.info("\n" + "="*60)
        logger.info("DOMAIN DISCOVERY")
        logger.info("="*60)
        logger.info(f"Known domains: {len(known_domains)}")
        logger.info("Searching for new Avature domains...\n")

        discovery = EnhancedAvatureDiscovery(timeout=10)
        new_domains = discovery.discover_all(existing_domains=known_domains)

        logger.info(f"\n✓ Discovery complete: {len(new_domains)} new domains found")

        if new_domains:
            logger.info("\nNew domains:")
            for domain in new_domains:
                logger.info(f"  + {domain}")

            # Save to file
            with open('newly_discovered_domains.txt', 'a') as f:
                f.write(f"\n# Discovered on {datetime.now().isoformat()}\n")
                for domain in new_domains:
                    f.write(f"{domain}\n")

        return new_domains

    def scrape_domain_append_only(self, domain):
        """Scrape only NEW job URLs from a domain"""
        job_urls = self.fetch_sitemap(domain)

        if not job_urls:
            return []

        new_urls = [url for url in job_urls if url not in self.previous_urls]

        if new_urls:
            logger.info(f"  {domain}: {len(new_urls)} new jobs")

        domain_jobs = []
        for job_url in new_urls:
            job_details = self.fetch_job_details(job_url)
            if job_details:
                job_details['source_domain'] = domain
                job_details['first_seen'] = datetime.now().isoformat()
                job_details['is_new'] = True
                domain_jobs.append(job_details)
                self.stats['jobs_scraped'] += 1
                self.stats['new_jobs'] += 1

        return domain_jobs

    def scrape_domains_with_discovery(self, base_domains, discover_new=True):
        """Scrape all domains - with optional discovery"""

        # Discover new domains
        all_domains = list(base_domains)
        if discover_new:
            new_domains = self.discover_new_domains(base_domains)
            all_domains.extend(new_domains)

            # Update domain list file
            if new_domains:
                with open('all_avature_domains.txt', 'w') as f:
                    for domain in sorted(set(all_domains)):
                        f.write(f"{domain}\n")
                logger.info(f"✓ Updated domain list: all_avature_domains.txt")

        logger.info(f"\n{'='*60}")
        logger.info("INCREMENTAL SCRAPE")
        logger.info(f"{'='*60}")
        logger.info(f"Total domains to check: {len(all_domains)}")
        logger.info(f"Previous jobs: {len(self.previous_jobs)}")
        logger.info("Strategy: Keep all previous + Add new")

        # Initialize stats
        self.stats['new_jobs'] = 0
        self.stats['jobs_kept'] = len(self.previous_jobs)
        self.stats['new_domains_discovered'] = len(new_domains) if discover_new else 0

        # Keep all previous jobs
        for job in self.previous_jobs.values():
            if 'is_new' in job:
                job['is_new'] = False
            self.jobs.append(job)

        logger.info(f"✓ Keeping all {len(self.previous_jobs)} previous jobs\n")

        # Scrape new jobs
        from concurrent.futures import ThreadPoolExecutor, as_completed

        with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            future_to_domain = {
                executor.submit(self.scrape_domain_append_only, domain): domain
                for domain in all_domains
            }

            for future in as_completed(future_to_domain):
                try:
                    new_domain_jobs = future.result()
                    self.jobs.extend(new_domain_jobs)

                    if self.stats['new_jobs'] % 100 == 0 and self.stats['new_jobs'] > 0:
                        logger.info(f"Progress: {self.stats['new_jobs']} new jobs found...")

                except Exception as e:
                    pass

        return self.jobs

    def save_results_with_fixed_csv(self, filename='avature_jobs.json'):
        """Save JSON and CSV with proper field handling"""

        output = {
            'scrape_date': datetime.now().isoformat(),
            'scrape_type': 'append_only_with_discovery',
            'total_jobs': len(self.jobs),
            'stats': {
                **dict(self.stats),
                'previous_job_count': len(self.previous_jobs),
                'new_jobs_added': self.stats.get('new_jobs', 0),
                'jobs_kept_from_previous': self.stats.get('jobs_kept', 0),
                'new_domains_discovered': self.stats.get('new_domains_discovered', 0),
            },
            'jobs': self.jobs
        }

        logger.info(f"\nSaving {len(self.jobs)} jobs to {filename}...")
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(output, f, indent=2, ensure_ascii=False)
        logger.info(f"✓ JSON saved: {filename}")

        # Save CSV with FIXED field handling
        csv_filename = filename.replace('.json', '.csv')

        if not self.jobs:
            logger.warning("No jobs to save to CSV")
            return

        try:
            all_fields = set()
            for job in self.jobs:
                all_fields.update(job.keys())

            fieldnames = sorted(list(all_fields))

            with open(csv_filename, 'w', newline='', encoding='utf-8') as f:
                writer = csv.DictWriter(f, fieldnames=fieldnames, extrasaction='ignore')
                writer.writeheader()

                for job in self.jobs:
                    row = {field: job.get(field, '') for field in fieldnames}
                    writer.writerow(row)

            logger.info(f"✓ CSV saved: {csv_filename} ({len(self.jobs)} rows)")

        except Exception as e:
            logger.error(f"CSV export failed: {e}")

        # Backup
        backup_filename = f"avature_jobs_backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(backup_filename, 'w', encoding='utf-8') as f:
            json.dump(output, f, indent=2, ensure_ascii=False)
        logger.info(f"✓ Backup saved: {backup_filename}")

    def print_stats(self):
        """Print scraping statistics"""
        logger.info("\n" + "="*60)
        logger.info("SCRAPING STATISTICS")
        logger.info("="*60)
        logger.info(f"Previous job count: {len(self.previous_jobs):,}")
        logger.info(f"New domains discovered: {self.stats.get('new_domains_discovered', 0)}")
        logger.info(f"New jobs added: {self.stats.get('new_jobs', 0):,}")
        logger.info(f"Total jobs now: {len(self.jobs):,}")
        logger.info(f"Jobs removed: 0 (append-only)")
        logger.info("="*60)


def main():
    logger.info("="*60)
    logger.info("INCREMENTAL SCRAPER WITH DOMAIN DISCOVERY")
    logger.info("="*60)
    logger.info("Features:")
    logger.info("  ✓ Discovers new Avature domains automatically")
    logger.info("  ✓ Appends new jobs (never removes)")
    logger.info("  ✓ Fixed CSV export")
    logger.info("  ✓ Safety backups")
    logger.info("="*60)

    previous_file = 'avature_jobs.json'

    # Load base domains
    base_domains = load_domains_from_file('input_avature_domains.txt')
    logger.info(f"\nBase domains: {len(base_domains)}")

    # Check if full scrape needed
    if not os.path.exists(previous_file) or os.path.getsize(previous_file) < 1000:
        logger.info("\nNo previous results - performing FULL SCRAPE")
        logger.info("(Domain discovery will run, then full scrape)\n")

        scraper = IncrementalScraperWithDiscovery(
            previous_results_file=previous_file,
            max_workers=20,
            timeout=15
        )

        start_time = time.time()
        jobs = scraper.scrape_domains_with_discovery(base_domains, discover_new=True)
        end_time = time.time()

    else:
        logger.info("\nPrevious results found - INCREMENTAL scrape with discovery\n")

        scraper = IncrementalScraperWithDiscovery(
            previous_results_file=previous_file,
            max_workers=20,
            timeout=15
        )

        start_time = time.time()
        jobs = scraper.scrape_domains_with_discovery(base_domains, discover_new=True)
        end_time = time.time()

    scraper.print_stats()

    duration = end_time - start_time
    logger.info(f"\nTotal time: {duration:.2f} seconds ({duration/60:.2f} minutes)")

    scraper.save_results_with_fixed_csv('avature_jobs.json')

    logger.info("\n" + "="*60)
    logger.info("✓ COMPLETE!")
    logger.info("="*60)
    logger.info(f"✓ {scraper.stats.get('new_domains_discovered', 0)} new domains discovered")
    logger.info(f"✓ {scraper.stats.get('new_jobs', 0):,} new jobs added")
    logger.info(f"✓ {len(jobs):,} total jobs in database")
    logger.info("="*60)


if __name__ == "__main__":
    main()
