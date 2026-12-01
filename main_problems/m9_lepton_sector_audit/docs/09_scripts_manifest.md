# M9 docs/09 — scripts 清冊（八步 ①）

> 目的：逐支列「產物 data」與「對應文檔節」，令任何數字可追溯到腳本（`docs/08` A1–A4 機核）。
> 判準：**每支正典腳本自寫 `data/run_NN.log`**（非只寫 json）⟹ 其檢查計入 ledger。
> ⚠️ 實況：`01`–`07` 之 log 由**外層 `>` 重定向**產生（非腳本自寫），內容等同；`08`、`10`–`12` 為自寫 `Tee`。此差異屬實作形式，已於 `docs/08` §三 誠實標記。

## 一、正典（L1，**11 支**；ledger **146** 檢查）

| # | 腳本 | 作用 | 產物 | 檢查 | 文檔節 |
|:-:|:--|:--|:--|:--:|:--|
| 01 | `01_p1_p2_sigma.py` | P1/P2 權威精度 ＋ 三聲稱 σ 級距；CODATA 2022 直接比；`derived_doc`（γ₁/γ₇、圓整變體、5σ %、粗化因子） | `data/01_p1_p2_sigma.json`、`run_01.log` | 12/12 | `docs/01` |
| 02 | `02_phi_lock.py` | R2 `K_φ` 成員資格、格點殘差、族密度（解析＋MC 10⁷）、上游 primary-source 審計；`cell_pct`／`half_cell_pct`／`quarter_cell_pct`／`p_mc_pct` | `data/02_phi_lock.json`、`run_02.log` | 12/12 | `docs/02` |
| 03 | `03_language_consistency.py` | R3 加法 artifact（`b` 可加性）、`CAP`、L0 最近鄰、可證偽性判準 | `data/03_language.json`、`run_03.log` | 3/3 | `docs/03` |
| 04 | `04_spectral_uniqueness.py` | R4 語法凍結、`dof` 階梯、位元預算、holdout（`rel_u`）、`look_elsewhere` | `data/04_spectral.json`、`run_04.log` | 2/2 | `docs/04` |
| 05 | `05_doc_crosscheck.py` | 文檔 × 數據交叉核（52 項 headline 數字） | `data/05_doc_crosscheck.json`、`run_05.log` | 52/52 | `docs/01`–`docs/07` |
| 06 | `06_numerator_derivation.py` | R6：域分離定理、整數級 σ 表、選擇律 no-go、表達式空間飽和、單階梯 no-go | `data/06_numerator_derivation.json`、`run_06.log` | 18/18 | `docs/06` |
| 07 | `07_m15_phi_power_vs_gamma.py` | M15 handoff：√5 扇區重算、`φ^x ∈ ℚ(√5) ⟺ x ∈ ℤ`、`/90`·`/45` 撞擊集 `⊆ {±2,±4}`（**非**「0 撞擊」；見 `docs/07` §八 更正）、M15 目錄實掃（E1a 質量禁區／E1b 吸收檔分流） | `data/07_m15_handoff.json`、`run_07.log` | 13/13 | `docs/07` |
| 10 | `10_global_nogo.py` | 分類定理（`ord ∈ {5,10}`）＋ `φ(d) ≤ 4` 完備性 ＋ 扇區 9 值池 ＋ 範數類不變量 ＋ `/88` 乘性結構掃描（T-A…T-F，16/16） | `data/10_global_nogo.json`、`run_10.log` | 16/16 | `docs/10` |
| 11 | `11_carrier_census.py` | 載體普查 `N = 6..180`：存在性 ⟺ `5 ｜ N`、指數集分層（`T1–T7`，7/7） | `data/11_carrier_census.json`、`run_11.log` | 7/7 | `docs/11` |
| 12 | `12_arith_closure.py` | 算術封閉性四運算判準（比值／積／差／和；`A1–A5`，6/6） | `data/12_arith_closure.json`、`run_12.log` | 6/6 | `docs/12` |
| 13 | `13_composite_closure.py` | 三值組合六形式 × φ-冪（`K1–K6`，5/5）；0-bit 定量 ＋ 兩結構零 | `data/13_composite_closure.json`、`run_13.log` | 5/5 | `docs/13` |

## 二、審計（非正典，不入 ledger）

| # | 腳本 | 作用 | 產物 | 文檔 |
|:-:|:--|:--|:--|:--|
| 08 | `08_audit_verify.py` | **23** 項判據（A1–A11a、H1–H4、G1–G4、T1）；自寫 log | `data/08_audit_verify.json`、`run_08.log` | `docs/08` |

> 編號 **09** 保留給本清冊（`docs/09`），故 `scripts/` 無 `09_*`；編號不重排（避免斷鏈）。

## 三、一次性探針（`scripts/oneoff/probes_m9/`，doc-only，不入 L1）

| 探針 | 作用 | 產物 |
|:--|:--|:--|
| `probe_orphan_source.py` | 孤兒數值溯源（同值候選，含自指排除） | 只印 stdout（`data/probe_orphan_source.log`） |
| `probe_orphan_context.py` | 孤兒上下文（檔／行／文句／候選） | 只印 stdout（`data/probe_orphan_context.log`） |

## 四、缺口誠實聲明

1. 兩支探針屬**過程工具**，不寫 JSON —— 其輸出（孤兒清單）已被 `docs/08` §三 以定性方式記錄；事後補寫 JSON 會構成回溯污染，故不補。
2. 本記錄無 runtime 大檔（無 `.npy`／`.fits`）；`data/` 全部為 JSON／log，均入庫範圍。
3. `scripts/08` 之自身 JSON log 屬 meta，`docs/08` A3 對其作排除（固定點程序），非漏報。

## 五、水位

- **L1**：7 支（01–07）｜**ledger 111/111**（12＋12＋3＋2＋52＋18＋12）
- **審計**：`scripts/08`，判詞見 `data/08_audit_verify.json`
- **探針**：2 支（doc-only）
