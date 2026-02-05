# Output Files Location

## 📁 All outputs are stored in:

```
/Users/varma/my_folder/personal_project/hiring_cafe_assignment/
```

## 📊 Current Output Files

### Main Output Files

**1. Job Data (Already Generated)**
```bash
avature_jobs.json          # 79 MB - Complete job data (2,496 jobs)
avature_jobs.csv          # 31 KB - Same data in CSV format
scrape_summary.txt        # 373 B - Execution statistics
scraper.log              # Full execution log
```

**2. Discovery Output**
```bash
enhanced_discovered_domains.txt    # New domains found via Certificate Transparency
newly_discovered_domains.txt       # New domains from all discovery methods (if run)
all_avature_domains.txt           # Combined list (starter pack + discovered)
```

**3. Input Files**
```bash
avature_starter_pack.txt          # Original 781K URLs (provided by you)
input_avature_domains.txt         # 605 unique domains extracted
```

## 📂 View Output Files

### Quick Commands

```bash
# Navigate to output directory
cd /Users/varma/my_folder/personal_project/hiring_cafe_assignment/

# List all output files
ls -lh *.json *.csv *.txt

# View summary
cat scrape_summary.txt

# Check job count
python3 -c "import json; data=json.load(open('avature_jobs.json')); print(f'Total jobs: {data[\"total_jobs\"]}')"

# Preview first job
python3 -c "import json; data=json.load(open('avature_jobs.json')); print(json.dumps(data['jobs'][0], indent=2))" | head -30
```

## 🔄 When You Run Different Scripts

### If you run: `python3 run_full_scrape.py`
**Creates**:
- `avature_jobs.json`
- `avature_jobs.csv`
- `scrape_summary.txt`
- `scraper.log`

### If you run: `python3 run_discovery_and_scrape.py`
**Creates**:
- `avature_jobs_complete.json` ← Different filename
- `avature_jobs_complete.csv`
- `complete_scrape_summary.txt`
- `newly_discovered_domains.txt`
- `all_avature_domains.txt`

### If you run: `python3 avature_domain_discovery.py`
**Creates**:
- `newly_discovered_domains.txt`
- `all_avature_domains.txt`

### If you run: `python3 enhanced_discovery.py`
**Creates**:
- `enhanced_discovered_domains.txt`

## 📋 Current Output Summary

**Already available** (from completed scrape):
```
Location: /Users/varma/my_folder/personal_project/hiring_cafe_assignment/

Main files:
- avature_jobs.json (79 MB, 2,496 jobs)
- avature_jobs.csv (31 KB)
- scrape_summary.txt
```

## 📥 How to Access Files

### Option 1: Command Line
```bash
# Go to directory
cd /Users/varma/my_folder/personal_project/hiring_cafe_assignment/

# Open JSON in editor
open avature_jobs.json

# Open CSV in Excel/Numbers
open avature_jobs.csv
```

### Option 2: Finder
1. Open Finder
2. Press `Cmd + Shift + G`
3. Paste: `/Users/varma/my_folder/personal_project/hiring_cafe_assignment/`
4. Press Enter

### Option 3: Terminal
```bash
# List all outputs
ls -lh /Users/varma/my_folder/personal_project/hiring_cafe_assignment/*.{json,csv,txt}
```

## 📊 File Contents

### avature_jobs.json
```json
{
  "total_jobs": 2496,
  "stats": {
    "domains_with_jobs": 63,
    "total_job_urls": 15243,
    "jobs_scraped": 2496
  },
  "jobs": [
    {
      "url": "https://...",
      "job_id": "...",
      "title": "...",
      "description_text": "...",
      "description_html": "...",
      "location": "...",
      "source_domain": "..."
    },
    ...
  ]
}
```

### avature_jobs.csv
Spreadsheet with columns:
- url
- job_id
- title
- description_text
- location
- business_area
- reference_number
- source_domain

## 🎯 To Get Complete Output (All Jobs)

The current output has ~2,500 jobs out of 15,000+ available.

To scrape ALL jobs:
```bash
cd /Users/varma/my_folder/personal_project/hiring_cafe_assignment/
python3 run_discovery_and_scrape.py
```

This will create:
- `avature_jobs_complete.json` (with all ~15K jobs)
- `avature_jobs_complete.csv`

**Location**: Same directory - `/Users/varma/my_folder/personal_project/hiring_cafe_assignment/`
