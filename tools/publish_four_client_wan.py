"""Publish only a fully validated four-client WAN latency cohort."""
import json
import hashlib
import math
import os
import shutil
import statistics
import subprocess
import sys
from pathlib import Path

from publish_four_client import qualify, read, require, replace_homepage, TOP_START, TOP_END, CLIENTS
ROOT=Path(__file__).resolve().parents[1]
HARNESS="1de0e576747ac3cb4274bd4f6b82baaf51bd136b"
MATRIX_HARNESS="e95b5fd201ba54218306d94c3da7f11ff829bd6f"
MATRIX_TARGETS=(10,50,100,200)
RETRY_HARNESS="1a827c0cefe32eced85278c932814674f30d3f06"
REMAINING_HARNESS="121968837baf9f95a00f0729fe92a3dcd8075976"
PORTS={40121,*range(41000,41064)}

def calibration(ev,target):
    medians=[]
    for stage in ("before","after"):
        r=read(ev/f"calibration-{stage}.json")
        ports=r["ports"]
        require(r["qualified"] is True and r["target_added_stream_latency_ms"]==target and len(ports)==65 and {p["port"] for p in ports}==PORTS,"calibration identity mismatch")
        require(all(p["qualified"] is True and math.isfinite(p["added_ms"]) and abs(p["added_ms"]-target)<=max(3,target*.2) for p in ports),"latency calibration failed")
        medians.append(statistics.median(p["added_ms"] for p in ports))
    smoke=read(ev/"calibration-ftp.json")
    require(smoke["qualified"] is True and smoke["target"]==target and bool(smoke["passive_ports_observed"]) and set(smoke["passive_ports_observed"])<=PORTS-{40121},"FTP calibration failed")
    return medians

def stress_gate(ev,target):
    cfg=read(ev/"relay-config.json")
    require(cfg["profile"]=="TCP stream latency via half-close relay" and cfg["target"]==target and len(cfg["ports"])==65 and set(cfg["ports"])==PORTS and cfg["upstream_ms"]==target//2 and cfg["downstream_ms"]==target-target//2,"relay config mismatch")
    s=read(ev/"calibration-stress.json")
    require(s["qualified"] is True and s["target"]==target and s["sessions"]==2 and s["files"]==80 and len(s["records"])==80,"incomplete half-close stress qualification")
    expected={}
    for i in range(2):
        for j in range(40):
            name=f"worker-{i}-{j}.bin"
            n=34286 if j%2 else 34285
            expected[name]=(n,hashlib.sha256(hashlib.shake_256(name.encode()).digest(n)).hexdigest())
    require({r["file"] for r in s["records"]}==set(expected),"stress file identity mismatch")
    require(all((r["bytes"],r["sha256"])==expected[r["file"]] and r["port"] in PORTS-{40121} for r in s["records"]),"stress content mismatch")

def prehistory_gate(ev,target):
    history=read(ev/"calibration-before-history.json")
    require(isinstance(history,list) and 1<=len(history)<=3,"invalid preflight history")
    for i,item in enumerate(history,1):
        name=f"calibration-before-attempt-{i}.json"
        require(item["attempt"]==i and item["file"]==name and item["qualified"] is (i==len(history)),"invalid preflight attempt sequence")
        record=read(ev/name)
        ports=record["ports"]
        require(record["stage"]==f"before-attempt-{i}" and record["target_added_stream_latency_ms"]==target and len(ports)==65 and {p["port"] for p in ports}==PORTS,"invalid attempt calibration identity")
        valid=[math.isfinite(p["added_ms"]) and abs(p["added_ms"]-target)<=max(3,target*.2) for p in ports]
        require(all(p["qualified"] is v for p,v in zip(ports,valid)) and record["qualified"] is all(valid) and item["qualified"] is all(valid),"attempt calibration inconsistency")
    require(dict(record,stage="before")==read(ev/"calibration-before.json"),"final calibration differs from recorded sweep")
    return ["calibration-before-history.json"]+[i["file"] for i in history]

def fixed_samples_gate(ev,target,history_files):
    count=21 if target==10 else 5
    for name in [n for n in history_files if n!="calibration-before-history.json"]+["calibration-before.json","calibration-after.json"]:
        record=read(ev/name)
        require(record["samples_per_path"]==count,"unexpected sample count")
        for p in record["ports"]:
            direct=p["direct_samples_ms"]
            proxied=p["proxied_samples_ms"]
            require(len(direct)==len(proxied)==count and all(math.isfinite(x) and x>=0 for x in direct+proxied),"invalid echo samples")
            d=statistics.median(direct)
            q=statistics.median(proxied)
            require(math.isclose(d,p["direct_median_ms"],rel_tol=1e-12,abs_tol=1e-9) and math.isclose(q,p["proxied_median_ms"],rel_tol=1e-12,abs_tol=1e-9) and math.isclose(q-d,p["added_ms"],rel_tol=1e-12,abs_tol=1e-9),"echo median mismatch")

def main():
    ev=Path(sys.argv[1])
    run,sha,attempt=(os.environ[k] for k in ("SOURCE_RUN","SOURCE_SHA","SOURCE_ATTEMPT"))
    require(run.isdigit() and attempt.isdigit() and sha in (HARNESS,MATRIX_HARNESS,RETRY_HARNESS,REMAINING_HARNESS),"unexpected source")
    target=read(ev/"environment.json")["target_added_latency_ms"]
    require(target in (10,30,50,100,200),"non-WAN profile")
    if sha==MATRIX_HARNESS:
        require(target in MATRIX_TARGETS and str(target)==os.environ.get("SOURCE_TARGET"),"matrix target mismatch")
    history_files=[]
    if sha==RETRY_HARNESS:
        require(target==10,"unexpected retry profile")
        history_files=prehistory_gate(ev,target)
    if sha==REMAINING_HARNESS:
        require(target in (10,200) and str(target)==os.environ.get("SOURCE_TARGET"),"remaining profile mismatch")
        history_files=prehistory_gate(ev,target)
        fixed_samples_gate(ev,target,history_files)
    medians=calibration(ev,target)
    stress_gate(ev,target)
    provenance,checks=qualify(ev,run,sha,network_profile="TCP stream latency via half-close relay",target=target,allowed_harnesses=(HARNESS,MATRIX_HARNESS,RETRY_HARNESS,REMAINING_HARNESS))
    rows=read(ev/"results.json")
    fz=[r for r in rows if r["client"]=="FileZilla"]
    require(len(fz)==12 and all(r.get("selection_validated") is True and r.get("selection_marker")=="Selected 83 directories." for r in fz),"FileZilla selection evidence missing")
    if sha==REMAINING_HARNESS:
        winscp=[r for r in rows if r["client"]=="WinSCP"]
        require(len(winscp)==12 and all(r.get("selection_validated") is True and r.get("selection_marker")=="WinSCP native selected count: 83" for r in winscp),"WinSCP selection evidence missing")
        for r in winscp:
            sel=read(ev/r["run_id"]/"selection-evidence.json")
            require(sel["selected"]==83 and sel["item_count"] in (83,84) and sel["class"]==("TDirView" if r["direction"]=="upload" else "TUnixDirView"),"WinSCP selection mismatch")
    subprocess.run([sys.executable,str(ROOT/"wan/report_four_client_v2.py"),str(ev)],check=True)
    require(read(ev/"eligibility.json")["eligible"] is True,"WAN gate failed")
    suffix=f"-{target}ms" if sha in (MATRIX_HARNESS,RETRY_HARNESS,REMAINING_HARNESS) else ""
    dest=ROOT/"results/four-client-wan"/f"windows-{run}-{attempt}{suffix}"
    dest.mkdir(parents=True,exist_ok=False)
    for n in ("REPORT.md","summary.json","eligibility.json","environment.json","results.json","manifest.json","upload.svg","download.svg","index.html","provenance.json","ftpdx-source.txt","ffftp-source.txt","binaries.sha256.txt","calibration-before.json","calibration-after.json","calibration-ftp.json","relay-config.json","calibration-stress.json"):
        shutil.copy2(ev/n,dest/("README.md" if n=="REPORT.md" else n))
    for n in history_files:shutil.copy2(ev/n,dest/n)
    (dest/"manifest-evidence-sha256.json").write_text(json.dumps(checks,indent=2),encoding="utf-8")
    for n in ("upload.svg","download.svg"):
        p=dest/n
        svg=p.read_text(encoding="utf-8")
        require(all(">"+c+"</text>" in svg for c in CLIENTS),"missing chart client")
        p.write_text(svg.replace(">FileZilla</text>",">FileZilla Client</text>").replace(">FTPDX</text>",">FTPDX v1.9.0</text>"),encoding="utf-8")
    p=dest/"README.md"
    p.write_text(p.read_text(encoding="utf-8")+f"\n## Calibration and limitations\n\nAdded stream-delay target {target} ms. Before/after application-echo medians {medians[0]:.3f}/{medians[1]:.3f} ms; all 65 ports qualified before and after. No live Internet, packet RTT, bandwidth, jitter or loss emulation claim. FTPDX/FFFTP source builds; WinSCP 6.7.2/FileZilla 3.72.1 signed distribution builds.\n",encoding="utf-8")
    rel="results/four-client-wan/"+dest.name
    # Only the predeclared 30 ms condition is the default headline, regardless of winner.
    if target==30:
        changes=[]
        for name,ja in (("README.md",False),("README.ja.md",True)):
            p=ROOT/name
            title="## 4製品のWAN遅延再現速度比較 — 30ms" if ja else "## Four-client WAN latency comparison — 30 ms"
            note=("同一Windows Runner・525件・18MB・追加TCPストリーム遅延30ms。FTPDX v1.9.0、WinSCP 6.7.2、FFFTP（固定ソース）、FileZilla Client 3.72.1。各方向5回の中央値。全48試行成立、前後65ポート校正成功。帯域・損失・ジッターを含む実回線全体の再現ではありません。" if ja else "Same Windows runner; 525 files / 18 MB; 30 ms added TCP stream delay. FTPDX v1.9.0, WinSCP 6.7.2, FFFTP pinned source, FileZilla Client 3.72.1. Five scored trials per direction, all 48 trials verified, 65 ports calibrated before and after. Not a full Internet emulation with bandwidth, loss or jitter.")
            section="\n".join([TOP_START,title,"",note,"",f"![Upload]({rel}/upload.svg)","",f"![Download]({rel}/download.svg)","",f"[Full report / 詳細]({rel}/README.md) · [Actions](https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/{run})",TOP_END])
            changes.append((p,replace_homepage(p.read_text(encoding="utf-8"),section)))
        for p,s in changes:p.write_text(s,encoding="utf-8")
    from four_client_wan_index import update
    update(dest.parent)

if __name__=="__main__":main()
