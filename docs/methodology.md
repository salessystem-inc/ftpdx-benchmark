# Benchmark protocol v0.1 / 比較基準

## Disclosure / 開示
Commissioned by the FTPDX developer, AI-assisted methodology. Not independent certification. Publish every attempted run, including failures and unfavorable results. No claimed winner before actual measurements.
FTPDX開発元の依頼によるAI支援設計。第三者認証ではない。失敗や不利な結果も全件公開する。

## Mandatory comparison separation / 比較対象の厳格な分離

Only actual desktop GUI vs actual desktop GUI may enter the official GUI benchmark. No Core API adapter, CLI, scripting engine or headless transfer substituted for a GUI. Source-built products are the requested formal cohort; official binaries are diagnostic only until source-build equivalence is established. No mixed GUI/CLI, OS, runner, protocol, timing boundary, dataset or settings cohort. CLI benchmarks are deferred until a public FTPDX CLI exists; then CLI vs CLI only. Earlier Core/lftp pilots are historical engineering diagnostics, not comparative product results. Do not quote their ratios in rankings or marketing.

正式比較は完成品GUI同士、同一OS・同一runner・同一データ・同一条件のみ。公開ソースからの独自ビルドを正式比較の条件とし、配布済みバイナリは起動検証に限る。FTPDX CLI公開後にCLI同士を別枠で比較する。以前のCore/CLI測定は開発資料であって製品比較に採用しない。

## Products / 対象
Windows: FTPDX, FileZilla, WinSCP, FFFTP. Additional platform cohorts: Cyberduck and lftp where supported. Obtain official versions, record exact version, source URL, SHA-256 of installer/binary, source commit and build commands if built. Never substitute a library or different client for the named product. Unsupported cells are N/A, not zero.
Windowsを初期対象とし、他OSは別集計。非対応はN/A。各製品の公式配布元、版、ハッシュ、ビルド条件を記録。

## Fixed conditions / 固定条件
Use only an isolated, authorized test server and synthetic data; never production credentials or directories. Record OS, CPU, RAM, disk, server software/version, link rate, measured RTT, packet loss, protocol and server connection cap. FTP, verified FTPS and verified SFTP are separate cohorts; never disable certificate or host-key checks. Upload/download separate. Plain FTP only on isolated private test network. Start with an empty destination for fresh-transfer tests; overwrite and backup tests are distinct. Preserve equivalent integrity, overwrite and timestamp requirements. Do not disable protective features merely for speed.
許可された隔離環境と合成データのみを使用。平文FTPは隔離ネットワーク限定。証明書・ホスト鍵検証を維持。上書き・バックアップ有無は別条件とする。

## Modes / 比較モード
1. Factory defaults (fresh profile, disclose all necessary connection setup).
2. Tuned (same tuning budget for every product; freeze settings before scored runs).
3. Fixed concurrency (1, 2, 4, 8, 16 where supported; actual connections recorded).
Separate cold profile from warm learned profile. Compression on/off separate where supported. Never mix CLI and GUI or protocols in a single ranking without explicit labeling.
標準・最適設定・同一並列数を別集計。学習前後、圧縮有無も分離。設定は測定前に固定。

## Measurement / 測定
Five scored repetitions minimum for each exact cohort, plus a separately labeled warmup. Rotate product order each repetition using a predetermined order; no concurrent competing runs. Restore equivalent source/destination and cache policy. External monotonic timer starts immediately before transfer command/GUI action and ends after terminal completion. Include scanning and folder creation; exclude installation and post-run independent hash verification. Record failures, timeout and partial transfers. Hash every destination file against source, including relative paths and sizes; additional files fail verification. Report median, min, max, success rate; show all raw runs. No speed ranking if fewer than five successful verified runs or any failed scored run; report failure rate separately. Do not silently discard outliers.
各条件最低5回。順番を交替し、同時実行しない。転送指示から完了まで外部時計で測定、事前走査含む。事後ハッシュ検証は別時間。失敗を隠さず、成功5回未満または失敗がある条件は速度順位を付けない。

## Evidence / 証跡
Publish environment, settings, exact commands or GUI steps, raw timing rows, manifest, verification result, sanitized client/server logs and runner identity. Report what AI actually executed versus what a human or CI executed. No secrets, real customer files or personal paths in public evidence.
環境・設定・操作手順・生データ・検証結果を公開し、AIと人間・CIの担当を区別。機密情報は除外。
