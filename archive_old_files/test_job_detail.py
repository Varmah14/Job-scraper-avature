#!/usr/bin/env python3
"""Test job detail extraction"""

import requests
from bs4 import BeautifulSoup
import json
import re

job_url = "https://bloomberg.avature.net/careers/JobDetail/Senior-EU-Regulatory-Affairs-Manager/17091"

print(f"Fetching job from {job_url}...")
response = requests.get(job_url, timeout=10)
print(f"Status: {response.status_code}\n")

if response.status_code == 200:
    soup = BeautifulSoup(response.text, 'html.parser')

    job_data = {'url': job_url}

    # Extract job ID
    match = re.search(r'/(\d+)/?$', job_url)
    if match:
        job_data['job_id'] = match.group(1)

    # Extract title from og:title
    og_title = soup.find('meta', property='og:title')
    if og_title and og_title.get('content'):
        job_data['title'] = og_title['content'].strip()
        print(f"Title: {job_data['title']}")

    # Look for job description
    # Try to find the main content area
    main_content = soup.find('main') or soup.find('div', {'id': 'main'})

    if main_content:
        # Get all text from main content
        text = main_content.get_text(separator='\n', strip=True)
        lines = [l.strip() for l in text.split('\n') if l.strip()]

        print(f"\nFirst 10 lines of content:")
        for i, line in enumerate(lines[:10]):
            print(f"  {i+1}. {line[:100]}")

        # Try to find description section
        desc_keywords = ['description', 'what you', 'responsibilities', 'qualifications']
        for div in main_content.find_all(['div', 'section']):
            div_text = div.get_text(strip=True).lower()
            if any(kw in div_text for kw in desc_keywords):
                if len(div_text) > 200:  # Substantial content
                    job_data['description_text'] = div.get_text(separator=' ', strip=True)
                    print(f"\nFound description ({len(job_data['description_text'])} chars)")
                    break

    print(f"\nExtracted data:")
    print(json.dumps(job_data, indent=2))
