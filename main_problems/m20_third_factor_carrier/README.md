# M20 — 第三因子載體（third factor carrier）

## 狀態

🟡 **partial｜verdict partial**（**2026-11-30 生效**；`state`／`verdict` 皆 `partial`，**不 close**）
`T1 ✅ 定理`｜`T2 🔴`｜`T3 🔴`｜`T4 ✅ 類級 no-go`｜`Q1 ✅`／`Q2 🔴`／`Q3 🔴`／`Q4 ✅`
**水位**：`scripts` **15** 支（`00`–`13` ＋ `06b`）｜`docs` **12** 份（`01`–`12`）｜`data` **15** log ＋ **7** json｜四件套齊
**審計**：`scripts/08`（A1–A10 ＋ H1–H4）→ `data/08_audit_verify.json` 之 `result_line` = **104/104 PASS（0 FAIL）**
**數字追溯**：`scripts/11` ＝ **0 孤兒**（全數 ≥4 位小數 token 可追溯；counts 見 `data/11_trace_sweep.json`）
**σ 生效值**：`σ_ρd = 0.04478518`／`σ_ρu = 0.03358390`／`corr = −0.99635`（`docs/08`；M12 R27）⟹ 類級排除 2.43σ（獨立相加）／**≥3.3σ**（Mahalanobis）
**Handoff**：入向 **6** 條全回應（**待承接 0**）｜outgoing 8 條（M12 ×2、M13 ×2、M19 ×2、M23 ×2）
**殘留**：原 **22** ＋ 新開 **4**（`SL1`／`SL2`／`EX1`／`EX2`）＋ **1**（`SL3`，**已閉**）⟹ **25 項未閉／已閉 2（`SL3`、`SL2`）**；`MC04` **已解釋（L5）**⟹ **本 M 可動 0 項**（剩餘＝外部／前提／觀測層）
**★ 階段性收尾（2026-12-03）**：四數 = 全鏈 13/13｜L1 判定 15/15｜L3 孤兒 0｜audit **104/104 FAIL 0**；`state=partial`／`verdict=partial`，**開放項全保留**；接手點 = `docs/03 §二十一`（總帳）＋ `01_problem_record §二十 §四`（觸發器）
**★ L5（新增定理）**：`2ρ_d + ρ_u ≡ 2` 精確（chord 兩端 ≥ 4；3,119／3,119）⟹ 單鍵類 87.58% 落於斜率 −2 之不變線；目標 `R = −1.218881068613` ⟹ 命中者必須破壞 L5（`docs/10`）

> 歷史（原文保留）：`R1–R3 完成`（2026-11-19）｜`docs/01`＋`docs/02`｜`scripts/00–03`｜`T4 ✅ 類級 no-go`
> `M23 收件（2026-11-21）`：`docs/02 §十` 診斷**作廢**（`NG1′`）⟹ 殘留 22 → 21；存活通道收窄為 `w` 側（M12 `T0`）

## 一句話

```
「第三因子」造得出且**唯一**：Φ = +L_(2,4)（味站 {2,3,4} 之 AF 弦，= 𝒯 內唯一合 A1–A7 者）。
但佢預言 ρ_d = 85/41 = 2.073（z = +47.6；**R27 σ 下 z = 37.282**，`docs/08`）⟹ **否證**。
真收穫係兩條定理：① 已枚舉類 = Comm(K)  ② 鏈上任何 ±1 簽名 |ρ_d| ≡ 42/41（只能動 ρ_u）。
```

## 三條本輪新結果

| # | 內容 | 出處 |
|:-:|:--|:--|
| **1** | `𝒞 = {Σw_nφ_nφ_nᵀ} = f(K) = Comm(K)`（K 譜單簡）⟹ 「新載體 ⟺ `[Φ,K] ≠ 0`」 | `docs/01 §五`、`scripts/03` L2/L3 |
| **2** | 最小物件 = 味站三角形 AF 弦 `Φ = +L_(2,4)`；`N_trials = 1`（A1–A7 機械核）；阻挫指數 = 1、非二部、帶味、`[Φ,K]≠0` | `docs/01 §六–§七`、`scripts/01` |
| **3** | 鏈上任何 `±1` 簽名 `\|ρ_d\| ≡ 42/41`（差型／和型同值）⟹ 「阻挫住鏈上」對 `d` 讀數**被凍結** | `scripts/03` L1b–L1d |

## 定量結果（`scripts/01`）

| Φ | 准入 | `ρ_d` | z_d | `ρ_u` | z_u |
|:--|:-:|--:|--:|--:|--:|
| **F1 `+L_(2,4)`** | ✅ 唯一 | **85/41 = 2.0732** | +47.57 | −2/41 | −0.70 |
| F2 `−L_(2,4)` | ✗ 不定 | −1/41 | −12.19 | −2/41 | −0.70 |

> ★ 上表 z 值皆用 **R25** `σ_ρd = 0.03510`（本表寫於 2026-11-19，原文保留）。
> **生效值** = `docs/08 §二`（R27：`σ_ρd = 0.04478518`；F1 之 z_d = 37.282）。
| F3 `−M_(2,4)` | ✗ 不定 | 122/41 | +73.28 | −80/41 | −58.49 |
| F4 `+M_(2,4)` | ✗ 阻挫 0 | 14/41 = 0.3415 | **−1.77** | −28/41 | −19.96 |
| F5 三鍵重加 | ✗ 改既有鍵 | 63/41 | +32.28 | −2/41 | −0.70 |

★ 反諷：**落近目標者（F4）係平衡（無阻挫）之 FM 弦**；合「±1 阻挫」規格者（F1）錯得最遠。

## 窮盡掃描（`scripts/02`）

```
單鍵 ±1 類：3606 成員（全部位置 × {L,M} × {±1}），Fraction 精確
|z_d| < 1 = 0 ；min |z_d| = 1.77（= F4） ；min χ = 3.097（ρ_d 21/41, ρ_u −1/41）
MC null（10⁴）：p = 0.4334 ⟹ 無信號
592 個成員 ρ_u 中靶（|z_u|<1），但**冇一個** |z_d| < 3 ⟹ 兩讀數結構性反相關
⟹ 類級否證 ≥3.1σ（範圍：單鍵 ±1、零參數、最小物件；非範疇性）
   ★ σ(R27) 重算：獨立相加 2.43σ／Mahalanobis 17.06（等效 ≥3.3σ）—— 見 `docs/08`
```

## 診斷（`docs/02 §十`）

失敗在**單核 ansatz**（同一 `G` 供三個 `δ`），非在載體類：`ρ_d` 要求壓低、`ρ_u` 要求近零，方向相反。
★ 2026-11-30 更正：來源結構側已由 M23 `NG1′` 封閉 ⟹ 措辭改為「缺**核之結構來歷**（M12 `T0`）」（`docs/02 §十四`）。
改讀出式超本 M 章程 ⟹ **只記錄、發還**（與 M12 R24 §五「− 係配對之區分」、M13 近正交性同一處）。

## 檔案

| 檔 | 內容 |
|:--|:--|
| `final_result.md` | **四件套**：狀態／分層判詞／R20-1…7／判準公式／水位／殘留 |
| `SESSION_START.md` | 章程、重現閘、定義先行紀律、禁區（原文）＋ 末節「本 session 完成」 |
| `01_problem_record.md` | §〇 fence／Q／T／P／R／禁區 ＋ **§十 本輪結果／§十一 殘留清單（追加）** |
| `docs/01_phi_axiom_freeze.md` | **定義凍結**：A1–A7、語法、語義、Woodbury、T1 定理、強逼鏈、凍結族、判準 |
| `docs/02_r1r3_results.md` | 結果＋判詞＋窮盡掃描＋診斷＋自捕留痕 |
| `docs/03_residual_register.md` | **殘留清單權威版**：22 項（MA 8／MB 5／MC 4／MD 5）＋重開觸發器 |
| `docs/04_handoff_S5_status.md` | **→ M12**：`S5` 狀態更正（「無可算載體」作廢） |
| `scripts/00` | 重現閘（**27 PASS** / 0 FAIL；11-30 由 26 更正，兩條字面 True 改機核） |
| `scripts/01` | 凍結族 F1–F5 精確評估（`N_trials` 由准入機械決定） |
| `scripts/02` | 單鍵 ±1 類 3606 成員窮盡 ＋ MC null |
| `scripts/03` | 結構引理 L1（簽名／kink）／L2（Comm）／L3（對易子支撐） |
| `scripts/04` | **殘留掃描**：剛性(∀N)／譜移動／精度門檻／ℚ/41 範圍／T4 可達性 ＋ **CHAIN 命名錨**（**19 PASS**；12-04 加命名錨，11-30 由 12 更正為 18） |
| `scripts/05` | **權衡前沿**：ρ_d 與 ρ_u 之聯合可達性（MC04 精確化） |
| `scripts/06` | ⚠️ **作廢**（Woodbury `G₀U` 誤寫＋F1 覆蓋缺口；保留作自捕記錄） |
| `scripts/06b` | **單位強度類 `𝒰*` 完整窮盡**（20,700 成員；禁帶；C0 回歸含 F1） |
| `docs/05_r6_unit_strength_complete.md` | R6 結果＋自捕＋MC04 第二次收窄 |
| `docs/06_r7_fractional_weights.md` | R7：具名分數權重 18 候選全滅＋載體側極限 |
| `docs/07_handoff_upstream.md` | **→ M12（T0）／M13（α）**：載體側終局 ＋ 兩條精確要求 |
| `docs/08_sigma_r27_recompute.md` | **σ(R27) 更正後全量重算**（生效值 `0.04478518`／`corr −0.99635`）；★ §六 之「15×」**已作廢**（`§九`） |
| `docs/10_direction_geometry.md` | **方向幾何 ＋ 定理 L5**（`2ρ_d+ρ_u≡2`）；15× 自捕作廢；必要條件 = 觸 `{1,2,3}` 之弦 |
| `docs/11_sl3_closure.md` | **`SL3` 閉**：L5 之 39 個近端例外 = `{(M,−1,1,j): j=5..43}`（集合相等） |
| `docs/12_audit_spec.md` | **審計器規格**（A1–A10 ＋ H1–H4 逐項判據、決定性策略、已知邊界） |
| `docs/09_handoff_processing.md` | **Handoff 處理帳**（入向 4 條 → 待承接 0；含 M23 水位更正） |
| `scripts/07` | 結構性分數權重（RD7）判定（C0 回歸 3/3） |
| `scripts/08` | **審計器**（A1–A10 ＋ H1–H4）；結果見 `data/08_audit_verify.json` |
| `scripts/09` | **σ(R27) 全量重算**（三類 ＋ 關鍵對象 ＋ 斜率；C0 交叉核 min χ = 3.097） |
| `scripts/10` | **數值顯示表**（Fraction → dec4/6/10/12；derived 44／external 14／legacy 3） |
| `scripts/11` | **數字追溯掃描**（≥4 位小數 token，孤兒 **0**） |
| `scripts/12` | **方向幾何**（5 PASS ＋ 6 NEG-RESULT）：15× 自捕核 ＋ **定理 L5** ＋ 必要條件 |
| `scripts/13` | **`SL3` 閉合**（5 PASS）：39 例外之集合相等 ＋ 合成判準 3,606/3,606 |
| `data/run_*.log` | 12 支腳本之 stdout（`stdout == log`）｜`data/*.json`：`09_rez_sigma27`／`10_display_table`／`11_trace_sweep`／`08_audit_verify`（＋`08_determinism` 慢支 md5） |

## 依賴

```
先決：M19（指數註冊）—— 未完成 ⟹ 本輪 R4 只覆 u/d/s
上游：M12（殘餘 S1–S5；T0；R27 σ）· M13（近正交性；α∝(1,2,4)；σ 協方差）· M14（δ_u<0）· M15（Q5）· M19／M23（已收件）
下游／發還：讀數來源結構（單核 → 雙源／關係型）—— 非 M20 可改（章程 §三 禁改讀出式）
```

## 註冊

`register.py` pid = `M20`｜state = `partial`｜verdict = `partial`｜ref = `docs/02_r1r3_results.md`

---

## 數據索引（`data/`；每支腳本一支 log，`stdout == log`）

| 檔 | 腳本 | 內容 |
|:--|:--|:--|
| `data/run_00_reproduction_gate.log` | `scripts/00` | 重現閘 27 PASS（θ/γ/δ/σ 全鏈重建 ＋ 精度界限 ＋ 白名單機核） |
| `data/run_01_family_evaluation.log` | `scripts/01` | F1–F5 評估；2 FAIL = 判準否證（T2/T3） |
| `data/run_02_single_chord_exhaustive.log` | `scripts/02` | 單鍵 3,606 窮盡 ＋ MC null |
| `data/run_03_structural_lemmas.log` | `scripts/03` | L1b/L1c/L1d/L2/L3（18 PASS） |
| `data/run_04_residual_sweep.log` | `scripts/04` | MA-A…MA-E（19 PASS；含譜 ≡ 閉式機核、CHAIN 命名錨） |
| `data/run_05_tradeoff_frontier.log` | `scripts/05` | 兩類權衡前沿 |
| `data/run_06_unit_strength_class.log` | `scripts/06` | **作廢**（Woodbury 錯；保留自捕） |
| `data/run_06b_unit_strength_complete.log` | `scripts/06b` | 單位強度支撐 ≤2 完整 20,700 |
| `data/run_07_fractional_weights.log` | `scripts/07` | 18 具名分數全滅 |
| `data/run_08_audit_verify.log` | `scripts/08` | **本記錄審計器**（A1–A10 ＋ H1–H4） |
| `data/run_09_rez_sigma27.log` | `scripts/09` | σ(R27) 全量重算（三類 ＋ 關鍵對象 ＋ 斜率） |
| `data/run_10_display_table.log` | `scripts/10` | 數值顯示表（Fraction → dec4/6/10/12） |
| `data/run_11_trace_sweep.log` | `scripts/11` | 數字追溯掃描（0 孤兒；counts 見 json） |
| `data/run_12_class_line_geometry.log` | `scripts/12` | 方向幾何 ＋ L5（5 PASS／6 NEG-RESULT） |
| `data/run_13_sl3_coincidence.log` | `scripts/13` | `SL3` 閉合（5 PASS） |
| `data/12_class_line_geometry.json`／`13_sl3_coincidence.json` | `scripts/12`／`13` | 機讀結果 |
| `data/08_audit_verify.json` | `scripts/08` | 審計機讀結果（`result_line`） |
| `data/08_determinism.json` | — | 慢支（`03`／`09`）一次性雙跑 md5 |
| `data/09_rez_sigma27.json` | `scripts/09` | 三類重算機讀結果 |
| `data/10_display_table.json` | `scripts/10` | derived 44／external 14／legacy 3 |
| `data/11_trace_sweep.json` | `scripts/11` | 掃描 counts ＋ 孤兒清單（空） |


---

## 腳本 ↔ 文檔 ↔ 產物 映射（步驟①之可核表；15 支全覆蓋）

| # | scripts | 職能 | 文檔（推導過程／結果所在） | data |
|:-:|:--|:--|:--|:--|
| 00 | `00_reproduction_gate.py` | 重現閘（`θ/γ/δ/σ` 全鏈重建；27 PASS） | `docs/02 §一`、`docs/01`（公理） | `run_00` |
| 01 | `01_family_evaluation.py` | F1–F5 評估（2 FAIL = T2/T3 否證） | `docs/02 §二–§四` | `run_01` |
| 02 | `02_single_chord_exhaustive.py` | 單鍵 ±1 窮盡（3,606）＋ MC null | `docs/02 §五–§八` | `run_02` |
| 03 | `03_structural_lemmas.py` | 引理 L1b/L1c/L1d/L2/L3（18 PASS） | `docs/02 §九` | `run_03` |
| 04 | `04_residual_sweep.py` | 殘留掃描 MA-A…MA-E（19 PASS；含 CHAIN 命名錨） | `docs/03 §〇` | `run_04` |
| 05 | `05_tradeoff_frontier.py` | 兩類權衡前沿 | `docs/03`（前沿節） | `run_05` |
| 06 | `06_unit_strength_class.py` | **作廢**（Woodbury 錯；保留作自捕） | `docs/05 §一`（比對） | `run_06` |
| 06b | `06b_unit_strength_complete.py` | 單位強度支撐 ≤2 完整（20,700） | `docs/05` | `run_06b` |
| 07 | `07_fractional_weights.py` | 18 具名分數全滅 | `docs/06` | `run_07` |
| 08 | `08_audit_verify.py` | **審計器**（A1–A10 ＋ H1–H4） | `docs/12`（規格） | `run_08`＋`08_audit_verify.json` |
| 09 | `09_rez_sigma27.py` | σ(R27) 全量重算 | `docs/08` | `run_09`＋`09_rez_sigma27.json` |
| 10 | `10_display_table.py` | 數值顯示表（Fraction → dec4/6/10/12） | `docs/03 §十五` | `run_10`＋`10_display_table.json` |
| 11 | `11_trace_sweep.py` | 數字追溯（0 孤兒） | `docs/03 §十五` | `run_11`＋`11_trace_sweep.json` |
| 12 | `12_class_line_geometry.py` | 方向幾何 ＋ **定理 L5** | `docs/10`、`docs/08 §九` | `run_12`＋`12_class_line_geometry.json` |
| 13 | `13_sl3_coincidence.py` | **`SL3` 閉合**（39 例外刻畫） | `docs/11` | `run_13`＋`13_sl3_coincidence.json` |

> `scripts/*.pre_patch_*`（5 個）為改檔前備份，**不屬推導鏈**，一律排除於覆蓋檢（A1/A4）。

