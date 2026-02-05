#!/usr/bin/env python3
"""
Complete Avature Scraper with Automated Discovery
1. Discovers new Avature domains
2. Combines with starter pack domains
3. Scrapes all jobs from all domains
"""

import logging
import time
from avature_domain_discovery import AvatureDomainDiscovery, load_existing_domains
from avature_scraper import AvatureScraper

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def main():
    logger.info("="*60)
    logger.info("AVATURE COMPLETE SCRAPER WITH DISCOVERY")
    logger.info("="*60)

    # PHASE 1: DOMAIN DISCOVERY
    logger.info("\n" + "="*60)
    logger.info("PHASE 1: DOMAIN DISCOVERY")
    logger.info("="*60)

    # Load existing domains from starter pack
    existing_domains = load_existing_domains('input_avature_domains.txt')
    logger.info(f"Loaded {len(existing_domains)} domains from starter pack")

    # Discover new domains
    logger.info("\nStarting automated domain discovery...")
    logger.info("This will test multiple discovery methods:")
    logger.info("  1. Fortune 500/1000 company patterns")
    logger.info("  2. Industry-specific patterns")
    logger.info("  3. DNS subdomain enumeration")
    logger.info("  4. Variations of known domains")
    logger.info("  5. Numeric patterns")
    logger.info("")

    discovery_start = time.time()
    discovery = AvatureDomainDiscovery(timeout=10)
    new_domains = discovery.discover_all(known_domains=existing_domains)
    discovery_time = time.time() - discovery_start

    logger.info(f"\nDiscovery completed in {discovery_time:.2f} seconds")
    logger.info(f"New domains found: {len(new_domains)}")

    # Combine all domains
    all_domains = list(set(existing_domains + new_domains))
    logger.info(f"Total domains to scrape: {len(all_domains)}")

    # Save discovery results
    if new_domains:
        with open('newly_discovered_domains.txt', 'w') as f:
            for domain in sorted(new_domains):
                f.write(f"{domain}\n")
        logger.info(f"Saved new domains to newly_discovered_domains.txt")

    with open('all_avature_domains.txt', 'w') as f:
        for domain in sorted(all_domains):
            f.write(f"{domain}\n")
    logger.info(f"Saved complete domain list to all_avature_domains.txt")

    # PHASE 2: JOB SCRAPING
    logger.info("\n" + "="*60)
    logger.info("PHASE 2: JOB SCRAPING")
    logger.info("="*60)

    logger.info(f"\nScraping jobs from {len(all_domains)} domains...")
    logger.info(f"Estimated time: {len(all_domains) * 0.5 / 60:.1f} - {len(all_domains) * 1 / 60:.1f} minutes")

    scrape_start = time.time()
    scraper = AvatureScraper(max_workers=20, timeout=15)
    jobs = scraper.scrape_domains(all_domains)
    scrape_time = time.time() - scrape_start

    # Print statistics
    scraper.print_stats()

    # FINAL SUMMARY
    logger.info("\n" + "="*60)
    logger.info("COMPLETE SUMMARY")
    logger.info("="*60)
    logger.info(f"Discovery time: {discovery_time/60:.2f} minutes")
    logger.info(f"Scraping time: {scrape_time/60:.2f} minutes")
    logger.info(f"Total time: {(discovery_time + scrape_time)/60:.2f} minutes")
    logger.info("")
    logger.info(f"Domains from starter pack: {len(existing_domains)}")
    logger.info(f"Newly discovered domains: {len(new_domains)}")
    logger.info(f"Total domains processed: {len(all_domains)}")
    logger.info(f"Domains with jobs: {scraper.stats.get('domains_with_jobs', 0)}")
    logger.info(f"Total jobs scraped: {len(jobs):,}")
    logger.info("")

    # Save results
    logger.info("Saving results...")
    scraper.save_jobs('avature_jobs_complete.json')

    # Save CSV
    try:
        import csv
        with open('avature_jobs_complete.csv', 'w', newline='', encoding='utf-8') as f:
            if jobs:
                writer = csv.DictWriter(f, fieldnames=jobs[0].keys())
                writer.writeheader()
                writer.writerows(jobs)
        logger.info("Saved CSV: avature_jobs_complete.csv")
    except Exception as e:
        logger.warning(f"Could not save CSV: {e}")

    # Save summary
    with open('complete_scrape_summary.txt', 'w') as f:
        f.write("AVATURE COMPLETE SCRAPER SUMMARY\n")
        f.write("="*60 + "\n\n")
        f.write(f"Date: {time.strftime('%Y-%m-%d %H:%M:%S')}\n\n")
        f.write("DISCOVERY:\n")
        f.write(f"  Starter pack domains: {len(existing_domains)}\n")
        f.write(f"  Newly discovered: {len(new_domains)}\n")
        f.write(f"  Total domains: {len(all_domains)}\n\n")
        f.write("SCRAPING:\n")
        f.write(f"  Domains with jobs: {scraper.stats.get('domains_with_jobs', 0)}\n")
        f.write(f"  Total jobs: {len(jobs):,}\n")
        f.write(f"  Success rate: {scraper.stats.get('domains_with_jobs', 0) * 100 / len(all_domains):.1f}%\n\n")
        f.write("PERFORMANCE:\n")
        f.write(f"  Discovery time: {discovery_time/60:.2f} minutes\n")
        f.write(f"  Scraping time: {scrape_time/60:.2f} minutes\n")
        f.write(f"  Total time: {(discovery_time + scrape_time)/60:.2f} minutes\n")

    logger.info("Saved summary: complete_scrape_summary.txt")

    logger.info("\n" + "="*60)
    logger.info("✓ COMPLETE! Successfully scraped {:,} jobs".format(len(jobs)))
    logger.info("="*60)


if __name__ == "__main__":
    main()
