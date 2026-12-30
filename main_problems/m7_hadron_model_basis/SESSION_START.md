# M7 SESSION_START — 強子模基展開：w_k(h) ⟹ ⟨O⟩ = w_1 − w_4

> ⚠️ **本文已於 2026-10-26 執行完畢（verdict: partial）** ⟹ 結果見 `final_result.md`；
> 執行紀錄 `docs/10`（R0 重現閘 19/19）、`docs/11`（R1 凍結）、`docs/12`（R5 判死）。以下為原始起手式，保留不動。

<!-- registry
pid:     M7
title:   強子模基展開：多夸克態 w_k(h) ⟹ ⟨O⟩ = w_1 − w_4
state:   partial
verdict: partial
flags:   r5-death-gate-fired; cross-M-conflict(M2); stage-closeout(2026-12-01); block-sync(2026-12-03)
owner:   M7
created: 2026-10-26
updated: 2026-12-03
prereq:  M4, M5, O210, O216
source:  調律者2026-10-26「開新m6，在其他session推」（M6 已佔 ⟹ 開為 M7）；缺口源自 M4 docs/32 §五 發還
-->

> **Session**: 2026-10-26（v11 Reality-Architecture 新開；**只開不推**）
> **狀態**: 📄 **已註冊 — 未開始；推導用新 session**
> **來源**: 調律者 2026-10-26「開新m6，在其他session推」（實際號 M7）
> **前置**: M4（`⟨O⟩` 三錨／判死結果）· M5（兩體徑向骨架）· O210（`𝒯` 代數）· O216（色標籤）
> **位置**: `main_problems/m7_hadron_model_basis/`

---

## 一、接手起點（第一步讀乜）

1. **M4 `docs/32_flavour_structure_scout.md`** §五 — 發還原文（缺口定義、為何非 M4、驗收條件）
2. **M4 `docs/28_matrix_element_resolution.md`** §二 — BMW TABLE I 三錨（`0.891±0.107 / 1.498±0.262 / 2.293±0.351`）＋ 取向約定 `ΔM_X = M(高電荷) − M(低電荷)`；§三 列出 `⟨O⟩` 偏樂觀之三個來源
3. **M4 `docs/31`／`docs/30`／`docs/29`** — 密度插入否證（108 模型）、包絡、形式判別（7/12 不可辨識）⟹ **唔好重試**
4. **M5 `docs/`**＋**M4 `docs/25_import_verification.md`** — 兩體 41×41 骨架與 15/15 重現值（`a₀ = 0.377422` fm、`t = 0.7884` MeV 等）
5. **O210** — `𝒯 = K_chain ⊗ K_tree` typed algebra（`w_k` 之承載結構）
6. **v9 原文** — `wfield_lattice/03_extended_derivation.md` §D.1（`k∈{1,4,5}` = Up/Down/Lepton）、`paper/17_paper.md` L217–231（Z₂ grading `d={3,2,0}`）
7. `01_problem_record.md` §二 — T1–T3（未證，**勿當結果引用**）、§五 R1–R5

## 二、唔准做（禁區）

- 🔴 密度插入（樹幾何）— M4 `docs/31` 已否證，重試即浪費
- 🔴 `K_tree` 味分支 — 前提不存在（M4 `docs/32`）
- 🔴 `⟨O⟩ ≡ 1` — 已否證 `p = 2.0×10⁻⁵`
- 🔴 `⟨O⟩_K > 1.537` 當證據 — BMW 以 `ΔM²_K` 作輸入校準 ⟹ 循環
- 🔴 `φ^exp` 族（O136）
- 🔴 重推 O210 代數／M5 兩體譜／O216 色標籤
- 🔴 在本 M 寫入其他 M／O 目錄（跨 O 只准 `register.py handoff --target-pid`）
- 🔴 **未凍結定義就先看三錨**（會變成事後湊算子）

## 三、重現閘（開推第一關）

**唔准重跑 M4／M5 腳本**（會寫入他 M 目錄，違反跨 O 寫檔鐵律）。重現方式 = 在本 M `scripts/` 內**零 import 獨立重建**，逐項對照 M4 記載值：

| 項 | 期望值（來源） |
|:--|:--|
| 兩體骨架獨立重建 | 15/15 全中：`a₀ = 0.377422` fm、`t = 0.7884` MeV、`⟨B^{−d}⟩ = 0.4728`、`P₀ = 0.3689`、`B⁷ = 16384`（M4 `docs/25`） |
| `⟨O⟩` 三錨 | `0.891 / 1.498 / 2.293`（±`0.107 / 0.262 / 0.351`）；`n_s = 0/1/2` 單調升（M4 `docs/28`） |
| 外部 `m_d − m_u` | `2.56 ± 0.094` MeV（FLAG24；M4 `docs/28` §九） |

**重現失敗／數值唔對 = 停手**，唔好開始 R1。重建腳本須印慣例標籤（44-鏈／88-site／176-L）以免跨慣例對錯數。

## 四、五處分工

| 檔 | 角色 |
|:--|:--|
| `README.md` | 對外導引（非賬本） |
| `01_problem_record.md` | 推導鏈（現時只有問題陳述，無推導） |
| `SESSION_START.md` | 本檔 = 起手式 |
| `final_result.md` | 未建（無結果可摘要） |
| `problem_register/` | 生命週期（pid `M7`） |

## 五、交接／依賴

- **上游定格**：M4 該線已收（A2 後驗、密度插入禁區）；M5 定格於兩體譜。兩者**唔好回去改**。
- **本 M 產物只可寫入 `m7_hadron_model_basis/`**；需要他 M／O 動作 = `register.py handoff`。
- **驗收（M4 設定）**：零參數給 `w_1 − w_4` 之三錨（`0.891 / 1.498 / 2.293`）或其等價，並解釋 `n_s` 依賴（`b = 0.675 ± 0.161` 之斜率）。
- **失敗亦係交付**：R5 判死閘先行 —— 若 `w_k` 與 `h` 無關則三錨立即否證 T2，須誠實記負並停線。
- 已知統計弱點：三錨同源（BMW 2013）、誤差相關、未含 QED 淬火 `O(10%)` ⟹ 任何 `χ²` 須打折報。
---

## ▶ 最新狀態（append-only，2026-11-23）—— 本檔原文不動

**執行期**：2026-10-26（R0–R5 判死）＋ 2026-10-27～11-23（持續攻堅）。
**核心判決未變**：T1 `w_k(h)` 退化恒等 / T2 `⟨O⟩ = w₁−w₄` 雙重死 / T3 三錨未閉合 ⟹ verdict **negative**。

**本輪新增（scripts `11–21`、docs `19–31`）**：

| 結果 | 判 | 出處 |
|:--|:--:|:--|
| O209 唯一分配重建（`1/362,880`、`RMS = 0.5872281308`） | ✅ 定理（0 bit 內容） | `docs/20`、`12` |
| u/d 扇區指派 | 🔴 NO-GO（排序恆真 ＋ 樣本外 `z = +7.56`） | `docs/20` §七、`13` |
| 外部 em(K⁺−K⁰) | 🔴 KILL（canonical `z = −9.76`；`X` 精確約定值 `−15.98`） | `docs/22`、`14`、`17` |
| **味盲定理**（`𝒜` 之生成元皆 label-blind） | 🔴 判死味分裂之 M7 來源（946 對精確 ＋ 10⁷ MC） | `docs/28`、`19` |
| M5 Δ0 算子槽位需求 | 🔴 缺「標籤層→譜量」橋；`√5` 只係 B-only fit | `docs/27`、`18` |
| M15 `3:16:41` 預算 | ✅ 以本 M 譜確認（`Σγ_odd = 44 = N_d`） | `docs/29`、`20` |
| M2 字面讀法傳播 | ✅ `λ≠0` 全族**結構性**排除（`dev=0` 族數 = 0） | `docs/31`、`21` |

**依據層級**：`docs/15` §十一 ⟹ §十二 **部分回正**至「交換律結構級」。
**審計**：`07` 40/40（B 層獨立重算 B1–B17、D1/D2 斷鏈閘）、`04` 文檔↔輸出 220+/220、`08` 4/4（含反向推送閘 C4）。
**開放問題總表**：`docs/32_unresolved_inventory.md`。

---

## ▶ 水位更正（append-only，2026-11-25）

上文「▶ 最新狀態」之審計行記 `07` 40/40；同輪後補 **B18**（`scripts/22`）＋ D2 擴至 `scripts 22` ⟹ 實為 **43/43**（findings 0）。`04` 文檔↔輸出 **234/234**、`08` 4/4（含 C4 反向推送閘）。原文保留，以本節為生效值。

---

## ▶ 水位與檔案（append-only，2026-11-25；四件套同一 block）

- **腳本 23 支**：`01_reproduction_gate`、`02_r5_mode_content_nogo`、`02b_r5_mode_content_nogo`、`03_grep_evidence`、`04_doc_consistency`、`05_additivity_scope`、`06_gap_closure`、`07_audit_full_chain`、`08_handoff_matrix`、`09_m4_receipt`、`10_watermark`、`11_o120_import_verify`、`12_o209_assignment`、`13_ud_verdict`、`14_external_recompute`、`15_m4_intake_recheck`、`16_m2_adjudication_verify`、`17_sigma_budget`、`18_m5_operator_slot`、`19_flavour_blind_theorem`、`20_m15_gate_check`、`21_m2_reading_verify`、`22_label_bridge_nogo`、`23_number_provenance`（計 24 名，含 `02b`）。
- **文檔 25 份**：`docs/10`–`docs/34`（連續編號）。
- **閘門**：`07` **43/43 PASS**（findings 0；C3 已改快照制，git 停用）｜`04` **234/234**｜`08` **4/4**（incoming 17/17 已回應、反向推送 0 未撤回）｜`23` **3/3**（全 corpus 零孤兒）。
- **register**：`M7` 無 `BLOCK-DRIFT`；本輪回執 M10（R23 數字更正）、M15（A6 回執）。
- **未執行 git**：依 2026-11-25 用戶明令（並行 session 共用 repo），本輪**零 git 命令**（含唯讀），全部改動已落碟待用戶統一 commit。

---

## ▶ 水位與檔案（append-only，2026-12-01；四件套同一 block）

- **腳本 25 支**：`01`–`24`（含 `02b`）；**文檔 26 份**：`docs/10`–`docs/35`（連續），全部列 `README`。
- **閘門**：`07` **43/43 PASS**（findings 0；C3 快照制、零 git）｜`04` **240/240**｜`08` **4/4**（incoming 19/19 已回應、反向推送 0 未撤回）｜`23` **3/3**（全 corpus 零孤兒）。
- **域內判詞**：全部清零 —— `⟨O⟩ = w₁−w₄` 死（`docs/12`）｜`Δ0 ≡ 0` 味盲（`docs/28`）｜標籤橋 no-go（`docs/33`）｜FH 參數不存在（`docs/35`）｜`𝒜` 完備（`docs/35`）。
- **域外**：`M₀` 標度（O38／O170）、屏障能（M5）、世代計數（M15）—— 只 register 發還。
- **本輪 handoff**：回執 M2／M11；範圍更新 M12（`docs/15 §十一` 措辭、橋由「缺」升「no-go」、FH 顯式化）。
- **零 git**：依 2026-12-01 用戶明令（並行 session 共用 repo），本輪無任何 git 命令；全部改動已落碟待統一 commit。

**▶ 階段性 closeout（append-only，2026-12-01）**：verdict = **`partial`**（域內清零、域外三項待外部）。四數：`07` 43/43｜`04` 240/240｜`08` 4/4（incoming 19/19）｜`23` 3/3。重開觸發器 5 條見 `docs/36` §六（`M₀` 裁定／M5 `⟨1 除 r⟩`／`𝒜` 新生成元／M15 世代身份／`03`、`05` 去 git）。
