# M23 docs/10 — 腳本清冊（scripts manifest）

**日期**：2026-11-21｜**範圍**：本記錄 `main_problems/m23_readout_source_structure/` 全部腳本
**用途**：八步收尾 ① 之機械接口（`scripts/08_audit_verify.py` 之 A1 以裸檔名核此清冊）

---

## §一 清冊（9 支，全在 `scripts/`）

| # | 腳本 | 用途 | 產物 `data/` | 對應文檔節 | 水位（其 log） |
|:-:|:--|:--|:--|:--|:--|
| 00 | `00_reproduction_gate.py` | 重現閘（六項 ＋ 兩條衞生）；零 import 他 M | `00_reproduction_gate.json`、`run_00_reproduction_gate.log` | `docs/02 §一` | **29/29 PASS** |
| 01 | `01_family_enum.py` | R2：SL1 形狀引理 ＋ DA1 ＋ F-A（946 對）＋ MC null 10⁷ | `01_family_enum.json`、`run_01_family_enum.log` | `docs/02 §三` | 9/9 ＋ 1 記錄 FAIL（探針 R2.6） |
| 02 | `02_three_forms.py` | R3/R4：T3 兩支精確值 ＋ T2 全族 ＋ 一參數分界 ＋ 格點閘 | `02_three_forms.json`、`run_02_three_forms.log` | `docs/02 §四–§五` | 6/6 ＋ 2 記錄 FAIL（探針 I1／J1） |
| 03 | `03_nogo_rigidity.py` | R5：NG1 ＋ 剛性（N=43/44/45）＋ 防重複（重建 M20 F1–F5／3606） | `03_nogo_rigidity.json`、`run_03_nogo_rigidity.log` | `docs/03 §四–§五` | 8/8 PASS |
| 04 | `04_completeness.py` | R6（後驗）：T3 語法窮盡 ＋ 7 段位類 ＋ 判別力 ＋ 形式邊界 | `04_completeness.json`、`run_04_completeness.log` | `docs/04` | 5/5 ＋ 1 記錄 FAIL（探針 C3） |
| 05 | `05_t1x.py` | R7：源對隨站（T1x）F-F1/F-F2 ＋ 剛性 ＋ 防重複 | `05_t1x.json`、`run_05_t1x.log` | `docs/06` | 7/7 PASS |
| 06 | `06_t1p.py` | R8：源剖面（T1p）P1–P8 ＋ P9 自由剖面 rank／witness | `06_t1p.json`、`run_06_t1p.log` | `docs/07 §五` | 7/7 PASS |
| 07 | `07_sc1_closure.py` | R9：SC1 封閉性審計（catalog 251 三元組 ＋ 自選位元帳） | `07_sc1.json`、`run_07_sc1_closure.log` | `docs/08` | 4/4 PASS |
| 08 | `08_audit_verify.py` | 審計器（A1–A10 ＋ A4s ＋ A10b ＋ H1–H4）——**唯讀為主**，只寫自身 json | `08_audit_verify.json`、`run_08_audit_verify.log` | `docs/11` | 見 `data/08_audit_verify.json` 之 `result_line` |
| 09 | `09_doc_anchor_table.py` | 文檔錨值表：doc 四捨五入引用之值 ↔ data 精確值並存（rounded 即場計算） | `09_doc_anchors.json`、`run_09_doc_anchor_table.log` | `docs/11 §六` | 4/4 PASS |

**Ledger（scripts 00–07、09 之 `own_checks` 之和）** = **83 檢查（79 PASS ＋ 4 記錄 FAIL）**
（★ 2026-11-21 更正：加 `scripts/09` 後由 `79 檢查（75 PASS ＋ 4 記錄 FAIL）` 升為上值；範圍 = 除審計支 08 以外之全部正典）。
★ 審計支（08）**不入 ledger**（否則總數會隨審計結果變動）；其結果只經 `result_line` 引用。

---

## §二 產物規則

```text
每支腳本自寫其 data/run_<tag>.log（經 shell `>` 單一 writer，無 driver 雙寫）
每支腳本自寫 data/<NN>_<name>.json，內含 own_checks = {script, n_pass, n_total, n_fail}
own_checks 之 n_total = [PASS] + [REC!] 行數；A4 以 log 之實際計數對核
```

---

## §三 缺口誠實聲明（① 之核心）

1. **零探針遺留**：本記錄之探索性計算（R2 途中之 `(1,24)` 探路、T3-c 之 χ、`1/ρ_d`／`2.5387×` 等代數值）
   一律以 **inline heredoc** 執行，**從未寫成 `.py` 檔** ⟹ `scripts/` 無需補歸檔，亦無 ckpt 探針。
   凡該等值最終入文檔者，皆已由 `scripts/01`／`02`／`04`／`07` 重算為 canonical（見 `docs/02 §七` 留痕）。
2. **`/tmp` scratch 披露**：`docs/07` 之 P1–P8 曾以 `/tmp` 一次性計算確認族非空（`docs/07 §六` 第 2 條）；
   該次計算不作證據，canonical 數字一律來自 `scripts/06`。
3. **備份不在 `scripts/`**：pre-patch 備份一律寫 `~/.hermes/backups/`（repo 外），`scripts/` 內零 `.bak`。
4. **runtime 大檔**：本記錄無大型 data（最大 json 3.6 KB、log < 6 KB）⟹ 無 `.gitignore` 例外需求。

<!-- 2026-11-30 σ 更正輪後水位（append-only） -->

**權威水位（2026-11-30）：92 檢查（88 PASS ＋ 4 記錄 FAIL）**
（範圍 = `scripts` `00`–`07`、`09`、`10` 之 `own_checks` 之和；`08` 為審計器不入 ledger。前值 `83 檢查（79 PASS ＋ 4 記錄 FAIL）` 為加入 `scripts/10` 前之快照。）
| 10 | `10_sigma27_rescoring.py` | σ 基線更正（R25 → R27）：T1／T1x／T1p／T2／關鍵單點全族重評、2-dof Mahalanobis、`r` 敏感帶 | `10_sigma27.json`、`run_10_sigma27_rescoring.log` | `docs/13` | 9/9 PASS |
| 11 | `11_l5_invariant.py` | L5 不變線獨立核（`2ρ_d+ρ_u≡2`）＋精確刻畫（`R=0 ⟺ δ∝k`，例外 `(2,3)`）＋`SL2′` 讀數層答覆 | `11_l5_invariant.json`、`run_11_l5_invariant.log` | `docs/14` | 6/6 PASS |

<!-- 2026-12-01 L5 輪後水位（append-only） -->

**權威水位（2026-12-01）：98 檢查（94 PASS ＋ 4 記錄 FAIL）**
（範圍 = `scripts` `00`–`07`、`09`–`11` 之 `own_checks` 之和；`08` 為審計器不入 ledger。前值 `92 檢查（88 PASS ＋ 4 記錄 FAIL）` 為加入 `scripts/11` 前之快照。）
| 12 | `12_station_assignment.py` | 站指派自由度窮盡（946 × 79,464 格）：命中、密度、位元成本、`r` 敏感帶 | `12_station_assignment.json`、`run_12_station_assignment.log` | `docs/15` | 6/6 PASS |
| 13 | `13_mc_null_assignment.py` | 指派族之 MC null（30 隨機目標、seed 20261201）：`p = 0.3667` ⟹ 命中零資訊 | `13_mc_null_assignment.json`、`run_13_mc_null_assignment.log` | `docs/15 §三` | 5/5 PASS |

<!-- 2026-12-01 指派自由度輪後水位（append-only） -->

**權威水位（2026-12-01）：109 檢查（105 PASS ＋ 4 記錄 FAIL）**
（範圍 = `scripts` `00`–`07`、`09`–`13` 之 `own_checks` 之和；`08` 為審計器不入 ledger。前值 `98 檢查（94 PASS ＋ 4 記錄 FAIL）` 為加入 `scripts/12`／`13` 前之快照。）
| 14 | `14_cross_record_citations.py` | 跨記錄引用可核登記（字串 ↔ 來源 ↔ 行號；在來源檔逐字核到） | `16_external_citations.json`、`run_14_cross_record_citations.log` | `docs/16 §五` | 3/3 PASS |

<!-- 2026-12-02 跨記錄引用登記後水位（append-only） -->

**權威水位（2026-12-02）：112 檢查（108 PASS ＋ 4 記錄 FAIL）**
（範圍 = `scripts` `00`–`07`、`09`–`14` 之 `own_checks` 之和；`08` 為審計器不入 ledger。前值 `109 檢查（105 PASS ＋ 4 記錄 FAIL）` 為加入 `scripts/14` 前之快照。）

<!-- 2026-12-04 G6.3 後水位（append-only） -->

**權威水位（2026-12-04）：113 檢查（109 PASS ＋ 4 記錄 FAIL）**
（範圍 = `scripts` `00`–`07`、`09`–`14` 之 `own_checks`；`08` 為審計器不入 ledger。前值 `112 檢查（108 PASS ＋ 4 記錄 FAIL）` 為加 `G6.3` 前之快照。）
| 15 | `15_inbound_checks.py` | 入向回執之獨立核：`σ_t` ↔ `σ_d/3.834`（0.0004327%）、`corr` 反解、`R*` 位數差、`(2,3)` 鏈邊性 | `17_inbound_checks.json`、`run_15_inbound_checks.log` | `docs/17 §一–§三` | 4/4 PASS |

<!-- 2026-12-04 scripts/15 後水位（append-only） -->

**權威水位（2026-12-04）：117 檢查（113 PASS ＋ 4 記錄 FAIL）**
（範圍 = `scripts` `00`–`07`、`09`–`15` 之 `own_checks`；`08` 為審計器不入 ledger。前值 `113 檢查（109 PASS ＋ 4 記錄 FAIL）` 為加入 `scripts/15` 前之快照。）
