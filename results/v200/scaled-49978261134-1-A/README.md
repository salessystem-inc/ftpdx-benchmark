# GUI benchmark / GUI性能比較

Validated / 検証成立

Actual GUI-to-GUI, same runner, fresh destination, direct loopback FTP, dataset A: 525 files / 18,000,000 bytes. Five verified scored trials per product/direction. AI-authored, developer-commissioned test, not independent certification.

同一runnerの完成品GUI同士。全件SHA-256照合とGUI完了表示を必須とする。CLI/Core測定を混在させない。

Actions: https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/49978261134

| Client | Direction | Verified/attempted | Median s | Min s | Max s |
|---|---|---:|---:|---:|---:|
| FTPDX-v1.9.0 | upload | 5/5 | 8.916 | 8.878 | 8.945 |
| FTPDX-v1.9.0 | download | 5/5 | 5.302 | 5.240 | 5.343 |
| FTPDX-v2.0.0 | upload | 5/5 | 8.541 | 8.467 | 8.672 |
| FTPDX-v2.0.0 | download | 5/5 | 5.254 | 5.209 | 5.296 |
| FFFTP | upload | 5/5 | 7.549 | 7.336 | 7.556 |
| FFFTP | download | 5/5 | 6.616 | 6.420 | 6.649 |

## Diagnostic observation costs (not adjusted speed)

Ready means observed path/size equality, not hash completion. Final positive marker-query duration is measured observer cost; product may finish during the query. Never subtract it to produce an adjusted ranking.

| Client | Direction | Ready median s | Final marker query median s | All marker queries median s | GUI-minus-ready median s | All path scans median s |
|---|---|---:|---:|---:|---:|---:|
| FTPDX-v1.9.0 | upload | 6.533 | 2.370 | 2.370 | 2.370 | 2.015 |
| FTPDX-v1.9.0 | download | 3.231 | 2.036 | 2.036 | 2.036 | 0.977 |
| FTPDX-v2.0.0 | upload | 6.273 | 2.283 | 2.283 | 2.283 | 1.950 |
| FTPDX-v2.0.0 | download | 3.220 | 2.033 | 2.033 | 2.033 | 0.991 |
| FFFTP | upload | 7.531 | 0.002 | 0.002 | 0.002 | 2.346 |
| FFFTP | download | 6.615 | 0.001 | 0.001 | 0.001 | 1.938 |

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
    Hash      : C9CA584785DA0FB1203DEF67E6CA33233E7E9A0DEFDEAA5E57C6117443F804E9
    Path      : D:\a\ftpdx-benchmark\ftpdx-benchmark\upstream-ffftp\Release\x64\ffftp.exe

**ffftp-compiler-mode.txt**

    /permissive (FFFTP compatibility retry)


Setup or automation failures are not product performance failures. All attempts are retained. See summary.json, results.json, source/build evidence and per-run manifests.

## Comparison charts / 比較グラフ

![Upload median and range](upload.svg)

![Download median and range](download.svg)
