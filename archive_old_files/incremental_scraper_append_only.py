#!/usr/bin/env python3
"""
Incremental Avature Scraper - APPEND ONLY Version
Never removes jobs - only adds new ones
Keeps complete historical record of all jobs ever found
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


class AppendOnlyAvatureScraper(AvatureScraper):
    """Extended scraper that ONLY APPENDS new jobs, never removes"""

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

    def scrape_domain_append_only(self, domain):
        """Scrape a domain, only fetching NEW job URLs"""

        # Get all current job URLs from sitemap
        job_urls = self.fetch_sitemap(domain)

        if not job_urls:
            return []

        # Determine which jobs are new
        new_urls = []
        existing_urls = []

        for url in job_urls:
            if url in self.previous_urls:
                existing_urls.append(url)
            else:
                new_urls.append(url)

        logger.info(f"  {domain}: {len(new_urls)} new jobs to scrape")

        # Fetch details for NEW jobs only
        domain_jobs = []
        for job_url in new_urls:
            job_details = self.fetch_job_details(job_url)
            if job_details:
                job_details['source_domain'] = domain
                job_details['first_seen'] = datetime.now().isoformat()
                job_details['is_new'] = True  # Mark as new
                domain_jobs.append(job_details)
                self.stats['jobs_scraped'] += 1
                self.stats['new_jobs'] += 1

        return domain_jobs

    def scrape_domains_append_only(self, domains):
        """Scrape multiple domains - APPEND ONLY (never remove jobs)"""

        logger.info(f"\nAPPEND-ONLY scrape starting...")
        logger.info(f"Domains to check: {len(domains)}")
        logger.info(f"Previously scraped jobs: {len(self.previous_jobs)}")
        logger.info(f"Strategy: Keep ALL old jobs + Add new jobs")

        # Initialize stats
        self.stats['new_jobs'] = 0
        self.stats['jobs_kept'] = len(self.previous_jobs)

        # Start with ALL previous jobs (never remove anything)
        logger.info(f"\n✓ Keeping all {len(self.previous_jobs)} previous jobs")

        # Mark old jobs as not new
        for job in self.previous_jobs.values():
            if 'is_new' in job:
                job['is_new'] = False  # They're not new anymore
            self.jobs.append(job)

        # Scrape new jobs only
        from concurrent.futures import ThreadPoolExecutor, as_completed

        logger.info(f"Checking for new jobs across {len(domains)} domains...\n")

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

                    if self.stats['new_jobs'] % 50 == 0 and self.stats['new_jobs'] > 0:
                        logger.info(f"Progress: {self.stats['new_jobs']} new jobs found so far...")

                except Exception as e:
                    logger.error(f"Error processing {domain}: {str(e)}")

        return self.jobs

    def save_append_only_results(self, filename='avature_jobs.json'):
        """Save results with append-only metadata"""

        output = {
            'scrape_date': datetime.now().isoformat(),
            'scrape_type': 'append_only',
            'total_jobs': len(self.jobs),
            'stats': {
                **dict(self.stats),
                'previous_job_count': len(self.previous_jobs),
                'new_jobs_added': self.stats.get('new_jobs', 0),
                'jobs_kept_from_previous': self.stats.get('jobs_kept', 0),
                'note': 'This scraper NEVER removes jobs - only appends new ones'
            },
            'jobs': self.jobs
        }

        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(output, f, indent=2, ensure_ascii=False)

        logger.info(f"Saved {len(self.jobs)} jobs to {filename}")

    def print_append_only_stats(self):
        """Print append-only scraping statistics"""

        logger.info("\n" + "="*60)
        logger.info("APPEND-ONLY SCRAPING STATISTICS")
        logger.info("="*60)
        logger.info(f"Previous job count: {len(self.previous_jobs):,}")
        logger.info(f"New jobs found: {self.stats.get('new_jobs', 0):,}")
        logger.info(f"Total jobs now: {len(self.jobs):,}")
        logger.info(f"Jobs removed: 0 (append-only mode)")
        logger.info("")
        logger.info(f"Domains processed: {self.stats.get('domains_with_jobs', 0) + self.stats.get('failed_domains', 0)}")
        logger.info(f"Domains with new jobs: {self.stats.get('domains_with_jobs', 0)}")
        logger.info("="*60)


def main():
    logger.info("="*60)
    logger.info("AVATURE APPEND-ONLY SCRAPER")
    logger.info("="*60)
    logger.info("Strategy: Keep ALL previous jobs + Add new jobs")
    logger.info("Never removes jobs from database")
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

    # Create append-only scraper
    scraper = AppendOnlyAvatureScraper(
        previous_results_file=previous_file,
        max_workers=20,
        timeout=15
    )

    # Run append-only scrape
    start_time = time.time()
    jobs = scraper.scrape_domains_append_only(domains)
    end_time = time.time()

    # Print statistics
    scraper.print_append_only_stats()

    # Time stats
    duration = end_time - start_time
    logger.info(f"\nTotal time: {duration:.2f} seconds ({duration/60:.2f} minutes)")

    if scraper.stats.get('new_jobs', 0) > 0:
        time_per_new_job = duration / scraper.stats['new_jobs']
        logger.info(f"Time per new job: {time_per_new_job:.2f} seconds")

    # Save results
    logger.info("\nSaving append-only results...")
    scraper.save_append_only_results('avature_jobs.json')

    # Also save a dated backup
    backup_filename = f"avature_jobs_backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    scraper.save_append_only_results(backup_filename)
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
    logger.info("APPEND-ONLY SCRAPE COMPLETE!")
    logger.info("="*60)
    logger.info(f"✓ {scraper.stats.get('new_jobs', 0):,} new jobs added")
    logger.info(f"✓ {len(self.previous_jobs):,} previous jobs retained")
    logger.info(f"✓ {len(jobs):,} total jobs in database")
    logger.info(f"✓ 0 jobs removed (append-only mode)")
    logger.info("="*60)


if __name__ == "__main__":
    main()
