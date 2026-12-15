#!/usr/bin/env bash
set -euo pipefail
mkdir -p evidence-gui
export DISPLAY=:99
Xvfb :99 -screen 0 1600x1000x24 -nolisten tcp > evidence-gui/xvfb.log 2>&1 &
xvfb_pid=$!
trap 'kill "$xvfb_pid" 2>/dev/null || true' EXIT
for i in $(seq 1 30); do xdpyinfo >/dev/null 2>&1 && break; sleep 1; done
openbox > evidence-gui/window-manager.log 2>&1 &
wm=$!
trap 'kill "$wm" "$xvfb_pid" 2>/dev/null || true' EXIT
export LANG=C.UTF-8
filezilla --version > evidence-gui/filezilla-version.txt 2>&1 || true
# Some distribution builds return 255 after successfully printing the version.
grep -q "FileZilla [0-9]" evidence-gui/filezilla-version.txt
sha256sum "$(command -v filezilla)" > evidence-gui/filezilla.sha256
sha256sum upstream/src/FTPDX.Desktop/bin/Release/net10.0/FTPDX.dll > evidence-gui/ftpdx.sha256
printf 'client,window_observed\n' > evidence-gui/launch.csv
probe() {
  local name="$1" pattern="$2"; shift 2
  local scratch
  scratch="$(mktemp -d)"
  HOME="$scratch" XDG_CONFIG_HOME="$scratch/config" XDG_DATA_HOME="$scratch/data" "$@" >"evidence-gui/$name.log" 2>&1 &
  local pid=$! found=no
  for i in $(seq 1 30); do
    if xdotool search --onlyvisible --name "$pattern" >"evidence-gui/$name-window.txt" 2>/dev/null; then found=yes; break; fi
    if ! kill -0 "$pid" 2>/dev/null; then break; fi
    sleep 1
  done
  printf '%s,%s\n' "$name" "$found" >> evidence-gui/launch.csv
  import -window root "evidence-gui/$name.png" || true
  kill "$pid" 2>/dev/null || true
  wait "$pid" 2>/dev/null || true
}
probe ftpdx FTPDX dotnet upstream/src/FTPDX.Desktop/bin/Release/net10.0/FTPDX.dll
probe filezilla FileZilla filezilla
cat evidence-gui/launch.csv
grep -q '^ftpdx,yes$' evidence-gui/launch.csv
grep -q '^filezilla,yes$' evidence-gui/launch.csv
