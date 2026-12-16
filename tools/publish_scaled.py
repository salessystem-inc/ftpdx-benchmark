"""Publish completed scaled GUI evidence after revalidation; never execute artifact code."""
import hashlib
import json
import math
import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
CLIENTS=("FTPDX-v1.8.1","FTPDX-v1.9.0","FFFTP")
CASES=("A","B","E")
FILES=("REPORT.md","summary.json","eligibility.json","results.json","environment.json",
       "manifest.json","index.html","upload.svg","download.svg")

def read(p):
    return json.loads(p.read_text(encoding="utf-8-sig"))

def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def observations_valid(row):
    try:
        ready=float(row["seconds_data_ready"])
        end=float(row["seconds_gui_complete"])
        qs=row["gui_marker_queries"]
        scan=float(row["path_scan_total_s"])
        if not all(math.isfinite(x) for x in (ready,end,scan)) or not (0<ready<=end and 0<=scan<=end):
            return False
        if type(row["path_scan_count"]) is not int or row["path_scan_count"]<1 or not qs:
            return False
        previous=ready
        for i,q in enumerate(qs):
            a,b,d=(float(q[k]) for k in ("start_s","end_s","duration_s"))
            if not all(math.isfinite(x) for x in (a,b,d)):
                return False
            if not (previous<=a<=b<=end+1e-6 and d>=0 and math.isclose(b-a,d,abs_tol=1e-6)):
                return False
            if q["marker_found"] is not (i==len(qs)-1):
                return False
            previous=b
        return math.isclose(previous,end,abs_tol=1e-6)
    except (KeyError,ValueError,TypeError,IndexError):
        return False

def qualify(ev,case,run,sha):
    env=read(ev/"environment.json")
    if str(env["run"])!=run or env["commit"]!=sha or env["dataset_case"]!=case:
        raise ValueError("Run, commit or dataset identity mismatch")
    if env["network_profile"]!="direct loopback" or env["target_added_latency_ms"]!=0:
        raise ValueError("Unexpected network profile")
    rows=read(ev/"results.json")
    if len(rows)!=36 or not all(observations_valid(r) for r in rows):
        raise ValueError("Incomplete or inconsistent observation records")
    # Use trusted repository validator, not scripts in downloaded artifacts.
    subprocess.run([sys.executable,str(ROOT/"tools/gui_report_cases.py"),str(ev),case,*CLIENTS],check=True)
    if read(ev/"eligibility.json")["eligible"] is not True:
        raise ValueError("Not qualified")
    if not all((ev/n).is_file() for n in FILES):
        raise ValueError("Publication files missing")
    # Save durable hashes of the full per-trial evidence files. Actual manifest
    # values must have matched the expected manifest in the strict reporter.
    checks=[]
    for row in rows:
        name=row["run_id"]
        if Path(name).name!=name or name in (".",".."):
            raise ValueError("Invalid trial identity")
        checks.append(dict(run_id=name,actual_manifest_sha256=digest(ev/name/"actual-manifest.json")))
    return checks

def main():
    artifacts=Path(sys.argv[1])
    run,sha,attempt=(os.environ[k] for k in ("SOURCE_RUN","SOURCE_SHA","SOURCE_ATTEMPT"))
    if not run.isdigit() or not attempt.isdigit() or len(sha)!=40 or any(c not in "0123456789abcdef" for c in sha):
        raise SystemExit("Invalid source identity")
    root=ROOT/"results/scaled"
    root.mkdir(parents=True,exist_ok=True)
    matrix=root/f"windows-{run}-{attempt}"
    if matrix.exists():
        raise SystemExit("Already published; do not overwrite")
    matrix.mkdir()
    lines=["# Windows scaled GUI comparison / ファイル構成別比較","",
           f"[Original Actions evidence](https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/{run})",
           "",f"Harness commit: `{sha}`. Separate runner per case; same runner for all three clients within each case.",
           "", "| Dataset | Status | Results |","|---|---|---|"]
    for case in CASES:
        ev=artifacts/f"windows-scaled-{case}-evidence"
        try:
            checks=qualify(ev,case,run,sha)
        except (OSError,KeyError,TypeError,ValueError,subprocess.CalledProcessError) as exc:
            print(f"{case}: not qualified: {exc}")
            lines.append(f"| {case} | Not qualified / evidence unavailable | Original Actions evidence |")
            continue
        dest=matrix/case
        dest.mkdir()
        for n in FILES:
            shutil.copy2(ev/n,dest/("README.md" if n=="REPORT.md" else n))
        (dest/"manifest-evidence-sha256.json").write_text(json.dumps(
            dict(expected_manifest_sha256=digest(ev/"manifest.json"),trials=checks),indent=2),encoding="utf-8")
        lines.append(f"| {case} | Qualified | [Report]({case}/README.md) |")
    lines += ["","Original full trial manifests, build logs and screenshots remain in Actions artifacts (retention policy applies). Published graphs and trial timing records are retained in Git. No ranking for unqualified cases."]
    (matrix/"README.md").write_text("\n".join(lines)+"\n",encoding="utf-8")
    index=root/"README.md"
    entries=["# Scaled GUI comparisons","",
             "Direct loopback FTP. Different dataset cases differ in total bytes as well as file count. Only qualified cohorts contain timing graphs.",""]
    for p in sorted(root.iterdir(),reverse=True):
        if p.is_dir() and (p/"README.md").is_file():
            entries.append(f"- [{p.name}]({p.name}/README.md)")
    index.write_text("\n".join(entries)+"\n",encoding="utf-8")

if __name__=="__main__":
    main()
