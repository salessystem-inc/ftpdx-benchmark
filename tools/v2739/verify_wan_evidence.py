#!/usr/bin/env python3
"""Independently validate v2.7.39 WAN GUI evidence at an explicitly expected delay.

Derived from the archived v2.7.39 validator; the archived file is unchanged.
Only pinned WAN targets are supported. Delay is never inferred from evidence.

No network calls, publication, or edits to evidence. The original report gate is
rerun only on a temporary copy using separately fetched pinned harness sources.
A false qualification is preserved; this tool never drops failed scored rows.
"""
from __future__ import annotations
import argparse
import collections
import hashlib
import json
import math
from pathlib import Path, PurePosixPath
import re
import shutil
import statistics
import subprocess
import sys
import tempfile
import zipfile

PRODUCT = "43c182fe44fffebac7fc58a02e90d1da929a6b45"
FFFTP = "c0347d1d6cdeccc4a58d7b0600488a456bacb4d3"
HARNESS = "1de0e576747ac3cb4274bd4f6b82baaf51bd136b"
SUPPORTED_DELAYS = (10, 30, 50, 100, 200)
# Historical manifest key identifies exact overlay bytes, not the new latency.
CORRECTION_PROFILE = "wan30"
PRODUCT_VERSION = "2.7.39"
CLIENTS = ("FTPDX", "FFFTP", "WinSCP", "FileZilla")
DIRECTIONS = ("upload", "download")
VERSIONS = {"WinSCP": "6.7.2", "FileZilla": "3.72.1"}
PORTS = [40121] + list(range(41000, 41064))
HEX64 = re.compile(r"^[0-9a-fA-F]{64}$")
HERE = Path(__file__).resolve().parent

def text(path):
    data = Path(path).read_bytes()
    # Current PowerShell 7 outputs UTF-8; support archived BOM-bearing text too.
    if data.startswith((b"\xff\xfe", b"\xfe\xff")):
        return data.decode("utf-16")
    return data.decode("utf-8-sig")

def read(path):
    return json.loads(text(path))

def sha256(path):
    h = hashlib.sha256()
    with Path(path).open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()

def finite(value, positive=False):
    return (isinstance(value, (int, float)) and not isinstance(value, bool)
            and math.isfinite(value) and (value > 0 if positive else value >= 0))

def close(a, b):
    return (finite(a) and finite(b)
            and math.isclose(a, b, rel_tol=1e-10, abs_tol=1e-8))

def expected_a_manifest():
    """Recreate only deterministic 18 MB fixture bytes, not performance runs."""
    rows = []
    q, rem = divmod(18_000_000, 525)
    for i in range(525):
        n = q + (i < rem)
        if i % 2 == 0:
            line = f"synthetic benchmark record {i:06d}\n".encode()
            data = (line * ((n + len(line) - 1) // len(line)))[:n]
            extension = "txt"
        else:
            data = hashlib.shake_256(f"ftpdx-benchmark-v1:A:{i}:0".encode()).digest(n)
            extension = "bin"
        rows.append({
            "path": f"dir-{i % 83:04d}/file-{i:06d}.{extension}",
            "bytes": n,
            "sha256": hashlib.sha256(data).hexdigest(),
        })
    return sorted(rows, key=lambda row: row["path"])

class Validator:
    def __init__(self, args):
        self.args = args
        self.ev = args.evidence.resolve()
        self.checks = []
        self.warnings = []
        self.trials = []
        self.report = {
            "schema": 2, "kind": "independent_wan_gui_benchmark_verification",
            "profile": args.profile, "expected_workflow_run": str(args.run_id),
            "expected_workflow_sha": args.workflow_sha,
            "expected_product_sha": PRODUCT,
            "expected_product_version": PRODUCT_VERSION,
            "expected_added_latency_ms": args.expected_latency_ms,
            "correction_manifest_profile_key": CORRECTION_PROFILE,
            "expected_harness_sha": HARNESS,
            "evidence_root": str(self.ev),
            "scope": "Recorded CI evidence checked locally; no independently repeated GUI transfers.",
        }

    def check(self, name, ok, detail=None):
        row = {"name": name, "passed": bool(ok)}
        if detail is not None:
            row["detail"] = detail
        self.checks.append(row)
        return bool(ok)

    def load(self, name, default=None, required=True):
        try:
            return read(self.ev / name)
        except (OSError, ValueError, UnicodeError) as exc:
            if required:
                self.check(f"read:{name}", False, type(exc).__name__ + ": " + str(exc))
            return default

    def source(self, name, expected):
        try:
            observed = text(self.ev / name).strip()
            self.check("source:" + name, observed == expected, {"expected": expected, "observed": observed})
        except (OSError, UnicodeError) as exc:
            self.check("source:" + name, False, str(exc))

    def provenance(self):
        env = self.load("environment.json", {})
        self.report["environment"] = env
        self.check("workflow_run", str(env.get("run")) == str(self.args.run_id))
        self.check("workflow_sha", env.get("commit") == self.args.workflow_sha)
        network = "TCP stream latency via half-close relay"
        target = self.args.expected_latency_ms
        self.check("network_identity", env.get("network_profile") == network and env.get("target_added_latency_ms") == target)
        self.check("poll_period", close(env.get("poll_seconds"), 0.1))
        self.source("ftpdx-source.txt", PRODUCT)
        self.source("ffftp-source.txt", FFFTP)
        self.source("harness-source.txt", HARNESS)
        records = self.load("provenance.json", [])
        ok = isinstance(records, list) and len(records) == 2 and {
            r.get("client") for r in records if isinstance(r, dict)} == set(VERSIONS)
        self.check("distribution_record_identity", ok)
        normalized_records = []
        if isinstance(records, list):
            for record in records:
                if not isinstance(record, dict):
                    continue
                client = record.get("client")
                version = re.sub(r"\s*,\s*", ".", str(record.get("version", "")).strip())
                expected = VERSIONS.get(client)
                valid = expected is not None and version in (expected, expected + ".0")
                valid = valid and record.get("signature") == "Valid" and bool(record.get("signer"))
                valid = valid and bool(HEX64.fullmatch(str(record.get("sha256", ""))))
                self.check("distribution:" + str(client), valid)
                normalized_records.append(dict(record, normalized_version=version))
        self.report["distribution_provenance"] = normalized_records
        self.warnings.append("Authenticode and executable hashes are CI-recorded provenance; executable binaries are not present for independent signature verification.")
        try:
            binary_text = text(self.ev / "binaries.sha256.txt")
            blocks = re.findall(
                r"Algorithm\s*:\s*(\S+)\s+Hash\s*:\s*([0-9a-fA-F]{64})\s+Path\s*:\s*([^\r\n]+)",
                binary_text)
            names = [PurePosixPath(p.strip().replace("\\", "/")).name.lower() for _, _, p in blocks]
            self.check("source_built_executable_digest_records",
                       len(blocks) == 2 and sorted(names) == ["ffftp.exe", "ftpdx.exe"]
                       and all(a.upper() == "SHA256" for a, _, _ in blocks))
            self.report["source_built_binary_records"] = [
                {"algorithm": a, "sha256": h.lower(), "path": p.strip()} for a, h, p in blocks]
        except (OSError, UnicodeError) as exc:
            self.check("source_built_executable_digest_records", False, str(exc))
        for name in ("ftpdx-build.log", "ffftp-build.log", "dotnet-info.txt", "cpu.json", "memory.json"):
            self.check("environment_or_build_file:" + name, (self.ev / name).is_file() and (self.ev / name).stat().st_size > 0)
        # CPU/RAM are diagnostic, not used to declare cross-runner equivalence.
        self.report["cpu"] = self.load("cpu.json", None, required=False)
        self.report["memory"] = self.load("memory.json", None, required=False)

    def corrections(self):
        """Require the exact corrected WAN harness overlay, with new workflow provenance.

        The archived manifest's wan30 key identifies the original overlay;
        the requested network delay is checked independently in all records.
        """
        supplied = read(self.args.correction_manifest)
        recorded = self.load("harness-corrections.json", {})
        self.source("harness-correction-source.txt", self.args.workflow_sha)
        self.check("correction_contract_identity",
                   supplied.get("kind") == "benchmark_harness_corrections_only"
                   and supplied.get("product_commit_unchanged") == PRODUCT
                   and recorded.get("kind") == supplied.get("kind")
                   and recorded.get("product_commit_unchanged") == PRODUCT)
        selected = [r for r in supplied.get("files", []) if r.get("profile") == CORRECTION_PROFILE]
        observed = [r for r in recorded.get("files", []) if r.get("profile") == CORRECTION_PROFILE]
        expected_paths = {"gui/windows_measure.py"}
        self.check("correction_exact_file_scope",
                   len(selected) == len(expected_paths)
                   and {r.get("path") for r in selected} == expected_paths
                   and sorted(selected, key=lambda r: r["path"]) == sorted(observed, key=lambda r: r["path"]))
        details = []
        for item in selected:
            rel = item.get("path")
            if rel not in expected_paths:
                self.check("correction_safe_path", False, str(rel))
                continue
            self.check("correction_base:" + rel, item.get("base_commit") == HARNESS)
            p = self.ev / "harness-corrected-files" / rel
            try:
                data = p.read_bytes()
                measured = {
                    "bytes": len(data), "sha256": hashlib.sha256(data).hexdigest(),
                    "git_blob_sha": hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest(),
                }
                self.check("corrected_harness_bytes:" + rel, measured == item.get("corrected"))
                details.append({"path": rel, "observed": measured, "expected": item.get("corrected")})
            except OSError as exc:
                self.check("corrected_harness_bytes:" + rel, False, str(exc))
        try:
            patch = text(self.ev / "harness-diff.patch")
            paths = re.findall(r"^diff --git a/(.+) b/(.+)$", patch, flags=re.MULTILINE)
            self.check("harness_diff_exact_scope", bool(paths)
                       and all(a == b for a, b in paths)
                       and len(paths) == len(expected_paths)
                       and {a for a, _ in paths} == expected_paths)
        except (OSError, UnicodeError) as exc:
            self.check("harness_diff_exact_scope", False, str(exc))
        self.report["correction_provenance"] = {
            "supplied_manifest_sha256": sha256(self.args.correction_manifest),
            "recorded_manifest_sha256": sha256(self.ev / "harness-corrections.json")
                if (self.ev / "harness-corrections.json").is_file() else None,
            "corrected_sources": details,
            "product_commit_unchanged": PRODUCT,
        }

    def verify_trials(self):
        expected = self.load("manifest.json", [])
        recreated = expected_a_manifest()
        self.check("expected_manifest_matches_independent_dataset_A", expected == recreated,
                   {"expected_files": 525, "expected_bytes": 18_000_000,
                    "expected_nonempty_directories": 83})
        rows = self.load("results.json", [])
        if not isinstance(rows, list):
            self.check("results_array", False)
            rows = []
        self.rows = [r for r in rows if isinstance(r, dict)]
        self.check("48_trial_count", len(rows) == 48)
        expected_ids = {
            f"{'preflight' if n == 0 else 'score'}-{direction}-{n}-{client}"
            for client in CLIENTS for direction in DIRECTIONS for n in range(6)
        }
        ids = [r.get("run_id") for r in self.rows]
        self.check("exact_unique_trial_ids", len(ids) == 48 and len(set(ids)) == 48 and set(ids) == expected_ids)
        all_tracked_ids = set()
        for row in self.rows:
            run_id = row.get("run_id")
            info = {"run_id": run_id, "client": row.get("client"), "direction": row.get("direction"),
                    "phase": row.get("phase"), "status": row.get("status"), "reason": row.get("reason", "")}
            ok = True
            if run_id not in expected_ids:
                self.check("trial_identity:" + str(run_id), False)
                info["verified"] = False
                self.trials.append(info)
                continue
            all_tracked_ids.add(run_id)
            client, direction, phase = row.get("client"), row.get("direction"), row.get("phase")
            intended = re.fullmatch(r"(preflight|score)-(upload|download)-(\d+)-(FTPDX|FFFTP|WinSCP|FileZilla)", run_id)
            shape = (intended and direction == intended[2] and client == intended[4]
                     and phase == ("preflight" if intended[1] == "preflight" else "scored"))
            ok &= self.check("trial_identity:" + run_id, shape)
            raw = self.load(run_id + "/result.json", None)
            ok &= self.check("raw_aggregate_equality:" + run_id, raw == row)
            actual_path = self.ev / run_id / "actual-manifest.json"
            actual = self.load(run_id + "/actual-manifest.json", None, required=row.get("status") in ("verified_gui", "verified_data_ready"))
            manifest_ok = actual == recreated
            ok &= self.check("full_manifest:" + run_id, manifest_ok)
            if actual_path.is_file():
                info["actual_manifest_file_sha256"] = sha256(actual_path)
            ready, end = row.get("seconds_data_ready"), row.get("seconds_gui_complete")
            timing_ok = finite(ready, True) and finite(end, True) and ready <= end
            ok &= self.check("timing:" + run_id, timing_ok)
            marker = row.get("terminal_marker")
            marker_ok = bool(marker)
            if client == "FileZilla":
                marker_ok = marker == "Queue: empty"
            elif client == "WinSCP":
                marker_ok = marker == "Commander foreground idle: both Refresh buttons enabled; no transfer dialog"
            elif client == "FTPDX":
                label = "アップロード" if direction == "upload" else "ダウンロード"
                marker_ok = isinstance(marker, str) and f"{label}完了: 成功 525 / スキップ 0 / 失敗 0" in marker
            elif client == "FFFTP":
                marker_ok = isinstance(marker, str) and marker.strip() in ("Files in queue: 0", "転送待ちファイル: 0個")
            status_ok = row.get("status") == "verified_gui" and row.get("terminal_state_validated") is True and marker_ok
            status_ok = status_ok and row.get("ranking_eligible") is (phase == "scored")
            ok &= self.check("terminal_status:" + run_id, status_ok)
            if client == "FileZilla":
                selection_ok = row.get("selection_validated") is True and row.get("selection_marker") == "Selected 83 directories."
                ok &= self.check("filezilla_selection:" + run_id, selection_ok)
            server = self.ev / run_id / "server.log"
            ok &= self.check("server_log_present:" + run_id, server.is_file() and server.stat().st_size > 0)
            screenshot_files = sorted((self.ev / run_id).glob("*.png"))
            screenshot_ok = any(p.read_bytes()[:8] == b"\x89PNG\r\n\x1a\n" for p in screenshot_files)
            ok &= self.check("screenshot_record_present:" + run_id, screenshot_ok)
            info.update(verified=bool(ok), seconds_data_ready=ready, seconds_gui_complete=end,
                        gui_minus_data_ready_seconds=end-ready if timing_ok else None,
                        screenshot_files=[p.name for p in screenshot_files])
            self.trials.append(info)
        extra_raw = sorted(str(p.relative_to(self.ev)) for p in self.ev.glob("*/result.json")
                           if p.parent.name not in all_tracked_ids)
        self.check("no_unaggregated_trial_results", not extra_raw, extra_raw)
        self.report["counts"] = {
            "planned_trials": 48, "attempt_records": len(self.rows),
            "planned_preflights": 8, "preflight_records": sum(r.get("phase") == "preflight" for r in self.rows),
            "planned_scored": 40, "scored_records": sum(r.get("phase") == "scored" for r in self.rows),
            "independently_verified_records": sum(r["verified"] for r in self.trials),
            "status_counts": dict(collections.Counter(str(r.get("status")) for r in self.rows)),
        }
        self.report["trials"] = self.trials

    def calibration(self):
        target = self.args.expected_latency_ms
        # Match the original pinned runner's passes(target, delta) contract.
        tolerance = max(3.0, target * 0.2)
        upstream = target // 2
        downstream = target - upstream
        sweep_stats = []
        for stage in ("before", "after"):
            rec = self.load("calibration-" + stage + ".json", {})
            declared_samples = rec.get("samples_per_path")
            # Pinned 1de0e takes exactly five samples and omits this metadata
            # field. Independently require all ten raw values below. A later
            # field, if present, must agree with the pinned contract.
            samples = 5
            self.check("calibration_identity:" + stage,
                       rec.get("stage") == stage and rec.get("qualified") is True
                       and rec.get("target_added_stream_latency_ms") == target
                       and rec.get("upstream_ms") == upstream and rec.get("downstream_ms") == downstream
                       and declared_samples in (None, 5))
            ports = rec.get("ports", [])
            if not isinstance(ports, list):
                ports = []
            self.check("calibration_ports:" + stage,
                       len(ports) == 65 and sorted(r.get("port", -1) for r in ports) == PORTS)
            computed = []
            for r in ports:
                name = stage + ":" + str(r.get("port"))
                direct, proxied = r.get("direct_samples_ms"), r.get("proxied_samples_ms")
                ok = (isinstance(direct, list) and isinstance(proxied, list)
                      and len(direct) == len(proxied) == 5
                      and all(finite(x) for x in direct + proxied))
                if ok:
                    d, p = statistics.median(direct), statistics.median(proxied)
                    delta = p-d
                    ok = (close(d, r.get("direct_median_ms")) and close(p, r.get("proxied_median_ms"))
                          and close(delta, r.get("added_ms")) and abs(delta-target) <= tolerance
                          and r.get("qualified") is True)
                    computed.append(delta)
                self.check("calibration_raw_samples:" + name, ok)
            sweep_stats.append({
                "stage": stage, "ports": len(ports), "samples_each_path_per_port": samples,
                "declared_samples_per_path": declared_samples,
                "recomputed_added_delay_median_ms": statistics.median(computed) if computed else None,
                "recomputed_added_delay_min_ms": min(computed) if computed else None,
                "recomputed_added_delay_max_ms": max(computed) if computed else None,
            })
        config = self.load("relay-config.json", {})
        self.check("relay_config",
                   config.get("profile") == "TCP stream latency via half-close relay"
                   and config.get("target") == target and config.get("ports") == PORTS
                   and config.get("upstream_ms") == upstream and config.get("downstream_ms") == downstream)
        smoke = self.load("calibration-ftp.json", {})
        observed = smoke.get("passive_ports_observed", [])
        self.check("ftp_smoke", smoke.get("qualified") is True and smoke.get("target") == target
                   and smoke.get("bytes") == 4096 and isinstance(observed, list)
                   and len(observed) >= 3 and set(observed) <= set(PORTS[1:]))
        stress = self.load("calibration-stress.json", {})
        records = stress.get("records", [])
        self.check("stress_identity", stress.get("qualified") is True and stress.get("target") == target
                   and stress.get("sessions") == 2 and stress.get("files") == 80
                   and isinstance(records, list) and len(records) == 80)
        exp = {}
        for worker in range(2):
            for j in range(40):
                name = f"worker-{worker}-{j}.bin"
                size = 34286 if j % 2 else 34285
                data = hashlib.shake_256(name.encode()).digest(size)
                exp[name] = (size, hashlib.sha256(data).hexdigest())
        actual_names = [r.get("file") for r in records if isinstance(r, dict)]
        self.check("stress_exact_file_set", len(actual_names) == 80 and len(set(actual_names)) == 80
                   and set(actual_names) == set(exp))
        for record in records:
            name = record.get("file")
            self.check("stress_content:" + str(name),
                       (record.get("bytes"), record.get("sha256")) == exp.get(name)
                       and name in exp and record.get("port") in PORTS[1:])
        self.report["calibration"] = {
            "metric": "added TCP stream application echo round-trip delta; not packet RTT",
            "target_ms": target, "absolute_tolerance_ms": tolerance,
            "upstream_ms": upstream, "downstream_ms": downstream,
            "port_sweeps": sweep_stats,
            "stress_expected_files": 80, "stress_record_count": len(records),
        }

    def original_gate(self):
        harness = self.args.original_source or HERE / "pinned" / HARNESS
        script = harness / "wan/report_four_client_v2.py"
        if not script.is_file():
            self.check("original_gate", False, "Pinned original validator source is missing: " + str(script))
            return
        with tempfile.TemporaryDirectory(prefix="ftpdx-v2739-report-check-") as td:
            copy = Path(td) / "evidence"
            copy.mkdir()
            # Original scripts write reports, so run them only against a copy.
            for src in self.ev.rglob("*"):
                if src.is_file() and not src.is_symlink() and src.suffix in (".json", ".txt"):
                    dst = copy / src.relative_to(self.ev)
                    dst.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copyfile(src, dst)
            args = [sys.executable, str(script), str(copy)]
            run = subprocess.run(args, capture_output=True, text=True, timeout=60)
            result = {
                "harness_sha": HARNESS,
                "script": str(script), "script_local_sha256": sha256(script),
                "exit_code": run.returncode,
                "stdout_tail": run.stdout[-2000:], "stderr_tail": run.stderr[-2000:],
                "executed_on_temporary_copy": True,
            }
            if (copy / "eligibility.json").is_file():
                result["eligibility"] = read(copy / "eligibility.json")
            self.report["original_validator"] = result
            self.check("original_gate", run.returncode == 0 and result.get("eligibility", {}).get("eligible") is True)

    def summary(self):
        observed = self.load("summary.json", None, required=False)
        eligibility = self.load("eligibility.json", {}, required=False)
        self.check("ci_eligibility_record", eligibility.get("eligible") is True)
        self.check("ci_summary_record", isinstance(observed, dict) and observed.get("eligible") is True)
        summarized = {}
        if isinstance(observed, dict):
            records = observed.get("summary", [])
            if isinstance(records, list):
                for record in records:
                    if isinstance(record, dict):
                        key = (record.get("client"), record.get("direction"))
                        if key in summarized:
                            self.check("unique_summary_groups", False, str(key))
                        summarized[key] = record
        self.check("exact_summary_groups", set(summarized) == {(c,d) for c in CLIENTS for d in DIRECTIONS})
        groups = []
        for client in CLIENTS:
            for direction in DIRECTIONS:
                group = [r for r in self.trials if r.get("client") == client and r.get("direction") == direction and r.get("phase") == "scored"]
                verified = [r for r in group if r.get("verified")]
                g = {"client": client, "direction": direction, "attempts": len(group),
                     "verified": len(verified), "success_rate": len(verified)/len(group) if group else None}
                complete = len(group) == len(verified) == 5
                values = [r["seconds_gui_complete"] for r in verified]
                gaps = [r["gui_minus_data_ready_seconds"] for r in verified]
                computed = {
                    "median_seconds": statistics.median(values) if complete else None,
                    "min_seconds": min(values) if complete else None,
                    "max_seconds": max(values) if complete else None,
                    "median_gui_minus_data_ready_seconds": statistics.median(gaps) if complete else None,
                }
                ci = summarized.get((client, direction), {})
                stats_ok = complete and ci.get("attempts") == 5 and ci.get("verified") == 5
                stats_ok = stats_ok and all(close(computed[k], ci.get(k))
                                           for k in ("median_seconds", "min_seconds", "max_seconds"))
                self.check("summary_recompute:" + client + ":" + direction, stats_ok)
                g.update(computed)
                groups.append(g)
        self.report["group_summary"] = groups

    def archive(self):
        if not self.args.artifact_zip:
            self.warnings.append("ZIP CRC / artifact digest are outside this invocation; pass --artifact-zip and optionally --artifact-sha256 to check them.")
            return
        path = self.args.artifact_zip
        digest = sha256(path)
        with zipfile.ZipFile(path) as z:
            bad = z.testzip()
            self.check("artifact_zip_crc", bad is None, bad)
            names = z.namelist()
            safe = all(not PurePosixPath(n).is_absolute() and ".." not in PurePosixPath(n).parts
                       and "\\" not in n for n in names)
            self.check("artifact_zip_paths", safe)
            count = len(names)
        if self.args.artifact_sha256:
            self.check("artifact_api_digest", digest == self.args.artifact_sha256.lower().removeprefix("sha256:"))
        self.report["artifact"] = {"file": str(path), "bytes": path.stat().st_size, "sha256": digest,
                                   "zip_entries": count, "api_digest_was_supplied": bool(self.args.artifact_sha256)}

    def run(self):
        for name, method in (("provenance", self.provenance), ("corrections", self.corrections), ("trials", self.verify_trials),
                             ("calibration", self.calibration), ("original_gate", self.original_gate),
                             ("summary", self.summary), ("archive", self.archive)):
            try:
                method()
            except Exception as exc:
                self.check("verification_exception:" + name, False, type(exc).__name__ + ": " + str(exc))
        passed = all(check["passed"] for check in self.checks)
        self.report["qualification_passed"] = passed
        self.report["ranking_eligible"] = passed
        self.report["checks"] = self.checks
        self.report["failed_checks"] = [check for check in self.checks if not check["passed"]]
        self.report["warnings"] = self.warnings
        if not passed:
            # Preserve attempt counts and raw evidence; publish no partial ranking.
            for group in self.report.get("group_summary", []):
                for key in ("median_seconds", "min_seconds", "max_seconds", "median_gui_minus_data_ready_seconds"):
                    group[key] = None
        self.args.output.parent.mkdir(parents=True, exist_ok=True)
        self.args.output.write_text(json.dumps(self.report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(json.dumps({"profile": self.args.profile, "qualification_passed": passed,
                          "checks": len(self.checks), "failed_checks": len(self.report["failed_checks"]),
                          "counts": self.report.get("counts"), "output": str(self.args.output)}, ensure_ascii=False))
        return 0 if passed else 1

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--evidence", type=Path, required=True)
    p.add_argument("--expected-latency-ms", type=int, choices=SUPPORTED_DELAYS, required=True,
                   help="Required independently expected added stream delay; never taken from artifact metadata.")
    p.add_argument("--run-id", required=True)
    p.add_argument("--workflow-sha", required=True)
    p.add_argument("--output", type=Path, required=True)
    p.add_argument("--original-source", type=Path)
    p.add_argument("--correction-manifest", type=Path, required=True,
                   help="Trusted original correction manifest; its historical wan30 entry applies to all WAN targets.")
    p.add_argument("--artifact-zip", type=Path, required=True,
                   help="Downloaded original artifact ZIP for CRC and API digest verification.")
    p.add_argument("--artifact-sha256", required=True,
                   help="Exact independently obtained GitHub API artifact SHA256, optionally prefixed sha256:.")
    args = p.parse_args()
    args.profile = f"wan{args.expected_latency_ms}"
    if not str(args.run_id).isdigit() or not re.fullmatch("[0-9a-f]{40}", args.workflow_sha):
        p.error("Exact numeric workflow run ID and 40-character workflow commit SHA are required.")
    if not HEX64.fullmatch(args.artifact_sha256.removeprefix("sha256:")):
        p.error("Exact GitHub API artifact SHA256 is required.")
    return Validator(args).run()

if __name__ == "__main__":
    raise SystemExit(main())

