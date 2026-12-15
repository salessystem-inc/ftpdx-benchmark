#!/usr/bin/env bash
# Preflight only: no timed transfers. Never grant or bypass accessibility permissions.
set -euo pipefail
app="$1"
slug="$2"
out="$3"
mkdir -p "$out"
test -d "$app"
app="$(cd "$(dirname "$app")" && pwd)/$(basename "$app")"
swiftc gui/probe-macos.swift -o "$RUNNER_TEMP/gui-probe"
executable="$(/usr/libexec/PlistBuddy -c 'Print :CFBundleExecutable' "$app/Contents/Info.plist")"
shasum -a 256 "$app/Contents/MacOS/$executable" > "$out/$slug-binary.sha256"
"$app/Contents/MacOS/$executable" > "$out/$slug-launch.log" 2>&1 &
launch_pid=$!
pid=""
for i in $(seq 1 40); do
  "$RUNNER_TEMP/gui-probe" > "$out/$slug-windows.json"
  if pid="$(python3 - "$out/$slug-windows.json" "$slug" <<'PY'
import sys,json
d=json.load(open(sys.argv[1]))
name=sys.argv[2].casefold()
for w in d["windows"]:
    b=w.get("bounds",{})
    if name in w["owner"].casefold() and b.get("Width",0)>200 and b.get("Height",0)>100:
        print(w["pid"]);raise SystemExit(0)
raise SystemExit(1)
PY
)"; then break; fi
  if ! kill -0 "$launch_pid" 2>/dev/null; then break; fi
  sleep 1
done
screencapture -x "$out/$slug-window.png" || true
if [[ -z "$pid" ]]; then
  echo "No actual application window observed: $slug"
  cat "$out/$slug-launch.log"
  mkdir -p "$out/$slug-crash"
  for p in "$HOME"/Library/Logs/DiagnosticReports/"$slug"* "$HOME"/Library/Logs/DiagnosticReports/Avalonia*; do
    if [[ -f "$p" ]]; then cp "$p" "$out/$slug-crash/"; fi
  done
  if [[ -f "$HOME/Library/Application Support/FTPDX/error.log" ]]; then cp "$HOME/Library/Application Support/FTPDX/error.log" "$out/$slug-crash/ftpdx-error.log"; fi
  kill "$launch_pid" 2>/dev/null || true
  exit 1
fi
echo "Visible window verified: $slug PID $pid"
kill "$pid" || true
