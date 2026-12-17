"""Publish v2.1.0 evidence in a version-specific archive, never replace v2.0.0."""
import hashlib
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path
from publish_four_client import qualify, require, read, CLIENTS
from publish_four_client_wan import calibration, stress_gate
from publish_scaled import observations_valid

ROOT=Path(__file__).resolve().parents[1]
SCALED_SHA="dfa76d14eb35a1733512b62cbb86ac8c642b8fd2"
WAN_SHA="2b92506bbfe5e53709cc25ee8518928fea34de96"
WAN_HARNESS="1de0e576747ac3cb4274bd4f6b82baaf51bd136b"
DIRECT_SHA="8c5bb68b49ef009af6fa679b2fe8ace7de7b9b13"
DIRECT_HARNESS="b313d7819cc9ac3777c935c4d88d002867582186"
V210="4af96c62939cfda75f2d6c757770b18065d61703"
V200="7ce605882ce3a1cd97fe8bd6df0d65506484392a"
FFFTP="c0347d1d6cdeccc4a58d7b0600488a456bacb4d3"
BASE_FILES=("REPORT.md","summary.json","eligibility.json","results.json","environment.json",
            "manifest.json","index.html","upload.svg","download.svg")
LABELS=("FTPDX-v2.0.0","FTPDX-v2.1.0","FFFTP")

def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()

def scaled(ev,run,sha,case):
    env=read(ev/"environment.json")
    require(str(env["run"])==run and env["commit"]==sha and sha==SCALED_SHA and env["dataset_case"]==case,"scaled identity mismatch")
    require(env["network_profile"]=="direct loopback" and env["target_added_latency_ms"]==0,"scaled network mismatch")
    rows=read(ev/"results.json")
    require(len(rows)==36 and len({r["run_id"] for r in rows})==36 and all(observations_valid(r) for r in rows),"invalid scaled timing evidence")
    expected=read(ev/"manifest.json")
    pins=dict(zip(LABELS,(V200,V210,FFFTP)))
    require(env["source_revisions"]==pins,"source revision mismatch")
    checks=[]
    for r in rows:
        name=r["run_id"]
        require(Path(name).name==name and name not in (".",".."),"invalid run id")
        require(r["source_commit"]==pins[r["client"]],"row source revision mismatch")
        require(read(ev/name/"result.json")=={k:v for k,v in r.items() if k!="source_commit"},"raw/aggregate mismatch")
        p=ev/name/"actual-manifest.json"
        require(read(p)==expected,"manifest mismatch")
        checks.append(dict(run_id=name,actual_manifest_sha256=digest(p)))
    subprocess.run([sys.executable,str(ROOT/"tools/gui_report_cases_v210.py"),str(ev),case,*LABELS],check=True)
    require(read(ev/"eligibility.json")["eligible"] is True,"not qualified")
    return checks

def wan(ev,run,sha):
    require(sha==WAN_SHA and (ev/"harness-source.txt").read_text(encoding="utf-8-sig").strip()==WAN_HARNESS,"WAN harness mismatch")
    medians=calibration(ev,30)
    stress_gate(ev,30)
    _,checks=qualify(ev,run,sha,network_profile="TCP stream latency via half-close relay",target=30,
                     allowed_harnesses=(WAN_SHA,),source_revisions={"ftpdx-source.txt":V210,"ffftp-source.txt":FFFTP})
    fz=[r for r in read(ev/"results.json") if r["client"]=="FileZilla"]
    require(len(fz)==12 and all(r.get("selection_validated") is True and r.get("selection_marker")=="Selected 83 directories." for r in fz),"FileZilla selection evidence missing")
    subprocess.run([sys.executable,str(ROOT/"wan/report_four_client_v2.py"),str(ev)],check=True)
    require(read(ev/"eligibility.json")["eligible"] is True,"not qualified")
    return checks,medians

def direct(ev,run,sha):
    require(sha==DIRECT_SHA and (ev/"harness-source.txt").read_text(encoding="utf-8-sig").strip()==DIRECT_HARNESS,"direct harness mismatch")
    _,checks=qualify(ev,run,sha,allowed_harnesses=(DIRECT_SHA,),source_revisions={"ftpdx-source.txt":V210,"ffftp-source.txt":FFFTP})
    return checks

def archive(ev,dest,checks,extra=(),wan_medians=None,direct_cohort=False):
    require(not dest.exists(),"already published")
    require(all((ev/n).is_file() for n in BASE_FILES+extra),"missing evidence")
    dest.mkdir(parents=True)
    try:
        for n in BASE_FILES+extra:shutil.copy2(ev/n,dest/("README.md" if n=="REPORT.md" else n))
        (dest/"manifest-evidence-sha256.json").write_text(json.dumps(dict(expected_manifest_sha256=digest(ev/"manifest.json"),trials=checks),indent=2),encoding="utf-8")
        if wan_medians is not None or direct_cohort:
            for name in ("upload.svg","download.svg"):
                p=dest/name
                s=p.read_text(encoding="utf-8")
                require(all(">"+c+"</text>" in s for c in CLIENTS),"missing chart client")
                p.write_text(s.replace(">FTPDX</text>",">FTPDX v2.1.0</text>").replace(">FileZilla</text>",">FileZilla Client</text>"),encoding="utf-8")
            p=dest/"README.md"
            heading="# FTPDX v2.1.0 — loopback engineering diagnostics" if direct_cohort else "# FTPDX v2.1.0 — 30 ms WAN validation"
            note="\nDirect loopback diagnostic; not an Internet speed ranking.\n" if direct_cohort else f"\nActual calibrated added delay median before/after {wan_medians[0]:.3f}/{wan_medians[1]:.3f} ms. Separate release cohort.\n"
            p.write_text(heading+"\n\n"+p.read_text(encoding="utf-8")+note,encoding="utf-8")
    except BaseException:
        shutil.rmtree(dest)
        raise

def main():
    root=Path(sys.argv[1]);mode=sys.argv[2]
    run,sha,attempt=(os.environ[k] for k in ("SOURCE_RUN","SOURCE_SHA","SOURCE_ATTEMPT"))
    require(run.isdigit() and attempt.isdigit(),"invalid run")
    base=ROOT/"results/v210"
    results=[]
    if mode=="scaled":
        require(sha==SCALED_SHA,"unexpected scaled workflow")
        for case in ("A","B","E"):
            ev=root/f"windows-scaled-v210-{case}-evidence"
            try:
                checks=scaled(ev,run,sha,case)
                dest=base/f"scaled-{run}-{attempt}-{case}"
                archive(ev,dest,checks,extra=("FTPDX-v2.0.0-source.txt","FTPDX-v2.1.0-source.txt","FFFTP-source.txt","binaries.sha256.txt"))
                results.append(dest)
            except (OSError,KeyError,ValueError,TypeError,subprocess.CalledProcessError) as e:
                print(f"{case} not published: {e}")
    elif mode=="wan":
        checks,medians=wan(root,run,sha)
        dest=base/f"wan-{run}-{attempt}-30ms"
        archive(root,dest,checks,extra=("ftpdx-source.txt","ffftp-source.txt","harness-source.txt","binaries.sha256.txt","provenance.json","calibration-before.json","calibration-after.json","calibration-ftp.json","calibration-stress.json","relay-config.json"),wan_medians=medians)
        results.append(dest)
    elif mode=="direct":
        checks=direct(root,run,sha)
        dest=base/f"direct-{run}-{attempt}"
        archive(root,dest,checks,extra=("ftpdx-source.txt","ffftp-source.txt","harness-source.txt","binaries.sha256.txt","provenance.json"),direct_cohort=True)
        results.append(dest)
    else:raise ValueError("Unknown mode")
    require(bool(results),"no new qualified cohorts")
    lines=["# FTPDX v2.1.0 qualified results / 正式検証記録","","Separate release archive. Scaled direct-loopback cases are engineering diagnostics; WAN is the user-facing comparison. No cross-runner version ranking.",""]
    for p in sorted(base.iterdir()):
        if p.is_dir() and (p/"README.md").is_file():lines.append(f"- [{p.name}]({p.name}/README.md)")
    (base/"README.md").write_text("\n".join(lines)+"\n",encoding="utf-8")

if __name__=="__main__":main()
