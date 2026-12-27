# free5GC 主備高可用性實驗

本專題在單節點 Kubernetes 環境中驗證 AMF、SMF、UPF 接手及 MongoDB 切換，並提供 [N4 雙路徑實驗](ha/k8s/N4_PATH_HA.md)。各批次結果與限制見[期末成果](ha/final/README.md)。

## 取得與建置

本版整合自 [wuyodi/free5gc-Final-PJ 的 main](https://github.com/wuyodi/free5gc-Final-PJ/commit/c2f77f3eace341b198e64616aa44756ba53f120b)。15 個 NF 與 webconsole 的完整原始碼已納入本庫，直接 clone 即可。[SOURCES.lock](SOURCES.lock) 每列依序記錄目錄、原始 commit、Git tree 與來源網址。

在 Linux 使用 Go 1.26.2、Git、Make、Bash 及 Python 3.10 以上版本。以下指令建置 10 個實驗用 NF、N2 relay 及 AMF 主備執行檔，並執行本機測試。

```bash
git clone https://github.com/ki225/free5gc-ab-ha.git
cd free5gc-ab-ha
make verify-sources
make local-ha
python3 -B -m unittest discover -s ha
python3 -B -m unittest discover -s ha/person4
```

`make verify-sources` 會檢查 16 個目錄的 Git tree、已追蹤的修改及子模組連結。PR 和手動執行的 GitHub Actions 會檢查本庫並執行 HA 回歸測試。原本依賴官方自架主機的工作流程保留在 `.github/upstream/`。

使用 `make nfs` 可編譯全部 15 個 NF。建置 `make webconsole` 另需 Node.js 22 與 Corepack。安裝 PyYAML 和 Helm 後，可執行 `python3 -B -m unittest discover -s ha/k8s` 測試 N4 路徑與 Helm 範本。

完整部署需要獨立 VM、指定映像與 gtp5g 0.9.5，請依[部署手冊](ha/person4/README.md)執行。`fresh --variant ha` 會核對實驗用 NF 的版本，在建置期間套用 CHF 補丁並還原。單獨執行 `make local-ha` 只建置原始版本。下列歷史報告的結果對應各自標示的實測版本。

## free5GC HA 期末交付｜2026-12-13

[全組成果與限制](ha/final/README.md) · [期末簡報](ha/final/free5GC-HA.pdf) · [書面報告](ha/final/free5GC-report.pdf) · [部署手冊](ha/person4/README.md) · [展示流程](ha/final/DEMO.md)

本分支整合單節點 Active/Backup 程式與驗證工具。原版 A/B 控制組兩次中止，完整 60 案使用 CHF 修補基準版。各批次的實測版本與限制請見全組成果。

### 歷史紀錄｜單 VM HA 專題進度（2026-12-08）

先看 [分享入口與版本](ha/SHARE.md)、[目前進度](ha/CURRENT.md)、[專題報告](ha/SCHOOL_REPORT.md)、[原版對照](ha/BASELINE_COMPARISON.md)。
本分支是單 VM 程序級 active／backup 展示，仍在開發；與 `ansible-helm` 的雙節點 SSET 部署是不同驗證範圍。

<p align="center">
<a href="https://free5gc.org"><img width="40%" src="https://forum.free5gc.org/uploads/default/original/1X/324695bfc6481bd556c11018f2834086cf5ec645.png" alt="free5GC"/></a>
</p>

<p align="center">
<a href="https://github.com/free5gc/free5gc/releases"><img src="https://img.shields.io/github/v/release/free5gc/free5gc?color=orange" alt="Release"/></a>
<a href="https://github.com/free5gc/free5gc/blob/master/LICENSE.txt"><img src="https://img.shields.io/github/license/free5gc/free5gc?color=blue" alt="License"/></a>
<a href="https://forum.free5gc.org"><img src="https://img.shields.io/discourse/topics?server=https%3A%2F%2Fforum.free5gc.org&color=lightblue" alt="Forum"/></a>
<a href="https://www.codefactor.io/repository/github/free5gc/free5gc"><img src="https://www.codefactor.io/repository/github/free5gc/free5gc/badge" alt="CodeFactor" /></a>
<a href="https://goreportcard.com/report/github.com/free5gc/free5gc"><img src="https://goreportcard.com/badge/github.com/free5gc/free5gc" alt="Go Report Card" /></a>
<a href="https://github.com/free5gc/free5gc/pulls"><img src="https://img.shields.io/badge/PRs-Welcome-brightgreen" alt="PRs Welcome"/></a>
<a href="https://www.bestpractices.dev/projects/9435"><img src="https://www.bestpractices.dev/projects/9435/badge"></a>
</p>

## What is free5GC

The free5GC (a Linux Foundation project) is an open-source project for 5th generation (5G) mobile core networks. The ultimate goal of this project is to implement the 5G core network (5GC) defined in 3GPP Release 15 (R15) and beyond.

For more information, please refer to [free5GC official site](https://free5gc.org/).

## Documentation

For document, please refer to [free5gc.org/guide/](https://free5gc.org/guide/).

## Discussion

For questions and support please use the [official forum](https://forum.free5gc.org). The issue list of this repo is exclusively for bug reports and feature requests.

## Contributing

We welcome you for contribution via [GitHub Pull Request](https://github.com/free5gc/free5gc/pulls).

## Release Note

Detailed changes for each release are documented in the [release notes](https://github.com/free5gc/free5gc/releases).

## License

free5GC is now under [Apache 2.0](https://github.com/free5gc/free5gc/blob/master/LICENSE.txt) license.

