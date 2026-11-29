# M28 final_result — W-field 自耦合 g₄ = 16/41 之散射預言（環側）

> 狀態：🟡 部分閉合（verdict = partial）｜2026-11-28 closeout
> 腳本：`scripts/00`–`05`（34 + 21 + 24 + 19 + 18 + 21 = **137 checks**，全 EXIT 0；兩跑 byte-identical）
> 判準：SESSION_START §二 T1/T2/T3（跑前寫死）｜01_problem_record §七（零參數／解析先於數值／dps ≥ 40）

---

## 一句話

> **`σ(hh → hh)` 可零參數算盡（M_thr = 64/41 精確），但七條觀測通道逐項判死 ⟹ 預言但不可測；
> 真收穫是三條層無關恆等式、一個層級裁定（m_h = 4M₀/√123 ≠ M₀/2），以及 B2 分支之 90／88 扇區載體。**

---

## 一、判詞（T1／T2／T3）

| # | 待證 | 結果 | 依據 |
|:--:|:--|:--:|:--|
| T1 | σ(2→2) 零參數可算、無自由參數 | **✅** | `docs/02` §一–§四；M = −g₄[1+3Σ1/(x−1)]；a·m_h = −2/(41π) |
| T2 | 與至少一個觀測上限相容或可預言 | **🔴** | `docs/03`：C-a 失效（h 有 2 條衰變道、τ = 7.8e−19 s、Ωh² = 5.2e−12）；C-b 失效（g₄ 不入 φφ）；七通道判死 |
| T3 | 只用環側（C = 88），無 Dirichlet 量作正規化 | **✅** | 正規化全用 Σγ(/88) = 90、Ω_Λ、M₀；/90 只作 M14 §49 no-go 引用 |

**verdict = partial**（T1 完成、T2 結構性判死、T3 守住界線）。非 falsified：
g₄ = 16/41 本身未被否證，被否證者為「其可觀測性」。

---

## 二、散射指紋（層無關之精確結果）

```
g₄        = 24λ_C = 16/41 = 0.39024390243902439024…            EXACT
g₃        = g₄⟨φ⟩ = (16/41)·M₀ = 10.8881619512 MeV             EXACT
M(s,t,u)  = −g₄[1 + 3/(x−1) + 3/(y−1) + 3/(z−1)],  x+y+z = 4
M_thr     = 4g₄ = 64/41 = 1.5609756098                          EXACT（純數）
g₃²/m_h²  = 3g₄ = 48/41 = 1.1707317073                          EXACT
g₄/m_h²   = 3/M₀² = 3.853757320031923e−3 MeV⁻²                  EXACT
a         = −2/(41π m_h)  ⟹  a·m_h = −2/(41π) = −0.01552731152  EXACT
σ_low     = 8πa² = 32/(1681π m_h²)                              EXACT 形
```

絕對值（採用層 C，m_h = 10.0629631 MeV）：
`σ_low = 5.98385e−5 MeV⁻² = 2.32999e−26 cm²`、`a = 0.304479 fm`。

---

## 三、層級裁定（R1 之硬結果）

```
13.9505 MeV = M₀/2 之出處：O37 §4c.3，m = 2M₀√κ，κ = B⁻² = 1/16
  ⟹ κ_lat = 1/16 超臨界 13.73×（κ_crit = sin(π/88)/⟨W⟩ = 0.00455132）
  ⟹ O37 自身文件列「B⁻⁴ vs B⁻² 未裁定」，且 B⁻² 無獨立推導
與 g₄ = 16/41 並用之自洽值：m_h = 4M₀/√123 = 10.0629631 MeV（λ = 2/123 反解自洽）
兩包之比 = √123/8 = 1.3863170633（≠ 1 ⟹ 不同位勢，非單位換算）
```

**裁定**：本 M 採 `m_h = 4M₀/√123`；`13.9505 MeV` 降為替代約定。
下游衝擊（只記錄，版本閘不寫入 v10.0）：
- O125 樹層表／Π_h／閾值表以 m_h = 13.9505 算出 ⟹ 需其自身 session 重算；
- O125 §5.2「h → φφ 通道 = 3 = N_gen 🟡 候選」以 m_h = 10.063 只餘 {1,2} ⟹ 該巧合失載體；
- O206 docs/14 line 160 之「V''(W₀) = 4μ² = 8 ⟹ m = M₀/2」為同族層級混寫。

---

## 四、B2 分支（`docs/04`）

```
① 位移對稱：∂V/∂θ = 0、∂²V/∂θ² = 0（sympy 精確）⟹ m_q 只依 |W|；θ 只准導數耦合
② 量綱加強版：y_f = m_f/M₀ ⟹ 9 個費米子中 6 個 y > 1（y_t = 5842）⟹ 線性 Yukawa 寫法
   結構上不可用；正確形式 m_q = M₀·f(|W|/W₀)，f = O(1)，5.5 個數量級交 M26
③ 三條後果：δm_q/m_q ≤ δ|W|/|W₀|（觀測映射 Δμ/μ ≲ 1e−5）；44 線離散調制；兩扇區可分開盲測
④ §5.5 扇區對應：整數扇區 Σγ = 90、半整數扇區 Σγ = 88（同鏈，EXACT）；
   半整數扇區 gapless（γ_min/γ_1 = 1/3.9987）⟹ 假說由 🔴 升 🟡（載體存在，角色指派未證）
   M14 §49（環 /88 ↔ Dirichlet /90）no-go 不受影響，不得混引
```

---

## 五、開放項（P）

| # | 項 | 狀態 | 下一步 |
|:--:|:--|:--:|:--|
| P1 | 2→2 截面零參數計算 | ✅ 閉合（`docs/02`） | — |
| P2 | 散射長與 m_h 之關係 | ✅ 閉合（a·m_h = −2/(41π) EXACT） | — |
| P3 | 觀測通道普查 | 🔴 否定（結構性：無漸近態 + g₄ 不入 DM/SM） | 除非發現 h 之非熱丰度來源（凝聚振盪），否則不可測 |
| P4 | m_h 之層級正典（B⁻² vs B⁻⁴ vs λ 反解） | 🟡 部分（本 M 採 λ 反解 4M₀/√123） | 等 O37 之 κ 裁定落地（v10.0 側） |
| P5 | 扇區→物理角色指派（B2 §5.5 殘餘） | 🔴 未證 | 需算子（半整數移位已具地位，缺角色映射） |
| P6 | O125 下游重算（m_h 換值） | 🔴 外部（版本閘） | O125 自身 session |

---

## 六、密度基準與驗證

```
N_search = 1（全部結構恆等式；無池掃描、無擬合）
N_trials = 0（零隨機）
d_obs = 0（無外部觀測數據可對；R3 全為上限比較，每項附數字）
q_obs = N/A
硬編碼字面 True：0（scripts/05 §C AST 掃描）
獨立重算：scripts/05 §A（第一原理）＋§B（t 積分 vs cosθ 積分，兩路線 rel dev < 1e−40）
```

## 七、產物

```
scripts/00_repro_gate.py            34/34   data/00_repro_gate.json
scripts/01_mdelta_provenance.py     21/21   data/01_mdelta_provenance.json
scripts/02_amplitude_sigma.py       24/24   data/02_amplitude_sigma.json
scripts/03_channels.py              19/19   data/03_channels.json
scripts/04_b2_branch.py             18/18   data/04_b2_branch.json
scripts/05_final_audit.py           21/21   data/05_final_audit.json
docs/01_conventions_and_layer_ledger.md   docs/02_amplitude_and_cross_section.md
docs/03_channel_survey.md                 docs/04_b2_branch.md
```

---

## 八、audit-verify 一輪（2026-11-30）

```
四數：L1 138/138｜L2 17/17｜L3 81/81｜audit 45/45（兩跑 byte-identical）
基建：scripts/l2_independent_verify.py、l3_doc_crosscheck.py、06_audit_verify.py、run_chain.sh
報告：docs/05_audit_verify.md（水位／六項核對／漂移表／傳播表／殘留 P4–P10）
改正 3 項漂移：D-a scripts/00 標籤（Ω_Λ 兩值）、D-b 176=4N_d 升格 producer、D-c L2 I5 閉式（2N−2→2N）
Handoff：M31→M28 D6/D7 已套用並回執；M28→M14 §48.5 附註請求（未推送 v10.0：版本閘）
判詞不變：verdict = partial（T1 ✅／T2 🔴／T3 ✅）
```
