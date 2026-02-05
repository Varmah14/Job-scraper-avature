#!/bin/bash
# Monitor scraper progress

echo "===== AVATURE SCRAPER PROGRESS ====="
echo ""

# Check if scraper is running
if pgrep -f "run_full_scrape.py" > /dev/null; then
    echo "Status: RUNNING ✓"
else
    echo "Status: NOT RUNNING (completed or stopped)"
fi

echo ""

# Count domains processed
domains_processed=$(grep -c "Found.*jobs in sitemap" scraper.log 2>/dev/null || echo "0")
echo "Domains processed: $domains_processed / 605 ($(echo "scale=1; $domains_processed * 100 / 605" | bc)%)"

# Count total job URLs found
total_jobs=$(grep "Found.*jobs in sitemap" scraper.log | grep -oE "Found [0-9]+ jobs" | grep -oE "[0-9]+" | awk '{sum+=$1} END {print sum}')
echo "Job URLs found: ${total_jobs:-0}"

# Estimate final total (if > 10 domains processed)
if [ "$domains_processed" -gt 10 ]; then
    avg_per_domain=$(echo "scale=0; ${total_jobs:-0} / $domains_processed" | bc)
    estimated_total=$(echo "scale=0; $avg_per_domain * 605" | bc)
    echo "Estimated final total: ~$estimated_total jobs"
fi

echo ""

# Show domains with most jobs
echo "Top 10 domains by job count:"
grep "Found.*jobs in sitemap" scraper.log | grep -v "Found 0 jobs" | sed -E 's/.*✓ ([^:]+): Found ([0-9]+).*/\2 \1/' | sort -rn | head -10 | awk '{printf "  %5d jobs - %s\n", $1, $2}'

echo ""

# Check for recent activity
echo "Last 5 log entries:"
tail -5 scraper.log | sed 's/^/  /'

echo ""
echo "To view full log: tail -f scraper.log"
echo "To stop scraper: pkill -f run_full_scrape.py"
