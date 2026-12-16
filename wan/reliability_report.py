"""Network fixture calibration only; never report FTP product reliability."""
import json
import math
import re
import sys
from pathlib import Path
from packet_calibration import parse_ping

def loss_record(text):
    m=re.search(r"(\d+) packets transmitted, (\d+) received",text)
    if not m: raise ValueError("Missing ping sample counts")
    sent,received=map(int,m.groups())
    if sent<=0 or not 0<=received<=sent: raise ValueError("Invalid ping counts")
    return dict(sent=sent,received=received,observed_loss_percent=100*(sent-received)/sent)

def pause_record(text,target):
    times=[float(v) for v in re.findall(r"^\[([\d.]+)\].*bytes from .*icmp_seq=",text,re.M)]
    if len(times)<2: raise ValueError("Insufficient timestamped echo replies")
    gaps=[b-a for a,b in zip(times,times[1:])]
    longest=max(gaps)
    # The observable gap includes ping cadence and command overhead.
    return dict(target_pause_seconds=target,observed_longest_reply_gap_seconds=longest,
                reply_samples=len(times),qualified=abs(longest-target)<=1.5)

def main(root):
    rd=lambda n:(root/n).read_text(encoding="utf-8")
    baseline=parse_ping(rd("baseline-ping.txt"))
    recovery=parse_ping(rd("recovery-ping.txt"))
    bandwidth=[]
    for rate in (10,50,100):
        for direction in ("upload","download"):
            raw=json.loads(rd(f"rate-{rate}-{direction}.json"))
            if raw.get("error"): raise ValueError(raw["error"])
            measured=float(raw["end"]["sum_received"]["bits_per_second"])/1e6
            bandwidth.append(dict(target_link_mbps=rate,direction=direction,measured_tcp_payload_mbps=measured,
                                  qualified=math.isfinite(measured) and 0<measured<=rate*1.15))
    loss=[]
    for target in ("0.1","0.5","1"):
        r=loss_record(rd(f"loss-{target}-ping.txt"))
        r["target_one_way_loss_percent"]=float(target)
        # Verify sample collection, not exact statistical agreement.
        r["sample_valid"]=r["sent"]==1000
        loss.append(r)
    jitter=parse_ping(rd("jitter-ping.txt"))
    pause=[pause_record(rd(f"pause-{n}-ping.txt"),n) for n in (3,10)]
    qualified=(baseline["sent"]==baseline["received"]==8 and recovery["sent"]==recovery["received"]==8
               and all(r["qualified"] for r in bandwidth) and all(r["sample_valid"] for r in loss)
               and jitter["sent"]==jitter["received"]==100 and all(r["qualified"] for r in pause))
    doc=dict(scope="Network calibration only; no FTP product measurements",qualified=qualified,
             baseline=baseline,bandwidth=bandwidth,loss=loss,jitter=jitter,pause=pause,recovery=recovery)
    (root/"calibration.json").write_text(json.dumps(doc,indent=2),encoding="utf-8")
    lines=["# v0.6 reliability fixture calibration / 通信障害条件の校正","",
           "Network fixture observations only, not FTP client speeds or reliability rankings.",
           f"Qualification: {qualified}","","| Link cap Mbps | Direction | Observed TCP payload Mbps |","|---:|---|---:|"]
    lines += [f"| {r['target_link_mbps']} | {r['direction']} | {r['measured_tcp_payload_mbps']:.3f} |" for r in bandwidth]
    lines += ["","| Configured one-way loss % | Echoes sent | Echoes received | Observed echo loss % |","|---:|---:|---:|---:|"]
    lines += [f"| {r['target_one_way_loss_percent']} | {r['sent']} | {r['received']} | {r['observed_loss_percent']:.3f} |" for r in loss]
    lines += ["",f"RTT variation: min {jitter['min_ms']} ms, average {jitter['avg_ms']} ms, max {jitter['max_ms']} ms, mdev {jitter['mdev_ms']} ms.",
              "","| Configured pause s | Longest observed echo reply gap s |","|---:|---:|"]
    lines += [f"| {r['target_pause_seconds']} | {r['observed_longest_reply_gap_seconds']:.3f} |" for r in pause]
    lines += ["",f"Recovery echo replies: {recovery['received']}/{recovery['sent']}.",
              "有限サンプルでの損失率、TCPペイロード速度、応答間隔の実測。製品の転送速度・再接続性能ではありません。"]
    (root/"REPORT.md").write_text("\n".join(lines)+"\n",encoding="utf-8")
    print("\n".join(lines))
    return 0 if qualified else 1
if __name__=="__main__":raise SystemExit(main(Path(sys.argv[1])))
