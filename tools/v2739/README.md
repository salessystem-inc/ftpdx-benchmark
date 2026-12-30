# Revalidate FTPDX v2.7.39 WAN GUI evidence

This directory contains the independent, local evidence validator used for the v2.7.39 WAN GUI comparisons. It does not run another performance test, make network calls, or publish results. Python 3.10 or newer and the standard library are sufficient for validation.

The validator requires the expected delay, original artifact ZIP, independently obtained GitHub API digest, run ID, workflow commit, and the exact harness correction manifest. Downloaded artifact code is never executed. The pinned report gate is rerun only on a temporary copy of the evidence.

## Fixed contract

- FTPDX: **v2.7.39**, source `43c182fe44fffebac7fc58a02e90d1da929a6b45`.
- Original WAN harness: `1de0e576747ac3cb4274bd4f6b82baaf51bd136b`.
- FFFTP source: `c0347d1d6cdeccc4a58d7b0600488a456bacb4d3`; WinSCP6.7.2 and FileZilla3.72.1 distributions.
- 48 trials: four products × two directions × one preflight plus five scored trials. Every trial must match the deterministic 525-file / 18,000,000-byte dataset and its GUI completion condition.
- Before/after calibration: all 65 ports, five direct and five proxied echo samples per port. The original tolerance is `max(3 ms, target × 20%)`: ±6ms at 30ms, ±10ms at 50ms, ±20ms at 100ms.
- FTP smoke test and the two-session, 80-file half-close stress gate must pass.
- The correction manifest's historical `wan30` key identifies the exact corrected source bytes. It does not set the measured delay; the required `--expected-latency-ms` is independently matched against every network record.

The correction manifest is copied without changes. Its file lengths, SHA256 and Git blob hashes are checked against the corrected source copies in each artifact. The correction-source commit must equal the supplied workflow commit.

## Obtain the original artifact and API metadata

Use the repository root as the working directory. The following example revalidates the completed **30ms** cohort:

| Field | Expected value |
|---|---|
| Run | `52693087299` |
| Workflow commit | `54971096d495d34f278a246e80641acbb4cda4dc` |
| Artifact ID | `18219513467` |
| Artifact name | `v2739-gui-corrected-wan30-evidence` |
| ZIP bytes | `9594799` |
| API digest | `sha256:1984df13e1271ab9183dc2875466cae828c7d869fcd84cdbc9c3c8fb383f7584` |

GitHub's artifact metadata endpoint includes `digest`, `workflow_run.id`, `workflow_run.head_sha`, and expiry information. The archive endpoint returns a temporary download redirect; only the original ZIP is suitable for comparison with its API digest. See the official [artifact metadata](https://docs.github.com/en/rest/actions/artifacts#get-an-artifact), [artifact download](https://docs.github.com/en/rest/actions/artifacts#download-an-artifact), and [GitHub CLI API](https://cli.github.com/manual/gh_api) documentation.

With GitHub CLI access to this repository:

```bash
mkdir -p local-evidence
gh api repos/salessystem-inc/ftpdx-benchmark/actions/artifacts/18219513467 \
  > local-evidence/wan30-artifact-api.json
gh api repos/salessystem-inc/ftpdx-benchmark/actions/artifacts/18219513467/zip \
  > local-evidence/wan30-original.zip
```

Alternatively, obtain the artifact ZIP from the [source run](https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/52693087299) and retrieve its metadata through the API. Artifacts may expire; if the original archive is unavailable, retain an explicit “not independently revalidated” status instead of substituting another run or a repacked ZIP.

Check identity, digest and CRC before extracting into a new directory:

```bash
python3 - <<'PY'
import hashlib, json, zipfile
from pathlib import Path, PurePosixPath

metadata = json.loads(Path("local-evidence/wan30-artifact-api.json").read_text())
archive = Path("local-evidence/wan30-original.zip")
assert metadata["id"] == 18219513467
assert metadata["name"] == "v2739-gui-corrected-wan30-evidence"
assert metadata["workflow_run"]["id"] == 52693087299
assert metadata["workflow_run"]["head_sha"] == "54971096d495d34f278a246e80641acbb4cda4dc"
expected = "1984df13e1271ab9183dc2875466cae828c7d869fcd84cdbc9c3c8fb383f7584"
assert metadata["digest"] == "sha256:" + expected
assert metadata["size_in_bytes"] == archive.stat().st_size == 9594799
assert hashlib.sha256(archive.read_bytes()).hexdigest() == expected
destination = Path("local-evidence/wan30")
assert not destination.exists(), "Use a new extraction directory."
with zipfile.ZipFile(archive) as bundle:
    assert bundle.testzip() is None
    assert all(not PurePosixPath(n).is_absolute() and ".." not in PurePosixPath(n).parts
               and "\\" not in n for n in bundle.namelist())
    bundle.extractall(destination)
print("Artifact identity, API digest, ZIP CRC and extraction checked.")
PY
```

## Run the independent validator

All paths below are relative to this repository root:

```bash
python3 tools/v2739/verify_wan_evidence.py \
  --evidence local-evidence/wan30 \
  --expected-latency-ms 30 \
  --run-id 52693087299 \
  --workflow-sha 54971096d495d34f278a246e80641acbb4cda4dc \
  --correction-manifest tools/v2739/correction_manifest.json \
  --artifact-zip local-evidence/wan30-original.zip \
  --artifact-sha256 1984df13e1271ab9183dc2875466cae828c7d869fcd84cdbc9c3c8fb383f7584 \
  --output local-evidence/wan30-independent-verification.json
```

The completed 30ms artifact passes **607 checks, zero failures, 48 verified trials**. Require exit code 0, `qualification_passed: true`, `ranking_eligible: true`, and an API digest-verified artifact. On any failed gate, all aggregate timings are suppressed; do not publish a partial ranking from the remaining rows.

For another completed cohort, change the artifact, explicit expected delay, run ID, workflow commit, and API digest together to their independently confirmed values. Do not relabel the 30ms artifact as 50ms or 100ms. Keep the product source and this exact correction manifest fixed for a comparable v2.7.39 cohort.

## Source files and scope

`PACKAGE_MANIFEST.json` lists hashes for these validator sources and dependencies. Files under `pinned/` are the separately retrieved inspection copies of the original report dependencies; a terminal line feed may differ from a Git blob, so this is not represented as an entire byte-identical checkout. Their hashes are recorded explicitly. The `publish_four_client*.py` files are imported only for report validation helpers: **do not execute their legacy publishing entry points**, which refer to older releases.

This checks recorded CI evidence. It does not independently re-run the GUI applications or validate private production servers. The delay metric is added application echo round-trip time through a TCP stream relay, not packet RTT, bandwidth, packet loss, or jitter. The five repetitions provide medians and observed min–max ranges, not a guarantee for all WAN environments.

日本語: 期待遅延・実行ID・コミット・API digestを明示し、48試行と全ファイル内容、GUI完了、前後校正を確認します。30msの記録を50／100msへ読み替えることはできません。実機の過去障害が根本解決したという判定は、この再検証には含まれません。
