# Results / 測定結果

## Official GUI benchmark / 正式GUI比較

[Verified GUI chart reports / グラフ付き正式比較](gui/README.md)

[Source-build and real GUI validation status / 独自ビルド・GUI検証結果](gui-validation/README.md)

The first qualified Windows GUI comparison is published: [FTPDX vs FFFTP, run 49632399840](gui/windows-49632399840-1/README.md). All twenty scored transfers passed full manifest verification. FFFTP had lower median elapsed time in both directions. Other cohorts remain unqualified. Only real GUI actions on source-built desktop products, on the same runner and matching conditions, qualify. Failed setup or automation attempts are not client performance failures.

## Historical diagnostics (excluded) / 開発資料（正式比較対象外）

- [Core/CLI diagnostic, run 49623327701](pilot-49623327701-attempt1/README.md)
- [Known harness issues](known-issues.md)
- [Actions logs and artifacts](https://github.com/salessystem-inc/ftpdx-benchmark/actions)

The earlier Core API adapter vs lftp CLI trials are **excluded from product comparisons**, even where file verification passed. No speed ratio from these trials belongs in official GUI or future CLI rankings. Preserve them as historical evidence; do not delete unfavorable or failed data.

正式比較はGUI同士のみ。以前のCore対CLI結果は開発資料として保存し、正式比較・宣伝には使用しない。FTPDX CLI版が公開された後にCLI同士を別途比較する。
