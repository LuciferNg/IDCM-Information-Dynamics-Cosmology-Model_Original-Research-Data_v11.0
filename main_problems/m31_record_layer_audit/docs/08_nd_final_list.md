# M31 docs/08 — `N_d = 88` 最終發還清單（S21；S15 ∪ S20 去重）

> 判據：S15 子句賦值式（嚴）∪ S20 全檔賦值式（五重守衛）。交集＝必真；差集已逐條裁。

## m4_mass_spectral_readout（6 行）

- `main_problems/m4_mass_spectral_readout/01_problem_record.md:571` 〔both〕 — **判別力檢定**：12 個結構形式（係數只由 `B=4`、`N_q=3`、`N_d=88`、`N_gen=3` 構成）中 **7 個通過 χ²<3**
- `main_problems/m4_mass_spectral_readout/01_problem_record.md:746` 〔both〕 — - `l2_independent_verify.py`：**零 L1 import、零 docs 讀**，由原始輸入（FLAG24／PDG／O257 R7／`N_d=88`／`L9=76`）重推 33 項；其中譜代數由 **pslq 精確最小多項式 ＋ Fraction 精確消元** 得出 `ra
- `main_problems/m4_mass_spectral_readout/docs/29_operator_structure.md:84` 〔s20-only〕 — | V5 | 不得引入未註冊常數；`B = 4`、`N_d = 88`、`N_gen = 3` 之外唔准加 |
- `main_problems/m4_mass_spectral_readout/docs/30_prediction_envelope.md:18` 〔both〕 — ## 二、模型類（12 個，全部係數只由已註冊整數 `B = 4`、`N_q = 3`、`N_d = 88`、`N_gen = 3` 構成）
- `main_problems/m4_mass_spectral_readout/scripts/30_prediction_envelope.py:10` 〔both〕 — P1 模型類**事前寫死**（見 MODELS），每個形式之係數只能由已註冊整數 `B = 4`、`N_q = 3`、`N_d = 88`、`N_gen = 3` 構成。
- `main_problems/m4_mass_spectral_readout/scripts/l2_independent_verify.py:47` 〔both〕 — N_d = 88                      # IDCM 鏈長（結構常數）

## m11_em_channel_operator_layer（3 行）

- `main_problems/m11_em_channel_operator_layer/01_problem_record.md:32` 〔s20-only〕 — 1. **R2-Q1｜`Ô` 之 inventory**：零參數結構算子之候選族 `ℐ` 須事前封閉（來源限 `{K_chain γ_n, K_tree, M₀/ħω_ring, N_d=88, A₅ 節點, q 標籤}`）；族上限須先寫死，否則「存在性」不可證偽（C4）。
- `main_problems/m11_em_channel_operator_layer/docs/01_r1_criteria_and_target.md:32` 〔both〕 — | C3 | 零參數鐵律：`Ô` 只准由既有存貨 `{K_chain γ_n, K_tree, M₀/ħω_ring, N_d=88, A₅ 節點, q 標籤}` 組成；dof 逐項列 |
- `main_problems/m11_em_channel_operator_layer/docs/03_r2_inventory_scan.md:14` 〔both〕 — 存貨（C3）：K_chain γ_n、K_tree、M₀/ħω_ring、N_d=88、A₅ 節點、q 標籤

## m12_cy3_flavour_operator（2 行）

- `main_problems/m12_cy3_flavour_operator/01_problem_record.md:14` 〔both〕 — 2. 其標度／形狀**全部**由已註冊結構常數（`K_chain γ_n`、`K_tree`、`N_d = 88`、`Σγ = 90`、`M₀`、`φ`-階梯、A₅）給出，**零新參數**；
- `main_problems/m12_cy3_flavour_operator/docs/01_problem_statement.md:38` 〔s20-only〕 — - **G4 剛性**：算子不得含可調參數；任何標度須追至已註冊常數（`K_chain γ_n`、`K_tree`、`N_d=88`、`Σγ=90`、`M₀`、`φ`-階梯、A₅）。

## m13_flavour_orthogonality（1 行）

- `main_problems/m13_flavour_orthogonality/01_problem_record.md:46` 〔both〕 — - (e) 全部標度可追溯至已註冊常數（`K_chain γ_n`、`K_tree`、`N_d = 88`、`Σγ = 90`、`M₀`、A₅、`h11 = 36`／`h21 = 98`）。

## m10_existence_legality（1 行）

- `main_problems/m10_existence_legality/docs/04_topology_gate.md:69` 〔s20-only〕 — N_d = 88 = 8 × 11，N_gen = 3，88 mod 3 = 1 ≠ 0

---

## §裁 S21 逐條裁定（2026-12-04）

```
S15 = 9 行｜S20 = 13 行｜交集 = 9｜僅 S15 = 0｜僅 S20 = 4 ⟹ 合併 13 行／5 記錄
（S20 之「誤」類守衛補上後，m12 之 14 個自我更正句不再誤計）
```

| 記錄 | 行數 | 裁定 |
|:--|:--:|:--|
| **m12** | 2 | ✅ **結案** —— `docs/01_problem_statement.md:38` 係原文（append-only 不得改），更正已 append 於同檔 `:72`／`:80`；`01_problem_record.md:261/269`、`final_result:576`、`docs/61:195` 皆有更正記述。**原文保留即正確做法**，不計缺陷 |
| **m4** | 6 | 🔴 未正名：`01_problem_record.md:571`／`:746`、`docs/30_prediction_envelope.md:18`、`docs/29_operator_structure.md:84`、`scripts/30_prediction_envelope.py:10`、`scripts/l2_independent_verify.py:47` |
| **m11** | 3 | 🔴 未正名（且屬 C3 存貨清單，污染判據）：`01_problem_record.md:32`、`docs/01_r1_criteria_and_target.md:32`、`docs/03_r2_inventory_scan.md:14` |
| **m13** | 1 | 🔴 `01_problem_record.md:46`（已註冊常數清單） |
| **m10** | 1 | 🔴 `docs/04_topology_gate.md:69`（`N_d = 88 = 8 × 11` —— 此處確實用 88 作 N_d，且 8×11 之分解本身係正確算術，但符號錯） |

**真缺陷 11 行／4 記錄**（m4 6｜m11 3｜m13 1｜m10 1）；m12 之 2 行屬 append-only 正確形態。
