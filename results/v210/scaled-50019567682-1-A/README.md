# GUI benchmark / GUI性能比較

Validated / 検証成立

Actual GUI-to-GUI, same runner, fresh destination, direct loopback FTP, dataset A: 525 files / 18,000,000 bytes. Five verified scored trials per product/direction. AI-authored, developer-commissioned test, not independent certification.

同一runnerの完成品GUI同士。全件SHA-256照合とGUI完了表示を必須とする。CLI/Core測定を混在させない。

Actions: https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/50019567682

| Client | Direction | Verified/attempted | Median s | Min s | Max s |
|---|---|---:|---:|---:|---:|
| FTPDX-v2.0.0 | upload | 5/5 | 6.252 | 6.186 | 6.446 |
| FTPDX-v2.0.0 | download | 5/5 | 4.386 | 4.327 | 4.416 |
| FTPDX-v2.1.0 | upload | 5/5 | 5.914 | 5.896 | 6.000 |
| FTPDX-v2.1.0 | download | 5/5 | 4.374 | 4.281 | 4.704 |
| FFFTP | upload | 5/5 | 7.501 | 7.423 | 7.564 |
| FFFTP | download | 5/5 | 6.664 | 6.523 | 6.704 |

## Diagnostic observation costs (not adjusted speed)

Ready means observed path/size equality, not hash completion. Final positive marker-query duration is measured observer cost; product may finish during the query. Never subtract it to produce an adjusted ranking.

| Client | Direction | Ready median s | Final marker query median s | All marker queries median s | GUI-minus-ready median s | All path scans median s |
|---|---|---:|---:|---:|---:|---:|
| FTPDX-v2.0.0 | upload | 4.484 | 1.774 | 1.774 | 1.774 | 0.882 |
| FTPDX-v2.0.0 | download | 2.796 | 1.531 | 1.531 | 1.531 | 0.459 |
| FTPDX-v2.1.0 | upload | 4.196 | 1.794 | 1.794 | 1.794 | 0.790 |
| FTPDX-v2.1.0 | download | 2.817 | 1.596 | 1.596 | 1.596 | 0.501 |
| FFFTP | upload | 7.500 | 0.001 | 0.001 | 0.001 | 1.437 |
| FFFTP | download | 6.663 | 0.001 | 0.001 | 0.001 | 1.181 |

## Preflight / 事前検証

- FTPDX-v2.0.0 upload: verified_gui; 
- FTPDX-v2.1.0 upload: verified_gui; 
- FFFTP upload: verified_gui; 
- FTPDX-v2.0.0 download: verified_gui; 
- FTPDX-v2.1.0 download: verified_gui; 
- FFFTP download: verified_gui; 

## Environment and source provenance / 測定環境・ソース証跡

OS: Windows-2022Server-10.0.20348-SP0

Run: 50019567682

Harness commit: dfa76d14eb35a1733512b62cbb86ac8c642b8fd2

Mode: fresh profiles, factory defaults except explicit isolated FTP and binary

The measured interval includes native GUI initiation and confirmation, when present, through observed completion. Connection and initial selection are outside timing. No Internet-speed or universal ranking claim.

**FFFTP-source.txt**

    c0347d1d6cdeccc4a58d7b0600488a456bacb4d3

**FTPDX-v2.0.0-source.txt**

    7ce605882ce3a1cd97fe8bd6df0d65506484392a

**FTPDX-v2.1.0-source.txt**

    4af96c62939cfda75f2d6c757770b18065d61703

**binaries.sha256.txt**

    Algorithm : SHA256
    Hash      : BE8274389311E6C3BB86FFEEB981265625F96D872584B8975F1605675CAEB12D
    Path      : D:\a\ftpdx-benchmark\ftpdx-benchmark\upstream\bin\Release\net10.0-windows\FTPDX.exe
    
    Algorithm : SHA256
    Hash      : 9370F53366729455345DD45A08CBEEF1E84A440A977502AF5748251562D89565
    Path      : D:\a\ftpdx-benchmark\ftpdx-benchmark\upstream-v210\bin\Release\net10.0-windows\FTPDX.exe
    
    Algorithm : SHA256
    Hash      : 828D0CCB09C80D76D846EAFB859D2A745C069060548A67BC9B7E06CC34608EA8
    Path      : D:\a\ftpdx-benchmark\ftpdx-benchmark\upstream-ffftp\Release\x64\ffftp.exe

**ffftp-compiler-mode.txt**

    /permissive (FFFTP compatibility retry)


Setup or automation failures are not product performance failures. All attempts are retained. See summary.json, results.json, source/build evidence and per-run manifests.

## Comparison charts / 比較グラフ

![Upload median and range](upload.svg)

![Download median and range](download.svg)
