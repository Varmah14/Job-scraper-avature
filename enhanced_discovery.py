#!/usr/bin/env python3
"""
Enhanced Avature Domain Discovery
Uses multiple advanced techniques to find domains
"""

import requests
import re
import time
from urllib.parse import urlparse, quote
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class EnhancedAvatureDiscovery:
    def __init__(self, timeout=10):
        self.timeout = timeout
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36'
        })
        self.discovered = set()

    def test_avature_domain(self, domain):
        """Test if a domain is a valid Avature site"""
        try:
            sitemap_url = f"https://{domain}/careers/sitemap.xml"
            response = self.session.head(sitemap_url, timeout=self.timeout, allow_redirects=True)
            if response.status_code == 200:
                # Verify it has jobs
                full_response = self.session.get(sitemap_url, timeout=self.timeout)
                return '/JobDetail/' in full_response.text
        except:
            pass
        return False

    def discover_from_common_crawl(self):
        """
        Search Common Crawl index for avature.net domains
        Common Crawl is a free web crawl database
        """
        logger.info("Method 1: Searching Common Crawl index...")

        try:
            # Common Crawl Index API (free)
            # Search for URLs matching *.avature.net
            url = "https://index.commoncrawl.org/CC-MAIN-2024-10-index"
            params = {
                'url': '*.avature.net/*',
                'output': 'json',
                'limit': 1000
            }

            response = self.session.get(url, params=params, timeout=30)
            if response.status_code == 200:
                domains = set()
                for line in response.text.strip().split('\n'):
                    try:
                        import json
                        data = json.loads(line)
                        if 'url' in data:
                            parsed = urlparse(data['url'])
                            if 'avature.net' in parsed.netloc:
                                domains.add(parsed.netloc)
                    except:
                        continue

                logger.info(f"  Found {len(domains)} domains from Common Crawl")
                return list(domains)
        except Exception as e:
            logger.warning(f"  Common Crawl search failed: {e}")

        return []

    def discover_from_certificate_transparency(self):
        """
        Search Certificate Transparency logs for avature.net certificates
        CT logs record all SSL certificates issued
        """
        logger.info("Method 2: Searching Certificate Transparency logs...")

        try:
            # Use crt.sh API (free CT log search)
            url = "https://crt.sh/"
            params = {
                'q': '%.avature.net',
                'output': 'json'
            }

            response = self.session.get(url, params=params, timeout=30)
            if response.status_code == 200:
                import json
                data = json.loads(response.text)

                domains = set()
                for entry in data:
                    name = entry.get('name_value', '')
                    # Extract domain names
                    for line in name.split('\n'):
                        if 'avature.net' in line:
                            # Remove wildcard
                            domain = line.replace('*.', '').strip()
                            if domain and domain.endswith('.avature.net'):
                                domains.add(domain)

                logger.info(f"  Found {len(domains)} domains from CT logs")
                return list(domains)
        except Exception as e:
            logger.warning(f"  CT log search failed: {e}")

        return []

    def discover_from_dns_dumpster(self):
        """
        Use DNSdumpster-style enumeration
        Find subdomains through DNS queries
        """
        logger.info("Method 3: DNS subdomain enumeration...")

        # Common subdomain wordlist for business sites
        subdomains = [
            'www', 'jobs', 'careers', 'apply', 'talent', 'recruiting',
            'hr', 'hiring', 'employment', 'work', 'join',
            'career', 'recruit', 'opportunities', 'openings',

            # Geographic
            'us', 'uk', 'eu', 'emea', 'apac', 'latam', 'americas',
            'europe', 'asia', 'global', 'international',
            'north', 'south', 'east', 'west',

            # Divisions
            'corporate', 'retail', 'tech', 'engineering',
            'sales', 'marketing', 'finance', 'operations',

            # Common company patterns
            'talent', 'university', 'college', 'students',
            'graduates', 'internships', 'campus',
        ]

        found = []
        for subdomain in subdomains:
            domain = f"{subdomain}.avature.net"
            if self.test_avature_domain(domain):
                logger.info(f"  ✓ Found: {domain}")
                found.append(domain)
                self.discovered.add(domain)
            time.sleep(0.1)

        logger.info(f"  DNS enumeration found {len(found)} domains")
        return found

    def discover_from_linkedin_company_pages(self):
        """
        Extract company career page URLs from LinkedIn
        Many companies link to their Avature sites from LinkedIn
        """
        logger.info("Method 4: Analyzing LinkedIn company patterns...")

        # Try common LinkedIn-referenced patterns
        # Companies often use: {companyname}careers.avature.net
        common_suffixes = ['careers', 'jobs', 'talent', 'hiring']

        # Top 100 companies by size (likely to have career sites)
        companies = [
            'amazon', 'walmart', 'apple', 'cvs', 'berkshire',
            'unitedhealth', 'mckesson', 'amerisourcebergen',
            'costco', 'cigna', 'cardinal', 'microsoft', 'kroger',
            'walgreens', 'chevron', 'marathon', 'exxon', 'ford',
            'atnt', 'generalmotors', 'verizon', 'fanniemae',
            'comcast', 'homedepot', 'target', 'freddiemac',
            'anthem', 'boeing', 'centene', 'dell', 'alphabet',
        ]

        found = []
        for company in companies:
            for suffix in common_suffixes:
                domain = f"{company}{suffix}.avature.net"
                if self.test_avature_domain(domain):
                    logger.info(f"  ✓ Found: {domain}")
                    found.append(domain)
                    self.discovered.add(domain)
                    break
            time.sleep(0.1)

        logger.info(f"  LinkedIn patterns found {len(found)} domains")
        return found

    def discover_from_github_references(self):
        """
        Search GitHub for Avature domain references
        Developers sometimes commit config files with Avature URLs
        """
        logger.info("Method 5: Searching GitHub code...")

        try:
            # GitHub Code Search API (requires no auth for limited queries)
            url = "https://api.github.com/search/code"
            params = {
                'q': 'avature.net careers filename:config',
                'per_page': 30
            }

            response = self.session.get(url, params=params, timeout=20)
            if response.status_code == 200:
                import json
                data = json.loads(response.text)

                domains = set()
                for item in data.get('items', []):
                    # Would need to fetch file content and parse for domains
                    # Simplified for now
                    pass

                logger.info(f"  GitHub search returned {data.get('total_count', 0)} results")
        except Exception as e:
            logger.warning(f"  GitHub search failed: {e}")

        return []

    def discover_all(self, existing_domains=None):
        """Run all discovery methods"""
        logger.info("="*60)
        logger.info("ENHANCED AVATURE DOMAIN DISCOVERY")
        logger.info("="*60)

        if existing_domains:
            self.existing = set(existing_domains)
            logger.info(f"Filtering out {len(existing_domains)} known domains\n")
        else:
            self.existing = set()

        all_found = []

        # Method 1: Certificate Transparency (most reliable)
        ct_domains = self.discover_from_certificate_transparency()
        new_ct = [d for d in ct_domains if d not in self.existing]
        all_found.extend(new_ct)
        logger.info(f"  → {len(new_ct)} new domains from CT logs\n")

        # Method 2: DNS enumeration
        dns_domains = self.discover_from_dns_dumpster()
        new_dns = [d for d in dns_domains if d not in self.existing and d not in all_found]
        all_found.extend(new_dns)
        logger.info(f"  → {len(new_dns)} new domains from DNS\n")

        # Method 3: Common patterns
        pattern_domains = self.discover_from_linkedin_company_pages()
        new_patterns = [d for d in pattern_domains if d not in self.existing and d not in all_found]
        all_found.extend(new_patterns)
        logger.info(f"  → {len(new_patterns)} new domains from patterns\n")

        # Remove duplicates
        unique_new = list(set(all_found))

        logger.info("="*60)
        logger.info("DISCOVERY COMPLETE")
        logger.info("="*60)
        logger.info(f"Total new domains found: {len(unique_new)}")

        return unique_new


if __name__ == "__main__":
    from avature_domain_discovery import load_existing_domains

    # Load existing
    existing = load_existing_domains('input_avature_domains.txt')
    logger.info(f"Loaded {len(existing)} existing domains\n")

    # Run enhanced discovery
    discovery = EnhancedAvatureDiscovery(timeout=10)
    new_domains = discovery.discover_all(existing_domains=existing)

    if new_domains:
        logger.info(f"\nNEW DOMAINS DISCOVERED:")
        for domain in sorted(new_domains):
            logger.info(f"  - {domain}")

        # Save results
        with open('enhanced_discovered_domains.txt', 'w') as f:
            for domain in sorted(new_domains):
                f.write(f"{domain}\n")

        logger.info(f"\nSaved to enhanced_discovered_domains.txt")

        # Test each new domain
        logger.info(f"\nVerifying new domains have active jobs...")
        verified = []
        for domain in new_domains:
            if discovery.test_avature_domain(domain):
                logger.info(f"  ✓ {domain} - HAS JOBS")
                verified.append(domain)
            else:
                logger.info(f"  ✗ {domain} - no jobs")

        logger.info(f"\nVerified {len(verified)} domains with active jobs")
    else:
        logger.info("\nNo new domains discovered beyond starter pack")
