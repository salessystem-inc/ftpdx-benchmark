# GUI benchmark / GUI性能比較

Validated / 検証成立

Actual GUI-to-GUI, same runner, fresh destination, direct loopback FTP, dataset E: 10,000 files / 1,000,000,000 bytes. Five verified scored trials per product/direction. AI-authored, developer-commissioned test, not independent certification.

同一runnerの完成品GUI同士。全件SHA-256照合とGUI完了表示を必須とする。CLI/Core測定を混在させない。

Actions: https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/49978261134

| Client | Direction | Verified/attempted | Median s | Min s | Max s |
|---|---|---:|---:|---:|---:|
| FTPDX-v1.9.0 | upload | 5/5 | 122.004 | 116.748 | 150.696 |
| FTPDX-v1.9.0 | download | 5/5 | 72.265 | 71.193 | 72.954 |
| FTPDX-v2.0.0 | upload | 5/5 | 146.977 | 113.764 | 147.606 |
| FTPDX-v2.0.0 | download | 5/5 | 72.741 | 70.568 | 74.769 |
| FFFTP | upload | 5/5 | 182.114 | 179.760 | 185.614 |
| FFFTP | download | 5/5 | 119.435 | 117.900 | 121.581 |

## Diagnostic observation costs (not adjusted speed)

Ready means observed path/size equality, not hash completion. Final positive marker-query duration is measured observer cost; product may finish during the query. Never subtract it to produce an adjusted ranking.

| Client | Direction | Ready median s | Final marker query median s | All marker queries median s | GUI-minus-ready median s | All path scans median s |
|---|---|---:|---:|---:|---:|---:|
| FTPDX-v1.9.0 | upload | 98.321 | 14.629 | 16.840 | 23.157 | 86.277 |
| FTPDX-v1.9.0 | download | 54.867 | 14.600 | 15.447 | 17.600 | 45.393 |
| FTPDX-v2.0.0 | upload | 123.459 | 14.634 | 17.254 | 23.307 | 84.788 |
| FTPDX-v2.0.0 | download | 54.633 | 14.520 | 15.785 | 19.825 | 46.172 |
| FFFTP | upload | 182.112 | 0.001 | 0.001 | 0.002 | 152.190 |
| FFFTP | download | 119.433 | 0.001 | 0.001 | 0.002 | 92.114 |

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
    Hash      : D664DFC317C428C950EB5E8C6C9397DFF68949D25018372AFBC00BC884DA81EF
    Path      : D:\a\ftpdx-benchmark\ftpdx-benchmark\upstream-ffftp\Release\x64\ffftp.exe

**ffftp-compiler-mode.txt**

    /permissive (FFFTP compatibility retry)


Setup or automation failures are not product performance failures. All attempts are retained. See summary.json, results.json, source/build evidence and per-run manifests.

## Comparison charts / 比較グラフ

![Upload median and range](upload.svg)

![Download median and range](download.svg)
