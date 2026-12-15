import json
import sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"tools"))
from summarize import summarize
out=ROOT/"evidence"
rows=summarize(out/"runs.csv")
(out/"summary.json").write_text(json.dumps(rows,indent=2))
env=json.loads((out/"environment.json").read_text())
text=["# FTPDX engineering pilot / 技術検証", "",
      "Developer-commissioned, AI-authored harness, executed by GitHub Actions. Not independent certification.",
      "開発元依頼・AI作成の検証コードをGitHub Actionsで実行。第三者認証ではありません。",
      "", "## Scope / 範囲", "",
      "FTPDX **Core API adapter** built from pinned public source vs the actual lftp CLI package. Not a desktop GUI comparison. Loopback plain FTP only; no Internet performance claim. Requested concurrency is not measured actual connection count. No global ranking.",
      "FTPDX Core APIとlftp CLIの技術比較。GUI製品の優劣や実回線速度は示しません。",
      "", f"Actions: https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/{env['run_id']}", "",
      "| Cohort | Client | Version | Verified / attempts | Median seconds | Min | Max |",
      "|---|---|---|---:|---:|---:|---:|"]
def fmt(x): return "—" if x is None else f"{x:.3f}"
for r in rows:
    text.append(f"| {r['cohort']} | {r['client']} | {r['version']} | {r['verified']}/{r['attempts']} | {fmt(r['median_seconds'])} | {fmt(r['min_seconds'])} | {fmt(r['max_seconds'])} |")
text += ["", "All attempts retained. Medians summarize verified attempts only; any failed cohort is ineligible for ranking.", "失敗を含む全試行を保存。失敗のある条件は順位付け対象外。", "",
         "Raw evidence: runs.csv, environment.json, manifest.json, client/server logs and verification JSON in the attached archive."]
(out/"REPORT.md").write_text("\n".join(text)+"\n")
print("\n".join(text))
