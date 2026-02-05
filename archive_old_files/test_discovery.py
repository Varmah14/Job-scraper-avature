#!/usr/bin/env python3
"""
Quick test of domain discovery - just test a few patterns
"""

from avature_domain_discovery import AvatureDomainDiscovery, load_existing_domains
import logging

logging.basicConfig(level=logging.INFO, format='%(message)s')

# Load existing domains
existing = load_existing_domains('input_avature_domains.txt')
print(f"Existing domains: {len(existing)}")
print(f"Sample existing: {existing[:5]}\n")

# Test just a few companies
discovery = AvatureDomainDiscovery(timeout=8)

print("Testing 10 sample companies...")
test_companies = [
    'microsoft', 'google', 'apple', 'amazon', 'meta',
    'walmart', 'target', 'nike', 'starbucks', 'tesla'
]

found = []
for company in test_companies:
    patterns = [
        f"{company}.avature.net",
        f"{company}careers.avature.net",
        f"{company}-careers.avature.net",
    ]

    for domain in patterns:
        if domain not in existing:
            if discovery.test_avature_domain(domain):
                print(f"✓ NEW DOMAIN FOUND: {domain}")
                found.append(domain)
                break
        else:
            print(f"  (already known: {domain})")
            break

print(f"\nTest complete: Found {len(found)} new domains")
if found:
    print("New domains:")
    for d in found:
        print(f"  - {d}")
