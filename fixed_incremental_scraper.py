#!/usr/bin/env python3
"""
FIXED Incremental Avature Scraper
- APPENDS new jobs (never removes)
- FIXES CSV export issue (handles variable fields)
- Creates proper backups before modifying data
"""

import json
import os
import time
import csv
from datetime import datetime
from avature_scraper import AvatureScraper, load_domains_from_file
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class FixedIncrementalScraper(AvatureScraper):
    """Scraper that APPENDS jobs and fixes CSV export"""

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
                # Create safety backup BEFORE doing anything
                file_size = os.path.getsize(self.previous_results_file)
                if file_size > 1000:  # Only backup if file has real data
                    backup_file = f"{self.previous_results_file}.safety_backup"
                    import shutil
                    shutil.copy2(self.previous_results_file, backup_file)
                    logger.info(f"✓ Safety backup created: {backup_file}")

                with open(self.previous_results_file, 'r') as f:
                    data = json.load(f)
                    previous_jobs_list = data.get('jobs', [])

                    # Index by URL
                    for job in previous_jobs_list:
                        url = job.get('url')
                        if url:
                            self.previous_jobs[url] = job
                            self.previous_urls.add(url)

                logger.info(f"Loaded {len(self.previous_jobs)} jobs from previous scrape")
                if len(self.previous_jobs) > 0:
                    logger.info(f"Previous scrape date: {data.get('scrape_date', 'unknown')}")

            except Exception as e:
                logger.warning(f"Could not load previous results: {e}")
                logger.info("Will perform full scrape")
        else:
            logger.info(f"No previous results found at {self.previous_results_file}")
            logger.info("Will perform full scrape")

    def scrape_domain_append_only(self, domain):
        """Scrape only NEW job URLs from a domain"""
        job_urls = self.fetch_sitemap(domain)

        if not job_urls:
            return []

        # Find new URLs
        new_urls = [url for url in job_urls if url not in self.previous_urls]

        if new_urls:
            logger.info(f"  {domain}: {len(new_urls)} new jobs")

        # Scrape only new jobs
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

    def scrape_domains_append_only(self, domains):
        """Scrape all domains - APPEND ONLY"""
        logger.info(f"\n{'='*60}")
        logger.info("APPEND-ONLY INCREMENTAL SCRAPE")
        logger.info(f"{'='*60}")
        logger.info(f"Strategy: Keep ALL {len(self.previous_jobs)} previous jobs + Add new jobs")
        logger.info(f"Checking {len(domains)} domains for new jobs...")

        # Initialize stats
        self.stats['new_jobs'] = 0
        self.stats['jobs_kept'] = len(self.previous_jobs)

        # START WITH ALL PREVIOUS JOBS (never remove)
        for job in self.previous_jobs.values():
            if 'is_new' in job:
                job['is_new'] = False  # Old jobs aren't new anymore
            self.jobs.append(job)

        logger.info(f"✓ Keeping all {len(self.previous_jobs)} previous jobs\n")

        # Find and scrape NEW jobs
        from concurrent.futures import ThreadPoolExecutor, as_completed

        with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            future_to_domain = {
                executor.submit(self.scrape_domain_append_only, domain): domain
                for domain in domains
            }

            for future in as_completed(future_to_domain):
                domain = future_to_domain[future]
                try:
                    new_domain_jobs = future.result()
                    self.jobs.extend(new_domain_jobs)

                    if self.stats['new_jobs'] % 100 == 0 and self.stats['new_jobs'] > 0:
                        logger.info(f"Progress: {self.stats['new_jobs']} new jobs found...")

                except Exception as e:
                    logger.error(f"Error processing {domain}: {str(e)}")

        return self.jobs

    def save_results_with_fixed_csv(self, filename='avature_jobs.json'):
        """Save JSON and CSV with proper field handling"""

        # Save JSON
        output = {
            'scrape_date': datetime.now().isoformat(),
            'scrape_type': 'append_only',
            'total_jobs': len(self.jobs),
            'stats': {
                **dict(self.stats),
                'previous_job_count': len(self.previous_jobs),
                'new_jobs_added': self.stats.get('new_jobs', 0),
                'jobs_kept_from_previous': self.stats.get('jobs_kept', 0),
            },
            'jobs': self.jobs
        }

        logger.info(f"\nSaving {len(self.jobs)} jobs to {filename}...")
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(output, f, indent=2, ensure_ascii=False)
        logger.info(f"✓ JSON saved: {filename}")

        # Save CSV with FIXED field handling
        csv_filename = filename.replace('.json', '.csv')
        logger.info(f"Saving CSV to {csv_filename}...")

        if not self.jobs:
            logger.warning("No jobs to save to CSV")
            return

        try:
            # Collect ALL possible fields from all jobs
            all_fields = set()
            for job in self.jobs:
                all_fields.update(job.keys())

            # Sort fields for consistent ordering
            fieldnames = sorted(list(all_fields))

            # Write CSV
            with open(csv_filename, 'w', newline='', encoding='utf-8') as f:
                writer = csv.DictWriter(f, fieldnames=fieldnames, extrasaction='ignore')
                writer.writeheader()

                # Write each job, filling missing fields with empty string
                for job in self.jobs:
                    # Ensure all fields exist (fill missing with '')
                    row = {field: job.get(field, '') for field in fieldnames}
                    writer.writerow(row)

            logger.info(f"✓ CSV saved: {csv_filename} ({len(self.jobs)} rows, {len(fieldnames)} columns)")

        except Exception as e:
            logger.error(f"CSV export failed: {e}")
            logger.info("JSON file was saved successfully, only CSV failed")

        # Create dated backup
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
        logger.info(f"New jobs added: {self.stats.get('new_jobs', 0):,}")
        logger.info(f"Total jobs now: {len(self.jobs):,}")
        logger.info(f"Jobs removed: 0 (append-only mode)")
        logger.info("")
        logger.info(f"Domains processed: {self.stats.get('domains_with_jobs', 0) + self.stats.get('failed_domains', 0)}")
        logger.info(f"Domains with new jobs: {self.stats.get('domains_with_jobs', 0)}")
        logger.info("="*60)


def main():
    logger.info("="*60)
    logger.info("FIXED INCREMENTAL SCRAPER")
    logger.info("="*60)
    logger.info("Features:")
    logger.info("  ✓ Appends new jobs (never removes old ones)")
    logger.info("  ✓ Fixed CSV export (handles all fields)")
    logger.info("  ✓ Creates safety backups")
    logger.info("="*60)

    previous_file = 'avature_jobs.json'

    # Load domains
    domains = load_domains_from_file('input_avature_domains.txt')

    # Check if we need to do full scrape or incremental
    if not os.path.exists(previous_file) or os.path.getsize(previous_file) < 1000:
        logger.info("\nNo previous results found or file is too small")
        logger.info("Performing FULL SCRAPE...\n")

        # Full scrape
        scraper = AvatureScraper(max_workers=20, timeout=15)
        jobs = scraper.scrape_domains(domains)
        scraper.print_stats()

        # Save with fixed CSV
        temp_scraper = FixedIncrementalScraper()
        temp_scraper.jobs = jobs
        temp_scraper.stats = scraper.stats
        temp_scraper.save_results_with_fixed_csv('avature_jobs.json')

    else:
        logger.info("\nPrevious results found - performing INCREMENTAL scrape...\n")

        # Incremental scrape
        scraper = FixedIncrementalScraper(
            previous_results_file=previous_file,
            max_workers=20,
            timeout=15
        )

        start_time = time.time()
        jobs = scraper.scrape_domains_append_only(domains)
        end_time = time.time()

        scraper.print_stats()

        duration = end_time - start_time
        logger.info(f"\nTotal time: {duration:.2f} seconds ({duration/60:.2f} minutes)")

        if scraper.stats.get('new_jobs', 0) > 0:
            time_per_new_job = duration / scraper.stats['new_jobs']
            logger.info(f"Time per new job: {time_per_new_job:.2f} seconds")

        scraper.save_results_with_fixed_csv('avature_jobs.json')

    logger.info("\n" + "="*60)
    logger.info("✓ COMPLETE!")
    logger.info("="*60)


if __name__ == "__main__":
    main()
