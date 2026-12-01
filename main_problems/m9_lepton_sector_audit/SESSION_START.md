<!-- registry
pid:     M9
title:   輕子扇區獨立攻：比值算子身份唯一化（譜讀數 vs φ-冪）
state:   closed
verdict: negative
flags:   sigma-not-percent; phi-lock-gate; primary-source-audit; density-gate; no-lepton-ratio-structure
owner:   M9
created: 2026-10-27
updated: 2026-10-27
prereq:  M4(docs/04,19), O34, O35, O120, O209, M6
source:  調律者 2026-10-27「開M9 + M10，但本session不直接推」
-->

> **Session**: v11.0 Reality-Architecture｜**2026-10-27 執行完成**
> **狀態**: 🔴 **closed（negative）** —— P1–P5 全部執行；scripts 01–04 **29/29 PASS**
> **開檔裁決**: 「開M9 + M10，但本session不直接推」⟹ 開檔 session 零推導；**本 session（接手）已按 §二 次序全部執行**
> **結論**: 三聲稱全滅（428σ／tautology／50 373σ）；輕子扇區在 σ 級無結構比值 → `final_result.md`

---

# M9 接手起點

## §一 一句話

**同一個觀測量 `m_μ/m_e`，三個互斥聲稱同時掛住 🟢。** 本 M 唯一任務 = 用統一判準（σ 級距 ＋ 結構強迫）把它們判成 **結構／後驗／否證**，唔係再造第四條公式。

## §二 接手第一步（次序固定）

1. 讀 `01_problem_record.md` §三（已知前置）——全部數字已核，唔需重算。
2. **P1 先行**：CODATA/PDG 權威不確定度（`m_e`、`m_μ`、`m_τ`）⟹ 定 σ 判準數值。
   ⚠️ 呢步決定其餘全部：`9.53e−6` 相對偏差，若觀測不確定度係 `2.2e−8` ⟹ ~430σ（⚠️ 現僅為 🟡 估算，**未權威核**，唔可以當結果引用）。
3. P2：三聲稱統一門檻重判（σ 表）。
4. 之後才可入 R2（φ-lock）、R3（語言一致性）、R4（譜唯一化）。
5. **次序唔可以倒**：先 R2 後 R1 = 先判死 φ 式，再用 % 門檻復活佢 ⟹ 直接違反 §六 禁區 6。

## §三 禁區（不得重推）

見 `01_problem_record.md` §六。摘要：①φ-power fitting ②`(γ₇/γ₁)(F_μ/F_e)` 後驗因子 ③絕對質量（M8/O38 G1）④`C_f` 反解（O120 dof=0）⑤跨版本 `γ_n` 慣例未標 ⑥以「最準」判勝負。

## §四 重現閘（**唔准重跑上游腳本**）

上游 M4／O34／O35／O120 之 scripts **一律唔准重跑**（會寫入他 M/O 目錄）⟹ 在本 M `scripts/` 內**零 import 獨立重建**，對照下表記載值；數唔對即停。

| 量 | 期望值 | 來源 |
|:--|--:|:--|
| `m_μ/m_e` | 206.768282988 | CODATA 2022 |
| `m_τ/m_μ` | 16.8170293324 | 同上 |
| `φ^(11+7/88)` | 206.770253211 | 本 session 直算 |
| dev（值） | +0.000952865 %（`9.53e−6` 相對） | 同上 |
| `log_φ(206.7682827)` | 11.07952565 | 同上 |
| `11 + 7/88` | 11.07954545 | 同上 |
| `γ₇/γ₁` | 48.008835 | `γ_n = 4sin²(πn/88)` |
| `log_φ(m_τ/m_μ)` | 5.865175951 | 同上 |

## §五 分工（vs 其他 M/O）

| 項 | 屬主 | 本 M 只做 |
|:--|:--|:--|
| 絕對質量標度 `M₀` | M8／O38 G1 | 引用「單位制 artifact」，不碰 |
| `γ_n` 譜定義 | M4／O137 | 引用 |
| φ 指數階梯推導 | O34／O35 | 只審「指數是否事前結構」（φ-lock） |
| 質量層 `C_f` 池 | O120（dof=0 已判） | 引用判決，不重推 |
| mode ↔ 粒子分配 | O209／O233 | 引用，不改 |
| `⟨1/r_ij⟩` 重疊算子（強子 em 分裂） | M5 | 不碰（輕子無束縛） |

## §六 交接

- ~~下一 session 由此檔起：**先 P1 再 P2**，然後 R2/R3/R4 順序推。~~ **已全部執行**（見 §七）。
- 任何結論要能回答：「**結構強迫咗咩？定係只係數值容許咗咩？**」⟹ 答：三聲稱**零結構強迫**，全部只係數值容許（且係 % 級門檻下嘅容許）。
- 檔案：`01_problem_record.md` → `docs/01…05` → `final_result.md`（**全部已建**）
- 註冊：register pid **M9**（大寫），folder `m9_lepton_sector_audit`（細寫）。

---

## §七 本 session 執行記錄（2026-10-27，接手 session）

| 步 | 動作 | 產出 | 結果 |
|:-:|:--|:--|:--|
| P1 | CODATA 2022 權威不確定度（NIST ascii，sha256 `77fb90e6…`） | `docs/01` §一、`scripts/01` | ✅ `u_rel(μ/e) = 2.225e−8`；原 🟡「~430σ」核實成立 |
| P2 | 三聲稱 σ 重判 | `docs/01` §三、`scripts/01` | 🔴 428.4σ／恆等 tautology／50 373σ |
| R2 | φ-lock 閘 ＋ 密度 ＋ **上游 primary-source 審計** | `docs/02`、`scripts/02` | 🔴 `11+7/88 ∉ K_φ`；上游先算目標後硬編 `(11,7)`、1800 點反搜、`m_e = 0.511` |
| R3 | 語言一致性 | `docs/03`、`scripts/03` | ✅ 加法一致性 = 取整 artifact；**Q3 前提更正**（τ/μ 有 528 分母條目） |
| R4 | 譜語法唯一化 ＋ dof 階梯 ＋ holdout | `docs/04`、`scripts/04` | 🔴 L0 全落空；L2 P_MC(1e−5) = 52 %；holdout p/e、n/e 同樣落空 |
| R5 | 預註冊預言 | `docs/05` | ✅ CAP 預言（`784.9646644`）＋ φ-ladder 永久否證 |
| 收 | register `close --verdict negative` | register | ✅ |
| 核 | `scripts/05` 文檔 × 數據交叉核（52 項 headline 數字） | `data/05_doc_crosscheck.json` | ✅ 52/52 PASS |
| **R6** | **分子推導攻堅（調律者裁決：不交 O35，在 M9 推）** | `docs/06`、`scripts/06` | ✅ 18/18 PASS：域分離定理 ＋ 整數級 σ ＋ 選擇律 no-go ＋ 表達式空間 100 % ＋ 單階梯 13 592σ |
| **H1** | 入向 handoff：M15（11-02，同版本） | `docs/07`、`scripts/07` | ✅ 12/12：聲稱核對成立（三 grep 0 命中）＋ 定理補完 ＋ 56 比值×121 p 0 撞擊 |
| 撤 | 跨版本推送撤回（v11.0→v10.0 逆向，2026-10-28 裁決） | `register.py withdraw`（`handoff_withdrawn` 事件）＋ M9／O35 note | ✅ 閘門實測拒寫（jsonl 3447→3447）；v10 檔案零污染（git clean、mtime 未變） |

**判決**：T1 ✅（零個係結構身份，比原命題更強）；T2 ❌（φ-lock FAIL）；T3 ✅（無同語言伙伴 → φ 式作廢）；T4 🟡（否定式成立、肯定式不成立，誠實報）。

**未閉**：`μ/τ`、`e/τ` 之 ladder 命中 P = 0.38（無證據亦無否證）→ handoff **O35**；分子 7／71／29 無推導出處。

## 水位與檔案（2026-11-22 八步收尾）

- **ledger 146/146**：`01` 12/12｜`02` 12/12｜`03` 3/3｜`04` 2/2｜`05` 52/52｜`06` 18/18｜`07` 13/13｜`10` 16/16｜`11` 7/7｜`12` 6/6｜`13` 5/5（`08` 審計不計入 ledger）
- **audit**：`scripts/08_audit_verify.py`；判詞見 `data/08_audit_verify.json`（本節不抄審計自身數字）
- **data（7 json）**：`01_p1_p2_sigma.json`、`02_phi_lock.json`、`03_language.json`、`04_spectral.json`、`05_doc_crosscheck.json`、`06_numerator_derivation.json`、`07_m15_handoff.json`
- **data（7 log）**：`run_01.log`、`run_02.log`、`run_03.log`、`run_04.log`、`run_05.log`、`run_06.log`、`run_07.log`（＋審計 `run_08.log`）
- **scripts**：`01`–`07` ＋ `10`–`13` 正典（**11 支**）＋ `08_audit_verify.py`（審計，**23 判據**）＋ `oneoff/probes_m9/`（探針 2 支，doc-only）

## 本 session 完成（2026-11-22，八步收尾）

- ① 腳本歸檔：正典 **11 支**（`01`–`07`、`10`–`13`）＋ 審計 `08` ＋ 探針 2 支；清冊 `docs/09`
- ② audit：`scripts/08`（**23 判據**）判詞見 `data/08_audit_verify.json`
- ③ 數字：硬孤兒 0；8 類修正（`docs/08` §二）
- ④⑤ handoff：入向 2（M15）全回執，待承接 0；出向 O35 已 withdraw
- ⑥ 下游：零重算（理由見 `docs/08` §三・`final_result` §殘留 N4）
- ⑦ 四件套：本節 ＋ ledger 146/146 ＋ data 清單
- ⑧ 殘留：**N1 已閉（11-22）** —— 分類定理：`φ^x = γ_a/γ_b` 全部解 = `{±2, ±4}`（僅 `5｜N`；`/88` 全禁），`docs/10` ／ `scripts/10`（9/9）；N2 亦已閉（孤兒 66→0）；餘 N3／N4；N5 交 M15、N6 閉
