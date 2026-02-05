#!/usr/bin/env python3
"""Quick test of sitemap fetching"""

import requests
import xml.etree.ElementTree as ET

domain = 'bloomberg.avature.net'
sitemap_url = f"https://{domain}/careers/sitemap.xml"

print(f"Fetching sitemap from {sitemap_url}...")
response = requests.get(sitemap_url, timeout=10)
print(f"Status: {response.status_code}")

if response.status_code == 200:
    root = ET.fromstring(response.content)
    namespace = {'ns': 'http://www.sitemaps.org/schemas/sitemap/0.9'}

    job_urls = []
    for url_elem in root.findall('.//ns:url', namespace):
        loc = url_elem.find('ns:loc', namespace)
        if loc is not None and '/JobDetail/' in loc.text:
            job_urls.append(loc.text)

    print(f"Found {len(job_urls)} job URLs")
    print(f"Sample URLs:")
    for url in job_urls[:5]:
        print(f"  - {url}")
