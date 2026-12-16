"""Revalidate the pinned four-client cohort before publishing its timings.
Downloaded evidence is treated as data; never execute downloaded scripts.
"""
import json
import hashlib
import math
import os
import re
import shutil
import sys
from pathlib import Path
from gui_report import report

ROOT=Path(__file__).resolve().parents[1]
CLIENTS=("FTPDX","FFFTP","WinSCP","FileZilla")
REVISIONS={"ftpdx-source.txt":"738ec0486cdcc4f51aadb77df403e3a47b092de3",
           "ffftp-source.txt":"c0347d1d6cdeccc4a58d7b0600488a456bacb4d3"}
VERSIONS={"WinSCP":"6.7.2","FileZilla":"3.72.1"}
HARNESS="496ac4bd70f3a294d53a5fa0047612934e848a8b"
ACTIVE_HARNESS="b313d7819cc9ac3777c935c4d88d002867582186"

def read(p):
    return json.loads(p.read_text(encoding="utf-8-sig"))

def require(ok,message):
    if not ok:raise ValueError(message)

def qualify(ev,run,sha):
    env=read(ev/"environment.json")
    require(sha in (HARNESS,ACTIVE_HARNESS) and str(env["run"])==run and env["commit"]==sha,"unexpected run/commit")
    require(env["network_profile"]=="direct loopback" and env["target_added_latency_ms"]==0,"unexpected network")
    for name,revision in REVISIONS.items():
        require((ev/name).read_text(encoding="utf-8-sig").strip()==revision,"source mismatch")
    provenance=read(ev/"provenance.json")
    require(isinstance(provenance,list) and len(provenance)==2,"missing distribution provenance")
    require({p["client"] for p in provenance}==set(VERSIONS),"unexpected distributions")
    for p in provenance:
        version=re.sub(r"\s*,\s*",".",p["version"].strip())
        require(version in (VERSIONS[p["client"]],VERSIONS[p["client"]]+".0"),"version mismatch")
        require(p["signature"]=="Valid" and bool(p["signer"]) and re.fullmatch("[0-9a-fA-F]{64}",p["sha256"]),"distribution signature/hash missing")
    expected=read(ev/"manifest.json")
    require(len(expected)==525 and len({p["path"] for p in expected})==525 and sum(p["bytes"] for p in expected)==18000000,"wrong dataset")
    require(all(re.fullmatch(r"dir-\d{4}/file-\d{6}\.(txt|bin)",p["path"]) and re.fullmatch("[0-9a-f]{64}",p["sha256"]) for p in expected),"invalid manifest records")
    rows=read(ev/"results.json")
    require(len(rows)==48 and len({r["run_id"] for r in rows})==48,"incomplete cohort")
    checks=[]
    for r in rows:
        name=r["run_id"]
        require(Path(name).name==name and name not in (".",".."),"invalid run id")
        require(r["client"] in CLIENTS and r["direction"] in ("upload","download") and r["phase"] in ("preflight","scored"),"unknown trial")
        ready,end=r["seconds_data_ready"],r["seconds_gui_complete"]
        require(math.isfinite(ready) and math.isfinite(end) and 0<ready<=end,"invalid timing")
        p=ev/name/"actual-manifest.json"
        require(read(p)==expected,"manifest mismatch")
        require(read(ev/name/"result.json")==r,"raw/aggregate record mismatch")
        marker=r["terminal_marker"]
        if r["client"]=="FileZilla":require(marker=="Queue: empty","FileZilla terminal mismatch")
        if r["client"]=="WinSCP":require(marker=="Commander foreground idle: both Refresh buttons enabled; no transfer dialog","WinSCP terminal mismatch")
        checks.append({"run_id":name,"actual_manifest_sha256":hashlib.sha256(p.read_bytes()).hexdigest()})
    require(report(ev,list(CLIENTS)),"GUI report gate failed")
    require(read(ev/"eligibility.json")["eligible"] is True,"ineligible")
    return provenance,checks

def main():
    ev=Path(sys.argv[1])
    run,sha,attempt=(os.environ[k] for k in ("SOURCE_RUN","SOURCE_SHA","SOURCE_ATTEMPT"))
    require(run.isdigit() and attempt.isdigit(),"invalid run identity")
    provenance,checks=qualify(ev,run,sha)
    dest=ROOT/"results/four-client"/f"windows-{run}-{attempt}"
    dest.mkdir(parents=True,exist_ok=False)
    for n in ("REPORT.md","summary.json","eligibility.json","environment.json","results.json","manifest.json","upload.svg","download.svg","index.html","provenance.json","ftpdx-source.txt","ffftp-source.txt","binaries.sha256.txt"):
        shutil.copy2(ev/n,dest/("README.md" if n=="REPORT.md" else n))
    (dest/"manifest-evidence-sha256.json").write_text(json.dumps(checks,indent=2),encoding="utf-8")
    p=dest/"README.md"
    p.write_text(p.read_text(encoding="utf-8")+"\n## Build provenance / 配布形態\n\nFTPDX v1.9.0 and FFFTP: pinned source builds. WinSCP 6.7.2 and FileZilla 3.72.1: pinned Authenticode-valid distributions. Mixed provenance, separate from the source-only cohorts. WinSCP uses observed foreground idle and FileZilla uses queue-empty state, plus exact destination manifest verification. GUI observer costs differ between products. Full evidence: Actions artifact (retention applies).\n\n"+ "\n".join(f"- {r['client']}: {r['version']}; SHA-256 `{r['sha256']}`; signer: {r['signer']}" for r in provenance)+"\n",encoding="utf-8")
    root=dest.parent
    (root/"README.md").write_text("# Qualified four-client comparisons\n\n"+ "\n".join(f"- [{p.name}]({p.name}/README.md)" for p in sorted(root.iterdir(),reverse=True) if p.is_dir() and (p/"README.md").exists())+"\n",encoding="utf-8")
if __name__=="__main__":main()
