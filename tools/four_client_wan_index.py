"""Build a WAN profile index from already-qualified published cohorts.

The index is descriptive, never a replacement for the publication gate.
Separate runners are not pooled; every qualified repeat remains visible.
"""
import json
import math
import re
from pathlib import Path

TARGETS=(10,30,50,100,200)
CLIENTS=("FTPDX","FileZilla","FFFTP","WinSCP")
DIRS=("upload","download")

def read(p):
    return json.loads(p.read_text(encoding="utf-8-sig"))

def collect(root):
    cohorts=[]
    for p in sorted(root.iterdir()):
        if not p.is_dir() or not re.fullmatch(r"windows-\d+-\d+(?:-\d+ms)?",p.name):
            continue
        try:
            e=read(p/"eligibility.json")
            s=read(p/"summary.json")
            env=s["environment"]
            target=env["target_added_latency_ms"]
            if (e["eligible"] is not True or e["preflight_attempts"]!=8 or e["scored_attempts"]!=40
                or s["eligible"] is not True or target not in TARGETS
                or env["network_profile"]!="TCP stream latency via half-close relay"
                or str(env["run"])!=p.name.split("-")[1]
                or not all((p/n).is_file() and (p/n).stat().st_size for n in ("README.md","upload.svg","download.svg"))):
                continue
            rows=s["summary"]
            by={(r["client"],r["direction"]):r for r in rows}
            if len(rows)!=8 or set(by)!={(c,d) for c in CLIENTS for d in DIRS}:
                continue
            if not all(r["attempts"]==5 and r["verified"]==5
                       and all(math.isfinite(r[k]) and r[k]>0 for k in ("min_seconds","median_seconds","max_seconds"))
                       and r["min_seconds"]<=r["median_seconds"]<=r["max_seconds"] for r in rows):
                continue
            cohorts.append((target,p.name,by))
        except (OSError,KeyError,ValueError,TypeError):
            continue
    return sorted(cohorts,key=lambda x:(x[0],int(x[1].split("-")[1]),int(x[1].split("-")[2])))

def render(root):
    cohorts=collect(root)
    targets={t for t,_,_ in cohorts}
    lines=["# Qualified four-client WAN latency cohorts / 4製品WAN比較","",""
           "525 files / 18 MB; Windows; five scored trials per product/direction. "
           "Each row is a separate same-runner cohort. TCP stream delay, not packet RTT or live Internet. "
           "No pooling, interpolation, or selection of the fastest repeat.","",
           "各行は独立した同一Runner比較。短いほど高速。未成立・未公開の条件は数値を表示しません。","",""
           f"**Qualified profiles / 成立済み条件: {len(targets)}/5**","",
           "| Target | Qualified cohorts |","|---:|---:|"]
    for t in TARGETS:
        n=sum(x[0]==t for x in cohorts)
        lines.append(f"| {t} ms | {n if n else 'Not published / 未公開'} |")
    for direction in DIRS:
        lines.extend(["",f"## {direction.capitalize()} median seconds / 中央値（秒）","",
                      "| Target | Cohort | FTPDX | FileZilla Client | FFFTP | WinSCP |",
                      "|---:|---|---:|---:|---:|---:|"])
        for target,name,by in cohorts:
            values=" | ".join(f'{by[c,direction]["median_seconds"]:.3f}' for c in CLIENTS)
            lines.append(f"| {target} ms | [{name}]({name}/README.md) | {values} |")
    lines.extend(["","## Reports and charts / 詳細・グラフ",""])
    for target,name,_ in cohorts:
        lines.append(f"- {target} ms — [{name}]({name}/README.md) · [Upload]({name}/upload.svg) · [Download]({name}/download.svg)")
    lines.extend(["","[Measurement policy and failed attempts](../../docs/four-client-wan.md) · [Direct-loopback engineering archive](../four-client/README.md)",""])
    return "\n".join(lines)

def update(root):
    root=Path(root)
    (root/"README.md").write_text(render(root),encoding="utf-8")

if __name__=="__main__":
    update(Path(__file__).resolve().parents[1]/"results/four-client-wan")
