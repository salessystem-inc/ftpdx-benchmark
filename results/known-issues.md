# Recorded harness issues / 検証基盤の既知の問題

## Run 49622466004 — invalid as a cross-client comparison

The first pilot built FTPDX Core from public source and verified 20 FTPDX transfers. All 20 lftp attempts stopped **before transfer** because the AI-authored harness supplied the unsupported lftp option `ftp:use-type-i`. This is a harness error, not evidence of an lftp defect, poor performance, or lower reliability. No cross-product ranking can be drawn. The original evidence is retained.

The unsupported setting was removed in commit e3a11c5027a224c1ab70e4044b2d92254c5fd0d4. A new full-cohort run is required; do not merge results across the two runs.

初回パイロットは検証スクリプト側の設定ミスによりlftpが転送を開始できませんでした。製品不具合ではなく、他社比較として無効です。FTPDXの20回の全件ハッシュ一致は単独の動作確認としてのみ扱います。初回ログは削除せず、修正版の全条件再測定とは分離します。

Original run: https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/49622466004
Original evidence: https://github.com/salessystem-inc/ftpdx-benchmark/releases/tag/pilot-49622466004-1
