# FTPDX v2.4.10 — 30 ms WAN GUI comparison

# WAN v0.5 GUI comparison / WAN再現GUI比較

**Added TCP stream latency: 30 ms — application echo calibrated, not packet RTT**

TCP接続確立やパケット損失を再現するものではありません。

Validated / 検証成立

Actual GUI-to-GUI, same runner, fresh destination, loopback FTP, 525 files / 18,000,000 bytes. Five verified scored trials per product/direction. AI-authored, developer-commissioned test, not independent certification.

同一runnerの完成品GUI同士。全件SHA-256照合とGUI完了表示を必須とする。CLI/Core測定を混在させない。

Actions: https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/51563509037

| Client | Direction | Verified/attempted | Median s | Min s | Max s |
|---|---|---:|---:|---:|---:|
| FTPDX | upload | 5/5 | 31.190 | 30.871 | 31.252 |
| FTPDX | download | 5/5 | 18.310 | 18.038 | 18.506 |
| FFFTP | upload | 5/5 | 91.071 | 90.587 | 91.550 |
| FFFTP | download | 5/5 | 65.905 | 65.617 | 66.390 |
| WinSCP | upload | 5/5 | 110.447 | 109.260 | 111.493 |
| WinSCP | download | 5/5 | 80.945 | 80.434 | 81.335 |
| FileZilla | upload | 5/5 | 37.880 | 37.489 | 37.969 |
| FileZilla | download | 5/5 | 24.885 | 24.799 | 25.155 |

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
    Hash      : 3F00ADD1FB35ED55498A61F7602153DB031281699ADC07545F61335ABC477310
    Path      : D:\a\ftpdx-benchmark\ftpdx-benchmark\upstream-ffftp\Release\x64\ffftp.exe

**ffftp-compiler-mode.txt**

    /permissive (FFFTP compatibility retry)

**ffftp-source.txt**

    c0347d1d6cdeccc4a58d7b0600488a456bacb4d3

**ftpdx-source.txt**

    425e19ab5123519c0414b278816fd3578128b8df

**harness-source.txt**

    1de0e576747ac3cb4274bd4f6b82baaf51bd136b


Setup or automation failures are not product performance failures. All attempts are retained. See summary.json, results.json, source/build evidence and per-run manifests.

## Comparison charts / 比較グラフ

![Upload median and range](upload.svg)

![Download median and range](download.svg)

## Configuration and limitations / 比較条件

30 ms added TCP stream delay; before/after application-echo medians 31.962/31.961 ms; 65 ports calibrated before and after. Not packet RTT or live Internet (no bandwidth, jitter or loss emulation).

FTPDX v2.4.10 and FFFTP: pinned source builds. WinSCP 6.7.2 and FileZilla 3.72.1: pinned signature-validated distributions. Fresh profiles and destinations, plain FTP, native GUI default settings (not equal concurrency). FTPDX Auto-Command 2.0 defaults ON; no claim of isolated Auto-Command effect. No overwrite/backup workload. Different runners for direct and WAN; compare clients only within each cohort.
