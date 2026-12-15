# Engineering pilot / 技術検証

The first executable pilot is deliberately a separate Linux loopback cohort: FTPDX Core adapter (unmodified public Core source at v1.7.11 commit b909200b199aaf571b9f6c3cc36029317c54b458) and the actual lftp Ubuntu package. lftp is not built from source in this pilot. The adapter is not FTPDX's desktop GUI. Requested parallelism 1 and 4, fresh destination and profile, dataset A, upload and download, five scored repetitions each, alternating order. External process timing includes startup and connection. No artificial WAN latency. Exact SHA-256 manifest comparison after timing. No product ranking or general speed claims. All scored outcomes are retained; CI archives evidence and attempts to publish a prerelease.

初回はLinux・ループバック限定の技術検証であり、GUI製品比較とは分離します。FTPDX公開Coreを独自ビルドし、lftpはUbuntuの実製品パッケージを取得します。要求並列数1・4、アップロード・ダウンロード各5回、全ファイル照合。実並列数、CPU・メモリの時系列、WAN、FTPS/SFTP、GUI製品比較は未実装です。Actionsの実行結果を確認して初めて実測として扱います。
