"""Bounded infrastructure-only requalification before any client is measured."""
import json
import time
from pathlib import Path

def qualify_before(out, target, calibrate, attempts=3, pause_seconds=2):
    out=Path(out)
    if attempts not in (1,2,3):raise ValueError("Invalid preflight retry limit")
    history=[]
    for attempt in range(1,attempts+1):
        stage=f"before-attempt-{attempt}"
        record_path=out/f"calibration-{stage}.json"
        try:
            record=calibrate(target,stage)
        except RuntimeError:
            # Retry only an actual recorded out-of-tolerance sweep, not a
            # broken fixture or an unexpected exception.
            if not record_path.is_file():raise
            record=json.loads(record_path.read_text(encoding="utf-8"))
            if record.get("qualified") is not False:raise
        history.append({"attempt":attempt,"qualified":record["qualified"],"file":record_path.name})
        (out/"calibration-before-history.json").write_text(json.dumps(history,indent=2),encoding="utf-8")
        if record["qualified"] is True:
            final=dict(record,stage="before")
            (out/"calibration-before.json").write_text(json.dumps(final,indent=2),encoding="utf-8")
            return final
        if attempt<attempts:time.sleep(pause_seconds)
    raise RuntimeError("Pre-run latency calibration failed in all allowed sweeps")
