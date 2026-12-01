<!-- registry
pid:     M9
title:   輕子扇區獨立攻：比值算子身份唯一化（譜讀數 vs φ-冪）
state:   closed
verdict: negative
flags:   sigma-not-percent; phi-lock-gate; primary-source-audit; density-gate; field-separation-theorem; no-lepton-ratio-structure
owner:   M9
created: 2026-10-27
updated: 2026-10-27
prereq:  M4(docs/04,19), O34, O35, O120, O209, M6
source:  調律者 2026-10-27「開M9 + M10，但本session不直接推」；同日「不需 handoff O35, 在 M9 推」
-->

# M9 — 輕子扇區獨立攻：比值算子身份唯一化

## 狀態: 🔴 closed（negative，2026-10-27）｜P1–P5 ＋ R6 完成｜scripts 01–04 **29/29**、06 **18/18**、`scripts/05` 交叉核 **52/52 PASS**

**問題**：同一個觀測量 `m_μ/m_e = 206.7682827`，三個互斥聲稱同時掛住 🟢。

## 三聲稱判決（統一 σ 門檻）

| 公式 | 值 | σ（u = 4.6e−6） | 判 |
|:--|--:|--:|:--|
| `φ^(11+7/88)`（O34/O35） | 206.770253211 | **428.4σ** | 🔴 後驗 fit ＋ 數值否證 ＋ K_φ FAIL |
| `(γ₇/γ₁)(F_μ/F_e)`（memory／M4 L58） | 206.705 記載 | 恆等 0σ | 🔴 **1 dof tautology**（`F_μ/F_e ≡ 目標/(γ₇/γ₁)`）；記載值不可重現 |
| 整數 `207`／「界內可達」（M4 docs/19） | 207 | **50 373σ** | 🔴 deg-0 空洞；「可達」非預言 |

## 病因

三個 🟢 能並存**唔係理論問題，係門檻問題**：全部用 % 級（C2 之 0.000469471–C3 之 0.112066 %）門檻。
輕子權威相對精度 `2.225e−8` ⟹ **% 門檻粗 4–6 個數量級**。

## 判準（本 M 唯一新東西）

同一量**唔可能**有兩個合法身份；判準唔係「邊個準」：

1. **事前性**：參數須在見目標前凍結（φ-lock）。
2. **可證偽性／族密度**：族必須有能力落空。φ-ladder 係**插值族**（528 半格 0.0456 % ⟹ 任何目標都「命中」⟹ 每次檢定 0 bit）；γ-ratio 係**離散族**（1 892 值，可落空）。
3. **dof 成本**：每反解因子／每取整 = 1 dof（L2 雙 γ 比 P_MC(1e−5) = 52 %）。
4. **域論（R6 追加）**：兩族**唔同域** ⟹ 「同時成立」係不可能，唔止無證據。

## 主要結果

- `CAP = γ₄₄/γ₁ = 784.9646644`；`m_τ/m_e = 3477.23 = 4.43× CAP` ⟹ 跨代輕子比**結構上**非單模。
- L0 譜語法（零 dof）：μ/e 最近 1.1524 %、τ/μ 1.039568 %、τ/e 77.4 % ⟹ 全落空。
- O209 唯一分配之純 γ-ratio 讀值錯 46×–6.097e+04× ⟹ 輕子質量唔可能係 γ 比值。
- holdout `m_p/m_e`、`m_n/m_e` 同樣 −57 % ⟹ 譜比語言整體無法達 σ 級。
- 上游 `o34/scripts/21` primary source：先算目標後硬編 `(11,7)`、1800 點網格反搜、反解打印、`m_e = 0.511` —— 記載 `0.0003 %`／`0.0015 %` 由此圓整重現，真值 `0.000953 %`。

## R6（追加：分子 7／71／29 攻堅 —— 在 M9 內推，不交 O35）

| 項 | 結果 |
|:--|:--|
| **域分離定理** | ✅ `∀x∈ℚ\{0}: φ^x ∉ ℚ(ζ₈₈)`；`γ_a/γ_b ∈ ℚ(ζ₈₈)` ⟹ **φ-冪 ≠ 譜讀數（恆真）**；φ 階梯**唔可能**係 K_chain 輸出（`disc(ℚ(√5)) = 5`、`88 = 2³·11` ⟹ 交集 = ℚ） |
| 整數級 σ | μ/e `b* = 41.989543` 距整數 **428.37σ** ⟹ rung 本身死；μ/τ **2.63σ**、e/τ **2.71σ** ⟹ 數值相容 |
| 選擇律 | 🔴 同一 `(lepton, gap=1)` 給 `a = 11` vs `6`、`b = +42` vs `−71`、`D = 88` vs `528` ⟹ 無 `f(sector, gap)` |
| dof | 每比值 ≥3 自由整數（10.6 bit）；2 個獨立躍遷 ⟹ **預言 = 0**（第三個自動，非測試） |
| 表達式空間 | 🔴 23 個文檔化結構數 ＋ `{±,×,÷}`，**2 步已覆蓋 [1,528] 100 %**（MC 10⁷）⟹ 「搵到 71 = 16+55」= **0 bit** |
| 單階梯 | 🔴 幾何級數 ⟹ 等步 ⟹ 偏離 **13 592σ** |

⟹ **φ 階梯 = 逐比值後驗編碼（每比值 3 自由整數），唔係理論；其語言與譜層域論上不相容。**

## 檔案

| 檔案 | 描述 | 狀態 |
|:--|:--|:--:|
| `01_problem_record.md` | 問題 ＋ fence ＋ 禁區 ＋ 判據 ＋ 執行記錄（含 §十·5 R6） | ✅ |
| `SESSION_START.md` | 接手起點（已更新為已執行） | ✅ |
| `docs/01_sigma_table.md` | P1/P2 權威精度 ＋ σ 表 | ✅ |
| `docs/02_phi_lock_gate.md` | R2 K_φ ＋ 密度 ＋ primary-source 審計 | ✅ |
| `docs/03_language_consistency.md` | R3 可證偽性判準（含 Q3 更正） | ✅ |
| `docs/04_spectral_uniqueness.md` | R4 語法 ＋ dof 階梯 ＋ holdout | ✅ |
| `docs/05_preregistered_predictions.md` | R5 預註冊預言 | ✅ |
| `docs/06_numerator_derivation.md` | **R6 域分離定理 ＋ 分子攻堅** | ✅ |
| `docs/07_m15_handoff_verdict.md` | **M15 handoff 裁定（√5 載體窮舉、定理補完）** | ✅ |
| `docs/08_audit_report.md` | **audit-verify 報告（23 判據、修正紀錄、誠實標記）** | ✅ |
| `docs/09_scripts_manifest.md` | **scripts 清冊（逐支產物 ↔ 文檔節）** | ✅ |
| `docs/10_global_nogo_refined.md` | **N1：φ-冪 vs γ 比值之精確分類定理（更正 docs/07）** | ✅ |
| `docs/11_carrier_census.md` | **載體普查：存在性判準 ⟺ `5 ｜ N`；指數集按 `10 ｜ N` 分層（175 載體）** | ✅ |
| `docs/12_arith_closure.md` | **算術封閉性：比值／積／差／和 × φ-冪 四運算判準（175 載體）** | ✅ |
| `docs/13_composite_closure.md` | **三值組合（N9）：命中爆炸 ⟹ 0 bit；兩項結構零；奇階作用域收緊** | ✅ |
| `scripts/01…07` | 零 import 獨立重建（29/29 ＋ 18/18 ＋ 12/12）＋ 文檔×數據交叉核（52/52） | ✅ |
| `data/run_01…07.log` ＋ 7 JSON | 執行記錄 | ✅ |
| `final_result.md` | 結論摘要 | ✅ |

## 依賴

M4（docs/04,19）｜O34（scripts/21 審計）｜O35（docs/02 階梯）｜O209（Sel(𝒮)、分配）｜O120（C_f dof=0）｜M6（dof=1）｜O38 scripts/33（φ-lock 慣例）｜M8／O38 G1（絕對標度，未碰）

## 註冊

register pid **M9**｜2026-10-27 `close --verdict negative`｜handoff O35 兩度處理：先按 10-27 裁決 retract（改在 M9 推）→ 10-28 再判為**跨版本逆向推送**（v11.0→v10.0），已發 `handoff_withdrawn` append-only 事件（原 handed_off 保留；O35 incoming 轉「已撤回」）＋ M9／O35 note｜`reopen` → R6 → `close`｜本 M 未寫入任何其他 M/O 目錄（v10 `o34`/`o35` git clean、mtime 未變）｜**禁區 15**：新→舊逆向推送全禁

## 水位與檔案（2026-12-01 最新）

- **ledger 146/146**：`01` 12/12｜`02` 12/12｜`03` 3/3｜`04` 2/2｜`05` 52/52｜`06` 18/18｜`07` 13/13｜`10` 16/16｜`11` 7/7｜`12` 6/6｜`13` 5/5（`08` 審計不計入 ledger）
- **audit**：`scripts/08_audit_verify.py`（**23 判據**）→ `23/23 PASS ｜ 0 FAIL`；連兩跑同 md5；判詞見 `data/08_audit_verify.json`
- **scripts（12 檔）**：正典 **11 支** `01`–`07`、`10`–`13`；審計 `08`；探針 2 支於 `scripts/oneoff/probes_m9/`
- **docs（13 份）**：`docs/01`–`docs/13`（`docs/09` 為 scripts 清冊）
- **data（13 JSON）**：`00_method_constants`、`01_p1_p2_sigma`、`02_phi_lock`、`03_language`、`04_spectral`、`05_doc_crosscheck`、`06_numerator_derivation`、`07_m15_handoff`、`08_audit_verify`、`10_global_nogo`、`11_carrier_census`、`12_arith_closure`、`13_composite_closure`
- **data（14 log）**：`run_01`–`run_08`、`run_10`–`run_13`（12）＋ `probe_orphan_source`、`probe_orphan_context`（2）
- **數值追溯**：嚴格子串孤兒 **0**、硬孤兒 **0**（`T1`；門檻常數 provenance 見 `data/00_method_constants.json`）

## 八步收尾（最新一輪）

- ① 腳本歸檔：正典 11 支 ＋ 審計 `08` ＋ 探針 2 支；清冊 `docs/09`（含 10–13，並註明 `09` 編號保留給清冊）
- ② audit：全鏈 01 12/12｜02 12/12｜03 3/3｜04 2/2｜05 52/52｜06 18/18｜07 13/13｜10 16/16｜11 7/7｜12 6/6｜13 5/5；審計 `23/23 PASS ｜ 0 FAIL`
- ③ 漂移：`T1` 孤兒 0；`05` 交叉核 52/52；新增 `A11a` 覆 docs 10–13 headline ↔ data
- ④⑤ handoff：入向 4（全 M15）全部回執、**待承接 0**；出向含 O35 `handoff_withdrawn`、M15 多件、M24 一件
- ⑥ 交付後：audit 重跑 23/23；M15 明示「兩路並列、非互證」⟹ 本 M 無下游需重算
- ⑦ 四件套：本檔／`SESSION_START`／`01_problem_record`／`final_result` 同載 ledger 146、11 支、docs 01–13、audit 23 判據
- ⑧ 殘留：N1–N3、N5–N9 全閉；唯一 **N4**（M15 已吸收、零重算）
