# FTPDX version A/B — 2026-12-16 / バージョン間比較

Developer-commissioned AI-authored benchmark, not independent certification. Same Windows runner **within each cohort**, native GUI, direct loopback FTP, fresh profiles and destinations, dataset A (525 files, 18,000,000 bytes), four successful preflights and twenty scored trials. Both versions alternate in each direction. No cross-run speedup claim.

## v1.8.1 vs v1.9.0 (Auto-Turbo 3.0)

![Version A/B GUI time](v190.svg)

| Direction | v1.8.1 median (min–max), s | v1.9.0 median (min–max), s | Candidate elapsed change |
|---|---:|---:|---:|
| Upload | 10.718 (10.410–10.767) | 8.819 (8.786–8.866) | -17.72% |
| Download | 5.270 (5.213–5.447) | 5.341 (5.081–5.459) | +1.34% |

Upload throughput ratio: 1.215x (same bytes); all five candidate upload trials faster than all five baseline trials. Download intervals overlap; small slowdown observed, repeat before concluding a regression.

| Direction | Version | Scored GUI seconds (execution order within group) | Median path/size ready s | Median per-trial GUI-minus-ready s |
|---|---|---|---:|---:|
| Upload | v1.8.1 | 10.718, 10.767, 10.740, 10.410, 10.661 | 8.492 | 2.226 |
| Upload | v1.9.0 | 8.854, 8.819, 8.789, 8.786, 8.866 | 6.498 | 2.321 |
| Download | v1.8.1 | 5.259, 5.270, 5.213, 5.447, 5.280 | 3.242 | 2.017 |
| Download | v1.9.0 | 5.348, 5.081, 5.341, 5.459, 5.249 | 3.292 | 2.068 |

Path/size readiness is diagnostic only, not a hash or transfer completion timestamp. The gap includes accessibility polling overhead and product finalization; do not subtract it from the official GUI metric. Upload readiness improves 23.48%; the marker gap has not decreased. Measure marker query duration independently before tuning product finalization further.

Source baseline: `14801340834c4c613c2d8e095e52c9e41c107231`; candidate: `738ec0486cdcc4f51aadb77df403e3a47b092de3`; benchmark: `f8c14ed865cb44a7a50e1bf2387f4e65bb3f7d9c`.

[Actions run 49744796061](https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/49744796061) · [Original artifact 16973943376](https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/49744796061/artifacts/16973943376). Archive SHA-256 `004a47fb9e920c2a1b4afed5349f7b5a35aa313292129a394d108c603d74627c` matched metadata; CRC passed; all 24 recorded actual manifests equal expected 525 paths, sizes and SHA-256 values. Recheck of recorded evidence, not a fresh independent transfer.

## v1.8.1 vs v1.8.2 (separate runner)

| Direction | v1.8.1 median (min–max), s | v1.8.2 median (min–max), s | Candidate elapsed change |
|---|---:|---:|---:|
| Upload | 10.490 (10.292–10.837) | 10.516 (10.364–10.975) | +0.25% |
| Download | 5.372 (5.279–5.410) | 5.452 (5.379–5.548) | +1.48% |

| Direction | Version | Scored GUI seconds | Median path/size ready s | Median per-trial GUI-minus-ready s |
|---|---|---|---:|---:|
| Upload | v1.8.1 | 10.837, 10.772, 10.292, 10.490, 10.403 | 8.327 | 2.221 |
| Upload | v1.8.2 | 10.975, 10.606, 10.516, 10.452, 10.364 | 8.277 | 2.237 |
| Download | v1.8.1 | 5.372, 5.341, 5.279, 5.410, 5.376 | 3.355 | 2.018 |
| Download | v1.8.2 | 5.548, 5.452, 5.379, 5.468, 5.391 | 3.369 | 2.049 |

Candidate `15737b23f8c2de0332ba53ed0d219a5847c27887`; harness `f302e9e175ab0bded2f15b986c935b362df8df9f`. [Actions run 49744742976](https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/49744742976) · [Original artifact 16974730997](https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/49744742976/artifacts/16974730997). Archive SHA-256 `2b36f8e4511301855fb619d803b8eaa9d15b2be5d3cacf63277f3fc2af570f9e`, CRC and all 24 manifest records verified. No material upload improvement established here.

## 日本語まとめ

v1.9.0の通常環境アップロード所要時間はv1.8.1から17.7%短縮（約1.22倍の速度）。ダウンロードは1.3%増加、試行範囲が重なるため要再測定。GUI完了までの追加時間は約2秒残る。ファイル到達時間の改善は確認できるが、終了処理の内訳は未確定。別RunnerでのFFFTP過去結果との直接優劣は判定しない。v1.9.0対FFFTP WAN測定は別途実行中。Linux通常環境の再試行は事前検証不成立のため正式順位なし。上書き・バックアップ・大量ファイル・障害復旧の測定は別工程。製品本体は変更していない。
