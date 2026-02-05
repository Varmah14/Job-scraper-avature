#!/usr/bin/env python3
"""
Main script to run the complete Avature scraping process
"""

from avature_scraper import AvatureScraper, load_domains_from_file
import logging
import time

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def main():
    logger.info("="*60)
    logger.info("AVATURE ATS COMPREHENSIVE SCRAPER")
    logger.info("="*60)

    # Load domains from starter pack
    logger.info("\nLoading domains...")
    domains = load_domains_from_file('avature_starter_pack.txt')

    logger.info(f"Total domains to scrape: {len(domains)}")
    logger.info(f"Starting full scrape at {time.strftime('%Y-%m-%d %H:%M:%S')}")

    # Create scraper with optimized settings
    # Use 20 workers for faster scraping, 15s timeout
    scraper = AvatureScraper(max_workers=20, timeout=15)

    # Start scraping
    start_time = time.time()
    jobs = scraper.scrape_domains(domains)
    end_time = time.time()

    # Print statistics
    scraper.print_stats()

    # Calculate time
    duration = end_time - start_time
    logger.info(f"\nTotal time: {duration:.2f} seconds ({duration/60:.2f} minutes)")
    logger.info(f"Average time per domain: {duration/len(domains):.2f} seconds")

    if len(jobs) > 0:
        logger.info(f"Average jobs per domain: {len(jobs)/scraper.stats.get('domains_with_jobs', 1):.2f}")

    # Save results
    logger.info("\nSaving results...")
    scraper.save_jobs('avature_jobs.json')

    # Also save a CSV for easier analysis
    try:
        import csv

        with open('avature_jobs.csv', 'w', newline='', encoding='utf-8') as f:
            if jobs:
                writer = csv.DictWriter(f, fieldnames=jobs[0].keys())
                writer.writeheader()
                writer.writerows(jobs)

        logger.info(f"Also saved as avature_jobs.csv")
    except Exception as e:
        logger.warning(f"Could not save CSV: {e}")

    # Create summary file
    with open('scrape_summary.txt', 'w') as f:
        f.write("AVATURE ATS SCRAPING SUMMARY\n")
        f.write("="*60 + "\n\n")
        f.write(f"Date: {time.strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write(f"Total domains processed: {len(domains)}\n")
        f.write(f"Domains with jobs: {scraper.stats.get('domains_with_jobs', 0)}\n")
        f.write(f"Total jobs scraped: {len(jobs)}\n")
        f.write(f"Time taken: {duration/60:.2f} minutes\n\n")

        if jobs:
            f.write("Sample job:\n")
            f.write(f"  Title: {jobs[0].get('title', 'N/A')}\n")
            f.write(f"  URL: {jobs[0].get('url', 'N/A')}\n")
            f.write(f"  Domain: {jobs[0].get('source_domain', 'N/A')}\n")

    logger.info(f"Saved summary to scrape_summary.txt")

    logger.info("\n" + "="*60)
    logger.info("SCRAPING COMPLETE!")
    logger.info(f"✓ {len(jobs)} jobs successfully scraped")
    logger.info("="*60)

if __name__ == "__main__":
    main()
