# GUI benchmark / GUI性能比較

Validated / 検証成立

Actual GUI-to-GUI, same runner, fresh destination, loopback FTP, 525 files / 18,000,000 bytes. Five verified scored trials per product/direction. AI-authored, developer-commissioned test, not independent certification.

同一runnerの完成品GUI同士。全件SHA-256照合とGUI完了表示を必須とする。CLI/Core測定を混在させない。

Actions: https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/49718983388

| Client | Direction | Verified/attempted | Median s | Min s | Max s |
|---|---|---:|---:|---:|---:|
| FTPDX | upload | 5/5 | 15.377 | 14.991 | 15.556 |
| FTPDX | download | 5/5 | 28.388 | 27.672 | 30.033 |
| FFFTP | upload | 5/5 | 7.430 | 7.316 | 7.453 |
| FFFTP | download | 5/5 | 6.170 | 6.161 | 6.189 |

## Preflight / 事前検証

- FTPDX upload: verified_gui; 
- FFFTP upload: verified_gui; 
- FTPDX download: verified_gui; 
- FFFTP download: verified_gui; 

## Environment and source provenance / 測定環境・ソース証跡

OS: Windows-2022Server-10.0.20348-SP0

Run: 49718983388

Harness commit: a23cc0ade59f61804bc1181f9b4263b1f723a32b

Mode: factory defaults except explicit isolated FTP and binary transfer

The measured interval includes native GUI initiation and confirmation, when present, through observed completion. Connection and initial selection are outside timing. No Internet-speed or universal ranking claim.

**binaries.sha256.txt**

    Algorithm : SHA256
    Hash      : 2C2054C65FB6E50308A706E15AD1026786897B5444A94FAAC0C1F628FC1EBDA8
    Path      : D:\a\ftpdx-benchmark\ftpdx-benchmark\upstream\bin\Release\net10.0-windows\FTPDX.exe
    
    Algorithm : SHA256
    Hash      : 329D5DB4D492952F45B6483865021E7708A6629AA92EBCED5A4E150B7E7A723E
    Path      : D:\a\ftpdx-benchmark\ftpdx-benchmark\upstream-ffftp\Release\x64\ffftp.exe

**ffftp-compiler-mode.txt**

    /permissive (FFFTP compatibility retry)

**ffftp-source.txt**

    c0347d1d6cdeccc4a58d7b0600488a456bacb4d3

**ftpdx-source.txt**

    b909200b199aaf571b9f6c3cc36029317c54b458


Setup or automation failures are not product performance failures. All attempts are retained. See summary.json, results.json, source/build evidence and per-run manifests.

## Comparison charts / 比較グラフ

![Upload median and range](upload.svg)

![Download median and range](download.svg)
