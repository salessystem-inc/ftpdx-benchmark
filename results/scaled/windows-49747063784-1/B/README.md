# GUI benchmark / GUI性能比較

Validated / 検証成立

Actual GUI-to-GUI, same runner, fresh destination, direct loopback FTP, dataset B: 5,000 files / 180,000,000 bytes. Five verified scored trials per product/direction. AI-authored, developer-commissioned test, not independent certification.

同一runnerの完成品GUI同士。全件SHA-256照合とGUI完了表示を必須とする。CLI/Core測定を混在させない。

Actions: https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/49747063784

| Client | Direction | Verified/attempted | Median s | Min s | Max s |
|---|---|---:|---:|---:|---:|
| FTPDX-v1.8.1 | upload | 5/5 | 74.580 | 72.596 | 75.342 |
| FTPDX-v1.8.1 | download | 5/5 | 31.405 | 31.026 | 32.335 |
| FTPDX-v1.9.0 | upload | 5/5 | 60.632 | 60.192 | 61.139 |
| FTPDX-v1.9.0 | download | 5/5 | 31.531 | 30.679 | 32.037 |
| FFFTP | upload | 5/5 | 72.122 | 70.349 | 73.012 |
| FFFTP | download | 5/5 | 59.618 | 59.016 | 59.878 |

## Diagnostic observation costs (not adjusted speed)

Ready means observed path/size equality, not hash completion. Final positive marker-query duration is measured observer cost; product may finish during the query. Never subtract it to produce an adjusted ranking.

| Client | Direction | Ready median s | Final marker query median s | All marker queries median s | GUI-minus-ready median s | All path scans median s |
|---|---|---:|---:|---:|---:|---:|
| FTPDX-v1.8.1 | upload | 63.659 | 7.150 | 8.795 | 11.107 | 50.697 |
| FTPDX-v1.8.1 | download | 24.562 | 6.843 | 6.843 | 6.843 | 17.605 |
| FTPDX-v1.9.0 | upload | 49.273 | 7.160 | 9.072 | 11.349 | 39.131 |
| FTPDX-v1.9.0 | download | 24.726 | 6.804 | 6.804 | 6.805 | 17.690 |
| FFFTP | upload | 72.121 | 0.001 | 0.001 | 0.001 | 54.467 |
| FFFTP | download | 59.617 | 0.001 | 0.001 | 0.001 | 41.647 |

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
    Hash      : 4C65BC503D139442BE23AD218A6E05C22B4936A926E9EBD57CD5FD0D0379338F
    Path      : D:\a\ftpdx-benchmark\ftpdx-benchmark\upstream-ffftp\Release\x64\ffftp.exe

**ffftp-compiler-mode.txt**

    /permissive (FFFTP compatibility retry)


Setup or automation failures are not product performance failures. All attempts are retained. See summary.json, results.json, source/build evidence and per-run manifests.

## Comparison charts / 比較グラフ

![Upload median and range](upload.svg)

![Download median and range](download.svg)
