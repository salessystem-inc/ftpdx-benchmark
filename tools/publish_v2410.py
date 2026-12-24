"""Revalidate v2.4.10 four-client GUI evidence; WAN 30 ms is the headline."""
import hashlib
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path
from publish_four_client import qualify, require, read, replace_homepage, TOP_START, TOP_END, CLIENTS
from publish_four_client_wan import calibration, stress_gate

ROOT = Path(__file__).resolve().parents[1]
FTPDX = "425e19ab5123519c0414b278816fd3578128b8df"
FFFTP = "c0347d1d6cdeccc4a58d7b0600488a456bacb4d3"
HARNESSES = {"wan30": "1de0e576747ac3cb4274bd4f6b82baaf51bd136b",
             "direct": "b313d7819cc9ac3777c935c4d88d002867582186"}
BASE = ("REPORT.md","summary.json","eligibility.json","results.json","environment.json",
        "manifest.json","index.html","upload.svg","download.svg","provenance.json",
        "ftpdx-source.txt","ffftp-source.txt","harness-source.txt","binaries.sha256.txt")
WAN = ("calibration-before.json","calibration-after.json","calibration-ftp.json",
       "calibration-stress.json","relay-config.json")

def archive(ev, profile, run, sha, attempt, base):
    require((ev/"harness-source.txt").read_text(encoding="utf-8-sig").strip() == HARNESSES[profile], "harness mismatch")
    is_wan = profile == "wan30"
    target = 30 if is_wan else 0
    if is_wan:
        medians = calibration(ev, target)
        stress_gate(ev, target)
    provenance, checks = qualify(ev, run, sha,
        network_profile="TCP stream latency via half-close relay" if is_wan else "direct loopback",
        target=target, allowed_harnesses=(sha,),
        source_revisions={"ftpdx-source.txt":FTPDX,"ffftp-source.txt":FFFTP})
    if is_wan:
        fz = [r for r in read(ev/"results.json") if r["client"]=="FileZilla"]
        require(len(fz)==12 and all(r.get("selection_validated") is True and r.get("selection_marker")=="Selected 83 directories." for r in fz), "FileZilla selection evidence missing")
        subprocess.run([sys.executable,str(ROOT/"wan/report_four_client_v2.py"),str(ev)],check=True)
    require(read(ev/"eligibility.json")["eligible"] is True,"not qualified")
    files = BASE + (WAN if is_wan else ())
    require(all((ev/n).is_file() for n in files), "missing evidence")
    dest = base/f"{profile}-{run}-{attempt}"
    require(not dest.exists(), "already published")
    dest.mkdir(parents=True)
    try:
        for n in files:
            shutil.copy2(ev/n,dest/("README.md" if n=="REPORT.md" else n))
        (dest/"manifest-evidence-sha256.json").write_text(json.dumps(checks,indent=2),encoding="utf-8")
        for n in ("upload.svg","download.svg"):
            chart=dest/n
            svg=chart.read_text(encoding="utf-8")
            require(all(">"+c+"</text>" in svg for c in CLIENTS),"missing chart label")
            chart.write_text(svg.replace(">FTPDX</text>",">FTPDX v2.4.10</text>").replace(">FileZilla</text>",">FileZilla Client</text>"),encoding="utf-8")
        note = ("30 ms added TCP stream delay; before/after application-echo medians "
                f"{medians[0]:.3f}/{medians[1]:.3f} ms; 65 ports calibrated before and after. "
                "Not packet RTT or live Internet (no bandwidth, jitter or loss emulation)."
                if is_wan else "Direct loopback; engineering reference, not Internet performance.")
        p=dest/"README.md"
        p.write_text("# FTPDX v2.4.10 — "+("30 ms WAN GUI comparison" if is_wan else "direct loopback GUI comparison")+"\n\n"+
            p.read_text(encoding="utf-8")+"\n## Configuration and limitations / 比較条件\n\n"+
            note+"\n\nFTPDX v2.4.10 and FFFTP: pinned source builds. WinSCP 6.7.2 and FileZilla 3.72.1: pinned signature-validated distributions. Fresh profiles and destinations, plain FTP, native GUI default settings (not equal concurrency). FTPDX Auto-Command 2.0 defaults ON; no claim of isolated Auto-Command effect. No overwrite/backup workload. Different runners for direct and WAN; compare clients only within each cohort.\n",
            encoding="utf-8")
    except BaseException:
        shutil.rmtree(dest)
        raise
    return dest

def main():
    run,sha,attempt=(os.environ[k] for k in ("SOURCE_RUN","SOURCE_SHA","SOURCE_ATTEMPT"))
    require(run.isdigit() and attempt.isdigit(),"invalid run identity")
    root=Path(sys.argv[1]);base=ROOT/"results/v2410"
    published={}
    for profile in ("wan30","direct"):
        try:
            published[profile]=archive(root/f"v2410-{profile}-evidence",profile,run,sha,attempt,base)
        except (OSError,ValueError,TypeError,KeyError,subprocess.CalledProcessError) as e:
            print(f"{profile}: not published: {e}")
    require(bool(published),"no qualified comparison; prior public results unchanged")
    lines=["# FTPDX v2.4.10 qualified GUI comparisons / 正式比較","",
           "30 ms calibrated added TCP stream delay is the primary comparison; direct loopback is a separate reference. Each cohort is same-runner, 525 files / 18 MB, 5 verified trials per product and direction. No cross-runner speed ranking.",""]
    for p in sorted(base.iterdir()):
        if p.is_dir() and (p/"README.md").is_file():
            lines.append(f"- [{p.name}]({p.name}/README.md)")
    (base/"README.md").write_text("\n".join(lines)+"\n",encoding="utf-8")
    if "wan30" not in published:
        return
    rel="results/v2410/"+published["wan30"].name
    direct=("results/v2410/"+published["direct"].name+"/README.md") if "direct" in published else None
    for name,ja in (("README.md",False),("README.ja.md",True)):
        heading="## 最新の4製品WAN速度比較 — FTPDX v2.4.10・30ms" if ja else "## Latest four-client WAN comparison — FTPDX v2.4.10 · 30 ms"
        intro=("同一Windows Runner、525件・18MB、追加TCPストリーム遅延30ms。FTPDX v2.4.10、WinSCP 6.7.2、FFFTP（固定ソース）、FileZilla Client 3.72.1。各方向5回のGUI完了時間の中央値。全48試行のSHA-256・GUI完了と前後65ポート校正を確認。既定設定の比較で、実回線やパケットRTTを完全再現するものではありません。"
               if ja else "Same Windows runner, 525 files / 18 MB, 30 ms calibrated added TCP stream delay. FTPDX v2.4.10, WinSCP 6.7.2, FFFTP pinned source, FileZilla Client 3.72.1. Median GUI completion of five per direction, all 48 trials verified and 65 ports calibrated before/after. Default settings; not a complete Internet or packet RTT emulation.")
        links=f"[詳細 / Full report]({rel}/README.md) · [Actions](https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/{run})"
        extra=(f"[直接ループバック比較 / Direct loopback]({direct})" if direct else "Direct loopback: not qualified in this run / 今回は正式比較不成立")
        section="\n".join([TOP_START,heading,"",intro,"",f"![Upload 30ms]({rel}/upload.svg)","",f"![Download 30ms]({rel}/download.svg)","",links,"",extra,"","[全 v2.4.10 結果 / All v2.4.10 results](results/v2410/README.md)",TOP_END])
        p=ROOT/name
        p.write_text(replace_homepage(p.read_text(encoding="utf-8"),section),encoding="utf-8")

if __name__=="__main__":
    main()
