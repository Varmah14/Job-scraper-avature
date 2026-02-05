#!/usr/bin/env python3
"""
Incremental Avature Scraper
Only scrapes new/changed jobs, updates existing results
"""

import json
import os
import time
from datetime import datetime
from avature_scraper import AvatureScraper, load_domains_from_file
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class IncrementalAvatureScraper(AvatureScraper):
    """Extended scraper that only fetches new/changed jobs"""

    def __init__(self, previous_results_file='avature_jobs.json', **kwargs):
        super().__init__(**kwargs)
        self.previous_results_file = previous_results_file
        self.previous_jobs = {}
        self.previous_urls = set()
        self.load_previous_results()

    def load_previous_results(self):
        """Load previous scrape results"""
        if os.path.exists(self.previous_results_file):
            try:
                with open(self.previous_results_file, 'r') as f:
                    data = json.load(f)
                    previous_jobs_list = data.get('jobs', [])

                    # Index by URL for quick lookup
                    for job in previous_jobs_list:
                        url = job.get('url')
                        if url:
                            self.previous_jobs[url] = job
                            self.previous_urls.add(url)

                logger.info(f"Loaded {len(self.previous_jobs)} jobs from previous scrape")
                logger.info(f"Previous scrape date: {data.get('scrape_date', 'unknown')}")

            except Exception as e:
                logger.warning(f"Could not load previous results: {e}")
                logger.info("Will perform full scrape")
        else:
            logger.info(f"No previous results found at {self.previous_results_file}")
            logger.info("Will perform full scrape")

    def scrape_domain_incremental(self, domain):
        """Scrape a domain, only fetching new/changed job URLs"""

        # Get all current job URLs from sitemap
        job_urls = self.fetch_sitemap(domain)

        if not job_urls:
            return []

        # Determine which jobs are new
        new_urls = []
        unchanged_urls = []

        for url in job_urls:
            if url in self.previous_urls:
                unchanged_urls.append(url)
            else:
                new_urls.append(url)

        logger.info(f"  {domain}: {len(new_urls)} new, {len(unchanged_urls)} unchanged")

        # Scrape only new jobs
        domain_jobs = []

        # Add unchanged jobs from previous scrape (no need to fetch again)
        for url in unchanged_urls:
            if url in self.previous_jobs:
                domain_jobs.append(self.previous_jobs[url])
                self.stats['jobs_reused'] += 1

        # Fetch details for new jobs only
        for job_url in new_urls:
            job_details = self.fetch_job_details(job_url)
            if job_details:
                job_details['source_domain'] = domain
                job_details['scrape_date'] = datetime.now().isoformat()
                job_details['is_new'] = True  # Mark as new
                domain_jobs.append(job_details)
                self.stats['jobs_scraped'] += 1
                self.stats['new_jobs'] += 1

        return domain_jobs

    def scrape_domains_incremental(self, domains):
        """Scrape multiple domains incrementally"""

        logger.info(f"\nIncremental scrape starting...")
        logger.info(f"Domains to check: {len(domains)}")
        logger.info(f"Previously scraped jobs: {len(self.previous_jobs)}")

        # Initialize stats
        self.stats['jobs_reused'] = 0
        self.stats['new_jobs'] = 0
        self.stats['removed_jobs'] = 0

        # Scrape all domains
        from concurrent.futures import ThreadPoolExecutor, as_completed

        with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            future_to_domain = {
                executor.submit(self.scrape_domain_incremental, domain): domain
                for domain in domains
            }

            for future in as_completed(future_to_domain):
                domain = future_to_domain[future]
                try:
                    domain_jobs = future.result()
                    self.jobs.extend(domain_jobs)

                    if len(self.jobs) % 100 == 0 and len(self.jobs) > 0:
                        logger.info(f"Progress: {len(self.jobs)} total jobs processed...")

                except Exception as e:
                    logger.error(f"Error processing {domain}: {str(e)}")

        # Identify removed jobs (were in previous scrape but not in current sitemaps)
        current_urls = {job['url'] for job in self.jobs}
        removed_urls = self.previous_urls - current_urls
        self.stats['removed_jobs'] = len(removed_urls)

        if removed_urls:
            logger.info(f"\n{len(removed_urls)} jobs were removed since last scrape")
            # Save list of removed jobs
            with open('removed_jobs.txt', 'w') as f:
                for url in sorted(removed_urls):
                    f.write(f"{url}\n")

        return self.jobs

    def save_incremental_results(self, filename='avature_jobs.json'):
        """Save results with incremental metadata"""

        output = {
            'scrape_date': datetime.now().isoformat(),
            'scrape_type': 'incremental',
            'total_jobs': len(self.jobs),
            'stats': {
                **dict(self.stats),
                'previous_job_count': len(self.previous_jobs),
                'new_jobs_added': self.stats.get('new_jobs', 0),
                'jobs_reused': self.stats.get('jobs_reused', 0),
                'jobs_removed': self.stats.get('removed_jobs', 0),
            },
            'jobs': self.jobs
        }

        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(output, f, indent=2, ensure_ascii=False)

        logger.info(f"Saved {len(self.jobs)} jobs to {filename}")

    def print_incremental_stats(self):
        """Print incremental scraping statistics"""

        logger.info("\n" + "="*60)
        logger.info("INCREMENTAL SCRAPING STATISTICS")
        logger.info("="*60)
        logger.info(f"Previous scrape had: {len(self.previous_jobs):,} jobs")
        logger.info(f"New jobs found: {self.stats.get('new_jobs', 0):,}")
        logger.info(f"Jobs reused (unchanged): {self.stats.get('jobs_reused', 0):,}")
        logger.info(f"Jobs removed: {self.stats.get('removed_jobs', 0):,}")
        logger.info(f"Total jobs now: {len(self.jobs):,}")
        logger.info("")
        logger.info(f"Domains processed: {self.stats.get('domains_with_jobs', 0) + self.stats.get('failed_domains', 0)}")
        logger.info(f"Domains with jobs: {self.stats.get('domains_with_jobs', 0)}")
        logger.info("="*60)


def main():
    logger.info("="*60)
    logger.info("AVATURE INCREMENTAL SCRAPER")
    logger.info("="*60)

    # Check for previous results
    previous_file = 'avature_jobs.json'

    if not os.path.exists(previous_file):
        logger.warning(f"\nNo previous results found at {previous_file}")
        logger.info("This will be a FULL scrape (not incremental)")
        logger.info("For incremental updates, run this script again tomorrow\n")

        # Fall back to regular scraper
        from avature_scraper import AvatureScraper
        domains = load_domains_from_file('input_avature_domains.txt')
        scraper = AvatureScraper(max_workers=20, timeout=15)
        jobs = scraper.scrape_domains(domains)
        scraper.print_stats()
        scraper.save_jobs('avature_jobs.json')
        return

    # Load domains
    domains = load_domains_from_file('input_avature_domains.txt')

    # Create incremental scraper
    scraper = IncrementalAvatureScraper(
        previous_results_file=previous_file,
        max_workers=20,
        timeout=15
    )

    # Run incremental scrape
    start_time = time.time()
    jobs = scraper.scrape_domains_incremental(domains)
    end_time = time.time()

    # Print statistics
    scraper.print_incremental_stats()

    # Time stats
    duration = end_time - start_time
    logger.info(f"\nTotal time: {duration:.2f} seconds ({duration/60:.2f} minutes)")

    if scraper.stats.get('new_jobs', 0) > 0:
        time_per_new_job = duration / scraper.stats['new_jobs']
        logger.info(f"Time per new job: {time_per_new_job:.2f} seconds")

    # Save results
    logger.info("\nSaving incremental results...")
    scraper.save_incremental_results('avature_jobs.json')

    # Also save a dated backup
    backup_filename = f"avature_jobs_backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    scraper.save_incremental_results(backup_filename)
    logger.info(f"Backup saved to {backup_filename}")

    # Save CSV
    try:
        import csv
        with open('avature_jobs.csv', 'w', newline='', encoding='utf-8') as f:
            if jobs:
                writer = csv.DictWriter(f, fieldnames=jobs[0].keys())
                writer.writeheader()
                writer.writerows(jobs)
        logger.info("CSV saved to avature_jobs.csv")
    except Exception as e:
        logger.warning(f"Could not save CSV: {e}")

    # Summary
    logger.info("\n" + "="*60)
    logger.info("INCREMENTAL SCRAPE COMPLETE!")
    logger.info("="*60)
    logger.info(f"✓ {scraper.stats.get('new_jobs', 0):,} new jobs added")
    logger.info(f"✓ {scraper.stats.get('jobs_reused', 0):,} existing jobs retained")
    logger.info(f"✓ {len(jobs):,} total jobs in database")

    if scraper.stats.get('removed_jobs', 0) > 0:
        logger.info(f"ℹ {scraper.stats.get('removed_jobs', 0):,} jobs removed (see removed_jobs.txt)")

    logger.info("="*60)


if __name__ == "__main__":
    main()
