# GUI benchmark / GUI性能比較

Validated / 検証成立

Actual GUI-to-GUI, same runner, fresh destination, direct loopback FTP, dataset E: 10,000 files / 1,000,000,000 bytes. Five verified scored trials per product/direction. AI-authored, developer-commissioned test, not independent certification.

同一runnerの完成品GUI同士。全件SHA-256照合とGUI完了表示を必須とする。CLI/Core測定を混在させない。

Actions: https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/49747063784

| Client | Direction | Verified/attempted | Median s | Min s | Max s |
|---|---|---:|---:|---:|---:|
| FTPDX-v1.8.1 | upload | 5/5 | 128.490 | 125.830 | 155.648 |
| FTPDX-v1.8.1 | download | 5/5 | 66.841 | 66.552 | 67.114 |
| FTPDX-v1.9.0 | upload | 5/5 | 103.983 | 102.593 | 104.113 |
| FTPDX-v1.9.0 | download | 5/5 | 66.624 | 66.429 | 67.733 |
| FFFTP | upload | 5/5 | 183.514 | 182.863 | 183.927 |
| FFFTP | download | 5/5 | 113.750 | 112.481 | 119.682 |

## Diagnostic observation costs (not adjusted speed)

Ready means observed path/size equality, not hash completion. Final positive marker-query duration is measured observer cost; product may finish during the query. Never subtract it to produce an adjusted ranking.

| Client | Direction | Ready median s | Final marker query median s | All marker queries median s | GUI-minus-ready median s | All path scans median s |
|---|---|---:|---:|---:|---:|---:|
| FTPDX-v1.8.1 | upload | 105.037 | 15.245 | 18.518 | 23.684 | 88.747 |
| FTPDX-v1.8.1 | download | 47.251 | 15.488 | 17.089 | 19.608 | 38.396 |
| FTPDX-v1.9.0 | upload | 80.257 | 15.408 | 18.685 | 23.710 | 69.021 |
| FTPDX-v1.9.0 | download | 47.154 | 15.575 | 17.203 | 19.746 | 38.228 |
| FFFTP | upload | 183.513 | 0.001 | 0.001 | 0.002 | 146.558 |
| FFFTP | download | 113.748 | 0.001 | 0.001 | 0.002 | 82.796 |

## Preflight / 事前検証

- FTPDX-v1.8.1 upload: verified_gui; 
- FTPDX-v1.9.0 upload: verified_gui; 
- FFFTP upload: verified_gui; 
- FTPDX-v1.8.1 download: verified_gui; 
- FTPDX-v1.9.0 download: verified_gui; 
- FFFTP download: verified_gui; 

## Environment and source provenance / 測定環境・ソース証跡

OS: Windows-2022Server-10.0.20348-SP0

Run: 49747063784

Harness commit: d1b5f3bdcd9b3a79bebe4722389941b67f637dba

Mode: fresh profiles, factory defaults except explicit isolated FTP and binary

The measured interval includes native GUI initiation and confirmation, when present, through observed completion. Connection and initial selection are outside timing. No Internet-speed or universal ranking claim.

**FFFTP-source.txt**

    c0347d1d6cdeccc4a58d7b0600488a456bacb4d3

**FTPDX-v1.8.1-source.txt**

    14801340834c4c613c2d8e095e52c9e41c107231

**FTPDX-v1.9.0-source.txt**

    738ec0486cdcc4f51aadb77df403e3a47b092de3

**binaries.sha256.txt**

    Algorithm : SHA256
    Hash      : 38345493C4ED09720804F6A0EF00BE91CF6BE38CEDEE18287CCF83CF8E7A95EC
    Path      : D:\a\ftpdx-benchmark\ftpdx-benchmark\upstream\bin\Release\net10.0-windows\FTPDX.exe
    
    Algorithm : SHA256
    Hash      : 6F3B9C94C1758A46A31F3733FE32818512A0DDE0E148FC3619706B68FC007045
    Path      : D:\a\ftpdx-benchmark\ftpdx-benchmark\upstream-v190\bin\Release\net10.0-windows\FTPDX.exe
    
    Algorithm : SHA256
    Hash      : DA796954AF094D9F803EF337657953292BD50096DF750956AFA34D311E480CE8
    Path      : D:\a\ftpdx-benchmark\ftpdx-benchmark\upstream-ffftp\Release\x64\ffftp.exe

**ffftp-compiler-mode.txt**

    /permissive (FFFTP compatibility retry)


Setup or automation failures are not product performance failures. All attempts are retained. See summary.json, results.json, source/build evidence and per-run manifests.

## Comparison charts / 比較グラフ

![Upload median and range](upload.svg)

![Download median and range](download.svg)
