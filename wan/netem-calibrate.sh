#!/usr/bin/env bash
# Dedicated disposable network namespaces only; do not change runner routes/qdiscs.
set -euo pipefail
out="$(pwd)/evidence-netem"
mkdir -p "$out"
a="bench-client-$$"
b="bench-server-$$"
cleanup() {
  sudo ip netns del "$a" 2>/dev/null || true
  sudo ip netns del "$b" 2>/dev/null || true
}
trap cleanup EXIT
sudo ip netns add "$a"
sudo ip netns add "$b"
sudo ip link add va0 type veth peer name vb0
sudo ip link set va0 netns "$a"
sudo ip link set vb0 netns "$b"
sudo ip -n "$a" addr add 192.0.2.1/30 dev va0
sudo ip -n "$b" addr add 192.0.2.2/30 dev vb0
sudo ip -n "$a" link set lo up
sudo ip -n "$b" link set lo up
sudo ip -n "$a" link set va0 up
sudo ip -n "$b" link set vb0 up
sudo ip -n "$a" route show > "$out/client-routes.txt"
sudo ip -n "$b" route show > "$out/server-routes.txt"
for ms in 0 1 10 30 50 100 200; do
  half=$(python3 -c "print($ms/2)")
  sudo ip netns exec "$a" tc qdisc replace dev va0 root netem delay "${half}ms"
  sudo ip netns exec "$b" tc qdisc replace dev vb0 root netem delay "${half}ms"
  sudo ip netns exec "$a" tc -s qdisc show dev va0 > "$out/$ms-client-qdisc.txt"
  sudo ip netns exec "$b" tc -s qdisc show dev vb0 > "$out/$ms-server-qdisc.txt"
  sudo ip netns exec "$a" ping -n -c 8 -i .3 -W 2 192.0.2.2 | tee "$out/$ms-ping.txt"
done
python3 - "$out" <<'PY'
import json,re,sys
from pathlib import Path
out=Path(sys.argv[1])
rows=[]
for target in (0,1,10,30,50,100,200):
    t=(out/f"{target}-ping.txt").read_text()
    match=re.search(r"= ([\d.]+)/([\d.]+)/([\d.]+)/([\d.]+) ms",t)
    assert match
    lo,avg,hi,jitter=map(float,match.groups())
    rows.append(dict(target_added_ms=target,icmp_min_ms=lo,icmp_avg_ms=avg,icmp_max_ms=hi,icmp_mdev_ms=jitter))
baseline=rows[0]["icmp_avg_ms"]
for r in rows:
    d=r["icmp_avg_ms"]-baseline
    r["measured_delta_ms"]=d
    t=r["target_added_ms"]
    r["qualified"]=abs(d-t)<=max(.5,t*.15)
(out/"calibration.json").write_text(json.dumps(rows,indent=2))
print(json.dumps(rows,indent=2))
assert all(r["qualified"] for r in rows), "Packet latency calibration outside tolerance"
PY
