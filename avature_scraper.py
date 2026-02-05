#!/usr/bin/env python3
"""
Comprehensive Avature ATS Scraper
Extracts job postings from Avature-hosted career sites
"""

import requests
import xml.etree.ElementTree as ET
import json
import re
import time
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse
from concurrent.futures import ThreadPoolExecutor, as_completed
from collections import defaultdict
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class AvatureScraper:
    def __init__(self, max_workers=10, timeout=15):
        self.max_workers = max_workers
        self.timeout = timeout
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36'
        })
        self.jobs = []
        self.stats = defaultdict(int)

    def extract_job_from_sitemap_url(self, url):
        """Extract job information from a sitemap job URL"""
        # Pattern: /careers/JobDetail/{title}/{id}
        match = re.search(r'/JobDetail/([^/]+)/(\d+)', url)
        if match:
            return {
                'title_slug': match.group(1).replace('-', ' '),
                'job_id': match.group(2),
                'url': url
            }
        return None

    def fetch_sitemap(self, domain):
        """Fetch and parse sitemap from an Avature domain"""
        sitemap_url = f"https://{domain}/careers/sitemap.xml"

        try:
            response = self.session.get(sitemap_url, timeout=self.timeout)
            if response.status_code != 200:
                logger.debug(f"No sitemap at {sitemap_url}")
                return []

            # Parse XML sitemap
            root = ET.fromstring(response.content)
            namespace = {'ns': 'http://www.sitemaps.org/schemas/sitemap/0.9'}

            job_urls = []
            for url_elem in root.findall('.//ns:url', namespace):
                loc = url_elem.find('ns:loc', namespace)
                if loc is not None and '/JobDetail/' in loc.text:
                    job_urls.append(loc.text)

            logger.info(f"✓ {domain}: Found {len(job_urls)} jobs in sitemap")
            self.stats['domains_with_jobs'] += 1
            self.stats['total_job_urls'] += len(job_urls)
            return job_urls

        except Exception as e:
            logger.debug(f"✗ {domain}: {str(e)}")
            self.stats['failed_domains'] += 1
            return []

    def fetch_job_details(self, job_url):
        """Fetch and extract detailed information from a job page"""
        try:
            response = self.session.get(job_url, timeout=self.timeout)
            if response.status_code != 200:
                return None

            soup = BeautifulSoup(response.text, 'html.parser')

            job_data = {
                'url': job_url,
                'application_url': job_url  # Same as job URL in Avature
            }

            # Extract job ID from URL
            match = re.search(r'/(\d+)/?$', job_url)
            if match:
                job_data['job_id'] = match.group(1)

            # Extract title from og:title meta tag
            og_title = soup.find('meta', property='og:title')
            if og_title and og_title.get('content'):
                job_data['title'] = og_title['content'].strip()

            # Fallback: Try to find h1 with job title
            if 'title' not in job_data:
                h1 = soup.find('h1')
                if h1:
                    job_data['title'] = h1.get_text(strip=True)

            # Extract job description from main content area
            main_content = soup.find('main') or soup.find('div', {'id': 'main'})

            if main_content:
                # Get full HTML of main content
                job_data['description_html'] = str(main_content)
                # Get clean text
                job_data['description_text'] = main_content.get_text(separator=' ', strip=True)

            # Extract location - check multiple patterns
            location = None
            location_patterns = [
                soup.find('meta', {'name': 'location'}),
                soup.find('span', {'class': re.compile(r'location', re.I)}),
                soup.find('div', {'class': re.compile(r'location', re.I)}),
                soup.find(string=re.compile(r'Location', re.I)),
            ]

            for loc_elem in location_patterns:
                if loc_elem:
                    if hasattr(loc_elem, 'name'):
                        if loc_elem.name == 'meta':
                            location = loc_elem.get('content')
                        else:
                            location = loc_elem.get_text(strip=True)
                    else:
                        # It's a text node, get the next sibling
                        next_elem = loc_elem.find_next()
                        if next_elem:
                            location = next_elem.get_text(strip=True)

                    if location and len(location) > 2:
                        job_data['location'] = location
                        break

            # Extract reference number
            ref_pattern = soup.find(string=re.compile(r'Ref\s*#', re.I))
            if ref_pattern:
                next_elem = ref_pattern.find_next()
                if next_elem:
                    job_data['reference_number'] = next_elem.get_text(strip=True)

            # Extract business area / department
            business_pattern = soup.find(string=re.compile(r'Business Area|Department', re.I))
            if business_pattern:
                next_elem = business_pattern.find_next()
                if next_elem:
                    job_data['business_area'] = next_elem.get_text(strip=True)

            return job_data

        except Exception as e:
            logger.debug(f"Error fetching {job_url}: {str(e)}")
            return None

    def scrape_domain(self, domain):
        """Scrape all jobs from a single Avature domain"""
        job_urls = self.fetch_sitemap(domain)

        domain_jobs = []
        for job_url in job_urls:
            job_details = self.fetch_job_details(job_url)
            if job_details:
                job_details['source_domain'] = domain
                domain_jobs.append(job_details)
                self.stats['jobs_scraped'] += 1

        return domain_jobs

    def scrape_domains(self, domains):
        """Scrape jobs from multiple Avature domains concurrently"""
        logger.info(f"Starting scrape of {len(domains)} Avature domains...")
        logger.info(f"Using {self.max_workers} workers")

        with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            future_to_domain = {
                executor.submit(self.scrape_domain, domain): domain
                for domain in domains
            }

            for future in as_completed(future_to_domain):
                domain = future_to_domain[future]
                try:
                    domain_jobs = future.result()
                    self.jobs.extend(domain_jobs)

                    if len(self.jobs) % 100 == 0:
                        logger.info(f"Progress: {len(self.jobs)} jobs scraped so far...")

                except Exception as e:
                    logger.error(f"Error processing {domain}: {str(e)}")

        return self.jobs

    def save_jobs(self, filename='avature_jobs.json'):
        """Save scraped jobs to a JSON file"""
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump({
                'total_jobs': len(self.jobs),
                'stats': dict(self.stats),
                'jobs': self.jobs
            }, f, indent=2, ensure_ascii=False)

        logger.info(f"Saved {len(self.jobs)} jobs to {filename}")

    def print_stats(self):
        """Print scraping statistics"""
        logger.info("\n" + "="*60)
        logger.info("SCRAPING STATISTICS")
        logger.info("="*60)
        logger.info(f"Domains processed: {self.stats.get('domains_with_jobs', 0) + self.stats.get('failed_domains', 0)}")
        logger.info(f"Domains with jobs: {self.stats.get('domains_with_jobs', 0)}")
        logger.info(f"Failed domains: {self.stats.get('failed_domains', 0)}")
        logger.info(f"Total job URLs found: {self.stats.get('total_job_urls', 0)}")
        logger.info(f"Jobs successfully scraped: {len(self.jobs)}")
        logger.info("="*60)


def load_domains_from_file(filename):
    """Load and extract unique Avature domains from URL list"""
    domains = set()

    with open(filename, 'r') as f:
        for line in f:
            line = line.strip()
            if line and line.startswith('http'):
                parsed = urlparse(line)
                if 'avature.net' in parsed.netloc:
                    domains.add(parsed.netloc)

    logger.info(f"Loaded {len(domains)} unique Avature domains from {filename}")
    return sorted(list(domains))


if __name__ == "__main__":
    # Load domains from starter pack
    domains = load_domains_from_file('avature_starter_pack.txt')

    # Create scraper instance
    scraper = AvatureScraper(max_workers=20, timeout=15)

    # Scrape all domains
    jobs = scraper.scrape_domains(domains)

    # Print statistics
    scraper.print_stats()

    # Save results
    scraper.save_jobs('avature_jobs.json')

    logger.info(f"\n✓ Scraping complete! Total jobs: {len(jobs)}")
