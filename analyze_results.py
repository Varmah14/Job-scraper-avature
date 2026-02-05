#!/usr/bin/env python3
"""
Analyze the scraped job data and generate insights
"""

import json
from collections import defaultdict, Counter
import re

def analyze_jobs(filename='avature_jobs.json'):
    """Analyze the scraped job data"""

    print("Loading job data...")
    with open(filename, 'r') as f:
        data = json.load(f)

    jobs = data['jobs']
    total = data['total_jobs']

    print(f"\n{'='*60}")
    print(f"AVATURE JOBS ANALYSIS")
    print(f"{'='*60}\n")

    print(f"Total jobs scraped: {total:,}")
    print(f"Jobs with data: {len(jobs):,}")

    # Analyze by domain
    by_domain = defaultdict(int)
    for job in jobs:
        by_domain[job.get('source_domain', 'unknown')] += 1

    print(f"\nUnique domains: {len(by_domain)}")
    print(f"\nTop 20 domains by job count:")
    for i, (domain, count) in enumerate(sorted(by_domain.items(), key=lambda x: x[1], reverse=True)[:20], 1):
        print(f"  {i:2}. {count:5,} jobs - {domain}")

    # Analyze locations
    locations = []
    for job in jobs:
        loc = job.get('location')
        if loc and len(loc) > 2:
            locations.append(loc)

    if locations:
        print(f"\nJobs with location data: {len(locations):,} ({len(locations)*100/len(jobs):.1f}%)")
        print(f"\nTop 20 locations:")
        for i, (loc, count) in enumerate(Counter(locations).most_common(20), 1):
            print(f"  {i:2}. {count:5,} jobs - {loc}")

    # Analyze titles
    print(f"\nMost common job title keywords:")
    title_words = []
    for job in jobs:
        title = job.get('title', '')
        # Extract significant words (3+ chars, not common words)
        words = [w for w in re.findall(r'\b\w{3,}\b', title.lower())
                 if w not in ['the', 'and', 'for', 'with', 'from', 'this', 'that']]
        title_words.extend(words)

    if title_words:
        for i, (word, count) in enumerate(Counter(title_words).most_common(30), 1):
            print(f"  {i:2}. {word:20} - {count:5,} occurrences")

    # Calculate data completeness
    print(f"\n{'='*60}")
    print("DATA COMPLETENESS")
    print(f"{'='*60}")

    fields_to_check = {
        'title': 'Job Title',
        'description_text': 'Description',
        'location': 'Location',
        'business_area': 'Business Area',
        'reference_number': 'Reference Number',
        'job_id': 'Job ID',
    }

    for field, label in fields_to_check.items():
        count = sum(1 for job in jobs if job.get(field))
        pct = count * 100 / len(jobs) if jobs else 0
        print(f"  {label:20} : {count:6,} / {len(jobs):6,} ({pct:5.1f}%)")

    # Export summary
    summary = {
        'total_jobs': total,
        'unique_domains': len(by_domain),
        'top_domains': dict(sorted(by_domain.items(), key=lambda x: x[1], reverse=True)[:20]),
        'data_completeness': {
            field: {
                'count': sum(1 for job in jobs if job.get(field)),
                'percentage': sum(1 for job in jobs if job.get(field)) * 100 / len(jobs) if jobs else 0
            }
            for field in fields_to_check.keys()
        }
    }

    with open('analysis_summary.json', 'w') as f:
        json.dump(summary, f, indent=2)

    print(f"\nSummary saved to analysis_summary.json")

if __name__ == "__main__":
    import sys

    filename = sys.argv[1] if len(sys.argv) > 1 else 'avature_jobs.json'

    try:
        analyze_jobs(filename)
    except FileNotFoundError:
        print(f"Error: {filename} not found")
        print("Run the scraper first: python3 run_full_scrape.py")
    except Exception as e:
        print(f"Error analyzing jobs: {e}")
