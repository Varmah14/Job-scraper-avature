#!/usr/bin/env python3
"""
Automated Avature Domain Discovery System
Finds new Avature-hosted career sites beyond the starter pack
"""

import requests
import re
import time
from urllib.parse import urlparse
from concurrent.futures import ThreadPoolExecutor, as_completed
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class AvatureDomainDiscovery:
    def __init__(self, timeout=10):
        self.timeout = timeout
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36'
        })
        self.discovered_domains = set()

    def test_avature_domain(self, domain):
        """Test if a domain is a valid Avature site with jobs"""
        try:
            # Test sitemap endpoint
            sitemap_url = f"https://{domain}/careers/sitemap.xml"
            response = self.session.head(sitemap_url, timeout=self.timeout, allow_redirects=True)

            if response.status_code == 200:
                # Verify it has jobs by checking for JobDetail URLs
                full_response = self.session.get(sitemap_url, timeout=self.timeout)
                if '/JobDetail/' in full_response.text:
                    return True
        except:
            pass

        return False

    def discover_fortune_companies(self):
        """Test Fortune 500/1000 company name patterns"""
        logger.info("Method 1: Testing Fortune company patterns...")

        # Major companies that might use Avature
        companies = [
            # Tech
            'microsoft', 'google', 'apple', 'meta', 'amazon', 'netflix', 'salesforce',
            'oracle', 'adobe', 'intel', 'nvidia', 'amd', 'qualcomm', 'cisco',
            'ibm', 'dell', 'hp', 'vmware', 'servicenow', 'workday', 'zoom',

            # Finance
            'jpmorgan', 'jpmorganchase', 'chase', 'wellsfargo', 'bofa', 'bankofamerica',
            'citigroup', 'citi', 'goldmansachs', 'morganstanley', 'amex', 'visa',
            'mastercard', 'paypal', 'schwab', 'fidelity', 'vanguard', 'blackrock',

            # Healthcare/Pharma
            'pfizer', 'jnj', 'johnsonandjohnson', 'merck', 'abbvie', 'bristol',
            'bms', 'lilly', 'novartis', 'roche', 'sanofi', 'gsk', 'biogen',
            'unitedhealth', 'anthem', 'cigna', 'humana', 'cvs', 'walgreens',

            # Retail/Consumer
            'walmart', 'target', 'costco', 'homedepot', 'lowes', 'bestbuy',
            'macys', 'kohls', 'tjx', 'ross', 'gap', 'nike', 'adidas',
            'underarmour', 'lululemon', 'northface', 'patagonia',

            # Food/Beverage
            'mcdonalds', 'starbucks', 'chipotle', 'subway', 'wendys', 'burgerking',
            'yum', 'tacobell', 'kfc', 'pizzahut', 'dominos', 'pepsi', 'cocacola',
            'kraft', 'nestle', 'unilever', 'generalmills', 'kellogg', 'mondelez',

            # Auto
            'ford', 'gm', 'generalmotors', 'stellantis', 'tesla', 'rivian',
            'toyota', 'honda', 'nissan', 'bmw', 'mercedes', 'volkswagen',

            # Energy
            'exxon', 'exxonmobil', 'chevron', 'shell', 'bp', 'conocophillips',
            'marathon', 'valero', 'phillips66', 'occidental', 'halliburton',

            # Industrial
            'ge', 'generalelectric', 'honeywell', '3m', 'caterpillar', 'boeing',
            'lockheedmartin', 'raytheon', 'northropgrumman', 'deere', 'emerson',

            # Telecom/Media
            'att', 'verizon', 'tmobile', 'comcast', 'charter', 'disney',
            'warnermedia', 'paramount', 'nbcuniversal', 'fox', 'cbs',

            # Transportation/Logistics
            'fedex', 'ups', 'usps', 'delta', 'united', 'american', 'southwest',
            'marriott', 'hilton', 'hyatt', 'ihg', 'accor', 'wyndham',

            # Consulting/Professional Services
            'deloitte', 'pwc', 'ey', 'kpmg', 'mckinsey', 'bain', 'bcg',
            'accenture', 'capgemini', 'cognizant', 'infosys', 'wipro', 'tcs',

            # Insurance
            'progressive', 'geico', 'statefarm', 'allstate', 'travelers',
            'nationwide', 'liberty', 'metlife', 'prudential', 'aig',
        ]

        found = []

        for company in companies:
            # Try multiple domain patterns
            patterns = [
                f"{company}.avature.net",
                f"{company}careers.avature.net",
                f"{company}-careers.avature.net",
                f"{company}jobs.avature.net",
                f"{company}-jobs.avature.net",
            ]

            for domain in patterns:
                if self.test_avature_domain(domain):
                    logger.info(f"  ✓ Found: {domain}")
                    found.append(domain)
                    self.discovered_domains.add(domain)
                    break  # Don't try other patterns for this company

            time.sleep(0.2)  # Rate limiting

        logger.info(f"Fortune companies: Found {len(found)} new domains")
        return found

    def discover_industry_patterns(self):
        """Test common industry and sector patterns"""
        logger.info("\nMethod 2: Testing industry patterns...")

        # Industry terms that might be used in domain names
        industry_terms = [
            'tech', 'technology', 'software', 'data', 'cloud', 'ai', 'digital',
            'finance', 'financial', 'banking', 'capital', 'investment', 'wealth',
            'healthcare', 'health', 'medical', 'pharma', 'biotech', 'lifesciences',
            'retail', 'shopping', 'ecommerce', 'consumer', 'fashion', 'apparel',
            'manufacturing', 'industrial', 'engineering', 'automotive', 'aerospace',
            'energy', 'power', 'utilities', 'renewable', 'solar', 'oil', 'gas',
            'consulting', 'advisory', 'professional', 'services', 'business',
            'media', 'entertainment', 'gaming', 'sports', 'telecom', 'wireless',
            'realestate', 'property', 'construction', 'hospitality', 'travel',
            'education', 'university', 'college', 'research', 'science',
            'logistics', 'supply', 'transportation', 'shipping', 'freight',
        ]

        found = []

        for term in industry_terms:
            patterns = [
                f"{term}.avature.net",
                f"{term}careers.avature.net",
                f"{term}jobs.avature.net",
            ]

            for domain in patterns:
                if self.test_avature_domain(domain):
                    logger.info(f"  ✓ Found: {domain}")
                    found.append(domain)
                    self.discovered_domains.add(domain)
                    break

            time.sleep(0.2)

        logger.info(f"Industry patterns: Found {len(found)} new domains")
        return found

    def discover_from_dns_enumeration(self):
        """Try common subdomain patterns on avature.net"""
        logger.info("\nMethod 3: Testing common subdomain patterns...")

        # Common company/brand name patterns
        patterns = [
            # Single letters (for large companies)
            *[f"{letter}.avature.net" for letter in 'abcdefghijklmnopqrstuvwxyz'],

            # Common business terms
            'jobs', 'careers', 'hiring', 'talent', 'recruit', 'employment',
            'apply', 'opportunities', 'work', 'join', 'team',

            # Geographic
            'us', 'uk', 'eu', 'apac', 'emea', 'global', 'international',
            'americas', 'europe', 'asia', 'north', 'south', 'east', 'west',

            # Common prefixes
            'my', 'our', 'we', 'join', 'work', 'career',
        ]

        found = []

        for pattern in patterns:
            domain = f"{pattern}.avature.net"
            if self.test_avature_domain(domain):
                logger.info(f"  ✓ Found: {domain}")
                found.append(domain)
                self.discovered_domains.add(domain)

            time.sleep(0.1)

        logger.info(f"Subdomain enumeration: Found {len(found)} new domains")
        return found

    def discover_from_similar_domains(self, known_domains):
        """Find variations of known working domains"""
        logger.info("\nMethod 4: Testing variations of known domains...")

        found = []

        for known in known_domains[:50]:  # Test top 50 known domains
            # Extract company name
            company = known.replace('.avature.net', '')

            # Try variations
            variations = [
                f"{company}global.avature.net",
                f"{company}us.avature.net",
                f"{company}uk.avature.net",
                f"{company}eu.avature.net",
                f"{company}apac.avature.net",
                f"{company}2.avature.net",
                f"{company}talent.avature.net",
                f"global{company}.avature.net",
                f"talent{company}.avature.net",
            ]

            for domain in variations:
                if domain not in known_domains and self.test_avature_domain(domain):
                    logger.info(f"  ✓ Found: {domain}")
                    found.append(domain)
                    self.discovered_domains.add(domain)

            time.sleep(0.1)

        logger.info(f"Domain variations: Found {len(found)} new domains")
        return found

    def discover_from_number_patterns(self):
        """Test numeric patterns (some companies use numbers)"""
        logger.info("\nMethod 5: Testing numeric patterns...")

        found = []

        # Some companies use numbers in their Avature subdomains
        # Test reasonable range
        for i in range(1, 100):
            patterns = [
                f"company{i}.avature.net",
                f"client{i}.avature.net",
                f"org{i}.avature.net",
            ]

            for domain in patterns:
                if self.test_avature_domain(domain):
                    logger.info(f"  ✓ Found: {domain}")
                    found.append(domain)
                    self.discovered_domains.add(domain)

            time.sleep(0.05)

        logger.info(f"Numeric patterns: Found {len(found)} new domains")
        return found

    def discover_all(self, known_domains=None):
        """Run all discovery methods"""
        logger.info("="*60)
        logger.info("AVATURE DOMAIN DISCOVERY")
        logger.info("="*60)

        if known_domains:
            logger.info(f"Known domains to avoid: {len(known_domains)}")
            # Filter out known domains from results
            self.known_domains = set(known_domains)
        else:
            self.known_domains = set()

        all_found = []

        # Run discovery methods
        all_found.extend(self.discover_fortune_companies())
        all_found.extend(self.discover_industry_patterns())
        all_found.extend(self.discover_from_dns_enumeration())

        if known_domains:
            all_found.extend(self.discover_from_similar_domains(known_domains))

        all_found.extend(self.discover_from_number_patterns())

        # Remove duplicates and known domains
        unique_new = list(set(all_found) - self.known_domains)

        logger.info("\n" + "="*60)
        logger.info("DISCOVERY SUMMARY")
        logger.info("="*60)
        logger.info(f"Total new domains discovered: {len(unique_new)}")

        return unique_new


def load_existing_domains(filename='input_avature_domains.txt'):
    """Load existing domains from file"""
    try:
        with open(filename, 'r') as f:
            return [line.strip() for line in f if line.strip()]
    except FileNotFoundError:
        return []


if __name__ == "__main__":
    # Load existing domains
    existing = load_existing_domains()
    logger.info(f"Loaded {len(existing)} existing domains from starter pack")

    # Discover new domains
    discovery = AvatureDomainDiscovery(timeout=10)
    new_domains = discovery.discover_all(known_domains=existing)

    # Save results
    if new_domains:
        logger.info(f"\nNew domains found:")
        for domain in sorted(new_domains):
            logger.info(f"  - {domain}")

        # Save to file
        with open('newly_discovered_domains.txt', 'w') as f:
            for domain in sorted(new_domains):
                f.write(f"{domain}\n")

        logger.info(f"\nSaved {len(new_domains)} new domains to newly_discovered_domains.txt")

        # Create combined list
        all_domains = existing + new_domains
        with open('all_avature_domains.txt', 'w') as f:
            for domain in sorted(set(all_domains)):
                f.write(f"{domain}\n")

        logger.info(f"Total domains (old + new): {len(all_domains)}")
        logger.info(f"Saved complete list to all_avature_domains.txt")
    else:
        logger.info("\nNo new domains discovered")
