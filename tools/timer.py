"""External elapsed timer. Timing alone never proves successful transfer."""
import datetime
import json
import subprocess
import sys
import time
from pathlib import Path

def main():
    if len(sys.argv) < 3 or sys.argv[1] not in ("gui", "cli"):
        raise SystemExit("Usage: timer.py gui OUT.json | cli OUT.json -- executable args")
    mode, path = sys.argv[1:3]
    args = sys.argv[3:]
    if mode == "cli" and (len(args) < 2 or args[0] != "--"):
        raise SystemExit("Missing -- executable")
    if mode == "gui" and args:
        raise SystemExit("Unexpected arguments")
    with Path(path).open("x", encoding="utf-8") as f:
        if mode == "gui":
            input("Enter immediately before initiating the transfer: ")
        utc = datetime.datetime.now(datetime.timezone.utc).isoformat()
        start = time.perf_counter_ns()
        code = None
        error = None
        try:
            if mode == "gui":
                input("Enter immediately after terminal completion: ")
            else:
                code = subprocess.run(args[1:], shell=False, timeout=3600).returncode
        except subprocess.TimeoutExpired:
            error = "timeout"
        except (KeyboardInterrupt, OSError, EOFError):
            error = "interrupted_or_launch_error"
        seconds = (time.perf_counter_ns() - start) / 1e9
        record = {"mode": mode, "started_utc": utc, "seconds": seconds,
                  "exit_code": code, "error": error, "verified": False}
        json.dump(record, f, indent=2)
        print(json.dumps(record))
    return 1 if error or (code is not None and code != 0) else 0

if __name__ == "__main__":
    raise SystemExit(main())
