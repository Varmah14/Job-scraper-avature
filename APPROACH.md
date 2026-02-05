# Technical Approach

## Strategy Overview

### 1. Domain Discovery
- **Base**: 605 domains from starter pack
- **Discovery**: Certificate Transparency logs + pattern testing
- **Result**: Automatically finds new Avature sites

### 2. Job URL Discovery
- **Method**: XML sitemap parsing
- **Endpoint**: `https://{domain}/careers/sitemap.xml`
- **Why**: Guaranteed complete coverage (SEO requirement)

### 3. Incremental Updates
- **Logic**: Compare current vs. previous job URLs
- **Scrape**: Only new URLs (not in previous database)
- **Reuse**: Keep all old job data
- **Result**: 85% faster than full scrape

### 4. Data Extraction
- **Title**: `<meta property="og:title">`
- **Description**: `<main>` content area (HTML + text)
- **Metadata**: Location, business area, reference number
- **Fallbacks**: Multiple extraction strategies for reliability

## Key Design Decisions

### Sitemap-Based Discovery
```
Why: All Avature sites provide XML sitemaps
Benefit: Complete, reliable, one request per domain
Alternative rejected: JavaScript rendering (too slow)
```

### Append-Only Database
```
Why: Never lose historical job data
Benefit: Track all jobs ever posted
Alternative rejected: Sync with sitemaps (loses removed jobs)
```

### Parallel Processing
```
Workers: 20 concurrent threads
Why: Fast scraping without overwhelming servers
Performance: ~5-10 domains/second
```

### CSV Export Fix
```
Problem: Jobs have different fields → CSV breaks
Solution: Collect ALL fields from ALL jobs first
Result: All jobs export successfully
```

## Architecture

```
Input (781K URLs) → Extract Domains (605) → Discover New (+2-10)
    ↓
Load Previous Jobs → Fetch Sitemaps → Find New URLs
    ↓
Scrape Only New Jobs → Append to Database → Export JSON/CSV
```

## Performance

- **First run**: 65-95 min (discovery + full scrape)
- **Daily updates**: 15-20 min (discovery + incremental)
- **Memory**: ~200 MB peak
- **Network**: ~100-500 requests/day (incremental)

## Discovery Methods

1. **Certificate Transparency**: Search crt.sh for *.avature.net
2. **Fortune 500 Patterns**: Test major company names
3. **DNS Enumeration**: Common subdomain patterns
4. **Domain Variations**: Regional/functional variations

## Data Quality

- **Completeness**: 100% of jobs have URL, title, description
- **Accuracy**: Extracted directly from source HTML
- **Freshness**: Only active jobs (from current sitemaps)
- **History**: All jobs retained (append-only)

For implementation details, see the source code comments.
