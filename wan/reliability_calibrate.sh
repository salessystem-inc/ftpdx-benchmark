#!/usr/bin/env bash
# v0.6 preparation: private, disposable network fixture only. No product timings.
set -euo pipefail
[[ "${GITHUB_ACTIONS:-}" == true && "${RUNNER_OS:-}" == Linux ]]
out="$(pwd)/evidence-reliability-calibration"
mkdir -p "$out"
a="ftpdx-reliability-client-$$"
b="ftpdx-reliability-server-$$"
cleanup() {
  for n in "$a" "$b"; do
    sudo ip netns pids "$n" 2>/dev/null | xargs -r sudo kill -TERM || true
    sudo ip netns del "$n" 2>/dev/null || true
  done
}
trap cleanup EXIT
sudo ip netns add "$a"
sudo ip netns add "$b"
sudo ip link add va0 type veth peer name vb0
sudo ip link set va0 netns "$a"
sudo ip link set vb0 netns "$b"
sudo ip -n "$a" addr add 192.0.2.1/30 dev va0
sudo ip -n "$b" addr add 192.0.2.2/30 dev vb0
for n in "$a" "$b"; do sudo ip -n "$n" link set lo up; done
sudo ip -n "$a" link set va0 up
sudo ip -n "$b" link set vb0 up
sudo ip -n "$a" route show > "$out/client-routes.txt"
sudo ip -n "$b" route show > "$out/server-routes.txt"
sudo ip netns exec "$a" tc qdisc replace dev va0 root netem delay 15ms
sudo ip netns exec "$b" tc qdisc replace dev vb0 root netem delay 15ms
sudo ip netns exec "$a" ping -n -c 8 -i .2 -W 2 192.0.2.2 > "$out/baseline-ping.txt"
# Bidirectional link rate, measured TCP throughput separately in both directions.
# The configured link cap is not a promise of TCP payload throughput.
sudo ip netns exec "$b" iperf3 -s -B 192.0.2.2 -p 5201 > "$out/iperf-server.log" 2>&1 &
sleep 1
for rate in 10 50 100; do
  sudo ip netns exec "$a" tc qdisc replace dev va0 root netem delay 15ms rate "${rate}mbit"
  sudo ip netns exec "$b" tc qdisc replace dev vb0 root netem delay 15ms rate "${rate}mbit"
  sudo ip netns exec "$a" tc -s qdisc show dev va0 > "$out/rate-$rate-client-qdisc.txt"
  sudo ip netns exec "$b" tc -s qdisc show dev vb0 > "$out/rate-$rate-server-qdisc.txt"
  sudo ip netns exec "$a" iperf3 -c 192.0.2.2 -p 5201 -t 5 -J > "$out/rate-$rate-upload.json"
  sudo ip netns exec "$a" iperf3 -c 192.0.2.2 -p 5201 -t 5 -R -J > "$out/rate-$rate-download.json"
done
# Statistical loss on one direction only. Preserve sample counts and observed
# loss; a finite sample need not exactly equal the configured probability.
sudo ip netns exec "$b" tc qdisc replace dev vb0 root netem delay 15ms
for loss in 0.1 0.5 1; do
  sudo ip netns exec "$a" tc qdisc replace dev va0 root netem delay 15ms loss "${loss}%"
  sudo ip netns exec "$a" ping -n -c 1000 -i .01 -W 1 192.0.2.2 > "$out/loss-$loss-ping.txt" || true
  sudo ip netns exec "$a" tc -s qdisc show dev va0 > "$out/loss-$loss-qdisc.txt"
done
# Symmetric delay variation. Record observed min/max/mdev rather than
# reporting the setting as measured jitter.
sudo ip netns exec "$a" tc qdisc replace dev va0 root netem delay 15ms 5ms
sudo ip netns exec "$b" tc qdisc replace dev vb0 root netem delay 15ms 5ms
sudo ip netns exec "$a" ping -n -c 100 -i .03 -W 2 192.0.2.2 > "$out/jitter-ping.txt"
sudo ip netns exec "$a" tc qdisc replace dev va0 root netem delay 15ms
sudo ip netns exec "$b" tc qdisc replace dev vb0 root netem delay 15ms
# A controlled pause on the fixture link, never a real Internet connection.
for duration in 3 10; do
  count=$(( (duration+4)*5 ))
  sudo ip netns exec "$a" ping -n -D -O -c "$count" -i .2 -W 1 192.0.2.2 > "$out/pause-$duration-ping.txt" &
  probe=$!
  sleep 2
  sudo ip netns exec "$a" tc qdisc replace dev va0 root netem delay 15ms loss 100%
  sleep "$duration"
  sudo ip netns exec "$a" tc qdisc replace dev va0 root netem delay 15ms
  wait "$probe" || true
done
sudo ip netns exec "$a" ping -n -c 8 -i .2 -W 2 192.0.2.2 > "$out/recovery-ping.txt"
python3 wan/reliability_report.py "$out"
