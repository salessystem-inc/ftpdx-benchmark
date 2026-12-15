# Reproduction / 再現手順

Python 3.10+; no third-party Python dependencies. Run from repository root.

1. Create a fresh directory for synthetic data: `python tools/dataset.py generate A ./work/source`
2. Save its manifest outside the source: `python tools/dataset.py manifest ./work/source ./work/source.json`
3. Set up a dedicated authorized test server on an isolated network; configure a fresh account and empty destination. For upload, verify the server-side destination using a local filesystem mount or server console after timing. For download, verify the local destination. Do not use an extra FTP download as part of the timed upload.
4. Install each official client (or build unmodified public source at a pinned commit), record version and SHA-256. For FTPDX, use the official repository https://github.com/salessystem-inc/ftpdx and follow its version-specific build guide. Record build output and exact commands. No build is claimed by this repository yet.
5. For GUI timing, run `python tools/timer.py gui ./work/timing.json`. Press Enter immediately before initiating transfer, and again immediately after completion. Human reaction delay is included; use consistent operator and disclose it. For CLI, use `python tools/timer.py cli ./work/timing.json -- executable arguments`; only use authorized test endpoints. Do not include secrets in arguments. CLI exit alone is not a successful transfer.
6. Verify the destination: `python tools/dataset.py verify ./work/destination ./work/source.json`. Save stdout and exit status as evidence. A mismatch invalidates the run.
7. Record every scored run in a copy of results/runs.csv, with unique run_id, exact cohort, version, measured seconds, status and evidence reference. Keep warmups separately. Repeat at least five times per product/condition.
8. Run `python tools/summarize.py ./work/runs.csv` to report per-cohort medians and failure counts. It does not authenticate evidence or produce a universal ranking.

日本語：上記の順に合成ファイルを生成し、隔離した検証環境で各製品を同じ条件で操作します。GUIは外部タイマーの手動操作、CLIはプロセス終了までの外部計時です。全ファイルのハッシュ照合を必須とし、失敗もCSVに記録します。GUI自動操作・サーバー自動構築・全製品自動ビルドはこの初期版には含まれません。

Use a new output path for each timing/manifest and a new empty destination per fresh-transfer run. Review logs for secrets before publishing.
