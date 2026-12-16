"""Same-runner FTPDX version A/B using the unchanged Windows GUI harness."""
import json
import os
import platform
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
LABELS = ("FTPDX baseline", "FTPDX candidate")

def plan():
    for direction in ("upload", "download"):
        for i in range(2):
            yield direction, i, i, False
    for direction in ("upload", "download"):
        for n in range(1, 6):
            for i in ((0, 1) if n % 2 else (1, 0)):
                yield direction, 2 * n + i, i, True

def main():
    if os.name != "nt" or os.environ.get("GITHUB_ACTIONS") != "true" or os.environ.get("BENCHMARK_WAN") == "1":
        raise SystemExit("Dedicated direct-loopback Windows Actions fixture only")
    import windows_measure as gui
    from gui_report import report
    revisions = [os.environ[k] for k in ("BASELINE_SHA", "CANDIDATE_SHA")]
    if any(not re.fullmatch(r"[0-9a-f]{40}", s) for s in revisions) or revisions[0] == revisions[1]:
        raise SystemExit("Two distinct exact commit SHAs required")
    out = ROOT / "evidence-version-ab"
    gui.OUT = out
    gui.WORK = ROOT / "work/version-ab"
    gui.WORK.mkdir(parents=True, exist_ok=False)
    out.mkdir(exist_ok=True)
    for label, sha in zip(("baseline", "candidate"), revisions):
        if (out / f"{label}-source.txt").read_text(encoding="utf-8-sig").strip() != sha:
            raise SystemExit("Built source identity mismatch")
    exes = [Path(x).resolve(strict=True) for x in sys.argv[1:]]
    if len(exes) != 2 or exes[0] == exes[1]:
        raise SystemExit("Two distinct built GUI executables required")
    source = gui.WORK / "source"
    gui.generate("A", source)
    expected = gui.manifest(source)
    (out / "manifest.json").write_text(json.dumps(expected, indent=2), encoding="utf-8")
    env = dict(os=platform.platform(), cpu=platform.processor(), logical_cpus=os.cpu_count(),
               run=os.environ["GITHUB_RUN_ID"], commit=os.environ["GITHUB_SHA"],
               poll_seconds=gui.POLL, mode="fresh factory-default profiles, direct loopback FTP, binary",
               scope="FTPDX version A/B; same runner; native GUI only", network_profile="direct loopback",
               target_added_latency_ms=0, baseline_sha=revisions[0], candidate_sha=revisions[1])
    (out / "environment.json").write_text(json.dumps(env, indent=2), encoding="utf-8")
    rows = []
    for direction, n, variant, scored in plan():
        if scored and not all(r["status"] == "verified_gui" for r in rows if r["phase"] == "preflight"):
            break
        # Original run_one always uses the same actual FTPDX GUI path for both
        # builds. Unique trial numbers preserve raw evidence without collisions.
        raw = gui.run_one("FTPDX", exes[variant], direction, source, expected, n, scored)
        row = dict(raw, client=LABELS[variant], engine_client="FTPDX", source_commit=revisions[variant],
                   sequence=len(rows)+1)
        rows.append(row)
        (out / "results.json").write_text(json.dumps(rows, ensure_ascii=False, indent=2), encoding="utf-8")
    return 0 if report(out, list(LABELS)) else 1

if __name__ == "__main__":
    raise SystemExit(main())
