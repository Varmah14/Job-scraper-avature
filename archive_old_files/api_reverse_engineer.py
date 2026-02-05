#!/usr/bin/env python3
"""
Reverse-engineer Avature API endpoints by analyzing sample sites
"""

import requests
import json
import re
from urllib.parse import urljoin, urlparse

def analyze_avature_site(base_url):
    """Analyze an Avature site to discover API endpoints and patterns"""

    print(f"\n{'='*60}")
    print(f"Analyzing: {base_url}")
    print(f"{'='*60}")

    try:
        # Fetch the main careers page
        response = requests.get(base_url, timeout=10)
        html = response.text

        # Look for common API patterns in the HTML
        patterns = {
            'searchIndexId': r'"searchIndexId":"([^"]+)"',
            'listSpecId': r'"listSpecId":"([^"]+)"',
            'portalUrlPath': r'"portalUrlPath":"([^"]+)"',
            'portal.id': r'name="avature\.portal\.id"\s+content="([^"]+)"',
            'requestType': r'"requestType":"([^"]+)"',
        }

        findings = {}
        for key, pattern in patterns.items():
            match = re.search(pattern, html)
            if match:
                findings[key] = match.group(1)
                print(f"✓ Found {key}: {match.group(1)}")

        # Try common API endpoints
        domain = urlparse(base_url).netloc
        test_endpoints = [
            f"https://{domain}/api/jobs",
            f"https://{domain}/api/search",
            f"https://{domain}/api/portal/search",
            f"https://{domain}/careers/api/jobs",
            f"https://{domain}/SearchJobs/api",
        ]

        print("\nTesting API endpoints:")
        for endpoint in test_endpoints:
            try:
                r = requests.get(endpoint, timeout=5)
                if r.status_code == 200 and len(r.content) > 0:
                    print(f"✓ {endpoint} - Status: {r.status_code}, Size: {len(r.content)} bytes")
                    # Try to parse as JSON
                    try:
                        data = r.json()
                        print(f"  JSON keys: {list(data.keys())[:10]}")
                    except:
                        pass
            except Exception as e:
                pass

        # Look for JavaScript files that might contain API calls
        js_files = re.findall(r'<script[^>]+src="([^"]+)"', html)
        print(f"\nFound {len(js_files)} JavaScript files")

        return findings

    except Exception as e:
        print(f"✗ Error analyzing {base_url}: {e}")
        return {}

if __name__ == "__main__":
    # Test with the three example sites
    test_sites = [
        "https://bloomberg.avature.net/careers",
        "https://uclahealth.avature.net/careers",
        "https://cbs.avature.net/careers",
    ]

    all_findings = []
    for site in test_sites:
        findings = analyze_avature_site(site)
        all_findings.append({
            'url': site,
            'findings': findings
        })

    print(f"\n{'='*60}")
    print("SUMMARY")
    print(f"{'='*60}")
    print(json.dumps(all_findings, indent=2))
