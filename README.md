# Avature ATS Scraper

Comprehensive scraper for Avature-hosted job sites with domain discovery and incremental updates.

---

## 🚀 Quick Start

### First Time Setup

```bash
# Install dependencies
pip install requests beautifulsoup4 lxml

# Run the scraper (will do full scrape first time)
python3 incremental_with_discovery.py
```

**Time**: 65-95 minutes (first run)

---

## 📁 Essential Files

### Main Scrapers (Pick One)

| File | What It Does | When to Use |
|------|--------------|-------------|
| **`incremental_with_discovery.py`** ⭐ | Discovers new domains + scrapes new jobs | **Daily use (Recommended)** |
| `fixed_incremental_scraper.py` | Fast incremental updates (no discovery) | When you want speed only |
| `run_full_scrape.py` | Full scrape every time | One-time use or weekly refresh |

### Core Components

- `avature_scraper.py` - Main scraper class (used by all scrapers)
- `enhanced_discovery.py` - Domain discovery system (Certificate Transparency, patterns)
- `avature_domain_discovery.py` - Alternative discovery methods

### Input/Output

- `input_avature_domains.txt` - Base list of 605 Avature domains
- `avature_starter_pack.txt` - Original 781K URLs (for reference)
- `avature_jobs.json` - Output: All scraped jobs
- `avature_jobs.csv` - Output: Jobs in CSV format

### Utilities

- `analyze_results.py` - Analyze scraped data
- `monitor_progress.sh` - Monitor scraper progress
- `test_scraper.py` - Quick test on 3 domains
- `requirements.txt` - Python dependencies

### Documentation

- `README.md` - This file
- `APPROACH.md` - Technical details
- `SCRAPER_OPTIONS.md` - Complete comparison of all scrapers

---

## 🎯 Recommended Daily Workflow

```bash
# Run this daily (15-20 minutes)
python3 incremental_with_discovery.py
```

**What it does**:
1. Discovers new Avature domains (5 min)
2. Finds new jobs from all domains (10-15 min)
3. Appends to existing database (never removes jobs)
4. Exports to JSON and CSV
5. Creates automatic backups

---

## 📊 What Gets Scraped

For each job:
- ✅ Job Title
- ✅ Job Description (HTML + clean text)
- ✅ Application URL
- ✅ Job ID
- ✅ Location
- ✅ Business Area
- ✅ Reference Number
- ✅ Source Domain

---

## 🔄 How Incremental Updates Work

**Day 1** (First run):
```
Discovers domains: 605 base + 2 new = 607 total
Scrapes all jobs: 15,243 jobs
Time: 65-95 minutes
```

**Day 2** (Incremental):
```
Discovers domains: 607 previous + 1 new = 608 total
Keeps: 15,243 old jobs
Scrapes: 200 new jobs only
Total: 15,443 jobs
Time: 15-20 minutes
```

**Result**: Database only grows, never shrinks!

---

## 📂 Output Files

After scraping:
```
avature_jobs.json                      # Complete job database (JSON)
avature_jobs.csv                       # Jobs in CSV format
avature_jobs_backup_[timestamp].json   # Automatic backup
all_avature_domains.txt                # All discovered domains
newly_discovered_domains.txt           # New domains found
scraper.log                            # Detailed execution log
```

---

## 📝 Example Commands

```bash
# Recommended: Daily scraping with discovery
python3 incremental_with_discovery.py

# Fast: Daily scraping without discovery
python3 fixed_incremental_scraper.py

# Full: Re-scrape everything
python3 run_full_scrape.py

# Test: Try on 3 sample domains first
python3 test_scraper.py

# Monitor: Watch progress in real-time
./monitor_progress.sh

# Analyze: View statistics
python3 analyze_results.py
```

---

## 📋 Requirements

```bash
pip install -r requirements.txt
```

**Dependencies**:
- requests (HTTP requests)
- beautifulsoup4 (HTML parsing)
- lxml (XML parsing)

---

## 🔗 Key Features

✅ **Append-Only** - Never removes jobs, only adds new ones
✅ **Domain Discovery** - Finds new Avature sites automatically
✅ **Fixed CSV Export** - Handles all field variations properly
✅ **Safety Backups** - Automatic dated backups every run
✅ **Fast Updates** - Only scrapes new jobs (85% faster)
✅ **Complete Coverage** - Tracks all jobs ever posted

---

For detailed information, see `APPROACH.md` and `SCRAPER_OPTIONS.md`
