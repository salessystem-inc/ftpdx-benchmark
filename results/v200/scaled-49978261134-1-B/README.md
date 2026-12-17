# GUI benchmark / GUI性能比較

Validated / 検証成立

Actual GUI-to-GUI, same runner, fresh destination, direct loopback FTP, dataset B: 5,000 files / 180,000,000 bytes. Five verified scored trials per product/direction. AI-authored, developer-commissioned test, not independent certification.

同一runnerの完成品GUI同士。全件SHA-256照合とGUI完了表示を必須とする。CLI/Core測定を混在させない。

Actions: https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/49978261134

| Client | Direction | Verified/attempted | Median s | Min s | Max s |
|---|---|---:|---:|---:|---:|
| FTPDX-v1.9.0 | upload | 5/5 | 42.453 | 41.314 | 45.720 |
| FTPDX-v1.9.0 | download | 5/5 | 30.198 | 27.511 | 36.349 |
| FTPDX-v2.0.0 | upload | 5/5 | 41.749 | 39.973 | 44.221 |
| FTPDX-v2.0.0 | download | 5/5 | 27.417 | 25.042 | 35.308 |
| FFFTP | upload | 5/5 | 65.335 | 65.188 | 66.454 |
| FFFTP | download | 5/5 | 48.491 | 47.681 | 50.969 |

## Diagnostic observation costs (not adjusted speed)

Ready means observed path/size equality, not hash completion. Final positive marker-query duration is measured observer cost; product may finish during the query. Never subtract it to produce an adjusted ranking.

| Client | Direction | Ready median s | Final marker query median s | All marker queries median s | GUI-minus-ready median s | All path scans median s |
|---|---|---:|---:|---:|---:|---:|
| FTPDX-v1.9.0 | upload | 34.638 | 4.671 | 6.070 | 7.666 | 25.275 |
| FTPDX-v1.9.0 | download | 25.707 | 4.628 | 4.762 | 4.762 | 16.134 |
| FTPDX-v2.0.0 | upload | 33.542 | 4.466 | 6.221 | 8.024 | 24.912 |
| FTPDX-v2.0.0 | download | 22.744 | 4.602 | 4.602 | 4.602 | 14.826 |
| FFFTP | upload | 65.334 | 0.001 | 0.001 | 0.001 | 42.557 |
| FFFTP | download | 48.490 | 0.001 | 0.001 | 0.001 | 29.622 |

## Preflight / 事前検証

- FTPDX-v1.9.0 upload: verified_gui; 
- FTPDX-v2.0.0 upload: verified_gui; 
- FFFTP upload: verified_gui; 
- FTPDX-v1.9.0 download: verified_gui; 
- FTPDX-v2.0.0 download: verified_gui; 
- FFFTP download: verified_gui; 

## Environment and source provenance / 測定環境・ソース証跡

OS: Windows-2022Server-10.0.20348-SP0

Run: 49978261134

Harness commit: 1b583e6e96996b594a63093d2a4e3bbadd5c95de

Mode: fresh profiles, factory defaults except explicit isolated FTP and binary

The measured interval includes native GUI initiation and confirmation, when present, through observed completion. Connection and initial selection are outside timing. No Internet-speed or universal ranking claim.

**FFFTP-source.txt**

    c0347d1d6cdeccc4a58d7b0600488a456bacb4d3

**FTPDX-v1.9.0-source.txt**

    738ec0486cdcc4f51aadb77df403e3a47b092de3

**FTPDX-v2.0.0-source.txt**

    7ce605882ce3a1cd97fe8bd6df0d65506484392a

**binaries.sha256.txt**

    Algorithm : SHA256
    Hash      : 6F3B9C94C1758A46A31F3733FE32818512A0DDE0E148FC3619706B68FC007045
    Path      : D:\a\ftpdx-benchmark\ftpdx-benchmark\upstream\bin\Release\net10.0-windows\FTPDX.exe
    
    Algorithm : SHA256
    Hash      : BE8274389311E6C3BB86FFEEB981265625F96D872584B8975F1605675CAEB12D
    Path      : D:\a\ftpdx-benchmark\ftpdx-benchmark\upstream-v190\bin\Release\net10.0-windows\FTPDX.exe
    
    Algorithm : SHA256
    Hash      : 2FDD9DD8E5DAF57493B5D719A282D2F5D039460C677CA431C360DB0ED706E8AB
    Path      : D:\a\ftpdx-benchmark\ftpdx-benchmark\upstream-ffftp\Release\x64\ffftp.exe

**ffftp-compiler-mode.txt**

    /permissive (FFFTP compatibility retry)


Setup or automation failures are not product performance failures. All attempts are retained. See summary.json, results.json, source/build evidence and per-run manifests.

## Comparison charts / 比較グラフ

![Upload median and range](upload.svg)

![Download median and range](download.svg)
