#!/usr/bin/env python3
"""
Test the Avature scraper on a few sample domains
"""

from avature_scraper import AvatureScraper
import json

# Test with a few known domains
test_domains = [
    'bloomberg.avature.net',
    'uclahealth.avature.net',
    'abbvie.avature.net',
]

print("Testing Avature scraper on sample domains...")
print(f"Test domains: {test_domains}\n")

scraper = AvatureScraper(max_workers=3, timeout=15)
jobs = scraper.scrape_domains(test_domains)

scraper.print_stats()

# Save test results
scraper.save_jobs('test_avature_jobs.json')

# Print sample jobs
if jobs:
    print(f"\nSample job data:")
    print(json.dumps(jobs[0], indent=2))
