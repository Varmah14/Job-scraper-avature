#!/usr/bin/env python3
"""
Test discovery for patterns NOT in starter pack
"""

from avature_domain_discovery import AvatureDomainDiscovery, load_existing_domains
import logging

logging.basicConfig(level=logging.INFO, format='%(message)s')

existing = load_existing_domains('input_avature_domains.txt')
print(f"Existing domains: {len(existing)}\n")

discovery = AvatureDomainDiscovery(timeout=8)

print("Testing patterns likely NOT in starter pack...\n")

# Test 1: Company name variations
print("1. Testing company name variations:")
test_variations = [
    'amazoncareers.avature.net',
    'googlecareers.avature.net',
    'microsoftcareers.avature.net',
    'applecareers.avature.net',
    'metacareers.avature.net',
    'teslacareers.avature.net',
    'nvidiajobs.avature.net',
    'intelcareers.avature.net',
]

found = []
for domain in test_variations:
    if domain not in existing:
        if discovery.test_avature_domain(domain):
            print(f"  ✓ FOUND: {domain}")
            found.append(domain)
        else:
            print(f"  ✗ Not found: {domain}")
    else:
        print(f"  (known): {domain}")

# Test 2: Regional variations
print("\n2. Testing regional variations of known companies:")
regional_tests = [
    'amazonglobal.avature.net',
    'amazoneu.avature.net',
    'amazonapac.avature.net',
    'googleemea.avature.net',
    'microsoftglobal.avature.net',
]

for domain in regional_tests:
    if domain not in existing:
        if discovery.test_avature_domain(domain):
            print(f"  ✓ FOUND: {domain}")
            found.append(domain)
        else:
            print(f"  ✗ Not found: {domain}")

# Test 3: Industry leaders not commonly known
print("\n3. Testing mid-tier companies:")
midtier = [
    'salesforce', 'oracle', 'sap', 'adobe', 'servicenow',
    'workday', 'atlassian', 'spotify', 'uber', 'lyft',
    'airbnb', 'doordash', 'instacart', 'stripe', 'square',
    'zillow', 'redfin', 'compass', 'robinhood', 'coinbase',
]

for company in midtier:
    domain = f"{company}.avature.net"
    if domain not in existing:
        if discovery.test_avature_domain(domain):
            print(f"  ✓ FOUND: {domain}")
            found.append(domain)

# Test 4: Consulting/Professional Services
print("\n4. Testing consulting firms:")
consulting = [
    'bain', 'bcg', 'mckinsey', 'deloitteus', 'pwcus', 'eyus', 'kpmgus',
    'capgemini', 'cognizant', 'infosys', 'wipro', 'tcs',
]

for company in consulting:
    domain = f"{company}.avature.net"
    if domain not in existing:
        if discovery.test_avature_domain(domain):
            print(f"  ✓ FOUND: {domain}")
            found.append(domain)

print(f"\n{'='*60}")
print(f"DISCOVERY TEST RESULTS")
print(f"{'='*60}")
print(f"Total new domains found: {len(found)}")
if found:
    print("\nNew domains:")
    for d in found:
        print(f"  - {d}")

    # Save them
    with open('test_discovered_domains.txt', 'w') as f:
        for d in found:
            f.write(f"{d}\n")
    print(f"\nSaved to test_discovered_domains.txt")
