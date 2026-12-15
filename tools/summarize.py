"""Group raw scored runs; never rank incomplete or failed cohorts."""
import csv
import json
import math
import statistics
import sys
from collections import defaultdict

def summarize(path):
    groups = defaultdict(list)
    ids = set()
    with open(path, newline="", encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            if not all(row.get(k, "").strip() for k in ("run_id", "cohort", "client", "version", "status", "evidence")):
                raise ValueError("Missing required fields")
            if row["run_id"] in ids:
                raise ValueError("Duplicate run ID")
            ids.add(row["run_id"])
            if row["status"] not in ("verified", "failed", "timeout", "mismatch"):
                raise ValueError("Invalid status")
            seconds = float(row["seconds"])
            if not math.isfinite(seconds) or seconds <= 0:
                raise ValueError("Invalid elapsed time")
            groups[(row["cohort"], row["client"], row["version"])].append((seconds, row["status"]))
    output = []
    for (cohort, client, version), rows in sorted(groups.items()):
        times = [t for t, status in rows if status == "verified"]
        output.append(dict(cohort=cohort, client=client, version=version,
            attempts=len(rows), verified=len(times), failures=len(rows)-len(times),
            median_seconds=statistics.median(times) if times else None,
            min_seconds=min(times) if times else None, max_seconds=max(times) if times else None,
            eligible_for_comparison=len(times)>=5 and len(times)==len(rows)))
    return output

if __name__ == "__main__":
    print(json.dumps(summarize(sys.argv[1]), indent=2, ensure_ascii=False))
