#!/usr/bin/env python3
"""
Discover additional Avature domains beyond the starter pack
Using web search and common patterns
"""

import requests
import re
from urllib.parse import urlparse
import time

def discover_via_google_dorks():
    """
    Use Google search patterns to find Avature domains
    Note: This is a placeholder - actual implementation would require
    Google Custom Search API or web scraping
    """
    # Common Google dorks for finding Avature sites:
    dorks = [
        'site:avature.net/careers',
        'inurl:avature.net/careers "apply"',
        'inurl:avature.net "job" OR "career"'
    ]

    print("Google dork patterns to manually search:")
    for dork in dorks:
        print(f"  - {dork}")

    return []

def discover_via_fortune_companies():
    """
    Many Fortune 500/1000 companies use Avature
    Try common company name patterns
    """
    # Sample of major companies that might use Avature
    companies = [
        'microsoft', 'google', 'apple', 'amazon', 'meta', 'netflix',
        'tesla', 'nike', 'walmart', 'target', 'costco', 'homedepot',
        'jpmorgan', 'chase', 'wellsfargo', 'citigroup', 'bofa',
        'pfizer', 'jnj', 'merck', 'abbvie', 'bristol',
        'exxon', 'chevron', 'shell', 'bp', 'conocophillips',
        'ge', 'honeywell', '3m', 'caterpillar', 'boeing',
        'att', 'verizon', 'tmobile', 'comcast', 'disney',
        'ford', 'gm', 'toyota', 'honda', 'nissan',
        'pepsi', 'cocacola', 'kraft', 'nestle', 'unilever',
        'mcdonalds', 'starbucks', 'chipotle', 'subway',
        'fedex', 'ups', 'delta', 'united', 'american',
        'marriott', 'hilton', 'hyatt', 'ihg',
    ]

    found_domains = []

    print(f"\nTesting {len(companies)} company name patterns...")

    for company in companies:
        # Try various domain patterns
        patterns = [
            f"{company}.avature.net",
            f"{company}careers.avature.net",
            f"{company}-careers.avature.net",
            f"{company}jobs.avature.net",
        ]

        for domain in patterns:
            url = f"https://{domain}/careers"
            try:
                response = requests.head(url, timeout=5, allow_redirects=True)
                if response.status_code == 200:
                    found_domains.append(domain)
                    print(f"  ✓ Found: {domain}")
                    break  # Don't try other patterns for this company
            except:
                pass

        time.sleep(0.1)  # Be nice to servers

    return found_domains

def discover_via_industry_patterns():
    """
    Try common industry and sector patterns
    """
    industries = [
        'healthcare', 'pharma', 'biotech', 'medical',
        'finance', 'bank', 'insurance', 'investment',
        'tech', 'software', 'consulting', 'advisory',
        'retail', 'fashion', 'apparel', 'luxury',
        'energy', 'oil', 'gas', 'utilities',
        'auto', 'automotive', 'manufacturing',
        'aerospace', 'defense', 'aviation',
        'hospitality', 'hotel', 'restaurant',
        'media', 'entertainment', 'gaming',
        'telecom', 'wireless', 'broadband',
    ]

    found_domains = []

    print(f"\nTesting {len(industries)} industry pattern combinations...")

    # Try industry + common suffixes
    for industry in industries[:10]:  # Limit to avoid too many requests
        domain = f"{industry}.avature.net"
        url = f"https://{domain}/careers"
        try:
            response = requests.head(url, timeout=5)
            if response.status_code == 200:
                found_domains.append(domain)
                print(f"  ✓ Found: {domain}")
        except:
            pass

        time.sleep(0.1)

    return found_domains

def extract_domains_from_starter_pack(filename):
    """Get existing domains from starter pack for deduplication"""
    domains = set()
    with open(filename, 'r') as f:
        for line in f:
            line = line.strip()
            if line and 'avature.net' in line:
                parsed = urlparse(line)
                domains.add(parsed.netloc)
    return domains

if __name__ == "__main__":
    print("="*60)
    print("AVATURE DOMAIN DISCOVERY")
    print("="*60)

    # Get existing domains
    existing = extract_domains_from_starter_pack('avature_starter_pack.txt')
    print(f"\nExisting domains in starter pack: {len(existing)}")

    # Discover new domains
    new_domains = []

    # Method 1: Fortune company patterns
    found = discover_via_fortune_companies()
    new_domains.extend(found)

    # Method 2: Industry patterns
    found = discover_via_industry_patterns()
    new_domains.extend(found)

    # Method 3: Google dorks (manual)
    discover_via_google_dorks()

    # Deduplicate against existing
    truly_new = [d for d in new_domains if d not in existing]

    print(f"\n{'='*60}")
    print(f"DISCOVERY RESULTS")
    print(f"{'='*60}")
    print(f"New domains found: {len(truly_new)}")

    if truly_new:
        print("\nNew domains:")
        for domain in truly_new:
            print(f"  - {domain}")

        # Save to file
        with open('discovered_avature_domains.txt', 'w') as f:
            for domain in truly_new:
                f.write(f"https://{domain}/careers\n")

        print(f"\nSaved to discovered_avature_domains.txt")
