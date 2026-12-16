# GUI benchmark / GUI性能比較

Validated / 検証成立

Actual GUI-to-GUI, same runner, fresh destination, direct loopback FTP, dataset A: 525 files / 18,000,000 bytes. Five verified scored trials per product/direction. AI-authored, developer-commissioned test, not independent certification.

同一runnerの完成品GUI同士。全件SHA-256照合とGUI完了表示を必須とする。CLI/Core測定を混在させない。

Actions: https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/49747063784

| Client | Direction | Verified/attempted | Median s | Min s | Max s |
|---|---|---:|---:|---:|---:|
| FTPDX-v1.8.1 | upload | 5/5 | 8.969 | 8.916 | 9.198 |
| FTPDX-v1.8.1 | download | 5/5 | 4.761 | 4.694 | 4.850 |
| FTPDX-v1.9.0 | upload | 5/5 | 7.361 | 7.262 | 7.405 |
| FTPDX-v1.9.0 | download | 5/5 | 4.770 | 4.685 | 4.842 |
| FFFTP | upload | 5/5 | 7.539 | 7.531 | 7.730 |
| FFFTP | download | 5/5 | 6.525 | 6.470 | 6.679 |

## Diagnostic observation costs (not adjusted speed)

Ready means observed path/size equality, not hash completion. Final positive marker-query duration is measured observer cost; product may finish during the query. Never subtract it to produce an adjusted ranking.

| Client | Direction | Ready median s | Final marker query median s | All marker queries median s | GUI-minus-ready median s | All path scans median s |
|---|---|---:|---:|---:|---:|---:|
| FTPDX-v1.8.1 | upload | 7.155 | 1.882 | 1.882 | 1.882 | 1.639 |
| FTPDX-v1.8.1 | download | 3.119 | 1.645 | 1.645 | 1.645 | 0.615 |
| FTPDX-v1.9.0 | upload | 5.408 | 1.871 | 1.871 | 1.871 | 1.197 |
| FTPDX-v1.9.0 | download | 3.164 | 1.628 | 1.628 | 1.628 | 0.651 |
| FFFTP | upload | 7.538 | 0.001 | 0.001 | 0.001 | 1.652 |
| FFFTP | download | 6.525 | 0.001 | 0.001 | 0.001 | 1.337 |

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
    Hash      : 013B6099E87091B2414A83CD23625CFF9ACF84B9D99082FFE5065705A377C3D9
    Path      : D:\a\ftpdx-benchmark\ftpdx-benchmark\upstream-ffftp\Release\x64\ffftp.exe

**ffftp-compiler-mode.txt**

    /permissive (FFFTP compatibility retry)


Setup or automation failures are not product performance failures. All attempts are retained. See summary.json, results.json, source/build evidence and per-run manifests.

## Comparison charts / 比較グラフ

![Upload median and range](upload.svg)

![Download median and range](download.svg)
