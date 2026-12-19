# M21 docs/34 — 腳本清冊（scripts manifest）：27 正典支 ＋ 2 審計器

**日期**: 2026-12-04｜**用途**: 八步收尾 ① 之機械底稿 —— 逐支列「腳本 → 產物 json → canonical log → 對應文檔節」
**範圍**: `scripts/[0-9][0-9]_*.py` 共 **28 支**（其中 06、09 為審計器，不產生推導）

---

## §1 清冊（全部 28 支）

| # | 腳本 | 產物 json | log | 主要文檔節 |
|:--|:--|:--|:--|:--|
| 00 | `00_reproduction_gate.py` | `00_reproduction_gate.json` | `run_00.log` | `docs/00`／`docs/05`／`docs/26` |
| 01 | `01_a5_census_identity.py` | `01_a5_census.json` ⚠stem | `run_01.log` | `docs/01`（含 249 分解） |
| 02 | `02_cy3_pool_gate.py` | `02_cy3_pool_gate.json` | `run_02.log` | `docs/02` |
| 03 | `03_two_factor_audit.py` | `03_two_factor_audit.json` | `run_03.log` | `docs/03` |
| 04 | `04_derivation_graph.py` | `04_derivation_graph.json` | `run_04.log` | `docs/04` |
| 05 | `05_registry_and_dedup.py` | `05_registry_Nd.json` ⚠stem | `run_05.log` | `docs/05`（§6 快照語義） |
| 06 | `06_audit_counts.py` | `06_audit_counts.json` | `run_06.log` | 審計器（水位＋byte-identical） |
| 07 | `07_m22_intake.py` | `07_m22_intake.json` | `run_07.log` | `docs/06` |
| 08 | `08_br1_mechanism_verdict.py` | `08_br1_mechanism_verdict.json` | `run_08.log` | `docs/06`／`docs/26` |
| 09 | `09_full_audit.py` | `09_full_audit.json` | `run_09.log` | 審計器（全鏈／claim／五檔） |
| 10 | `10_da1_22_identity.py` | `10_da1_22_identity.json` | `run_10.log` | `docs/09` |
| 11 | `11_da2_h11_canonical.py` | `11_da2_h11_canonical.json` | `run_11.log` | `docs/09` |
| 12 | `12_da3_coarse_label.py` | `12_da3_coarse_label.json` | `run_12.log` | `docs/09` |
| 13 | `13_m24_receipt_verify.py` | `13_m24_receipt_verify.json` | `run_13.log` | `docs/10` |
| 14 | `14_sector_and_df4.py` | `14_sector_and_df4.json` | `run_14.log` | `docs/11`／`docs/12` |
| 15 | `15_br3_carrier_audit.py` | `15_br3_carrier_audit.json` | `run_15.log` | `docs/13` |
| 16 | `16_df5_selector.py` | `16_df5_selector.json` | `run_16.log` | `docs/14` |
| 17 | `17_ab2_prediction_gauge.py` | `17_ab2_prediction_gauge.json` | `run_17.log` | `docs/15`／`docs/16` |
| 18 | `18_ab3_ab4_n4.py` | `18_ab3_ab4_n4.json` | `run_18.log` | `docs/17`／`docs/18` |
| 19 | `19_numeric_registry.py` | `19_numeric_registry.json` | `run_19.log` | `docs/19`／`docs/21`（數值登記／孤兒閘） |
| 20 | `20_p91_discrimination.py` | `20_p91_discrimination.json` | `run_20.log` | `docs/20`／`docs/21` |
| 21 | `21_ab3_refutation.py` | `21_ab3_refutation.json` | `run_21.log` | `docs/22` |
| 22 | `22_ab2_single_functor_nogo.py` | `22_ab2_single_functor_nogo.json` | `run_22.log` | `docs/23`／`docs/24`／`docs/25` |
| 23 | `23_degree_audit.py` | `23_degree_audit.json` | `run_23.log` | `docs/27`／`docs/28`／`docs/31` |
| 24 | `24_degree_spectrum.py` | `24_degree_spectrum.json` | `run_24.log` | `docs/30` |
| 25 | `25_degree_closure.py` | `25_degree_closure.json` | `run_25.log` | `docs/32` |
| 26 | `26_ab1_wording_audit.py` | `26_ab1_wording_audit.json` | `run_26.log` | `docs/33` |
| 27 | `27_m27_quotient_audit.py` | `27_m27_quotient_audit.json` | `run_27.log` | `docs/33` §4（M27 商障礙獨立重算） |

**機械核**（本輪實測）：`scripts/*.py` = 28｜`data/*.json` = 28｜`data/run_*.log` = 28｜
每支 script 皆有對應 `run_NN.log`（缺 = 0）｜每份 json 皆有 producer（缺 = 0，見 §2 兩處 stem 例外）。

## §2 誠實缺口聲明

```
① stem 不對稱（2 處，**不改名**）：
   01_a5_census.json ↔ 01_a5_census_identity.py
   05_registry_Nd.json ↔ 05_registry_and_dedup.py
   原因：早期命名；`scripts/06` 之 PAIRS 用**顯式映射表**（非 stem 推導）⟹ 無實際風險。
   教訓（skill ①）：新支一律「腳本 basename = json basename = run_NN.log」，本記錄自 20 起已遵守。
② 無 scripts/oneoff／probes 目錄：本記錄之探針**全部升為正典支**（20–27），
   故無 oneoff 歸檔；查核者若見 oneoff 缺而報「探針未歸檔」屬誤報。
   ★ 範圍限制：外部 ckpt 目錄（`/home/wsl/idcm_ckpt`）在本 session 之 gate 讀取範圍外，
   未掃描；故「無外部探針」只可聲明為「本記錄 scripts/ 內無非正典支」，不作全域斷言。
③ 06／09 係審計器：不入「推導水位」，但**入** 06 自身之 PASS 計數（其檢查本身係閘）。
④ `data/` 另有 3 類非腳本產物：`run_*.log`（stdout 重定向）、`*.json` 之 checks 段、
   `snapshot` 元資料（05）；皆由對應支生成，無手寫數據。
```

## §3 逐支自寫 log 之核查

```
28/28 支皆有 data/run_NN.log（本輪 ls 實測）
05 之 log 由 shell 重定向產生（腳本自寫 json 為主）—— 已於 docs/26 §自查 記錄此差異
★ 嚴禁 driver 與腳本雙寫同一 log（NUL 位元組風險）：本記錄全部由 shell 重定向單一 writer
```

## §4 文檔 → 腳本 覆蓋（反向）

```
docs/00–33 共 34 份；每份之數字來源：
  已被 scripts 產出者：00–05、07–33（含 34 本檔為清冊，無新數）
  純裁決／預註冊類（無新數，只引既有 log）：06、10、13、19、22、23、24、25、26、27、28、29、31、32、33
驗收：`scripts/09` 之 claim 表對每份含數文檔逐條核數字出現（本輪 104/104 PASS）
```

## §5 更新節（append-only）

```
2026-12-04  首建。28 支全列；§2 兩處 stem 例外 ＋ 外部 ckpt 未掃之範圍聲明。

2026-12-04  追加兩支（原計數更正）：
  28  `28_character_decomposition.py` → `data/28_character_decomposition.json`（11/11）
      A₅ 特徵標分解獨立重算（Λ²／Sym²／Λ³／Sym³ 之重數）；對應 `docs/35 §2`
  29  `29_inbound_verify.py` → `data/29_inbound_verify.json`（10/10）
      入站數字批次獨立重算（環自同構／跡不變／dof／2B／9·4）；對應 `docs/35 §4`
  27  `27_m27_quotient_audit.py` → `data/27_m27_quotient_audit.json`（11/11）
      M27 商障礙 T-A11 獨立重算；對應 `docs/33 §4`
  ★ 原標題「27 正典支 ＋ 2 審計器」與 §1 之「共 **28 支**」更正為：
    **28 正典支 ＋ 2 審計器 = 30 支**（scripts/00–29）。原句保留（append-only）。

### §5b 更新節（append-only）：凍結後新增

```
30_m37_grading_audit.py → data/30_m37_grading_audit.json → data/run_30.log
  內容：M37 分次層判詞之獨立重算（δ 半整數網格 [-2,2]^5 = 59,049 點；T^k weight class 枚舉）
  閘 17/17；對應文檔 docs/36；入向 M37 2026-12-04T21:56:58
⟹ 現為 **31 支**（scripts/00–30）；鏈水位 303 PASS / 7 FAIL

31_m39_equivariance_audit.py → data/31_m39_equivariance_audit.json → data/run_31.log
  內容：M39 之 Π-no-go 獨立重算（25 個 gl₅ 生成元顯式矩陣 + ℚ 上 intertwiner nullspace；另 A₅ 層特徵標內積）
  閘 11/11；對應文檔 docs/37；入向 M24 2026-12-20T05:55:55
⟹ 現為 **32 支**（scripts/00–31）；鏈水位 314 PASS / 7 FAIL
```
```