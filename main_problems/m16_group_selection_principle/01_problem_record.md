# M16 — 公理層缺口：**群選擇原理**（Group Selection Principle）

> **狀態**: ⚪ **已註冊、未開推**（本 session 只建三件套；待其他 session 承接）
> **來源**: `M15 docs/25 §6` —— A₅ 之 irrep 恆等式解釋了 `60 = 16 + 44`，但「為何係 A₅」未有選擇原理
> **版本**: v11.0｜**性質**: 公理層（axiomatic），非計算層

---

## 1. 問題陳述

`M15 docs/25` 證：A₅ 之不可約表示維數 `d = [1,3,3,4,5]` 滿足

```
Σd² = 60（分母）｜Σd = 16（DM 分子）｜Σd(d−1) = 44（N_d）
⟹ Σd² = Σd + Σd(d−1)  ⟺  60 = 16 + 44        （同一 irrep 清單之一條恆等式）
```

⟹ 預算分母之分解**唔再係凑數**。但下一步立即撞牆：

> **為何係 A₅ 而唔係其他群？**

呢個唔係計算缺口 —— 係**公理層缺口**：需要一條「群選擇原理」（selection principle），
而 corpus 現時冇。

## 2. 已核事實（本 session 即場重算）

```
A₅：dims [1,3,3,4,5] ⟹ 相異非平凡 {3,4,5}：∏ = 60 = |A₅| ✓｜Σ = 12 ✓
S₅：dims [1,1,4,4,5,5,6] ⟹ {4,5,6}：∏ = 120 = |S₅| ✓｜Σ = 15 ✗
Σ = 12 且 ∏ = 60 之整數三元組：**唯一 (3,4,5)**
```

⟹ v10 舊有準則（見 §6 `O171`）**算術正確**，且會唯一挑出 `{3,4,5}`。

## 3. 缺口清單

| # | 缺口 | 具體問法 |
|:-:|:--|:--|
| **R1** | 準則之來源 | 「`∏` 相異非平凡 irrep 維數 = `|G|`」與「`Σ = 12 = B·N_gen`」兩條件**各自**之結構理由？為何係積與和，唔係平方和（`Σd² = |G|` 恆真、無鑑別力）？ |
| **R2** | 全域唯一性 | 所有階 `≤ 500` 之群，同時滿足兩條件者是否**只有** A₅？（現時只測過 S₅ 一例） |
| **R3** | 修飾詞之必要性 | 「**相異**」與「**非平凡**」兩個限定是否必要？去掉任何一個會否選出其他群？→ 若會，則準則之自由度 ≥ 2 |
| **R4** | 事後性 | 準則係**見到 A₅ 之後**寫出（v10 `O171` 文件時序）抑或事前可指定？若事後 ⟹ 須做 look-elsewhere 校正 |
| **R5** | 與 `60 = |A₅|` 之關係 | `M3` 已立「分母 `60 = |A₅|` 🟢」；而 `Σd² = |G|` 係恆真 ⟹ 兩者係同一陳述抑或兩條？若同一，`M3` 之 🟢 須降級為「恆真」 |

## 4. 判準（接受標準）

1. 準則**事前**指定（先寫判準，後掃群；不得見解後補）。
2. **全域掃描**：階 `≤ 500` 之全部群（GAP 或標準表），列出所有滿足者。
3. **look-elsewhere 校正**：候選準則族（積／和／平方和／類數 之各種組合）之命中率。
4. 判死**亦算結果**：若「群選擇」不可由結構決定 ⟹ 明寫「A₅ = 輸入」，並撤回任何「A₅ 係推導所得」之表述。

## 5. 範圍與邊界

- **不重推**：A₅ ↔ 88-site 配分（`O171` 已閉）、`60 = 16 + 44`（`M15 docs/25` 已閉）、
  冷斑位置（`p4`）、12 五邊形 ↔ SU(12)（`O102`）。
- **只處理**：「為何此群」及準則本身之地位。
- 跨版本：v10 側只讀，**不推送**；若需 v10 修訂，須由 v10 session 自行承接。

## 6. 參考集（v10 ＋ v11 A₅ 相關，按角色分類）

### 6.1 主先前工作（v10）

| 檔案 | 角色 |
|:--|:--|
| `v10 open_problems_fresh/o171_a5_partition_theory/` | ★ **主先前工作**：A₅ ↔ 88-site 配分理論（13 輪、58 腳本、1596 PASS）。`final_result.md:225` 已給群選擇準則；剩「家族識別原理性封頂」 |
| └ `docs/04_r1_sector_selection_law.md:67` | 「群選擇檢定（非平凡 irrep 維數之積 = `|G|`）」原文 |
| `v10 o137_cy3_topological_resonance/` | CY₃ 拓撲諧振；`docs/25_problem1_a5_synthesis.md`；`docs/24:259` 明寫「下一步應轉向：為何 A₅ 集 `{1,2,3,4,5,7,9,11,13}` 被選?」 |
| `v10 o19_lowl_dodecahedron/` | 低 `ℓ` 異常（`60°` 尺度、A₅ 節點網絡） |
| `v10 o102_12_pentagons_su12/` | 12 五邊形 ↔ SU(12) 增強 |
| `v10 o238_mass_as_cost/` | `scripts/27_a5_isomorphism_probe.py`、`docs/14_lo4_irreducibility.md` |
| `v10 o167_cmb_h0_tension/scripts/18_o3_a5_identity.py` | A₅ 身份之 CMB 側 |
| `v10 o213_world_dynamics/scripts/10_chirality_absolute_orientation.py` | 手性／絕對定向（`|GeoAut|` 相關） |
| `v10 o220_spin_origin/docs/13_chain_from_icosahedral.md` | 二十面體 → 鏈 |
| `v10 main_problems/p4_cmb_cold_spot/` | 冷斑位置（A₅ 幾何） |

### 6.2 v11 側

| 檔案 | 角色 |
|:--|:--|
| `m15/docs/25_a5_sixty_uniqueness.md` | ★ 本 O 之直接來源：`Σd² = Σd + Σd(d−1)`；`(3,16,41)` 非唯一（`41` 有 5 條讀法） |
| `m15/scripts/02_a5_harmonic_multiplicity.py`、`docs/02` | A₅ 諧波重數掃描 |
| `m3/01_problem_record.md:37` | 已立「分母 `60 = |A₅|` 🟢（`O223` `|GeoAut| = 60`）」 |
| `m12/SESSION_START.md:36-37` | 「A₅ 頂點標籤 🔴」（三死一生） |
| `m4/docs/{30,33,34,37,47}`、`m7/docs/{17,19}` | A₅ 出現於味／強子側之引用（待逐條核對是否涉群選擇） |

## 7. 推導時序索引（待承接 session 填）

| 序 | 事件 | 位置 |
|:-:|:--|:--|
| 0 | 本 O 註冊（由 M15 §22.6 提出） | 本檔 |
| 1 | GAP 4.14.0 + SmallGrp 1.5.4 本地部署（deb 解包，無 root）；具名群維數權威讀出 | `scripts/00`、`data/run_00` |
| 2 | 算術歸約：Σ=12 之 8 候選集 → L2 只留 {3,4,5} → \|G\|=60 被逼（無階上界） | `scripts/01`、`docs/01` |
| 3 | 全域掃描 92,570 群（11 片並行，fail=0）→ 準則唯一命中 A₅ | `scripts/02/02b`、`docs/02` |
| 4 | 修飾詞承重 ＋ look-elsewhere（c=1..40 只 c=12 中 A₅；族 17/45） | `scripts/03`、`docs/02` |
| 5 | 候選原理族 13 條 → 三條等價形式唯一命中 A₅；DNT={3,4,5} 有 11 群（GL(2,4) 反例） | `scripts/05`、`docs/03` |
| 6 | 定理 M16-1／M16-2；判詞：A₅ = 條件導出，殘項 MR1–MR3 全在上游 | `docs/03`、`docs/04` |
| 7 | 閉合：final_result、README／SESSION_START 更新、register 收口 ＋ handoff → M3 | 本目錄 |

### 附註更正（append-only；原文不動）

```
2026-11-03  狀態 ⚪ 已註冊、未開推  →  🟢 closed（見 final_result.md）
            §3 缺口 R1–R5 全部回答（docs/04 §1）
            §4 判準四項全部達成：① 準則事前可述（內容由鏈數供給，條文後驗已披露）
                                 ② 階 ≤ 500 全部 92,570 群掃描 ＋ 無階上界之算術證明
                                 ③ look-elsewhere 實測（docs/02 §4）
                                 ④ 未判死：A₅ 係導出，非「輸入」
```

## 8. 產物

```
01_problem_record.md   本檔
SESSION_START.md       承接指引
README.md              定位
（待承接 session 建 docs/、scripts/、final_result.md）
```

## 9. 追加輪與全鏈審計（append-only，2026-11-07）

```
| 序 | 事件 | 位置 |
|:-:|:--|:--|
| 8  | 追加輪 1：最低成本原理 ≡ 同一選擇定理（|G| = k·∏DNT，k=|G:G'|；11/11 精確） | scripts/06、docs/05 |
| 9  | 追加輪 2：變分公理 MF1 被反證（naive min → S₃）＋ 約束下 vacuous ⟹ 撤回；M16-3 | scripts/07、docs/06 |
| 10 | 追加輪 3：MF2 閉合（Ω_b 測 k=1，+0.80σ）＋ MF1′ 收窄（ω 幣制零解） | scripts/08、docs/07 |
| 11 | 追加輪 4：MF1′ 撤回（Σ=12 ∧ 非平凡 ∧ L2 ⟹ 8→1）；AP／連續係結果 | scripts/09、docs/08 |
| 12 | 全鏈審計閘建立：L1 雙跑、L2 獨立重推導、L3 文檔交叉核、audit 六項＋機器閘 | scripts/11、l2_*、l3_*、10_audit_verify |
| 13 | GAP 路徑衛生修復：scratch → 記錄內 data/gap/（版本釘 gap 4.14.0-3 / smallgrp 1.5.4-2） | scripts/gap_setup.sh、gap_run.sh |
```

### 附註（append-only；原文不動）

```
2026-11-07  §8「產物」所述之 docs/scripts 已落地（docs/01–08、scripts/00–11 ＋ 三個審計腳本）
            四數：L1 13/13 ｜ L2 18/18 ｜ L3 64/64 ｜ audit 33/33（FAIL 0）（2026-11-30 重跑；L1 13 支含 scripts/12、13）
            狀態維持 🟢 closed（追加輪不改變 closed；本 O 自身殘項 = 0）
            路徑衛生缺陷（GAP 指向會被 prune 嘅 scratch）已修並納入 audit ③
```

### 附註（append-only，2026-11-21）：M18 入向 handoff 裁決

```
| 序 | 事件 | 位置 |
|:-:|:--|:--|
| 14 | M18 三向張力（MD3 × M16 × M18/12）裁決：張力第三腿之前提 M16 並不持有 | scripts/12、docs/11 |
| 15 | 機器核：|Hom(A₅,S_k)| k≤4 → 1（置換下界 5）；線性最小忠實度 3；J=2|A₅ = 5 維 irrep | data/run_12.log |
| 16 | 判詞：無需例外；MD14（A₅ 只作用根上一層）與 B=4 相容；E3（B→5）結構性判死 | docs/11 §5 |
```

狀態維持 🟢 closed；M16 定理與四數不變。

### 附註（append-only，2026-11-30）：M3 反駁之裁決

```
| 序 | 事件 | 位置 |
|:-:|:--|:--|
| 17 | M3（11-22）對 MF2 兩點反駁：σ_k 慣例差 2.93×；k 之反演屬定義式 | m3 docs/19 §1 |
| 18 | 裁決：接受「+0.80σ 無張力」過強（殘餘 = R2 H₀ 張力，兩口徑差 0.042σ）；反駁「定義式」指控（1/20 = 3/60 零參數） | scripts/13、docs/12 |
| 19 | MF2 由 🟢 降 🟡；自我更正錯誤歸因（M3 κ=B⁻² 出自容量界，與 perfect 無關） | docs/07 附註、docs/09 OC6 |
```

狀態維持 🟢 closed（本 O 定理不變；MF2 屬追加輪殘項之收窄）。

產物補列（2026-11-30）：`docs/09_open_problems_inventory.md`、`docs/10_audit_round.md`、
`docs/11_m18_faithfulness_adjudication.md`、`docs/12_m3_sigma_convention_adjudication.md`；
`scripts/12_m18_faithfulness_adjudication.py`、`scripts/12_gap_m18_facts.g`、`scripts/13_m3_sigma_convention.py`。

### 附註（append-only，2026-11-30 closeout）：四條入向 ＋ `M16-2` 升格

```
| 序 | 事件 | 位置 |
|:-:|:--|:--|
| 20 | M18 回執（11-30 13:43）：全部吸收 MB6；三向張力解消 | 本檔 §9 附註／docs/14 §1 |
| 21 | M17 回執（11-30 15:32）：CQ5 改判結構 no-go（屬其域） | docs/09 §7 |
| 22 | M3 回執（12-01 12:25）：σ 口徑對賬 ⟹ 爭議消解 | docs/14 §3 |
| 23 | M3 追補（12-01 13:40）：階 60 唯一性**非枚舉五步證明** | docs/14 §2 |
| 24 | 本 O 機核五步支點 21/21 PASS ⟹ M16-2 升格；92,570 枚舉降為冗餘 | scripts/14、docs/03 附註 |
```

階段性 closeout（verdict = partial；可推集 = 空集，待新結構再開）。

### 附註（append-only，2026-12-03）：NA-5 入向

```
| 序 | 事件 | 位置 |
|:-:|:--|:--|
| 25 | M22 外部發還 NA-5（T3 勢能對稱群 A₅ vs SO(3)） | register 12-02 23:48 |
| 26 | 判：二擇皆假 —— V(W) 對稱群 = U(1)；A₅ perfect ⟹ 單分量不能破缺 A₅；π₀ = 0 ⟹ 無域壁 | scripts/15（16/16）、docs/15 |
```

狀態維持 partial（階段性 closeout）；NA-5 已答，下游屬 M17／M22。

### 附註（append-only，2026-12-03）：OB8 判結

```
| 序 | 事件 | 位置 |
|:-:|:--|:--|
| 27 | M22 發還 OB8（W 可否為 A₅ 多重態） | register 12-03 01:10 |
| 28 | 判：標量性 = 推導（V irrep-盲 ＋ 梯度正定 ＋ 唯一零模 ⟹ 均勻 VEV ⟹ 平凡表示），零參數 | scripts/16（12/12）、docs/16 |
| 29 | T3 域壁永久判死（相對 L_W）；復活需新結構三路 | docs/16 §5 |
```

### 附註（append-only，2026-12-03 收尾輪）：λ 數值更正 ＋ 兩條回執

```
| 序 | 事件 | 位置 |
|:-:|:--|:--|
| 30 | M22 回執（12-03 03:43）：接受 OB8 判詞，但指出 docs/16 之 λ₁(N=16) 漏 4 因數 | register |
| 31 | 接受更正：λ₁(16) = 0.152240934977（= 2−2cos(π/8)）；0.0380602337 = sin²(π/16) 為已廢中間量 | docs/16 附註更正1；scripts/16 λ 表 |
| 32 | M17 回執（12-03 04:38）：接受 NA-5、T3 域壁作廢、NA-5 封閉 | register；docs/09 §7 |
```

判詞不受影響（λ 判據只依「λ_n > 0（n ≠ 0）」）。本輪四閘：L1 19/19｜L2 18/18｜L3 68/68｜audit 33/33。

### 附註（append-only，2026-12-03）：OB2 攻堅

```
| 序 | 事件 | 位置 |
|:-:|:--|:--|
| 33 | OB2 攻堅：① 由「∏ = |G|（識別 60）」降為「|G| < 120（深層 < 840）」 | scripts/17（17/17）、docs/17_ob2_premise_weakening.md |
| 34 | 定理：DNT = {3,4,5} ∧ |G| < 120 ⟹ G ≅ A₅（92,570 群機核）；循環唔再承重 | docs/03 附註、docs/09 OB2 🟢 |
| 35 | 新殘留 OB9：深層計數律 = |G|·L₄（只承不等式） | docs/17_ob2_premise_weakening.md §3 |
```

### 附註（append-only，2026-12-03）：OB1 攻堅

```
| 序 | 事件 | 位置 |
|:-:|:--|:--|
| 36 | OB1 攻堅：判據只消費 (Σ,∏) ⟹ 點對點對應不可觀測；36 候選 = phantom dof | scripts/18（16/16）、docs/18_ob1_identification_scope.md |
| 37 | 8 候選集經 Burnside 篩 ⟹ 唯一 {3,4,5}；12 有兩鏈源 | docs/18 §2 |
| 38 | OB1 🟡 → 🟢-；新殘留 OB10（恰好三扇區 + 和 = 12） | docs/03 附註、docs/09 |
```

### 附註（append-only，2026-12-03）：OB9 攻堅

```
| 序 | 事件 | 位置 |
|:-:|:--|:--|
| 42 | 全窗掃描：可行窗 = [420, 839]；觀測 420 = 下緣（向下 0 餘裕、向上 2 倍） | scripts/20（18/18）、docs/20_ob9_deep_count_window.md |
| 43 | 判據對 D 敏感度 0 ⟹ D 係輸入、不可反推 | docs/20 §4 |
| 44 | 更正 docs/17「餘裕 2 倍」單邊措辭；上游命題形式化為「深層帶數 = L₄ = 7」 | docs/17 附註更正2 |
```

### 附註（append-only，2026-12-03）：帶結構直接推導（OB10 閉合）

```
| 序 | 事件 | 位置 |
|:-:|:--|:--|
| 45 | 拍譜反射恆等式 γ_{2B−n}+γ_n = γ_max（∀n，偏差 0）| scripts/21（29/29）、docs/21_band_structure_derivation.md |
| 46 | 自共軛 ⟹ Σ = kB ⟹「S=γ_max(B−1)」⟺「k=B−1」（兩數字同一句）| docs/21 §3 |
| 47 | 篩鏈逼出 {3,4,5} 唯一、k=3、S=12（唔需最小性）| docs/21 §4 |
| 48 | 自共軛降為推論：錨於質量殼 γ_4 = μ² ＋ 相鄰共軛對 | docs/21 §10 |
| 49 | OB10 🟢 閉合；新殘留 OB11（質量殼錨定）；OB9 降 🟢- | docs/09 |
```

### 附註（append-only，2026-12-03）：OB11 消解

```
| 序 | 事件 | 位置 |
|:-:|:--|:--|
| 50 | 127 個角標子集掃描：只用 ④／①+Burnside／cap，唯一存活 {3,4,5} | scripts/22（17/17）、docs/22_ob11_anchor_dissolution.md |
| 51 | 錨定與自共軛降為**推論**（OB11 消解）；ablation 定三條承重 | docs/22 §4–§5 |
| 52 | M16 缺口收斂至：OB4（鏈譜帶結構）＋ 深層下界 420（觀測界） | docs/22 §9 |
```

### 附註（append-only，2026-12-03）：OB4 承重判定

```
| 序 | 事件 | 位置 |
|:-:|:--|:--|
| 53 | 負結果：計數恆等式對任何嚴格遞增譜皆真 ⟹ 平凡（非譜之結構證據） | scripts/23（17/17）、docs/23_ob4_spectrum_load_bearing.md |
| 54 | 篩函數不引用 γ；隨機單調譜同結論 ⟹ 譜函數對 A₅ 零承重 | docs/23 §4 |
| 55 | OB4 🔴 → 🟡 非阻塞；M16 承重清單收斂至三輸入 | docs/09、docs/23 §9 |
```

### 附註（append-only，2026-12-03）：OB3 轉形

```
| 序 | 事件 | 位置 |
|:-:|:--|:--|
| 56 | 唯一解 ⟺ C = D/L₄ ∈ [60,71]，對 B ≥ 3 全然 B-無關 | scripts/24（16/16）、docs/24_ob3_family_count_window.md |
| 57 | 翻譯：D ∈ [420, 497]；觀測 420 貼下緣；競者 {3,4,6} ⟹ D ≥ 504 破 | docs/24 §4 |
| 58 | look-elsewhere 由 1.79%（組合、錯零假設）改 9.29%（計數軸、更保守） | docs/24 §5 |
```

### 當前水位（append-only，2026-12-03 OB3 輪）

```
四數：L1 28/28 ｜ L2 18/18（104 keys）｜ L3 106/106（21 docs）｜ audit 36/36（FAIL 0）
腳本 37 支 ｜ docs 25 份 ｜ 零 git ｜ register 待承接 0
（2026-12-04 八步收尾輪：L2 擴至 104 keys、L3 由 68→106 檢查（覆蓋 21 份 docs）、audit 33→36（+A13a/b/c 文檔圍欄閘））
（上方 136 行之「L1 13/13」係 2026-11-30 之歷史記錄，保留不改）
```

### 附註（append-only，2026-12-03）：OB3 消解（k=3 推論）

```
| 序 | 事件 | 位置 |
|:-:|:--|:--|
| 59 | T1：ab < a²+b² 恆真 ⟹ k=2 永不滿足 Burnside（任何 cap） | scripts/25（15/15）、docs/25_ob3_member_count_derivation.md |
| 60 | T2 k≠1；T3 四度最小積 120 > cap 60 ⟹ k≠4；機核只 k=3 有解 | docs/25 §2–§3 |
| 61 | ⟹ 撤「k = B−1」前提；OB3 🟢 消解（成員數＋成員值皆推論） | docs/09、docs/19,21 附註 |
```

### 附註（append-only，2026-12-04）：八步收尾輪

```
| 序 | 事件 | 位置 |
|:-:|:--|:--|
| 62 | ① 腳本歸檔：37 支全在 scripts/；無 oneoff／probes 目錄（本輪 5 個 python3 -c 探針已升為 scripts/24、25 正典支，映射見 docs/13 §5） | docs/13 |
| 63 | ② 審計擴充：L2 加 §3′ OB 鍵集（76→104 keys）；L3 claims 由 10 份擴至 21 份（68→106 檢查）；audit 加 A13a/b/c 並擴至四件套 | scripts/l2、l3、10 |
| 64 | ③ 數字無漂移：L3 106/106、audit 36/36 全綠；L2 首批 4 鍵與文檔不符（win_len／le_counting／npairs／ngt1），已按文檔語義修正為 78、78/840、21、5 | data/l2、run_l3.log |
| 65 | ④⑤ Handoff：入向 17 全結清（待承接 0）；本輪回覆 M31（D8 修復）、M22／M15／M3（收據＋OB3/OB4/OB11 通報） | register |
| 66 | ⑥ 交付後審計：audit 36/36、L3 106/106、L1 28/28；下游影響 = 0（三收據對象零動作） | data/*.log |
| 67 | ⑦ 四件套同步至 2026-12-04 水位；SESSION_START §四 殘項表重寫為 OB1–OB12 | 四件套 |
| 68 | ⑧ 殘留：OB1 🟢-／OB2 🟢／OB3 🟢／OB4 🟡／OB5 🔴／OB6,7 🟡／OB8–OB11 🟢／OB12 🔴 新增（D 之結構來源） | docs/09 |
```

### 附註（append-only，2026-12-04）：階段性 closeout

```
| 序 | 事件 | 位置 |
|:-:|:--|:--|
| 69 | 階段性 closeout（partial 凍結）：結論、唯一硬判據、殘留總表、重開條件 R1–R4、接手者必讀三條 | final_result.md 末段 |
| 70 | 四閘：L1 28/28、L2 18/18（104 keys）、L3 106/106（21 docs）、audit 36/36（FAIL 0）；scripts 37、docs 25 | data/*.log、data/*.json |
| 71 | commit 範圍：僅本 O 目錄；未 push（本地 main ahead 15／behind 120，與遠端分叉，不 force-push） | 本輪 commit |
```

### 附註（append-only，2026-12-16）：修正本 O 之 register REF-MISSING（5 條）

```
| 序 | 事件 | 位置 |
|:-:|:--|:--|
| 72 | 症狀：register check 報 M16 REF-MISSING ×5（12-04 收尾輪之 handoff／note，ref 寫成 'M16/docs/10_audit_round.md'、'M16/final_result.md' 等自帶 pid 前綴之假路徑） | problem_register/register.jsonl |
| 73 | 根因：`check_ref_path` 已備 oNNN／slug 前綴剝除兩類（2026-10-08/09），但無「本 pid 自身前綴」類 ⟹ 剝無可剝 | register.py §check_ref_path |
| 74 | 修法（翻譯層，非改歷史）：新增類① 延伸 —— ref 以本 pid 開頭者，剝走前綴後只對**本 pid 自己目錄**（theme_dir）求解；唔做全庫猜測 | register.py（+comment 2026-12-16） |
| 75 | 附修：`audit-refs` 之 external 分類原先把任何 'M\d+' 開頭 ref 當外部引用 ⟹ 同批 5 條誤計；改為先過 check_ref_path，能解析者不計 external | register.py §cmd_audit_refs |
| 76 | 機核：check 之 M16 REF-MISSING 5→0；全域 HARD DRIFT 23→18（餘 18 全屬他記錄）；audit-refs --pid M16 = stale 0／format 0／history 0／external 0 | register.py check／audit-refs |
| 77 | 負面控制（仍須 MISSING）：'M16/docs/99_nonexistent.md' ✓、'docs/some_missing.md' ✓、他 pid 引用本 O 路徑（M22→'M16/docs/…'）✓、路徑穿越 'M16/../docs/…' ✓ | check_ref_path 單元探針 |
| 78 | 備份：register.py 改前已備 ~/.hermes/cache/scratch/pre_patch/register.py.20261216_151743.bak（sha256 86b5c5e2…） | pre_patch |
```

### 附註（append-only，2026-12-16）：R9 加固輪（預註冊 → 結果）

```
| 序 | 事件 | 位置 |
|:-:|:--|:--|
| 79 | 預註冊 docs/26（13 條預測，計算前凍結；明示禁推 OB12） | docs/26_prereg_round9.md |
| 80 | scripts/26 三節：rung 三讀、C 軸窗＋prior、k 窗通式；22/22 PASS | data/run_26.log、data/26_r9.json |
| 81 | 結果：11/13 命中；P4「三讀皆相容」FAIL（實測只有內部模相容）、P8 落差範圍 FAIL（3.5×／7.0× vs 預寫 2.9–6.5×） | docs/27 §1 |
| 82 | P4 失敗之副產物（標後驗）：L₄ = 2B−1 由「D=420 整除 ∧ C=60 唯一」反逼 ⟹ OB9 收窄 | docs/27 §2 |
| 83 | look-elsewhere 改寫：結構量 = 窗 [60,71]＋端點；9.29% 降為 prior 特例（禁單引作顯著性） | docs/27 §3 |
| 84 | k 窗通式 [min∏_k, 同 k 次小∏−1]；k_max(60)=3、k_max(120)=4；k=4 窗 [120,143] | docs/27 §4 |
| 85 | L2 +§3″ 十鍵（104→114 keys）；L3 +docs/27 十條（106→117／22 docs）；audit CORE_PY/PRODUCER/run_chain 加 26 | scripts/l2、scripts/l3、scripts/10、scripts/run_chain.sh |
```

### 附註（append-only，2026-12-16）：R10 OB12 可解性判定

```
| 序 | 事件 | 位置 |
|:-:|:--|:--|
| 86 | 預註冊 docs/28：S 集凍結（16 常數，禁 60／12／41／420）、P1–P6 | docs/28 |
| 87 | scripts/27：乘法族／加法族覆蓋、420 表示數；事實 6/6 PASS、預測 3 HIT／2 MISS | data/run_27.log、data/27_ob12.json |
| 88 | P2 MISS（覆蓋 14.6% vs 預寫 ≥60%）⟹ 方向相反：唯一分解具選擇性（~7:1），no-go 失效 | docs/29 §1 |
| 89 | 判：OB12 🟡 arithmetic-only（420 = 3·4·5·7，4 扇區無一識別；F₅ 無算子身份） | docs/29 §4 |
| 90 | 禁區新增：禁 3·4·5·7 作導出來源；禁加法湊數（41/41 = 100% 覆蓋） | docs/29 §4、docs/09 §9 |
```

### 附註（append-only，2026-12-20）：發還／回執清理

```
| 序 | 事件 | 位置 |
|:-:|:--|:--|
| 91 | 入向賬目：23 條（9 來源）；本輪前待承接 5 ⟹ 全部回執後 = 0 | register status --pid M16 |
| 92 | 回執 5 條（全標「無需再回」）：→M22（終端收訖、λ₁ 一致）｜→M15（★9.29% 降 prior 特例、窗不變） | register handoff |
| 93 | →M3（★四項更新：L₄=2B−1 反逼／prior 表／k 窗通式／OB12 arithmetic-only）｜→M55（RP3：k 同名不同物、撤回正確） | register handoff |
| 94 | →M31（D8 結案收訖：根因與 A13a/b/c 一致） | register handoff |
| 95 | 出向累計 25 條，全部已有對方回覆（零懸空）；本 O drift 0；版本閘 0 次 | register |
```

