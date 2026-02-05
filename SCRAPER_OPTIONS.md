# All Scraper Options - Which One to Use?

## Quick Answer

| What You Want | Use This | Time |
|---------------|----------|------|
| **Get jobs back NOW** | `fixed_incremental_scraper.py` | 60-90 min |
| **Daily updates (fast)** | `fixed_incremental_scraper.py` | 10-15 min |
| **Daily + find new domains** | `incremental_with_discovery.py` ⭐ | 15-20 min |
| **One-time full scrape** | `run_full_scrape.py` | 60-90 min |

---

## Detailed Comparison

### 1. `fixed_incremental_scraper.py` - Fixed & Fast ✅

**What it does**:
- Uses fixed 605 domains from `input_avature_domains.txt`
- Keeps all previous jobs
- Adds new jobs
- Fixed CSV export

**Domain Discovery**: ❌ NO - uses same 605 domains every time

**Use when**:
- Daily updates
- You trust the 605 domains list is complete
- You want speed

**Example**:
```bash
python3 fixed_incremental_scraper.py
```

**Time**:
- First run: 60-90 min (full scrape)
- Daily runs: 10-15 min (incremental)

---

### 2. `incremental_with_discovery.py` - Best of Both Worlds ⭐

**What it does**:
- Discovers NEW Avature domains automatically
- Uses 605 base domains + newly discovered
- Keeps all previous jobs
- Adds new jobs from all domains
- Fixed CSV export

**Domain Discovery**: ✅ YES - finds new domains every run

**Use when**:
- You want comprehensive coverage
- You want to find new companies using Avature
- Daily/weekly updates

**Example**:
```bash
python3 incremental_with_discovery.py
```

**Time**:
- First run: 65-95 min (discovery 5min + full scrape 60-90min)
- Daily runs: 15-20 min (discovery 5min + incremental 10-15min)

**What discovery finds**:
- Certificate Transparency: New domains with SSL certs
- Pattern testing: Fortune 500 companies
- DNS enumeration: Common subdomains

---

### 3. `run_full_scrape.py` - Basic Full Scrape

**What it does**:
- Uses fixed 605 domains
- Scrapes ALL jobs every time
- No incremental logic

**Domain Discovery**: ❌ NO

**Use when**:
- First time ever
- Weekly full refresh

**Example**:
```bash
python3 run_full_scrape.py
```

**Time**: 60-90 min (always)

---

## Feature Comparison

| Feature | fixed_incremental | incremental_with_discovery | run_full_scrape |
|---------|-------------------|----------------------------|-----------------|
| **Domain Discovery** | ❌ No | ✅ Yes | ❌ No |
| **Append-Only** | ✅ Yes | ✅ Yes | ❌ No |
| **Fixed CSV** | ✅ Yes | ✅ Yes | ❌ No |
| **Safety Backup** | ✅ Yes | ✅ Yes | ❌ No |
| **Speed (daily)** | ⚡ Fast (10-15min) | ⚡ Fast (15-20min) | ❌ Slow (60-90min) |
| **Finds new domains** | ❌ No | ✅ Yes | ❌ No |

---

## Domain Discovery Explained

### What It Does

**Every time you run `incremental_with_discovery.py`**:

1. **Loads base domains** (605 from starter pack)

2. **Runs discovery**:
   - Searches Certificate Transparency logs
   - Tests Fortune 500 company patterns
   - Tests DNS subdomain patterns
   - Tests domain variations

3. **Finds new domains** (if any)

4. **Scrapes all domains** (base + new)

5. **Saves new domains** to:
   - `newly_discovered_domains.txt` (new ones found)
   - `all_avature_domains.txt` (complete list)

### Example Output

```
Day 1:
  Base domains: 605
  Discovery finds: 2 new domains
  Total domains: 607
  Jobs scraped: 15,243

Day 2:
  Base domains: 605
  Discovery finds: 1 new domain
  Total domains: 608 (607 from yesterday + 1 new)
  New jobs: 150
```

---

## Speed Comparison

### Scenario: Daily Updates

#### Without Discovery (`fixed_incremental_scraper.py`)
```
Day 1: 60 min (full scrape, 605 domains)
Day 2: 10 min (incremental, 605 domains)
Day 3: 10 min (incremental, 605 domains)
Day 4: 10 min (incremental, 605 domains)

Total: 90 minutes over 4 days
Missing: Any new domains added by companies
```

#### With Discovery (`incremental_with_discovery.py`)
```
Day 1: 65 min (discovery 5min + full scrape 60min, 605 domains)
Day 2: 15 min (discovery 5min + incremental 10min, 606 domains)
Day 3: 15 min (discovery 5min + incremental 10min, 606 domains)
Day 4: 15 min (discovery 5min + incremental 10min, 607 domains)

Total: 110 minutes over 4 days
Benefit: Automatically finds 2 new domains!
```

**Trade-off**: Extra 20 minutes over 4 days to get complete coverage

---

## Recommendation

### For Maximum Coverage: Use `incremental_with_discovery.py` ⭐

**Why**:
- ✅ Finds new domains automatically
- ✅ Fast incremental updates
- ✅ Append-only (never loses jobs)
- ✅ Fixed CSV export
- ✅ Safety backups
- ✅ Complete coverage

**Only 5 extra minutes per day** to discover new domains!

### For Speed Only: Use `fixed_incremental_scraper.py`

**Why**:
- ⚡ Fastest (10-15 min daily)
- ✅ Append-only
- ✅ Fixed CSV export
- ✅ Safety backups

**But**: Misses any new Avature sites

---

## Workflow Examples

### Option 1: Maximum Coverage (Recommended)

```bash
# Daily (15-20 min)
python3 incremental_with_discovery.py

# Discovers new domains + scrapes new jobs
# Always has complete coverage
```

### Option 2: Speed Priority

```bash
# Daily (10-15 min)
python3 fixed_incremental_scraper.py

# Monthly (65 min - includes discovery)
python3 incremental_with_discovery.py

# Compromise: Fast daily, comprehensive monthly
```

### Option 3: Manual Control

```bash
# When you want discovery (15-20 min)
python3 incremental_with_discovery.py

# When you don't want discovery (10-15 min)
python3 fixed_incremental_scraper.py

# Choose based on need
```

---

## To Answer Your Question

### Does incremental scraper discover new domains?

| Scraper | Discovers New Domains |
|---------|----------------------|
| `fixed_incremental_scraper.py` | ❌ NO - Uses fixed 605 domains |
| `incremental_with_discovery.py` | ✅ YES - Discovers every run |
| `run_full_scrape.py` | ❌ NO - Uses fixed 605 domains |

---

## Which Files to Use

### Recover Jobs NOW:
```bash
python3 fixed_incremental_scraper.py
```

### Daily Use (Fast):
```bash
python3 fixed_incremental_scraper.py
```

### Daily Use (Complete Coverage):
```bash
python3 incremental_with_discovery.py
```

**My Recommendation**: Use `incremental_with_discovery.py` for comprehensive coverage!

The extra 5 minutes per day is worth it to never miss new Avature sites.
