#!/usr/bin/env bash
# No host route or interface qdisc is changed. Both endpoints have no default route.
set -euo pipefail
[[ "${GITHUB_ACTIONS:-}" == true && "${RUNNER_OS:-}" == Linux ]]
target="$BENCHMARK_LATENCY_MS"
case "$target" in 0|1|10|30|50|100|200) ;; *) exit 1;; esac
out="$(pwd)/evidence-linux-netem"
mkdir -p "$out"
a="ftpdx-client-$$"
b="ftpdx-server-$$"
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
sudo ip -n "$a" route get 192.0.2.2 > "$out/client-route.txt"
sudo ip -n "$b" route get 192.0.2.1 > "$out/server-route.txt"
sudo ip netns exec "$a" ping -n -c 8 -i .3 -W 2 192.0.2.2 > "$out/baseline-ping.txt"
half="$(python3 -c "print($target/2)")"
sudo ip netns exec "$a" tc qdisc replace dev va0 root netem delay "${half}ms"
sudo ip netns exec "$b" tc qdisc replace dev vb0 root netem delay "${half}ms"
calibrate() {
  local stage="$1"
  sudo ip netns exec "$a" tc -s qdisc show dev va0 > "$out/$stage-client-qdisc.txt"
  sudo ip netns exec "$b" tc -s qdisc show dev vb0 > "$out/$stage-server-qdisc.txt"
  sudo ip netns exec "$a" ping -n -c 8 -i .3 -W 2 192.0.2.2 | tee "$out/$stage-ping.txt"
  python3 wan/packet_calibration.py "$out" "$target" "$stage"
}
calibrate before
# Run desktop applications as the ordinary runner account in the private client
# namespace. The X server, window manager and D-Bus are local to this test.
sudo ip netns exec "$a" runuser -u "$(id -un)" -- env \
  HOME="$HOME" PATH="$PATH" DISPLAY=:98 GITHUB_ACTIONS=true \
  GITHUB_RUN_ID="$GITHUB_RUN_ID" GITHUB_SHA="$GITHUB_SHA" \
  BENCHMARK_NETEM=1 BENCHMARK_NETEM_SERVER_NS="$b" BENCHMARK_LATENCY_MS="$target" \
  bash -c '
    set -euo pipefail
    Xvfb :98 -screen 0 1600x1000x24 -nolisten tcp > evidence-linux-netem/xvfb.log 2>&1 &
    xpid=$!
    trap "kill $xpid 2>/dev/null || true" EXIT
    for i in $(seq 1 30); do xdpyinfo >/dev/null 2>&1 && break; sleep 1; done
    xdpyinfo >/dev/null
    dbus-run-session -- bash -c "openbox > evidence-linux-netem/wm.log 2>&1 & .gui-venv/bin/python gui/linux_measure.py"
  ' || result=$?
calibrate after
exit "${result:-0}"
