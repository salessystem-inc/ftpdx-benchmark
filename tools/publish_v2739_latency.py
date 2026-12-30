#!/usr/bin/env python3
"""Build the v2.7.39 public latency pages from an explicit, qualified GUI plan.

Local generation only: no GitHub/network calls, no transfer measurement, and no
legacy publisher invocation. Python 3.10+ and matplotlib are required for SVGs.
Plan paths are resolved relative to the plan file. All cohorts are validated
before any output is written. Original evidence files are copied unchanged.
"""
from __future__ import annotations
import argparse
import csv
import hashlib
import io
import json
import math
import re
import statistics
import sys
from pathlib import Path, PurePosixPath
from urllib.parse import urlsplit, unquote
import xml.etree.ElementTree as ET

PRODUCT = "43c182fe44fffebac7fc58a02e90d1da929a6b45"
FFFTP = "c0347d1d6cdeccc4a58d7b0600488a456bacb4d3"
HARNESS = "1de0e576747ac3cb4274bd4f6b82baaf51bd136b"
VERSION = "2.7.39"
BASE_MAIN = "a9eda2a8c6f6d3e1916c65beafc66ab9645c89c7"
REPO = "https://github.com/salessystem-inc/ftpdx-benchmark"
PRODUCT_REPO = "https://github.com/salessystem-inc/ftpdx"
CLIENTS = ("FTPDX", "FileZilla", "FFFTP", "WinSCP")
DIRECTIONS = ("upload", "download")
DELAYS = (30, 50, 100)
PORTS = [40121] + list(range(41000, 41064))
NETWORK = "TCP stream latency via half-close relay"
VERSIONS = {"WinSCP": "6.7.2", "FileZilla": "3.72.1"}
LABELS = {"FTPDX": "FTPDX v2.7.39", "FileZilla": "FileZilla 3.72.1",
          "FFFTP": "FFFTP (c0347d1)", "WinSCP": "WinSCP 6.7.2"}
SOURCE_FILES = {
    "ftpdx-source.txt": PRODUCT, "ffftp-source.txt": FFFTP,
    "harness-source.txt": HARNESS,
}
COPY_FILES = (
    "results.json", "summary.json", "manifest.json", "eligibility.json",
    "environment.json", "provenance.json", "cpu.json", "memory.json",
    "binaries.sha256.txt", "dotnet-info.txt", "ftpdx-build.log", "ffftp-build.log",
    "ffftp-compiler-mode.txt", "ffftp-submodules.txt",
    "ftpdx-source.txt", "ffftp-source.txt", "harness-source.txt",
    "harness-correction-source.txt", "harness-corrections.json", "harness-diff.patch",
    "harness-corrected-files/gui/windows_measure.py",
    "calibration-before.json", "calibration-after.json", "calibration-ftp.json",
    "calibration-stress.json", "calibration-ftp-server.log", "calibration-stress-server.log",
    "relay-config.json", "relay-ready.txt", "relay.log",
)
CSV_FIELDS = (
    "target_ms", "workflow_run_id", "workflow_sha", "artifact_id", "ftpdx_version",
    "ftpdx_commit", "run_id", "client", "direction", "phase", "status",
    "dataset_files", "dataset_bytes", "seconds_data_ready", "seconds_gui_complete",
    "terminal_state_validated", "terminal_marker", "ranking_eligible",
    "selection_validated", "selection_marker", "actions", "reason",
)
URL_RE = re.compile(r"https?://[^\s\"'<>]+", re.I)
PRIVATE_QUERY = re.compile(r"[?&](?:x-amz-signature|x-amz-credential|x-goog-signature|sig|signature|access_token|refresh_token|token|authorization)=[^&#\s]+", re.I)
CREDENTIAL = re.compile(r"\b(?:gh[pousr]_[A-Za-z0-9_]{25,}|github_pat_[A-Za-z0-9_]{25,}|Bearer\s+[A-Za-z0-9._~-]{30,})")
BT = chr(96)
HISTORY_ENTRY_FILES = ("docs/four-client-wan.md", "docs/competitor-comparison.md",
                       "results/README.md", "results/four-client-wan/README.md")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def text_bytes(data):
    return data.decode("utf-16") if data.startswith((b"\xff\xfe", b"\xfe\xff")) else data.decode("utf-8-sig")


def read(path):
    return json.loads(text_bytes(path.read_bytes()))


def json_bytes(value):
    return (json.dumps(value, ensure_ascii=False, indent=2) + "\n").encode("utf-8")


def finite(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value)


def close(a, b):
    return finite(a) and finite(b) and math.isclose(a, b, rel_tol=1e-10, abs_tol=1e-8)


def check_public_bytes(name, data):
    """Reject signed links/tool responses without printing their values."""
    s = text_bytes(data)
    require(not any(PRIVATE_QUERY.search(u) for u in URL_RE.findall(s)), name + ": signed/credential URL")
    require(CREDENTIAL.search(s) is None, name + ": credential-like content")
    if name.endswith(".json"):
        def walk(v):
            if isinstance(v, dict):
                require(not (isinstance(v.get("file_uri"), dict) and "download_url" in v["file_uri"]),
                        name + ": download-tool response")
                for k, x in v.items():
                    require(not (k.lower() in ("access_token", "refresh_token", "client_secret") and x and x not in ("***", "[redacted]")),
                            name + ": credential field")
                    walk(x)
            elif isinstance(v, list):
                for x in v:
                    walk(x)
        walk(json.loads(s))


def expected_manifest():
    result = []
    q, rem = divmod(18_000_000, 525)
    for i in range(525):
        n = q + (i < rem)
        if i % 2 == 0:
            line = f"synthetic benchmark record {i:06d}\n".encode()
            data = (line * ((n + len(line) - 1) // len(line)))[:n]
            ext = "txt"
        else:
            data = hashlib.shake_256(f"ftpdx-benchmark-v1:A:{i}:0".encode()).digest(n)
            ext = "bin"
        result.append({"path": f"dir-{i % 83:04d}/file-{i:06d}.{ext}", "bytes": n, "sha256": sha(data)})
    return sorted(result, key=lambda r: r["path"])


def validate_cohort(entry, plan_dir, expected):
    require(isinstance(entry, dict) and all(k in entry for k in
            ("target_ms", "evidence_dir", "verification_path", "artifact_metadata_path")), "Incomplete plan entry")
    target = entry["target_ms"]
    require(type(target) is int and target in DELAYS, "Only measured WAN GUI targets 30, 50, 100 are publishable")
    def path(key):
        p = Path(entry[key])
        return (p if p.is_absolute() else plan_dir / p).resolve()
    ev, vp, mp = path("evidence_dir"), path("verification_path"), path("artifact_metadata_path")
    require(ev.is_dir(), "Evidence directory is missing")
    v, meta, env = read(vp), read(mp), read(ev / "environment.json")
    require(v.get("qualification_passed") is True and v.get("ranking_eligible") is True,
            "Independent qualification failed")
    require(isinstance(v.get("checks"), list) and len(v["checks"]) >= 600
            and all(c.get("passed") is True for c in v["checks"]) and not v.get("failed_checks"),
            "Independent checks are missing/failed")
    require(v.get("profile") == f"wan{target}" and v.get("expected_product_sha") == PRODUCT
            and v.get("expected_harness_sha") == HARNESS, "Independent profile/source mismatch")
    if v.get("kind") == "independent_gui_benchmark_verification":
        require(target == 30, "Archived verifier applies only to original WAN30")
    else:
        require(v.get("kind") == "independent_wan_gui_benchmark_verification"
                and v.get("expected_added_latency_ms") == target
                and v.get("expected_product_version") == VERSION, "Expected delay/version mismatch")
    require(env.get("network_profile") == NETWORK and env.get("target_added_latency_ms") == target
            and close(env.get("poll_seconds"), .1), "Network/poll contract mismatch")
    run = str(env.get("run", ""))
    commit = env.get("commit", "")
    require(run.isdigit() and re.fullmatch("[0-9a-f]{40}", commit), "Invalid workflow identity")
    require(str(v.get("expected_workflow_run")) == run and v.get("expected_workflow_sha") == commit,
            "Verification/workflow mismatch")
    require(meta.get("workflow_run", {}).get("id") == int(run)
            and meta["workflow_run"].get("head_sha") == commit, "API artifact/workflow mismatch")
    a = v.get("artifact", {})
    require(a.get("api_digest_was_supplied") is True and re.fullmatch("[0-9a-f]{64}", str(a.get("sha256", "")))
            and meta.get("digest") == "sha256:" + a["sha256"]
            and meta.get("size_in_bytes") == a.get("bytes"), "API digest/size was not independently verified")
    for n, wanted in dict(SOURCE_FILES, **{"harness-correction-source.txt": commit}).items():
        require(text_bytes((ev / n).read_bytes()).strip() == wanted, "Source mismatch: " + n)
    summary, eligibility = read(ev / "summary.json"), read(ev / "eligibility.json")
    require(summary.get("eligible") is True and eligibility.get("eligible") is True, "Original qualification failed")
    require(summary.get("environment") == env, "Summary environment differs")
    require(read(ev / "manifest.json") == expected, "Dataset is not exact A: 525 files / 18,000,000 bytes")

    corrections = read(ev / "harness-corrections.json")
    require(corrections.get("kind") == "benchmark_harness_corrections_only"
            and corrections.get("product_commit_unchanged") == PRODUCT, "Wrong correction contract")
    overlay = [x for x in corrections.get("files", []) if x.get("profile") == "wan30"]
    require(len(overlay) == 1 and overlay[0].get("path") == "gui/windows_measure.py"
            and overlay[0].get("base_commit") == HARNESS, "Wrong corrected WAN file scope")
    overlay_bytes = (ev / "harness-corrected-files/gui/windows_measure.py").read_bytes()
    require(overlay[0]["corrected"].get("sha256") == sha(overlay_bytes)
            and overlay[0]["corrected"].get("bytes") == len(overlay_bytes), "Corrected harness hash mismatch")
    correction_proof = v.get("correction_provenance", {})
    require(correction_proof.get("recorded_manifest_sha256") == sha((ev / "harness-corrections.json").read_bytes())
            and correction_proof.get("product_commit_unchanged") == PRODUCT, "Correction proof differs")
    patch = text_bytes((ev / "harness-diff.patch").read_bytes())
    require(re.findall(r"^diff --git a/(.+) b/(.+)$", patch, re.M) ==
            [("gui/windows_measure.py", "gui/windows_measure.py")], "Unexpected harness diff")

    provenance = read(ev / "provenance.json")
    require(isinstance(provenance, list) and len(provenance) == 2
            and {r.get("client") for r in provenance} == set(VERSIONS), "Distribution evidence missing")
    for r in provenance:
        version = re.sub(r"\s*,\s*", ".", str(r.get("version", "")).strip())
        require(version in (VERSIONS[r["client"]], VERSIONS[r["client"]] + ".0")
                and r.get("signature") == "Valid"
                and re.fullmatch("[0-9a-fA-F]{64}", str(r.get("sha256", ""))), "Distribution provenance differs")
    expected_ids = {f"{'preflight' if n == 0 else 'score'}-{d}-{n}-{c}"
                    for c in CLIENTS for d in DIRECTIONS for n in range(6)}
    rows = read(ev / "results.json")
    require(isinstance(rows, list) and len(rows) == 48 and all(isinstance(r, dict) for r in rows),
            "Exactly 48 recorded attempts are required")
    require({r.get("run_id") for r in rows} == expected_ids, "Missing/duplicate planned attempts")
    trials = {r["run_id"]: r for r in v.get("trials", [])}
    require(set(trials) == expected_ids and len(v["trials"]) == 48, "Independent trial inventory differs")
    manifest_checks = []
    for r in rows:
        rid = r["run_id"]
        match = re.fullmatch(r"(preflight|score)-(upload|download)-([0-5])-(FTPDX|FileZilla|FFFTP|WinSCP)", rid)
        require(r["client"] == match[4] and r["direction"] == match[2]
                and r["phase"] == ("preflight" if match[1] == "preflight" else "scored"), "Trial identity mismatch")
        require(read(ev / rid / "result.json") == r, rid + ": raw/aggregate mismatch")
        require(r.get("status") == "verified_gui" and r.get("terminal_state_validated") is True
                and r.get("ranking_eligible") is (r["phase"] == "scored"), rid + ": failed/unfinished GUI trial")
        require(finite(r.get("seconds_data_ready")) and finite(r.get("seconds_gui_complete"))
                and 0 < r["seconds_data_ready"] <= r["seconds_gui_complete"], rid + ": invalid timing")
        proof = trials[rid]
        require(proof.get("verified") is True and all(proof.get(k) == r[k] for k in ("client", "direction", "phase", "status"))
                and all(close(proof.get(k), r[k]) for k in ("seconds_data_ready", "seconds_gui_complete")),
                rid + ": independent trial differs")
        actual_path = ev / rid / "actual-manifest.json"
        actual_bytes = actual_path.read_bytes()
        require(json.loads(text_bytes(actual_bytes)) == expected
                and proof.get("actual_manifest_file_sha256") == sha(actual_bytes), rid + ": manifest differs")
        marker = r.get("terminal_marker", "")
        require(isinstance(marker, str) and bool(marker), rid + ": terminal marker absent")
        if r["client"] == "FTPDX":
            word = "アップロード" if r["direction"] == "upload" else "ダウンロード"
            require(f"{word}完了: 成功 525 / スキップ 0 / 失敗 0" in marker, rid + ": FTPDX terminal differs")
        elif r["client"] == "FileZilla":
            require(marker == "Queue: empty" and r.get("selection_validated") is True
                    and r.get("selection_marker") == "Selected 83 directories.", rid + ": FileZilla selection/terminal differs")
        elif r["client"] == "WinSCP":
            require(marker == "Commander foreground idle: both Refresh buttons enabled; no transfer dialog",
                    rid + ": WinSCP terminal differs")
        elif r["client"] == "FFFTP":
            require(marker.strip() in ("Files in queue: 0", "転送待ちファイル: 0個"), rid + ": FFFTP terminal differs")
        server = ev / rid / "server.log"
        require(server.is_file() and server.stat().st_size > 0, rid + ": missing server log")
        manifest_checks.append({"run_id": rid, "client": r["client"], "direction": r["direction"], "phase": r["phase"],
                                "files": 525, "bytes": 18_000_000, "matches_expected": True,
                                "source_manifest_path": f"{rid}/actual-manifest.json", "manifest_sha256": sha(actual_bytes),
                                "server_log_sha256": sha(server.read_bytes())})
    require({p.parent.name for p in ev.glob("*/result.json")} == expected_ids, "Unaggregated trial evidence exists")

    groups = []
    for client in CLIENTS:
        for direction in DIRECTIONS:
            selected = [r for r in rows if (r["client"], r["direction"], r["phase"]) == (client, direction, "scored")]
            require(len(selected) == 5, "Each group requires exactly five scored trials")
            times = [r["seconds_gui_complete"] for r in selected]
            g = {"client": client, "direction": direction, "attempts": 5, "verified": 5,
                 "median_seconds": statistics.median(times), "min_seconds": min(times), "max_seconds": max(times)}
            for collection in (summary.get("summary", []), v.get("group_summary", [])):
                found = [x for x in collection if (x.get("client"), x.get("direction")) == (client, direction)]
                require(len(found) == 1 and found[0].get("attempts") == found[0].get("verified") == 5
                        and all(close(found[0].get(k), g[k]) for k in ("median_seconds", "min_seconds", "max_seconds")),
                        "Summary differs from all five raw trials")
            groups.append(g)

    calibration = []
    tolerance = max(3, target * .2)
    upstream, downstream = target // 2, target - target // 2
    for stage in ("before", "after"):
        rec = read(ev / f"calibration-{stage}.json")
        require(rec.get("qualified") is True and rec.get("stage") == stage
                and rec.get("target_added_stream_latency_ms") == target
                and rec.get("upstream_ms") == upstream and rec.get("downstream_ms") == downstream,
                "Calibration target/qualification mismatch")
        ports = rec.get("ports", [])
        require(len(ports) == 65 and sorted(r.get("port") for r in ports) == PORTS, "Calibration ports differ")
        deltas = []
        for r in ports:
            direct, proxied = r.get("direct_samples_ms"), r.get("proxied_samples_ms")
            require(isinstance(direct, list) and isinstance(proxied, list) and len(direct) == len(proxied) == 5
                    and all(finite(x) and x >= 0 for x in direct + proxied), "Calibration samples differ")
            d, p = statistics.median(direct), statistics.median(proxied)
            delta = p - d
            require(close(d, r.get("direct_median_ms")) and close(p, r.get("proxied_median_ms"))
                    and close(delta, r.get("added_ms")) and abs(delta - target) <= tolerance
                    and r.get("qualified") is True, "Calibration tolerance failed")
            deltas.append(delta)
        calibration.append({"stage": stage, "ports": 65, "median_ms": statistics.median(deltas),
                            "min_ms": min(deltas), "max_ms": max(deltas), "tolerance_ms": tolerance})
    relay = read(ev / "relay-config.json")
    require(relay.get("profile") == NETWORK and relay.get("target") == target and relay.get("ports") == PORTS
            and relay.get("upstream_ms") == upstream and relay.get("downstream_ms") == downstream, "Relay differs")
    for n in ("calibration-ftp.json", "calibration-stress.json"):
        rec = read(ev / n)
        require(rec.get("target") == target and rec.get("qualified") is True, "FTP/stress calibration differs")
    smoke = read(ev / "calibration-ftp.json")
    passive = smoke.get("passive_ports_observed", [])
    require(smoke.get("bytes") == 4096 and isinstance(passive, list)
            and len(passive) >= 3 and set(passive) <= set(PORTS[1:]), "FTP smoke bytes/ports differ")
    stress = read(ev / "calibration-stress.json")
    stress_rows = stress.get("records", [])
    require(stress.get("sessions") == 2 and stress.get("files") == 80
            and isinstance(stress_rows, list) and len(stress_rows) == 80, "Stress count/session mismatch")
    stress_expected = {}
    for worker in range(2):
        for number in range(40):
            name = f"worker-{worker}-{number}.bin"
            size = 34286 if number % 2 else 34285
            stress_expected[name] = (size, sha(hashlib.shake_256(name.encode()).digest(size)))
    require(all(isinstance(r, dict) for r in stress_rows)
            and {r.get("file") for r in stress_rows} == set(stress_expected), "Stress file set differs")
    for r in stress_rows:
        require((r.get("bytes"), r.get("sha256")) == stress_expected[r["file"]]
                and r.get("port") in PORTS[1:], "Stress bytes/hash/port mismatch")
    require(v.get("calibration", {}).get("target_ms") == target, "Independent calibration target differs")
    for a1, a2 in zip(calibration, v["calibration"].get("port_sweeps", [])):
        require(a1["stage"] == a2.get("stage") and close(a1["median_ms"], a2.get("recomputed_added_delay_median_ms")),
                "Independent calibration values differ")
    require(len(v["calibration"].get("port_sweeps", [])) == 2, "Missing calibration sweeps")
    copies = {}
    for n in COPY_FILES:
        p = ev / n
        require(p.is_file() and not p.is_symlink(), "Missing evidence file: " + n)
        data = p.read_bytes()
        require(0 < len(data) < 5_000_000, "Unexpected evidence file size: " + n)
        check_public_bytes(n, data)
        copies[n] = data
    for name, p in (("independent-verification.json", vp), ("artifact-metadata.json", mp)):
        data = p.read_bytes()
        check_public_bytes(name, data)
        copies[name] = data
    # Full per-trial manifests remain reviewable without the large screenshot
    # archive. The 48 paths usually share identical bytes; Git may deduplicate.
    for record in manifest_checks:
        name = record["source_manifest_path"]
        copies[name] = (ev / name).read_bytes()
    return {"target": target, "run": run, "commit": commit, "artifact_id": meta["id"],
            "artifact_name": meta["name"], "artifact_sha256": a["sha256"], "metadata": meta,
            "directory": f"results/v2739/wan{target}-{run}-1", "rows": rows, "groups": groups,
            "calibration": calibration, "copies": copies, "manifest_checks": manifest_checks,
            "verification_sha256": sha(vp.read_bytes()), "environment": env}


def summary_row(c, client, direction):
    return next(g for g in c["groups"] if g["client"] == client and g["direction"] == direction)


def cell(g, unit="s"):
    return f'{g["median_seconds"]:.3f} [{g["min_seconds"]:.3f}–{g["max_seconds"]:.3f}] {unit}'


def result_table(c):
    lines = ["| Client | Upload median [min–max], seconds | Download median [min–max], seconds |",
             "| --- | ---: | ---: |"]
    for client in CLIENTS:
        lines.append(f'| {LABELS[client]} | {cell(summary_row(c, client, "upload"), "")} | {cell(summary_row(c, client, "download"), "")} |')
    return "\n".join(lines)


def csv_bytes(c, scored_only):
    out = io.StringIO(newline="")
    writer = csv.DictWriter(out, fieldnames=CSV_FIELDS)
    writer.writeheader()
    for r in c["rows"]:
        if scored_only and r["phase"] != "scored":
            continue
        record = {k: r.get(k, "") for k in CSV_FIELDS}
        record.update(target_ms=c["target"], workflow_run_id=c["run"], workflow_sha=c["commit"],
                      artifact_id=c["artifact_id"], ftpdx_version=VERSION, ftpdx_commit=PRODUCT,
                      dataset_files=525, dataset_bytes=18_000_000)
        record["actions"] = json.dumps(r.get("actions", []), ensure_ascii=False)
        writer.writerow(record)
    return b"\xef\xbb\xbf" + out.getvalue().encode("utf-8")


def svg_chart(cohorts, direction, combined=False):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.ticker import MaxNLocator
    matplotlib.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10,
                               "svg.fonttype": "none", "svg.hashsalt": "ftpdx-v2739-latency"})
    colors = ["#0875b8", "#62758b", "#7d8fa1", "#9aa9b9"]
    if not combined:
        c = cohorts[0]
        groups = [summary_row(c, x, direction) for x in CLIENTS]
        med = [g["median_seconds"] for g in groups]
        lo = [g["median_seconds"] - g["min_seconds"] for g in groups]
        hi = [g["max_seconds"] - g["median_seconds"] for g in groups]
        fig, ax = plt.subplots(figsize=(11.8, 5.4))
        ax.barh(range(4), med, xerr=[lo, hi], color=colors, height=.56,
                error_kw={"ecolor": "#182939", "elinewidth": 1.6, "capsize": 5})
        ax.set_yticks(range(4), [LABELS[x] for x in CLIENTS])
        ax.invert_yaxis()
        maximum = max(g["max_seconds"] for g in groups)
        ax.set_xlim(0, maximum * 1.39)
        for i, g in enumerate(groups):
            ax.text(g["max_seconds"] + maximum * .025, i,
                    f'{g["median_seconds"]:.3f} s\n[{g["min_seconds"]:.3f}–{g["max_seconds"]:.3f}]',
                    va="center", fontsize=10, color="#172a3a")
        before, after = c["calibration"]
        title = f'{direction.title()} · FTPDX v{VERSION} · target {c["target"]} ms'
        subtitle = f'Added TCP stream latency · calibrated {before["median_ms"]:.2f} / {after["median_ms"]:.2f} ms (before / after)'
        ax.set_xlabel("GUI completion time (seconds) · lower is faster", labelpad=12)
        ax.xaxis.set_major_locator(MaxNLocator(nbins=6))
        ax.grid(axis="x", alpha=.17)
        fig.subplots_adjust(left=.21, right=.97, top=.73, bottom=.23)
    else:
        fig, ax = plt.subplots(figsize=(12.2, 5.8))
        width = .18
        maximum = 0
        for i, client in enumerate(CLIENTS):
            groups = [summary_row(c, client, direction) for c in cohorts]
            med = [g["median_seconds"] for g in groups]
            lo = [g["median_seconds"] - g["min_seconds"] for g in groups]
            hi = [g["max_seconds"] - g["median_seconds"] for g in groups]
            xs = [j + (i - 1.5) * width for j in range(len(cohorts))]
            ax.bar(xs, med, width=width, yerr=[lo, hi], label=LABELS[client], color=colors[i],
                   error_kw={"ecolor": "#182939", "elinewidth": 1.1, "capsize": 3})
            maximum = max(maximum, max(g["max_seconds"] for g in groups))
        ax.set_xticks(range(len(cohorts)), [f'{c["target"]} ms' for c in cohorts])
        ax.set_ylim(0, maximum * 1.18)
        ax.set_ylabel("GUI completion time (seconds) · lower is faster")
        ax.set_xlabel("Target added TCP stream delay · separate Windows runner per cohort", labelpad=10)
        ax.grid(axis="y", alpha=.17)
        ax.legend(loc="upper left", frameon=False, ncol=2, fontsize=9)
        title = f'{direction.title()} · FTPDX v{VERSION} · measured latency cohorts'
        subtitle = "Actual GUI measurements only · bars: median · whiskers: observed minimum–maximum"
        fig.subplots_adjust(left=.09, right=.98, top=.73, bottom=.24)
    ax.set_axisbelow(True)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    ax.spines["left"].set_color("#c3ccd4")
    ax.spines["bottom"].set_color("#c3ccd4")
    fig.patch.set_facecolor("white")
    fig.text(.04, .94, title, fontsize=18, weight="bold", color="#102d43", va="top")
    fig.text(.04, .87, subtitle, fontsize=10.5, color="#425669", va="top")
    footer = ("525 files · 18,000,000 bytes · 5 scored runs/client/direction · plain FTP, binary mode\n"
              "Bars: median; whiskers: min–max. Fresh profiles; FTPDX Auto-Turbo ON, backup OFF.\n"
              "Modelled stream delay, not measurements of user Internet connections. GUI polling adds observation overhead.")
    fig.text(.04, .035, footer, fontsize=8.5, color="#516476", va="bottom", linespacing=1.5)
    buf = io.BytesIO()
    fig.savefig(buf, format="svg", metadata={"Date": None, "Title": title,
                "Description": subtitle + ". " + footer, "Creator": "publish_v2739_latency.py / matplotlib"})
    plt.close(fig)
    data = buf.getvalue()
    node = ET.fromstring(data)
    require(node.tag.endswith("svg"), "Generated SVG is invalid")
    return data


def cohort_readme(c):
    t, run = c["target"], c["run"]
    b, a = c["calibration"]
    return f"""# FTPDX v{VERSION} — target {t} ms GUI comparison

[All v2.7.39 latency cohorts](../README.md) · [Actions run]({REPO}/actions/runs/{run}) · [Original artifact]({REPO}/actions/runs/{run}/artifacts/{c["artifact_id"]})

**追加TCPストリーム遅延の目標{t}ms。実GUIの正式40試行と事前確認8試行が成立しました。**
この遅延はネットワーク遅延を想定したモデルであり、実ユーザー回線の分布やパケットRTTを測定した値ではありません。

## Measured result

Median of five scored GUI-completion times per client and direction; brackets show the full observed minimum–maximum, not a confidence interval. Every scored attempt is retained.

{result_table(c)}

![FTPDX v{VERSION} upload comparison, target {t} ms](upload.svg)

![FTPDX v{VERSION} download comparison, target {t} ms](download.svg)

## Conditions / 条件

- Actual Windows desktop GUI clients in the same runner within this cohort; each latency cohort uses a separate runner.
- 525 deterministic files / 18,000,000 bytes (18 MB decimal), 83 nonempty directories, new destination and fresh profiles for every trial.
- Isolated plain FTP, passive mode, binary transfers. **FTPDX settings: Auto-Turbo ON, pre-upload backup OFF.** This compares product-specific GUI settings; clients are not forced to a common worker count or identical safety processing.
- FTPDX v{VERSION} and FFFTP are source-built from fixed commits. WinSCP 6.7.2 and FileZilla 3.72.1 are fixed signed-distribution installs, not independent source builds.
- The clock starts before the native transfer action and stops after data-ready and product-specific GUI terminal confirmation. Destination SHA-256 checks happen after the timed interval. GUI/automation polling is 0.1 s; observation work and UI confirmation are included. The data-ready timestamp is disclosed but is not substituted for GUI completion.
- Each client/direction has one preflight plus five scored trials: 48 total attempts, 40 scored. Full expected/actual path, size and SHA-256 manifests matched on all 48 attempts.
- Fresh profiles and a synthetic small-file workload do not establish real-network throughput, all-server reliability, overwrite/backup performance, FTPS/SFTP behavior, or resolution of long-running UI logging faults.

## Calibration / 校正

The target delay is split into {t // 2} ms upstream and {t - t // 2} ms downstream by the TCP stream relay. Each of 65 ports has five direct and five proxied application echo observations before and after the cohort. Added delay for a port is the difference between the two response medians.

| Stage | Median added delay across ports | Minimum–maximum across ports | Acceptance tolerance per port |
| --- | ---: | ---: | ---: |
| Before | {b["median_ms"]:.4f} ms | {b["min_ms"]:.4f}–{b["max_ms"]:.4f} ms | ±{b["tolerance_ms"]:.1f} ms |
| After | {a["median_ms"]:.4f} ms | {a["min_ms"]:.4f}–{a["max_ms"]:.4f} ms | ±{a["tolerance_ms"]:.1f} ms |

This is calibrated added stream latency, not packet RTT or a sample of real user connections. Data-channel calibration, FTP smoke checks and the two-session/80-file stress check passed. No interpolation or earlier-version numbers enter this cohort.

## Evidence / 証跡

- [All 48 raw attempts](results.json), [all 48 attempts as CSV](all-attempts.csv), [40 scored attempts as CSV](scored.csv), [raw summary](summary.json), [original eligibility](eligibility.json)
- [Expected 525-file manifest](manifest.json), [48 full per-trial manifest paths, SHA-256 and log summaries](individual-manifests.json)
- [Independent verification](independent-verification.json), [API artifact metadata](artifact-metadata.json), [publication validation](publication.json), [published-file SHA-256 list](SHA256SUMS.txt)
- [Before calibration](calibration-before.json), [after calibration](calibration-after.json), [FTP smoke](calibration-ftp.json), [stress check](calibration-stress.json), [relay configuration](relay-config.json), [relay log](relay.log)
- [Environment](environment.json), [CPU](cpu.json), [memory](memory.json), [installed distributions](provenance.json), [source-built executable hashes](binaries.sha256.txt)
- [Product source](ftpdx-source.txt), [FFFTP source](ffftp-source.txt), [harness source](harness-source.txt), [correction workflow source](harness-correction-source.txt)
- [Harness correction manifest](harness-corrections.json), [exact diff](harness-diff.patch), [corrected GUI helper](harness-corrected-files/gui/windows_measure.py)

The API archive URL is a stable unsigned endpoint. Signed download URLs and downloaded tool responses are excluded. All 48 full destination manifests are copied under their original trial paths here. Screenshots and complete per-trial server logs remain in the [original Actions artifact]({REPO}/actions/runs/{run}/artifacts/{c["artifact_id"]}); log hashes are disclosed here. GitHub artifact retention applies.

Product commit: [{PRODUCT}]({PRODUCT_REPO}/commit/{PRODUCT}). Workflow commit: [{c["commit"]}]({REPO}/commit/{c["commit"]}). Original artifact SHA-256: {BT}{c["artifact_sha256"]}{BT}.

The harness-only confirmation-dialog correction leaves the product commit unchanged. The archived manifest's historical {BT}wan30{BT} key identifies the corrected helper bytes; the requested {t} ms target is verified separately. [Original setup attempt]({REPO}/actions/runs/52690967097) and [corrected 30 ms attempt]({REPO}/actions/runs/52693087299) remain visible. Failed setup is not interpreted as product transfer speed. CI-recorded executable signatures/hashes are provenance; the public evidence subset is not an independent signature verification.

## Interpretation / 解釈

The reported ranking applies to this workload, these client settings and this cohort. Different-latency cohorts use different runners, so their differences are not an isolated causal estimate of latency. All five scored observations, including the slower observations, are disclosed. No CLI/core-engine values, direct-loopback values or older product versions are mixed into these GUI graphs.
"""


def index_table(cohorts, prefix, ja=False):
    unit = "秒" if ja else "s"
    lines = ["| " + ("目標追加遅延" if ja else "Target added delay") +
             " | FTPDX upload / download | FileZilla upload / download | FFFTP upload / download | WinSCP upload / download |",
             "| --- | ---: | ---: | ---: | ---: |"]
    for c in cohorts:
        link = prefix + PurePosixPath(c["directory"]).name + "/README.md"
        vals = [f'{summary_row(c, x, "upload")["median_seconds"]:.3f} / {summary_row(c, x, "download")["median_seconds"]:.3f} {unit}' for x in CLIENTS]
        lines.append(f'| [{c["target"]} ms]({link}) | ' + " | ".join(vals) + " |")
    return "\n".join(lines)


def root_readme(cohorts, ja=False):
    links = "\n".join(
        f'### {c["target"]} ms\n\n![FTPDX v{VERSION} upload, target {c["target"]} ms]({c["directory"]}/upload.svg)\n\n'
        f'![FTPDX v{VERSION} download, target {c["target"]} ms]({c["directory"]}/download.svg)\n\n'
        f'[{"全試行・校正・来歴" if ja else "All trials, calibration and provenance"}]({c["directory"]}/README.md)\n'
        for c in cohorts)
    prefix = "results/v2739/"
    combo = ""
    if len(cohorts) > 1:
        combo = f'\n![FTPDX v{VERSION} measured upload cohorts]({prefix}upload.svg)\n\n![FTPDX v{VERSION} measured download cohorts]({prefix}download.svg)\n'
    if ja:
        return f"""# FTPDX Benchmark

[English](README.md)

FTPDX開発元の依頼によりAI支援で設計・実施した公開比較検証です。第三者機関の認証やOpenAIによる推奨ではありません。

## 最新結果 — FTPDX v{VERSION}

実GUIによる、**30ms以上の追加TCPストリーム遅延**を対象とした測定結果です。ネットワーク遅延を想定したモデルであり、実ユーザー回線の分布・実回線速度・パケットRTTを測定したものではありません。以下には、この版の実測・校正・全試行検証を完了した条件だけを掲載しています。

同一条件内は同じWindows Runner、525ファイル・18,000,000 bytes（18MB）・83フォルダ、各製品/方向5回。数値はGUI完了までの秒数の中央値、小さいほど短時間です。各グラフのひげは全5回の最小–最大であり、信頼区間ではありません。

{index_table(cohorts, prefix, True)}
{combo}
{links}
## 条件と読み方

平文FTP・受動モード・バイナリ転送、新規転送先・新規プロファイル。FTPDXはAuto-Turbo ON・事前バックアップOFFです。FTPDX/FFFTPは固定ソースからビルド、WinSCP 6.7.2/FileZilla 3.72.1は固定配布版を使用します。比較製品の実際の設定も含む完成品GUI比較で、並列数を同一値へ揃えたエンジン比較ではありません。

目標30msの校正値は約32msです。各条件の前後校正値は詳細ページと画像内に表示しています。遅延条件ごとにRunnerが異なります。GUI/自動操作の観測負荷と0.1秒ポーリングを含み、時刻を補正して順位を作り直していません。全48試行（事前8・正式40）の記録、SHA-256・GUI終端・FileZilla選択・校正の確認結果、原本Actionsへのリンクを条件別ページで公開しています。

順位や倍率はこのデータ・設定・方向の範囲です。FTPS/SFTP、上書き・バックアップ、大容量転送、実機の長時間ログ停止や外部サーバーの失敗解消まで証明する測定ではありません。

## 証跡・再生成

- [v{VERSION}全採用条件と証跡](results/v2739/README.md)
- [固定製品コミット]({PRODUCT_REPO}/commit/{PRODUCT}) · [GitHub Actions]({REPO}/actions)
- [独立した公開生成処理](tools/publish_v2739_latency.py) — 明示planの合格済みGUI cohortだけから再計算します。Python 3.10+、matplotlibを使用します。
- [証跡の再検証手順と検証スクリプト](tools/v2739/README.md) — Python標準ライブラリで原本を読み直せます。

## 過去の測定

[更新前README原本（日）]({REPO}/blob/{BASE_MAIN}/README.ja.md) · [更新前README原本（英）]({REPO}/blob/{BASE_MAIN}/README.md) · [保存snapshot（日）](README.ja.pre-v2739.md) · [保存snapshot（英）](README.pre-v2739.md)

[旧版v2.4.10]({REPO}/tree/{BASE_MAIN}/results/v2410) · [旧版WAN履歴]({REPO}/tree/{BASE_MAIN}/results/four-client-wan) · [過去の全結果]({REPO}/tree/{BASE_MAIN}/results)

旧版、direct/0ms、core-engine診断は履歴・技術資料として保存し、上の最新GUIグラフには混ぜていません。不利な結果や自動操作不成立の原本も保持します。
"""
    return f"""# FTPDX Benchmark

[日本語](README.ja.md)

A public comparison project commissioned by the FTPDX developer and designed/executed with AI assistance. It is not an independent certification or an endorsement by OpenAI.

## Latest measured results — FTPDX v{VERSION}

Actual desktop GUI comparisons with **target added TCP stream delays of at least 30 ms**. This is a model of network latency, not a measurement of real user connection distributions, Internet performance or packet RTT. Only completed, calibrated and fully qualified cohorts for this product version appear below.

Within each cohort: one Windows runner, 525 files / 18,000,000 bytes (18 MB decimal), 83 directories, five scored trials per client/direction. Values are median seconds to GUI completion; lower is faster. Chart whiskers show all five observations' minimum–maximum, not confidence intervals.

{index_table(cohorts, prefix)}
{combo}
{links}
## Conditions and interpretation

Plain FTP, passive/binary transfer, fresh profiles and a new destination per trial. FTPDX uses Auto-Turbo ON and pre-upload backup OFF. FTPDX/FFFTP are built from pinned source; WinSCP 6.7.2/FileZilla 3.72.1 use fixed distributions. This compares complete GUI products with their measured settings, not engines forced to a common worker count.

The target 30 ms cohort calibrated to approximately 32 ms; exact before/after calibration appears in each chart and cohort report. Different latency cohorts use different runners. GUI/automation observation overhead and 0.1-second polling are included without subtracting estimated overhead. All 48 attempts (8 preflight + 40 scored), manifest/GUI/selection/calibration gates and original Actions links are disclosed.

Rankings and ratios apply to these measured settings, directions and workload. They do not establish FTPS/SFTP, overwrite/backup, large-file or all-server performance, nor resolution of device-specific transfer failures or long-running UI log stalls.

## Evidence and regeneration

- [All accepted v{VERSION} cohorts and evidence](results/v2739/README.md)
- [Pinned product commit]({PRODUCT_REPO}/commit/{PRODUCT}) · [GitHub Actions]({REPO}/actions)
- [Independent publication generator](tools/publish_v2739_latency.py) — recomputes only explicitly listed qualified GUI cohorts. Python 3.10+ and matplotlib.
- [Evidence revalidation guide and scripts](tools/v2739/README.md) — recheck the original evidence with Python's standard library.

## Historical measurements

[Original pre-update English README]({REPO}/blob/{BASE_MAIN}/README.md) · [Original Japanese README]({REPO}/blob/{BASE_MAIN}/README.ja.md) · [English snapshot](README.pre-v2739.md) · [Japanese snapshot](README.ja.pre-v2739.md)

[Earlier v2.4.10]({REPO}/tree/{BASE_MAIN}/results/v2410) · [Earlier WAN cohorts]({REPO}/tree/{BASE_MAIN}/results/four-client-wan) · [All historical results]({REPO}/tree/{BASE_MAIN}/results)

Earlier versions, direct/0 ms and core-engine diagnostics remain historical evidence and do not enter the latest GUI graphs. Unfavorable results and unsuccessful setup attempts remain preserved.
"""


def version_readme(cohorts):
    sections = "\n".join(
        f'- [{c["target"]} ms: all trials, graphs and calibration]({PurePosixPath(c["directory"]).name}/README.md) · '
        f'[Actions]({REPO}/actions/runs/{c["run"]}) · artifact {c["artifact_id"]}' for c in cohorts)
    charts = ""
    if len(cohorts) > 1:
        charts = f'\n![FTPDX v{VERSION} upload, measured cohorts](upload.svg)\n\n![FTPDX v{VERSION} download, measured cohorts](download.svg)\n'
    return f"""# FTPDX v{VERSION} — measured WAN GUI cohorts

[English overview](../../README.md) · [日本語](../../README.ja.md)

Only qualified actual-GUI measurements with targets of at least 30 ms appear here. Target delay is an added TCP stream model, not actual user connection measurements or packet RTT. All times are GUI-completion medians of five scored trials; cohort reports show the full min–max ranges and all 48 attempts.

{index_table(cohorts, "")}
{charts}
## Cohort evidence

{sections}

The deterministic workload is 525 files, 18,000,000 bytes and 83 nonempty directories. Each cohort has its own Windows runner and retains its own calibration and provenance. Plain FTP, binary transfers, fresh profiles/new destinations; FTPDX Auto-Turbo ON and backup OFF. GUI polling/observation overhead is included. Earlier versions, unmeasured targets and engine diagnostics are excluded.

## Provenance and reproduction

[Publication manifest](PUBLICATION_MANIFEST.json) lists every generated/copied file and SHA-256. [Source generator](../../tools/publish_v2739_latency.py) validates the complete explicit plan before writing. Invoke it with {BT}--plan <local plan.json> --repo-root <checkout>{BT}; a plan is an array of objects with {BT}target_ms{BT}, {BT}evidence_dir{BT}, {BT}verification_path{BT}, {BT}artifact_metadata_path{BT}. Paths are relative to the plan file. {BT}--check-only{BT} validates without generating files. It needs Python 3.10+ and matplotlib and does not contact GitHub or rerun transfers.

[Offline evidence revalidation guide and pinned scripts](../../tools/v2739/README.md) are included for checking the original artifact with Python's standard library.

The full original artifact is linked per cohort. The subset here copies raw tables/calibration/provenance, expected and all 48 individual destination manifests, independent verification, API metadata, corrected helper and diff. Per-trial log hashes refer back to the original artifact. No screenshots, large artifact ZIPs or signed download URLs are duplicated.

[Original historical README]({REPO}/blob/{BASE_MAIN}/README.md) · [Historical result tree]({REPO}/tree/{BASE_MAIN}/results)
"""


def generate(cohorts, repo, script_path):
    pending, evidence_paths = {}, set()
    for c in cohorts:
        directory = c["directory"]
        for n, data in c["copies"].items():
            path = directory + "/" + n
            pending[path] = data
            evidence_paths.add(path)
        pending[directory + "/individual-manifests.json"] = json_bytes({
            "expected_manifest_sha256": sha(c["copies"]["manifest.json"]),
            "records": c["manifest_checks"], "all_48_equal_expected_manifest": True,
            "note": "Full individual manifests are copied here at the listed trial paths; full server logs remain in the linked original Actions artifact."})
        pending[directory + "/scored.csv"] = csv_bytes(c, True)
        pending[directory + "/all-attempts.csv"] = csv_bytes(c, False)
        pending[directory + "/upload.svg"] = svg_chart([c], "upload")
        pending[directory + "/download.svg"] = svg_chart([c], "download")
        pending[directory + "/README.md"] = cohort_readme(c).encode()
        pending[directory + "/publication.json"] = json_bytes({
            "schema": 1, "qualified": True, "product_version": VERSION, "product_commit": PRODUCT,
            "target_added_stream_latency_ms": c["target"], "workflow_run_id": c["run"],
            "workflow_sha": c["commit"], "artifact_id": c["artifact_id"],
            "artifact_name": c["artifact_name"], "artifact_sha256": c["artifact_sha256"],
            "independent_verification_sha256": c["verification_sha256"],
            "all_attempts": 48, "preflights": 8, "scored": 40, "groups": c["groups"],
            "calibration": c["calibration"], "scope": "Recorded actual-GUI evidence; no transfer rerun",
            "original_actions": f'{REPO}/actions/runs/{c["run"]}',
            "original_artifact": f'{REPO}/actions/runs/{c["run"]}/artifacts/{c["artifact_id"]}'})
        sums = "\n".join(f"{sha(data)}  {PurePosixPath(n).relative_to(directory)}"
                         for n, data in sorted(pending.items()) if n.startswith(directory + "/")) + "\n"
        pending[directory + "/SHA256SUMS.txt"] = sums.encode()
    for language in ("", ".ja"):
        name, snapshot = f"README{language}.md", f"README{language}.pre-v2739.md"
        existing = repo / snapshot
        if existing.exists():
            pending[snapshot] = existing.read_bytes()
        else:
            require((repo / name).is_file(), "Original root README must exist before first generation")
            pending[snapshot] = (repo / name).read_bytes()
        pending[name] = root_readme(cohorts, ja=bool(language)).encode()
    pending["results/v2739/README.md"] = version_readme(cohorts).encode()
    for name in HISTORY_ENTRY_FILES:
        original = (repo / name).read_bytes()
        original = re.sub(rb"\A<!-- v2739-history-entry:start -->.*?<!-- v2739-history-entry:end -->\r?\n\r?\n",
                          b"", original, count=1, flags=re.S)
        prefix = "../" * len(PurePosixPath(name).parent.parts)
        notice = f"""<!-- v2739-history-entry:start -->
# Latest results / 最新結果 — FTPDX v{VERSION}

[Qualified v{VERSION} WAN GUI results / 最新の検証済み結果]({prefix}results/v2739/README.md) · [English overview]({prefix}README.md) · [日本語]({prefix}README.ja.md)

**The material below is older measurement and technical history.** References to “latest”, “qualified” or “unqualified” describe those historical releases and dates, not the current v{VERSION} publication. [Original document at the preserved historical commit]({REPO}/blob/{BASE_MAIN}/{name}).

**以下は旧版の測定履歴・技術履歴です。** 本文中の「最新」「成立」「未成立」等は過去時点の記録であり、現在のv{VERSION}の公開状況を示すものではありません。旧数値・原本リンクは履歴として保持しています。

---
<!-- v2739-history-entry:end -->

"""
        pending[name] = notice.encode("utf-8") + original
    if len(cohorts) > 1:
        for direction in DIRECTIONS:
            pending[f"results/v2739/{direction}.svg"] = svg_chart(cohorts, direction, combined=True)
    # Immutable historical README links are anchored at the original commit.
    # The snapshots remain at repository root, preserving their relative paths.
    for n, data in pending.items():
        check_public_bytes(n, data)
        if n in evidence_paths and (repo / n).exists():
            require((repo / n).read_bytes() == data, "Refusing to replace original copied evidence: " + n)
    script_rel = "tools/publish_v2739_latency.py"
    manifest_items = dict(pending)
    manifest_items[script_rel] = script_path.read_bytes()
    require((repo / "tools/v2739/README.md").is_file(), "Public revalidation guide is missing")
    for support in sorted((repo / "tools/v2739").rglob("*")):
        if (support.is_file() and not support.is_symlink() and "__pycache__" not in support.parts
                and support.suffix in (".py", ".json", ".md")):
            name = support.relative_to(repo).as_posix()
            data = support.read_bytes()
            check_public_bytes(name, data)
            manifest_items[name] = data
    manifest = {
        "schema": 1, "product_version": VERSION, "product_commit": PRODUCT,
        "accepted_targets_ms": [c["target"] for c in cohorts], "all_attempts": len(cohorts) * 48,
        "scored_attempts": len(cohorts) * 40, "history_base_commit": BASE_MAIN,
        "cohorts": [{k: c[k] for k in ("target", "run", "commit", "artifact_id", "artifact_sha256", "directory")} for c in cohorts],
        "files": [{"path": n, "bytes": len(data), "sha256": sha(data)} for n, data in sorted(manifest_items.items())],
        "excluded_self": "results/v2739/PUBLICATION_MANIFEST.json",
        "history_entry_only_updates": list(HISTORY_ENTRY_FILES),
        "note": "Older numeric/evidence bodies are retained; four historical indexes/docs receive only a latest-entry notice. Snapshot README files retain original bytes. No signed download URLs or artifact ZIPs."}
    pending["results/v2739/PUBLICATION_MANIFEST.json"] = json_bytes(manifest)
    check_links(pending, repo)
    return pending, manifest


def check_links(pending, repo):
    errors = []
    for n, data in pending.items():
        if not n.endswith(".md") or ".pre-v2739.md" in n:
            continue
        s = text_bytes(data)
        if n in HISTORY_ENTRY_FILES:
            # Historical bodies are unchanged from the pinned source. Check
            # newly introduced links without needing the full old checkout.
            s = s.split("<!-- v2739-history-entry:end -->", 1)[0]
        for href in re.findall(r"!?\[[^\]]*\]\(([^)\s]+)\)", s):
            parsed = urlsplit(href)
            if parsed.scheme or href.startswith("#"):
                continue
            dest = (PurePosixPath(n).parent / unquote(parsed.path))
            # Canonicalize relative links without touching outside filesystem.
            stack = []
            for part in dest.parts:
                if part == "..":
                    if not stack:
                        errors.append(n + ": link escapes repository")
                        break
                    stack.pop()
                elif part != ".":
                    stack.append(part)
            relative = "/".join(stack)
            if relative not in pending and not (repo / relative).is_file():
                errors.append(n + ": missing local link " + href)
    require(not errors, "; ".join(errors))


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--plan", type=Path, required=True)
    ap.add_argument("--repo-root", type=Path, required=True)
    ap.add_argument("--check-only", action="store_true")
    args = ap.parse_args()
    try:
        plan_path, repo = args.plan.resolve(), args.repo_root.resolve()
        plan = read(plan_path)
        require(isinstance(plan, list) and 1 <= len(plan) <= 3, "Plan must list one to three measured cohorts")
        expected = expected_manifest()
        cohorts = [validate_cohort(entry, plan_path.parent, expected) for entry in plan]
        require(len({c["target"] for c in cohorts}) == len(cohorts), "Duplicate latency target")
        cohorts.sort(key=lambda c: c["target"])
        require(any(c["target"] == 30 for c in cohorts), "The accepted original 30 ms cohort must remain in the latest set")
        for c in cohorts:
            print(f'Validated target={c["target"]} ms, run={c["run"]}, all=48, scored=40', file=sys.stderr)
        if args.check_only:
            print(json.dumps({"status": "PASS", "mode": "check-only", "targets_ms": [c["target"] for c in cohorts]}))
            return 0
        pending, manifest = generate(cohorts, repo, Path(__file__).resolve())
        for name, data in pending.items():
            destination = repo / name
            destination.parent.mkdir(parents=True, exist_ok=True)
            if not destination.exists() or destination.read_bytes() != data:
                temporary = destination.with_name(destination.name + ".publication-tmp")
                require(not temporary.exists(), "Existing temporary publication file")
                temporary.write_bytes(data)
                temporary.replace(destination)
        print(json.dumps({"status": "PASS", "local_generation_only": True,
                          "targets_ms": [c["target"] for c in cohorts], "cohorts": len(cohorts),
                          "generated_files": len(pending), "scored_rows": len(cohorts) * 40,
                          "manifest": str(repo / "results/v2739/PUBLICATION_MANIFEST.json"),
                          "links_checked": True}, ensure_ascii=False, indent=2))
        return 0
    except (OSError, ValueError, TypeError, KeyError, ImportError) as exc:
        print(json.dumps({"status": "FAIL", "reason": str(exc)}, ensure_ascii=False), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())

