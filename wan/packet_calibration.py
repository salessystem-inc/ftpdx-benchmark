"""Read real ping output, not requested configuration, for qualification."""
import json
import re
import sys
from pathlib import Path

PROFILES=(0,1,10,30,50,100,200)
def parse_ping(text):
    counts=re.search(r"(\d+) packets transmitted, (\d+) received",text)
    times=re.search(r"= ([\d.]+)/([\d.]+)/([\d.]+)/([\d.]+) ms",text)
    if not counts or not times:raise ValueError("Incomplete ping record")
    sent,received=map(int,counts.groups())
    lo,avg,hi,mdev=map(float,times.groups())
    return dict(sent=sent,received=received,min_ms=lo,avg_ms=avg,max_ms=hi,mdev_ms=mdev)
def passes(target,base,measured):
    return target in PROFILES and base["sent"]==base["received"]==8 and measured["sent"]==measured["received"]==8 and abs(measured["avg_ms"]-base["avg_ms"]-target)<=max(.5,target*.15)
def main(root,target,stage):
    b=parse_ping((root/"baseline-ping.txt").read_text())
    m=parse_ping((root/f"{stage}-ping.txt").read_text())
    r=dict(stage=stage,target_added_ms=target,baseline=b,measured=m,
           measured_delta_ms=m["avg_ms"]-b["avg_ms"],qualified=passes(target,b,m))
    (root/f"calibration-{stage}.json").write_text(json.dumps(r,indent=2))
    print(json.dumps(r,indent=2))
    return 0 if r["qualified"] else 1
if __name__=="__main__":raise SystemExit(main(Path(sys.argv[1]),int(sys.argv[2]),sys.argv[3]))
