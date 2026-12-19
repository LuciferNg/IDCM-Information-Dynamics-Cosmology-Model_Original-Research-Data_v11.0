# M25 — M₀ 由零點重構（逆泰勒／Hadamard 因子分解）推導

## 狀態: 🔴 路線否證｜🟢 H1 物件證成（2026-11-25 收官）

問：M₀ 可否唔經「階梯」（φ 冪／幾何平均／計數），而由**生成函數之零點結構**反解（Hadamard 因子分解 ＝ 逆泰勒）得出？

答：**唔可以，而且係定理級唔可以。** 零點物件完整重建出質量譜之**形狀**（dof = 0），
而其唯一未定係數就係**標度** —— M₀ 恰好就係該標度（跡歸一化）。「在零之間循環跳躍」正確描述了形狀動力學，
但跳躍振幅只係帶寬 `B = 4`（無量綱），唔帶質量單位。

## 全套件

| 檔案 | 描述 | 狀態 |
|:----|:-----|:----:|
| `docs/00_preregistration.md` | 凍結合約（物件／三類評估點／四目標／K1–K7）＋ §8 更正附註 | 🔒 |
| `docs/01_zero_object.md` | **H1**：零點物件存在且唯一（`P ∈ ℤ[x]`、`2(T_88(x/2−1)−1)`） | ✅ |
| `docs/02_moment_ladder.md` | **M25-T1**：全部矩階梯閉式 ＋ 逆泰勒級數母函數（半徑 1/B） | ✅ 新 |
| `docs/03_forced_points.md` | **H2**：帶寬界、強制點分類、Lucas 階梯、盲測 0 命中 | 🔴 |
| `docs/04_scale_theorem.md` | **H3**：標度定理 T5 ＋ M₀ 之跡歸一化身份 | 🔴＋🟢 |
| `docs/05_audit_and_verdict.md` | 獨立審計、判詞總表、殘留、禁區 | ✅ |
| `docs/06_scripts_manifest.md` | 腳本清冊（逐支：檢查數／產物／文檔節）＋ 缺口聲明 | ✅ |
| `docs/07_audit_report.md` | 審計報告 A1–A10／H1–H4 ＋ 數字 trace sweep | ✅ |
| `docs/08_inbound_handoffs_and_labels.md` | 入站 handoff 處置、缺陷錨標籤、handoff 總賬 | ✅ |
| `docs/09_handoff_deliverables.md` | 發還交付包 D1–D4 ＋ §D1.6 N1 定論 | ✅ |
| `docs/10_m0_category_impossibility.md` | **範疇級完備定理**：M₀ 不可由零點集決定（核 1 維）＋ 一個質量即閉合 | ✅ 新 |
| `docs/11_inverse_taylor_three_layer.md` | **逆泰勒三分**：形狀精確可得但逆推冗餘／經驗矩 `δ* = 3.0e−87` 不可行／標度範疇不可能 | ✅ 新 |
| `docs/12_chebyshev_square_factorisation.md` | **M25-T7**：`P = 4(T₄₄²−1)` ⟹ 帶寬界成恆等式、`B` 尖銳、45 零點／重數 88、階梯＝Lucas 加倍 | ✅ 新 |
| `docs/13_parity_factorisation.md` | **M25-T8**：`P = (Q−2)(Q+2)`、`Q` monic deg 44 ∈ ℤ[x]；宇稱 sector 迹各 88；矩退化至 k=43、分裂於 k=44（差 176） | ✅ 新 |
| `docs/14_o38_anchor_alignment.md` | **O38 唯讀對齊**：`N_O38` 重算；缺口秩 1；`(T)` 定位 ⟹ 譜掃描範疇上註定 | ✅ 新 |
| `docs/15_sector_moment_closed_form.md` | **M25-T10**：sector 矩閉式 `p_k^(±) = N_d·C(2k,k) ± N·C(2k,k−N_d)`；精確界 `2N_d−1` | ✅ 新 |
| `final_result.md` | 結果摘要（RESULT_TEMPLATE 格式） | ✅ |
| `scripts/00`–`06` ＋ `logs/` ＋ `data/` | 重現閘／推導／審計／文檔核；**216/216 檢查 PASS** | ✅ |

## 一句話結果

```
H1 ✅   γ_k 恰為 88-cycle Laplacian 之譜；P(x) = det(xI−L) = 2(T_88(x/2−1)−1) ∈ ℤ[x]、monic、degree 88
H2 🔴   譜帶上 |P| ≤ B = 4；強制點分類 ⟹ 值域 [−4,0]；帶外 Lucas 階梯 rung 空檔 ≥ 1.73 dex
H3 🔴   零點集只定形狀（dof 0）；標度 dof = 1 = M₀；M₀ = tr(m̂)/tr(L) = Σm_n/90 = m_22/2
```

## 前置摘要

- **O31（v10，🟢）**：Hadamard 先例（真空能物件，**非**質量物件 — 兩者零點集不同）
- **M8（v11，🟡）**：四路封閉（一致性／冪律橋／行列式／純計數族）；μ = M₀/M_Pl 未導出
- **O38（v10）**：`φ^x` 禁區、3.0M 掃描 null
- **O212**：dof = 1（本 M 只引用與定位，不重推）
- **O211**：Σγ = 90（本 M 之矩閉式在 m = 1 時即此值）

## 依賴

`O211（Σγ=90）→ O212（dof=1）→ O38/M8（M₀ 標度四路封閉）→ M25（零點重構路線否證）`

## 禁區（不得重推）

零點重構求 M₀｜以帶內任何點爬 > B｜帶外階梯命中三目標｜由目標反解評估點或 u｜M8 三路與純計數族｜
以「0 命中」單獨宣稱否證（本 M null ≈ 6.36352e−7，功率不足）。

## 註冊

pid `M25`（created 2026-11-23；2026-11-25 `close verdict=falsified`，路線層）；正增量 6 項見 `docs/05 §5`。

## 收尾（2026-11-30）

- **入站 handoff 2 條已回 2**：M30 之 N6（M₀ 校準通道命名／精度）＋ M8 之 `E_kchain` 裁決。
  兩者皆**零重算**（N6 只涉 0 bit 之定義式；`E_kchain` 由 variant 換正典位移 6.1e−9 dex）。見 `docs/08`。
- **`M₀ = defect anchor`（非公理）**：含 M₀ 之 4 條量一律標 **−1 defect anchor**；其餘結果 `0-anchor`；
  禁在任何含 M₀ 之量寫「零參數」。見 `docs/08 §2`。
- **腳本清冊**：`scripts/00`–`04`（L1 141）· `05`（L2 38）· `06`（L3 39）· `07`（audit）· `08`（入站重算 26）·
  `scripts/oneoff/probes_M25/`（探針 2 支，doc-only）。見 `docs/06_scripts_manifest.md`。
- **水位**：ledger 244/244 PASS；審計見 `data/07_audit_verify.json` 之 `result_line`。見 `docs/07_audit_report.md`。

- **非本記錄問題已發還**（2026-12-03）：N1 `M₀` δ 賬本 → **M1**；N3 defect-anchor corpus 標籤 ＋ `E_kchain` 慣例傳播 → **M31**；
  N2 `CY₃` 134/135 → 已由 M8 裁定關閉（A 正典、dof=0）。入站 5 條全回、待承接 0。詳 `docs/08 §8–§9`。

- **發還交付包**（2026-12-03）：`docs/09_handoff_deliverables.md` —— D1（δ 賬本，M1）／D2（corpus-wide 標籤＋慣例，M31）／
  D3（`CY₃` 已關閉，不發還）／D4（M7 並行觀察）。每包附可判死問題、已證前置、驗收判準、禁區。

- **水位（2026-12-04 第二輪）**：`ledger 254 / 254 PASS`（新增支 `scripts/09_m1_delta_co_propagation.py` = 10；緣起 IN-7 M1 之 δ 賬本回覆）；
  審計判詞見 `data/07_audit_verify.json` 之 `result_line`（不抄數字）。舊行 244 為前輪水位，原文保留。

- **狀態（2026-12-04）**：`state closed` ｜ `verdict falsified` ｜ `ledger 254 / 254 PASS`（判詞見 `data/07_audit_verify.json` 之 `result_line`）。

- **第三輪（2026-12-04）**：`ledger 264 / 264 PASS`（新增 `10` = 10）；判詞升級為**範疇不可能**（`docs/10`）：
  任何只依賴零點集形狀之泛函皆不含 M₀（核恰 1 維），一個質量即閉合標度。狀態行仍 `state closed`。

- **第四輪（2026-12-04）**：`ledger 277 / 277 PASS`（新增 `11` = 13）；`docs/11` 補完「逆泰勒」側 ——
  形狀可由閉式直接得（逆推係冗餘）、以經驗矩逆推需 `δ < 3.0e−87`（數量不可行）、標度側範疇不可能（`docs/10`）。

- **第五輪（2026-12-04）**：`ledger 289 / 289 PASS`（新增 `12` = 12）；`docs/12` 把帶寬界升為**恆等式**
  `P = 4(T₄₄²−1)` —— 下界 −4 恰在 44 點取到（`B` 尖銳）、零點 45 個、重數 `43×2+2×1 = 88`、階梯＝Lucas 加倍。

- **第六輪（2026-12-04）**：`ledger 307 / 307 PASS`（新增 `13` = 18）；`docs/13` 出 **M25-T8**：
  特徵多項式在 ℤ 上裂成兩個 44 次因子（宇稱 sector），跡各 88，`Res = 2⁸⁸`；
  **矩退化**：兩 sector 之矩至 k = 43 完全相同、首次分裂於 k = 44（差恰 176）。

- **第七輪（2026-12-04）**：`ledger 317 / 317 PASS`（新增 `14` = 10）；`docs/14` 為 **O38 唯讀對齊**（v10 零寫入）：
  `N_O38` 重算一致（差屬輸入位數）、**缺口秩 1**（`F_e`／`f_p⁻¹`／`M_Pl/M₀` 皆同一 `μ` 之函數）、
  **`(T)` 定位**：`μ` 不在任何譜泛函像中 ⟹ O38 之譜／數論掃描係範疇上註定，歸屬動力學階梯（O213）。

- **第八輪（2026-12-04）**：`ledger 328 / 328 PASS`（新增 `15` = 11）；`docs/15` 出 **M25-T10**：
  sector 矩閉式、分裂於 `k = N_d`、精確界 `2N_d − 1 = 87`（**此即 docs/02「m ≤ 87」之來源**）、首次失效 `k = 88` 偏差 `+N`。

- **第八輪補充**：`docs/14` 加 P2e —— 與 M30 之 `μ = M₀/M_Pl` 於輸入精度內一致（秩 1 兩側獨立會合）；`ledger 329 / 329 PASS`。

- **狀態（最新，2026-12-04 第二輪八步）**：`state closed` ｜ `verdict falsified` ｜ `ledger 329 / 329 PASS`
  （上文第 82 行之 254 屬第三輪快照；現行水位以本行為準，判詞見 `data/07_audit_verify.json` 之 `result_line`）。

- **範圍收窄（2026-12-04）**：`docs/14 §8` —— `(T)` 只覆譜泛函及其組合；純數巧合屬統計證據（密度論證）。入向 13／出向 16／待承接 1（終端 ack，M30 明示勿回）。

## 階段性 closeout（2026-12-04）

```
state closed｜verdict falsified｜ledger 329 / 329 PASS｜audit 34/34｜trace 0 孤兒
交付：scripts 16、docs 16、data 16、logs 16、四件套 4
殘留：域內 0｜域外 4（O38 判詞屬 v10；N_O38 導出屬 O213/M8；E_kchain convention 屬 M8；M30 終端）
重開條件：見 `final_result.md` §第十輪（R1–R4）—— 待日後有新結構才再續
```

- **第十一輪（2026-12-20）**：`docs/14 §9` —— 三分收斂為**兩分**（`A` = γ 之任何函數、`d = 0` 免疫／`B` = 純數巧合，統計）；`scripts/14` 10→13 checks（P3d／P3e）；`ledger 331 / 331 PASS`。
