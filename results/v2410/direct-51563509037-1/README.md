# FTPDX v2.4.10 — direct loopback GUI comparison

# GUI benchmark / GUI性能比較

Validated / 検証成立

Actual GUI-to-GUI, same runner, fresh destination, loopback FTP, 525 files / 18,000,000 bytes. Five verified scored trials per product/direction. AI-authored, developer-commissioned test, not independent certification.

同一runnerの完成品GUI同士。全件SHA-256照合とGUI完了表示を必須とする。CLI/Core測定を混在させない。

Actions: https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/51563509037

| Client | Direction | Verified/attempted | Median s | Min s | Max s |
|---|---|---:|---:|---:|---:|
| FTPDX | upload | 5/5 | 8.565 | 8.396 | 8.726 |
| FTPDX | download | 5/5 | 5.425 | 5.352 | 5.724 |
| FFFTP | upload | 5/5 | 7.545 | 7.529 | 7.695 |
| FFFTP | download | 5/5 | 6.623 | 6.438 | 6.655 |
| WinSCP | upload | 5/5 | 5.356 | 5.221 | 5.520 |
| WinSCP | download | 5/5 | 5.460 | 5.412 | 5.550 |
| FileZilla | upload | 5/5 | 4.533 | 4.477 | 4.610 |
| FileZilla | download | 5/5 | 4.543 | 4.503 | 4.552 |

## Preflight / 事前検証

- FTPDX upload: verified_gui; 
- FFFTP upload: verified_gui; 
- WinSCP upload: verified_gui; 
- FileZilla upload: verified_gui; 
- FTPDX download: verified_gui; 
- FFFTP download: verified_gui; 
- WinSCP download: verified_gui; 
- FileZilla download: verified_gui; 

## Environment and source provenance / 測定環境・ソース証跡

OS: Windows-2022Server-10.0.20348-SP0

Run: 51563509037

Harness commit: f396c18557881e6f05e5e50c61be3b8ea364d19d

Mode: fresh profiles; foreground native GUI; isolated FTP and binary

The measured interval includes native GUI initiation and confirmation, when present, through observed completion. Connection and initial selection are outside timing. No Internet-speed or universal ranking claim.

**binaries.sha256.txt**

    Algorithm : SHA256
    Hash      : E407CFBCB58B69B30CC50CAC88445569EA279EBD1CCA7627BF79C0994EF3E306
    Path      : D:\a\ftpdx-benchmark\ftpdx-benchmark\upstream\bin\Release\net10.0-windows\FTPDX.exe
    
    Algorithm : SHA256
    Hash      : 3583E589E685DB913C2B8186FBF3D0BBC051C0A7F5FFA5CFB7A301FC58B116FB
    Path      : D:\a\ftpdx-benchmark\ftpdx-benchmark\upstream-ffftp\Release\x64\ffftp.exe

**ffftp-compiler-mode.txt**

    /permissive (FFFTP compatibility retry)

**ffftp-source.txt**

    c0347d1d6cdeccc4a58d7b0600488a456bacb4d3

**ftpdx-source.txt**

    425e19ab5123519c0414b278816fd3578128b8df

**harness-source.txt**

    b313d7819cc9ac3777c935c4d88d002867582186


Setup or automation failures are not product performance failures. All attempts are retained. See summary.json, results.json, source/build evidence and per-run manifests.

## Comparison charts / 比較グラフ

![Upload median and range](upload.svg)

![Download median and range](download.svg)

## Configuration and limitations / 比較条件

Direct loopback; engineering reference, not Internet performance.

FTPDX v2.4.10 and FFFTP: pinned source builds. WinSCP 6.7.2 and FileZilla 3.72.1: pinned signature-validated distributions. Fresh profiles and destinations, plain FTP, native GUI default settings (not equal concurrency). FTPDX Auto-Command 2.0 defaults ON; no claim of isolated Auto-Command effect. No overwrite/backup workload. Different runners for direct and WAN; compare clients only within each cohort.
