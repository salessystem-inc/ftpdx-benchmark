# GUI benchmark / GUI性能比較

Validated / 検証成立

Actual GUI-to-GUI, same runner, fresh destination, direct loopback FTP, dataset B: 5,000 files / 180,000,000 bytes. Five verified scored trials per product/direction. AI-authored, developer-commissioned test, not independent certification.

同一runnerの完成品GUI同士。全件SHA-256照合とGUI完了表示を必須とする。CLI/Core測定を混在させない。

Actions: https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/50019567682

| Client | Direction | Verified/attempted | Median s | Min s | Max s |
|---|---|---:|---:|---:|---:|
| FTPDX-v2.0.0 | upload | 5/5 | 42.990 | 41.680 | 70.961 |
| FTPDX-v2.0.0 | download | 5/5 | 31.771 | 29.697 | 41.978 |
| FTPDX-v2.1.0 | upload | 5/5 | 38.733 | 37.279 | 39.438 |
| FTPDX-v2.1.0 | download | 5/5 | 31.558 | 30.601 | 39.562 |
| FFFTP | upload | 5/5 | 65.034 | 64.725 | 67.074 |
| FFFTP | download | 5/5 | 49.244 | 48.555 | 49.472 |

## Diagnostic observation costs (not adjusted speed)

Ready means observed path/size equality, not hash completion. Final positive marker-query duration is measured observer cost; product may finish during the query. Never subtract it to produce an adjusted ranking.

| Client | Direction | Ready median s | Final marker query median s | All marker queries median s | GUI-minus-ready median s | All path scans median s |
|---|---|---:|---:|---:|---:|---:|
| FTPDX-v2.0.0 | upload | 34.554 | 4.412 | 6.147 | 8.073 | 24.688 |
| FTPDX-v2.0.0 | download | 27.219 | 4.551 | 4.551 | 4.552 | 16.782 |
| FTPDX-v2.1.0 | upload | 30.814 | 4.516 | 6.337 | 8.302 | 22.277 |
| FTPDX-v2.1.0 | download | 26.131 | 4.542 | 5.048 | 5.804 | 16.788 |
| FFFTP | upload | 65.033 | 0.001 | 0.001 | 0.001 | 42.257 |
| FFFTP | download | 49.243 | 0.001 | 0.001 | 0.001 | 29.577 |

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
    Hash      : 8E10E0164F38D9B48FFF07248F777EFCB201301309D2B958BCF131F84580DF77
    Path      : D:\a\ftpdx-benchmark\ftpdx-benchmark\upstream-ffftp\Release\x64\ffftp.exe

**ffftp-compiler-mode.txt**

    /permissive (FFFTP compatibility retry)


Setup or automation failures are not product performance failures. All attempts are retained. See summary.json, results.json, source/build evidence and per-run manifests.

## Comparison charts / 比較グラフ

![Upload median and range](upload.svg)

![Download median and range](download.svg)
