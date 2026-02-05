# Quick Start Guide

## Installation

```bash
# Install dependencies
pip install requests beautifulsoup4 lxml

# Verify installation
python3 -c "import requests; from bs4 import BeautifulSoup; print('✓ Ready')"
```

## Option 1: Discover + Scrape (Recommended)

**Finds new domains automatically, then scrapes everything**

```bash
python3 run_discovery_and_scrape.py
```

**What it does**:
1. Loads 605 domains from starter pack
2. Runs automated discovery (Certificate Transparency, patterns, DNS)
3. Finds new Avature domains not in starter pack
4. Scrapes all jobs from all domains
5. Saves results to `avature_jobs_complete.json`

**Time**: ~60-120 minutes total

---

## Option 2: Scrape Only (Faster)

**Just scrape the 605 domains from starter pack**

```bash
python3 run_full_scrape.py
```

**Output**: `avature_jobs.json` (15K+ jobs)

**Time**: ~60-90 minutes

---

## Option 3: Discovery Only

**Just find new domains, don't scrape**

```bash
# Basic discovery
python3 avature_domain_discovery.py

# Advanced discovery (Certificate Transparency)
python3 enhanced_discovery.py
```

**Output**: `newly_discovered_domains.txt`

**Time**: ~5 minutes

---

## Monitor Progress

```bash
# Quick status
./monitor_progress.sh

# Live logs
tail -f scraper.log

# Check if running
ps aux | grep python | grep scrape
```

---

## Output Files

After scraping completes, you'll have:

- `avature_jobs.json` - Complete job data (JSON format)
- `avature_jobs.csv` - Same data in CSV format
- `scrape_summary.txt` - Statistics summary
- `scraper.log` - Detailed execution log

---

## Analyze Results

```bash
# Run analysis
python3 analyze_results.py

# View summary
cat scrape_summary.txt

# Check job count
python3 -c "import json; print(json.load(open('avature_jobs.json'))['total_jobs'])"
```

---

## Troubleshooting

**Scraper finds no jobs:**
- Check internet connection
- Verify starter pack file exists: `ls -lh avature_starter_pack.txt`

**Discovery finds nothing new:**
- This is normal - starter pack is very comprehensive
- Only ~1-2 new domains exist beyond the 605 in starter pack

**Timeout errors:**
- Increase timeout in scraper: Edit `run_full_scrape.py`, change `timeout=15` to `timeout=30`

**Memory issues:**
- Reduce workers: Change `max_workers=20` to `max_workers=10`

---

## What Gets Scraped

For each job, the scraper extracts:

- ✅ Job Title
- ✅ Job Description (HTML + clean text)
- ✅ Application URL
- ✅ Job ID
- ✅ Location
- ✅ Business Area (when available)
- ✅ Reference Number (when available)
- ✅ Source Domain

---

## Next Steps

1. **Run the scraper**: `python3 run_discovery_and_scrape.py`
2. **Wait for completion**: ~60-120 minutes
3. **Analyze results**: `python3 analyze_results.py`
4. **Use the data**: Open `avature_jobs.json` or `avature_jobs.csv`

**That's it!** The scraper handles everything automatically.
