# Scraper Comparison Guide

## Which Scraper Should I Use?

Quick decision guide:

```
┌─────────────────────────────────────────────┐
│  What do you want to do?                    │
└─────────────────────────────────────────────┘
           │
           ├─► First time scraping?
           │   → Use: run_full_scrape.py
           │   → Time: 60-90 minutes
           │   → Gets: All ~15K jobs
           │
           ├─► Daily/regular updates?
           │   → Use: incremental_scraper.py  ⭐ RECOMMENDED
           │   → Time: 10-15 minutes
           │   → Gets: Only NEW jobs
           │
           ├─► Want to find new Avature sites?
           │   → Use: run_discovery_and_scrape.py
           │   → Time: 65-125 minutes
           │   → Gets: New domains + all jobs
           │
           └─► Just testing?
               → Use: test_scraper.py
               → Time: 1-2 minutes
               → Gets: Sample from 3 domains
```

---

## Detailed Comparison

### 1. `run_full_scrape.py` - Full Scraper

**Use when**:
- ✅ First time running the scraper
- ✅ Want to refresh everything from scratch
- ✅ Weekly full refresh

**Process**:
```
1. Load 605 domains from starter pack
2. Fetch sitemap from each domain
3. Scrape ALL job URLs
4. Save complete results
```

**Command**:
```bash
python3 run_full_scrape.py
```

**Output**:
- `avature_jobs.json` - All jobs
- `avature_jobs.csv` - CSV format
- `scrape_summary.txt` - Statistics

**Performance**:
- Time: **60-90 minutes**
- Jobs: ~15,000
- Network: ~15,000 HTTP requests

---

### 2. `incremental_scraper.py` - Smart Updates ⭐

**Use when**:
- ✅ Daily updates
- ✅ Already have previous results
- ✅ Want fast updates

**Process**:
```
1. Load previous results (avature_jobs.json)
2. Fetch current sitemaps
3. Compare: Find NEW job URLs
4. Scrape ONLY new jobs
5. Combine with existing data
6. Save updated results
```

**Command**:
```bash
python3 incremental_scraper.py
```

**Output**:
- `avature_jobs.json` - Updated jobs
- `avature_jobs_backup_[date].json` - Automatic backup
- `removed_jobs.txt` - Jobs that disappeared

**Performance**:
- Time: **10-15 minutes** ⚡ (85% faster!)
- Jobs: Only new ones (typically 100-500/day)
- Network: ~200-500 HTTP requests

**Benefits**:
- 🔥 **85-95% faster** than full scrape
- 🔄 **Always up-to-date** - run daily
- 💾 **Automatic backups** - safety net
- 📊 **Change tracking** - see what's new

---

### 3. `run_discovery_and_scrape.py` - Complete Pipeline

**Use when**:
- ✅ Want to find NEW Avature sites
- ✅ Go beyond starter pack
- ✅ Comprehensive coverage

**Process**:
```
1. Load starter pack domains (605)
2. RUN DISCOVERY:
   - Certificate Transparency search
   - Fortune 500 pattern testing
   - DNS enumeration
   - Domain variations
3. Combine all domains
4. Scrape all jobs from all domains
5. Save complete results
```

**Command**:
```bash
python3 run_discovery_and_scrape.py
```

**Output**:
- `avature_jobs_complete.json` - All jobs
- `newly_discovered_domains.txt` - New domains found
- `all_avature_domains.txt` - Complete domain list
- `complete_scrape_summary.txt` - Stats

**Performance**:
- Time: **65-125 minutes**
  - Discovery: 5 minutes
  - Scraping: 60-120 minutes
- Jobs: ~15,000+
- Domains: 605+ (finds new ones)

---

### 4. Discovery Only Scripts

#### `avature_domain_discovery.py`
**Use**: Find new domains only (don't scrape)

```bash
python3 avature_domain_discovery.py
```

**Output**: `newly_discovered_domains.txt`
**Time**: ~5 minutes

#### `enhanced_discovery.py`
**Use**: Advanced discovery (Certificate Transparency)

```bash
python3 enhanced_discovery.py
```

**Output**: `enhanced_discovered_domains.txt`
**Time**: ~3 minutes

---

## Performance Comparison

| Scraper | Time | Jobs | When to Use |
|---------|------|------|-------------|
| **Full** | 60-90 min | 15,000 | First time, weekly refresh |
| **Incremental** ⭐ | 10-15 min | New only | Daily updates |
| **Discovery+Scrape** | 65-125 min | 15,000+ | Find new domains |
| **Test** | 1-2 min | ~100 | Testing |

---

## Recommended Workflow

### Week 1 - Initial Setup

**Monday** (First time):
```bash
python3 run_full_scrape.py
# Time: 60-90 minutes
# Result: avature_jobs.json with 15,000 jobs
```

### Week 1 - Daily Updates

**Tuesday-Sunday**:
```bash
python3 incremental_scraper.py
# Time: 10-15 minutes each day
# Result: Updated with new jobs
```

### Week 2+ - Regular Schedule

**Weekly** (Sunday):
```bash
# Full refresh once a week
python3 run_full_scrape.py
```

**Daily** (Mon-Sat):
```bash
# Quick incremental updates
python3 incremental_scraper.py
```

**Monthly**:
```bash
# Discover new domains
python3 run_discovery_and_scrape.py
```

---

## Example Scenarios

### Scenario 1: Starting Fresh

**Goal**: Get all jobs today

**Command**:
```bash
python3 run_full_scrape.py
```

**Result**: 15,000 jobs in 60-90 minutes

---

### Scenario 2: Daily Monitoring

**Goal**: Check for new jobs every day

**Day 1**:
```bash
python3 run_full_scrape.py  # Initial: 15,000 jobs
```

**Day 2-7**:
```bash
python3 incremental_scraper.py  # +150 jobs (10 min)
python3 incremental_scraper.py  # +200 jobs (12 min)
python3 incremental_scraper.py  # +100 jobs (8 min)
...
```

**Result**: Always up-to-date, minimal time

---

### Scenario 3: Maximum Coverage

**Goal**: Find ALL Avature sites and scrape everything

**Command**:
```bash
python3 run_discovery_and_scrape.py
```

**Result**:
- Discovers new domains beyond starter pack
- Scrapes all jobs from all domains
- Complete coverage

---

## Quick Reference

### I want...

**All jobs, first time**:
```bash
python3 run_full_scrape.py
```

**Daily updates (fastest)** ⭐:
```bash
python3 incremental_scraper.py
```

**Find new companies**:
```bash
python3 run_discovery_and_scrape.py
```

**Just test it**:
```bash
python3 test_scraper.py
```

---

## File Outputs

### All scrapers create:

```
avature_jobs.json         # Main output (or avature_jobs_complete.json)
avature_jobs.csv          # CSV format
scrape_summary.txt        # Statistics
scraper.log              # Detailed logs
```

### Incremental also creates:

```
avature_jobs_backup_[timestamp].json   # Automatic backup
removed_jobs.txt                       # Removed jobs list
```

### Discovery also creates:

```
newly_discovered_domains.txt    # New domains found
all_avature_domains.txt        # Complete domain list
```

---

## Summary

### For Most Users: Use Incremental ⭐

```bash
# First time
python3 run_full_scrape.py

# Then daily
python3 incremental_scraper.py
```

**Why?**
- 85% faster than full scrape
- Always up-to-date
- Automatic backups
- Perfect for daily monitoring

### For Maximum Coverage

```bash
python3 run_discovery_and_scrape.py
```

Use monthly to find new Avature sites.
