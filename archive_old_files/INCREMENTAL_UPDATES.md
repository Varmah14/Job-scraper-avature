# Incremental Updates Guide

## Problem: Re-scraping Everything is Wasteful

When you run the scraper tomorrow:
- ❌ **Without incremental updates**: Re-scrapes all 15,000+ jobs (60-120 minutes)
- ✅ **With incremental updates**: Only scrapes NEW jobs (5-15 minutes)

## Solution: Incremental Scraper

I've created `incremental_scraper.py` that intelligently updates your results.

---

## How It Works

### First Run (Today)
```bash
python3 incremental_scraper.py
```

**What happens**:
1. Checks for `avature_jobs.json` (previous results)
2. Not found → performs **FULL scrape**
3. Scrapes all 15,243 jobs
4. Saves to `avature_jobs.json`

**Result**: Complete database of all current jobs

---

### Second Run (Tomorrow)
```bash
python3 incremental_scraper.py
```

**What happens**:
1. Loads `avature_jobs.json` (previous results)
2. Fetches sitemaps from all domains (fast - just XML files)
3. Compares current job URLs vs. previous job URLs
4. **Only scrapes NEW job URLs** (not in previous results)
5. Reuses data for unchanged jobs (from previous scrape)
6. Updates `avature_jobs.json` with combined results

**Result**: Updated database with minimal scraping

---

## Detailed Logic

### Step-by-Step Process

```
1. LOAD PREVIOUS RESULTS
   └─ Read avature_jobs.json
   └─ Extract all job URLs (15,243 URLs)

2. FETCH CURRENT SITEMAPS
   └─ Get sitemap.xml from each domain
   └─ Extract current job URLs (e.g., 15,500 URLs)

3. COMPARE URLS
   ├─ New jobs: 15,500 - 15,243 = 257 new URLs ✨
   ├─ Unchanged: 15,200 URLs (same as before)
   └─ Removed: 43 URLs (no longer in sitemaps)

4. SMART SCRAPING
   ├─ Scrape ONLY the 257 new job URLs (5-10 min) ⚡
   └─ Reuse data for 15,200 unchanged jobs (instant)

5. UPDATE RESULTS
   ├─ Combine: 15,200 old + 257 new = 15,457 total
   ├─ Save to avature_jobs.json (replaces old file)
   └─ Create backup: avature_jobs_backup_20260202_100530.json

6. TRACK CHANGES
   └─ Save removed_jobs.txt (43 URLs that disappeared)
```

---

## Speed Comparison

### Full Scrape (run_full_scrape.py)
```
Fetch 605 sitemaps:     ~5 minutes
Scrape 15,243 jobs:     ~60-90 minutes
────────────────────────────────────
Total:                  ~65-95 minutes
```

### Incremental Scrape (incremental_scraper.py)
```
Load previous results:  ~1 second
Fetch 605 sitemaps:     ~5 minutes
Scrape 257 NEW jobs:    ~5-10 minutes
Reuse 15,000 old jobs:  instant
────────────────────────────────────
Total:                  ~10-15 minutes  ⚡ 85% FASTER!
```

---

## Usage Examples

### Daily Updates

**Monday** (first run):
```bash
python3 incremental_scraper.py
# Full scrape: 15,243 jobs (60 min)
```

**Tuesday**:
```bash
python3 incremental_scraper.py
# Incremental: +150 new jobs (8 min)
# Total: 15,393 jobs
```

**Wednesday**:
```bash
python3 incremental_scraper.py
# Incremental: +75 new jobs (5 min)
# Total: 15,468 jobs
```

**Result**: Always have latest jobs, minimal scraping time!

---

## Output Files

### Main Output
```
avature_jobs.json           # Updated with latest jobs
avature_jobs.csv            # CSV format (updated)
```

### Backups (Automatic)
```
avature_jobs_backup_20260201_143022.json  # Dated backup (every run)
avature_jobs_backup_20260202_091545.json
avature_jobs_backup_20260203_085312.json
```

### Change Tracking
```
removed_jobs.txt            # Jobs that were removed since last scrape
```

---

## Output Structure

### avature_jobs.json
```json
{
  "scrape_date": "2026-02-02T10:05:30",
  "scrape_type": "incremental",
  "total_jobs": 15393,
  "stats": {
    "previous_job_count": 15243,
    "new_jobs_added": 150,
    "jobs_reused": 15193,
    "jobs_removed": 0,
    "domains_with_jobs": 63
  },
  "jobs": [
    {
      "url": "...",
      "job_id": "...",
      "title": "...",
      "description_text": "...",
      "scrape_date": "2026-02-02T10:05:30",
      "is_new": true,  // ← Marks jobs added in this run
      ...
    },
    ...
  ]
}
```

---

## Benefits

### 1. **Speed** ⚡
- Only scrapes new jobs (typically 1-5% of total)
- 85-95% faster than full scrape
- 10-15 minutes instead of 60-90 minutes

### 2. **Freshness** 🔄
- Run daily/hourly without performance penalty
- Always have latest job postings
- Detect removed jobs immediately

### 3. **Efficiency** 💰
- Reduces server load (fewer HTTP requests)
- Saves bandwidth
- Lower impact on Avature servers (polite scraping)

### 4. **History Tracking** 📊
- Automatic dated backups
- Track when jobs were added (`is_new` flag)
- Record of removed jobs

### 5. **Data Integrity** ✅
- Never lose old job data
- Complete historical record
- Easy to roll back (backups)

---

## Advanced Usage

### Compare Changes
```bash
# Run scraper
python3 incremental_scraper.py

# Check what's new
python3 -c "
import json
data = json.load(open('avature_jobs.json'))
new_jobs = [j for j in data['jobs'] if j.get('is_new')]
print(f'New jobs today: {len(new_jobs)}')
for job in new_jobs[:5]:
    print(f\"  - {job['title']} at {job.get('source_domain', 'N/A')}\")
"
```

### View Removed Jobs
```bash
# Check which jobs were removed
cat removed_jobs.txt

# Count removed jobs
wc -l removed_jobs.txt
```

### Restore from Backup
```bash
# If something goes wrong, restore previous version
cp avature_jobs_backup_20260201_143022.json avature_jobs.json
```

---

## Scheduling Automatic Updates

### Daily Updates (Cron)

**Add to crontab**:
```bash
# Edit crontab
crontab -e

# Add this line (runs daily at 6 AM)
0 6 * * * cd /Users/varma/my_folder/personal_project/hiring_cafe_assignment && python3 incremental_scraper.py >> cron.log 2>&1
```

### Weekly Updates
```bash
# Runs every Monday at 8 AM
0 8 * * 1 cd /Users/varma/my_folder/personal_project/hiring_cafe_assignment && python3 incremental_scraper.py >> cron.log 2>&1
```

---

## Best Practices

### 1. **Run Incremental Daily**
```bash
# Every morning
python3 incremental_scraper.py
```

### 2. **Full Scrape Weekly**
```bash
# Once a week, do a full refresh
python3 run_full_scrape.py
```

### 3. **Keep Backups**
```bash
# Don't delete backup files
# They're your safety net
ls -lh avature_jobs_backup_*.json
```

### 4. **Monitor Removed Jobs**
```bash
# Check if many jobs disappeared
wc -l removed_jobs.txt

# If > 1000 jobs removed, investigate
# (might indicate scraper issue)
```

---

## Comparison: Full vs. Incremental

| Feature | Full Scrape | Incremental |
|---------|-------------|-------------|
| **Time** | 60-90 min | 10-15 min |
| **Network** | 15K requests | 200-500 requests |
| **CPU** | High | Low |
| **Use Case** | First run, weekly refresh | Daily updates |
| **Data** | All jobs | New jobs only |
| **Efficiency** | Low | High ⚡ |

---

## Troubleshooting

### "No new jobs found"
- **Normal!** If no companies posted new jobs today
- Check `stats.new_jobs_added` in output JSON

### "Many jobs removed"
- If > 1000 jobs removed, might be scraper issue
- Check `removed_jobs.txt` to see which domains
- Consider running full scrape: `python3 run_full_scrape.py`

### "Incremental slower than expected"
- If many new jobs (> 1000), will take longer
- Still faster than full scrape
- Check `stats.new_jobs_added` in output

### "Want to reset and start fresh"
- Delete `avature_jobs.json`
- Run `python3 incremental_scraper.py`
- Will perform full scrape

---

## Summary

### Key Commands

```bash
# First time (or reset)
python3 incremental_scraper.py
# → Full scrape (60-90 min)

# Daily updates
python3 incremental_scraper.py
# → Incremental (10-15 min)

# View stats
cat avature_jobs.json | python3 -c "import json, sys; data=json.load(sys.stdin); print(json.dumps(data['stats'], indent=2))"
```

### Benefits
- ✅ **85-95% faster** than full scrape
- ✅ **Always up-to-date** - run daily/hourly
- ✅ **Automatic backups** - never lose data
- ✅ **Track changes** - see new/removed jobs
- ✅ **Efficient** - minimal server impact

**Use `incremental_scraper.py` for daily updates!**
