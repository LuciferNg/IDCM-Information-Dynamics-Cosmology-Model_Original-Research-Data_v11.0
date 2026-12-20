# M24 docs/51 — 收官定稿：正向恆等式／對照式否定／無效路線（三欄 ＋ kill 條件）

> 本檔為 M24「結構語言層」35 輪攻堅之**收官索引**。
> 原則：**正命中有證據力；負命中在稀疏池下無證據力**（docs/50 校準；池覆蓋 15.2%，0 命中 p ≈ 0.85）。
> 故本檔之否定一律為**對照式**（同池 A 有、B 無），並逐項附 kill 條件。零 git。

---

## 甲、正向恆等式（零參數，有證據力）

| # | 恆等式 | 值 | 出處 | kill 條件（何者會推翻它） |
|:--:|:--|:--:|:--:|:--|
| A1 | `Λ²V ≅ 2B·(3⊕3′⊕4⊕5)`（trivial 重數 0） | 120 | docs/46 | 若 A₅ 特徵標表或 irrep 多重集有誤（已 25/25 正交機核）；或 V 之多重集改變 |
| A2 | `2B = m(Λ²V) = Σdim/2` | 8 | docs/46 | 同上；且需「Λ² 重數均勻」成立（已核，Sym² 不均勻為對照） |
| A3 | `h11 = m₄(Sym²V)·dim V₄ = 9·4` | 36 | docs/47 | tier-1 唯一；若出現第二個 zero-parameter 同值構作則失去唯一性（非推翻恆等式本身） |
| A4 | `45 = m₅(Λ³V) = Σγ/2` | 45 | docs/47 | 同上（唯一） |
| A5 | `16 = m₁(Sym³V) = Σdim` | 16 | docs/47 | 同上 |
| A6 | `98 = ½(Σdim² − Σd²) = dim Λ²V − Σ C(d_i,2)` | 98 | docs/48 | 恆等式本身不可推翻，但**無判別力**（對任何多重集皆給一數） |
| A7 | `36 = dim(V₃⊗V₃′⊗V₄)`（單一典範塊，deg 3） | 36 | docs/40 | 若塊標籤非典範（已核：標籤互異） |
| A8 | 跡不變：`h11 + h21 = N_d + Σγ` | 134 | docs/44 | 若出現第五個獨立量（如 χ 獨立給定）則 dof 改變，須重算 |
| A9 | 缺陷對稱：`N_d − h11 = h21 − Σγ` | 8 | docs/44 | 同上（與 A8 同源，同一自由度之兩寫法） |
| A10 | `Aut(C₈₈) = D₈₈`，階 `176 = 2⁴·11`，元素階無 3、無 5 | — | docs/43 | 若鏈之承載圖非 88-cycle |
| A11 | `#sign = 2`（偶環二部著色恰 2，差全域翻轉） | 2 | docs/45 | 若 N 為奇數 |
| A12 | dof 定理：四數＋跡不變 ⟹ `dof = 1`，`2B` 係唯一剩餘參數 | — | docs/45 | 若上游另給獨立約束（如 χ 獨立） |
| A13 | `Λ³V` 之 98 子集和 = **133,402**；36 = **790**；`Sym³` 98 = 97,419、36 = 529 | — | docs/36／46 | 若塊分解或 DP 有誤（已加零維塊防護、兩腳本互證） |
| A14 | 43 ∉ 任何 `Λ^k/Sym^k` 單塊維數（k ≤ 4）；素因子障礙 {2,3,5,7} | 43 | docs/41 | 若 k ≥ 5 出現因子 43（不可能：因子由 d ≤ 5 生成） |

## 乙、對照式否定（有證據力：同池 A 有、B 無）

```
B1【L1 已死】同一判準同一池下：
   · 單塊：36 有（V₃⊗V₃′⊗V₄）／98 **無**
   · 等型重數：36 有（9·4，tier-1 唯一）／98 **無**
   · Schur（11 個 λ）：36 於 D₄(Sym²) 有／98 **無**
   · 次數：36 於 deg 3 有、deg 2 須選（3 選 1）／98 於 deg 3 **無**（133,402 條須選）
  ⟹ 98 側四軸全無，36 側皆有 ⟹ **配對不可能由表示層內部獲得**（docs/48）
  kill 條件：找到一條**跨層 functor**（表示層 → Hodge），且其像恰為 (36, 98)

B2【S1 可機械化，S3 不可】
   S1a（典範性）：可判（X 典範 ⟺ X = atom 直和；block 94／atom 440）✅
   S1b（多候選選取）：不可判 —— **即 S3**（同一事两名）🔴
   ⟹ 「S1 ≡ S3」字面錯、精神對（docs/46）
  kill 條件：若給出「宇宙之典範選定規則」（非宣告），則 S1b 可降級

B3【43 之素數障礙只及單塊層】
   單塊：43 → 0；36 → 1 ⟹ 對照成立
   塊和：43 → Λ² 234／Λ³ 2,132 ⟹ **「43 無典範讀法」被否證**（docs/46 §七自更正）
  kill 條件：無（已自更正並回退 N3 至 🟡）
```

## 丙、無效路線（禁區 ＋ 為何）

| # | 路線 | 為何無效 | 出處 |
|:--:|:--|:--|:--|
| C1 | 由四數（N_d、Σγ、h11、h21）算術定 `2B` | **dof = 1** ⟹ 原理上不可能（非搜尋不足） | docs/45 |
| C2 | 由鏈側對稱選 `2B = 8` | 階 8 子群至少兩個且行為迥異；三個典範量皆 = 8 | docs/27 |
| C3 | 「98 於 deg 3 有唯一讀法」 | 實測 **133,402** 條 | docs/36 |
| C4 | 「44／90 結構上不可能」 | 成對層 44→170／222、90→166／75 | docs/34 §六 附註 |
| C5 | 「43 無任何典範讀法」 | 塊和 234／2,132（docs/41 附註） | docs/46 |
| C6 | 塊和／atom 宇宙作判準 | 可達數 10¹⁵–10²⁹ ⟹ 無判別力 | docs/46 |
| C7 | 用「0 命中」證明「X 非結構量」 | 池覆蓋 15.2%，0 命中 p ≈ 0.85 ⟹ 無證據力 | docs/50 |
| C8 | 負命中不作對照之孤立否定 | 同上（通則） | docs/50 |
| C9 | 由鏈側算術造 Hodge 數（非 rep 層） | 與 A12 一致；且「非 rep 量」推論本身已在 C7 收窄 | docs/49 附註 |

## 丁、殘留清單（收官狀態，逐項附 kill／解鎖條件）

```
✅ 已閉：R1｜R5（容量型）｜R6｜N4｜N5｜N7（無條件）｜N9（環自同構）｜N10｜H1｜N1a｜N1c
🔴 已定死：L1（四軸對照式否定）｜N1b（≡ S3，已正確命名）｜N3（回退 🟡：可達但無判別力）
🟡 待上游：R4／R2 合流為**命題 Π**（Π_{2B} = Π_sign ⊗ Π_branch；sign ✅=2、branch 待證 = dim V₄）
   解鎖條件：上游（O56 動力學）證 Π；或給出跨層 functor（= B1 之 kill 條件）
🟡 判準層：N2（五讀法不可統一）｜N6（同值不同源）—— 皆屬範疇／身份問題，無新計算入口
```

## 戊、本 M 之方法論沉澱（可移植）

```
① 判別力 = 宇宙粗細之函數（S1c，docs/46）
② 正命中有證據力；負命中須附池密度或對照（docs/50）
③ 數值選擇性 ≠ 算子身份（docs/33）
④ 免選擇性與正確次數互斥（docs/40）
⑤ 自由度定理：可定之量必由算子陳述供給，非由數字算術（docs/45）
⑥ 合流點：L1（functor）＝ Π（branch 因子）＝ R4（機制）—— 三者係**同一個缺口**
```

## 己、誠實標記

```
· 本檔為索引；一切數字以各 docs 之機核為準（scripts/ + logs/）
· 「已死」「不可」等判詞之範圍限於本 M 已檢查之宇宙；跨層 functor 未檢查（不存在性未證）
· 不改任何既有 doc 之原文；零 git
```

## 庚、機核索引（本檔每一條之腳本出處）

| 條目 | 腳本 | log／data |
|:--|:--|:--|
| A1、A2 | `scripts/41_s1_mechanisation.py`、`scripts/42_multiplicity_criterion.py` | `logs/41.txt`、`logs/42.txt`；`data/41_s1_mechanisation.json`、`data/42_multiplicity_criterion.json` |
| A3、A4、A5 | `scripts/42_multiplicity_criterion.py` | `logs/42.txt`；`data/42_multiplicity_criterion.json` |
| A6 | `scripts/43_schur_scan.py` | `logs/43.txt`；`data/43_schur_scan.json` |
| A7、A14 | `scripts/35_degree3_choice_free.py`、`scripts/36_43_prime_obstruction.py` | `logs/35.txt`、`logs/36.txt` |
| A8、A9 | `scripts/39_defect_symmetry.py` | `logs/39.txt`；`data/39_defect_symmetry.json` |
| A10 | `scripts/38_n9_cycle_automorphism.py` | `logs/38.txt`；`data/38_n9_cycle_automorphism.json` |
| A11、A12 | `scripts/40_2B_dof_theorem.py` | `logs/40.txt`；`data/40_2B_dof_theorem.json` |
| A13 | `scripts/32_pair_selection_equivariance.py`、`scripts/41_s1_mechanisation.py` | `logs/32.txt`、`logs/41.txt`；`data/32_pair_selection_equivariance.json` |
| B1 | `scripts/35`、`scripts/42`、`scripts/43`、`scripts/37_canonical_pairing_swap.py` | 見上；另 `data/37_canonical_pairing_swap.json` |
| B2 | `scripts/41_s1_mechanisation.py` | `logs/41.txt` |
| B3 | `scripts/36`、`scripts/42` | `logs/36.txt`、`logs/42.txt` |
| C1 | `scripts/40_2B_dof_theorem.py` | `logs/40.txt` |
| C2 | `scripts/24_l1b_2B_forcing.py` | `logs/24.txt`；`data/24_l1b_2B_forcing.json` |
| C3、C4 | `scripts/32`、`scripts/31_hodge_combination_reachability.py` | `logs/32.txt`、`logs/31.txt` |
| C5、C6 | `scripts/36`、`scripts/41` | `logs/36.txt`、`logs/41.txt` |
| C7、C8 | `scripts/45_criterion_extrapolation.py` | `logs/45.txt`；`data/45_criterion_extrapolation.json` |
| C9 | `scripts/44_cross_layer_dictionary.py` | `logs/44.txt`；`data/44_cross_layer_dictionary.json` |