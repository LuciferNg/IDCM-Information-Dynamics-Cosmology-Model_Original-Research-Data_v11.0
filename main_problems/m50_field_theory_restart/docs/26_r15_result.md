# M50 第十五輪結果 — R15：R4 閉合（12 個規範生成元）

> 執行：`scripts/16_r15_gauge_generators.py`（**9 gates PASS、0 FAIL、EXIT=0**；經修正）。
> 判準：`docs/25_r15_prereg.md`（已標事後謄寫）。
> 數據 `data/16_r15_gauge_generators.json`｜日誌 `logs/16_r15_gauge_generators.txt`。

---

## §一 判詞

**R4 閉合於 0 bit：`dim U(A_F) = 1+3+9 = 13`，么模條件 −1 ⟹ **12 = 1+3+8**（U(1) + SU(2) + SU(3)），與 R12 由內容反鎖之群完全一致。**

## §二 主鏈

### ① module 維數由內容讀出（非假設）

```
R9 canonical 之 (colour, weak) 結構 = {(1,1), (1,2), (3,1), (3,2)}
⟹ 每個多重態必為 A_F 某一單純和項之【完整不可約 module】
⟹ module 複維數必須恰為 state count：1、2、3
```

### ② Wedderburn 型全掃（M_n(K)，K ∈ {ℝ, ℂ, ℍ}，n ≤ 3）

```
M₁(ℝ)  cdim 1  real         dim U = 0
M₁(ℂ)  cdim 1  complex      dim U = 1     ✓ dim 1 之唯一複 module
M₁(ℍ)  cdim 2  quaternionic dim U = 3     ✓ dim 2 候選
M₂(ℝ)  cdim 2  real         dim U = 1     ✗ 手性剔
M₂(ℂ)  cdim 2  complex      dim U = 4     ✓ dim 2 候選
M₂(ℍ)  cdim 4  quaternionic dim U = 10
M₃(ℝ)  cdim 3  real         dim U = 3     ✗ 手性剔
M₃(ℂ)  cdim 3  complex      dim U = 9     ✓ dim 3 之唯一複 module
M₃(ℍ)  cdim 6  quaternionic dim U = 21

⟹ A_F = ℂ ⊕ ℍ ⊕ M₃(ℂ)
⟹ 殘餘歧義 = dim-2 和項之 {ℍ, M₂(ℂ)} ⟹ ≤ 1 bit（由 order-one 條件鎖定，宣示之公設）
```
（`dim U` 用正確公式：U(ℝⁿ) = n(n−1)/2、U(ℂⁿ) = n²、Sp(n) = n(2n+1)。）

### ③ 生成元計數（精確整數）

```
dim U(ℂ) = 1；dim U(ℍ) = Sp(1) ≅ SU(2) = 3；dim U(M₃(ℂ)) = U(3) = 9
⟹ dim U(A_F) = 1 + 3 + 9 = 13
么模（每和項 det = 1）：U(3) → SU(3)，−1；ℍ 已係 SU(2)（么模）；ℂ 之 U(1) 保留（= hypercharge）
⟹ dim gauge = 1 + 3 + 8 = 12 ✓
```
**記帳無關性**：若改用 U(ℍ) = U(2) = 4 之記帳，則 14 − 2 = 12，答案相同 ✓。

### ④ 殘餘 1 bit 是否影響 R4？

```
A_F' = ℂ ⊕ M₂(ℂ) ⊕ M₃(ℂ)：dim U = 1+4+9 = 14；么模（−1 −1）⟹ 12 ✓
⟹ 兩個候選給出同一 dim = 12 ⟹ R4【不受該 bit 影響】⟹ R4 = 0 bit
（差異在 module 之實結構 ℍ vs ℂ² ⟹ 只影響 reality/CP 結構，不影響生成元數）
```

## §三 R1–R5 收束表

```
R1 有限結構        ✅ 有限代數 ⊕ 有限 Hilbert 空間（譜三元組）
R2 粗粒化維度 4     ✅ 譜維度可量（R14：d̂ = 4.035）
R3 手性費米子       ✅ GW/overlap 唯一支（R14 D2）；複 module 要求已在 §二② 使用
R4 12 生成元        ✅ 本輪：13 − 1 = 12 = 1+3+8（0 bit）
R5 零自由整數       ⚠️ 條件式：對稱載體 ≤ 4.58 bit；最小 |G| ⟹ 0（R14 D4）
```

**⟹ R1–R4 全部關閉；R5 係唯一條件式項，而其 0 bit 依賴「最小 |G|」準則（最小性），與 R9/R10 同一原則。**

## §四 邊界（Z26：公設歸屬必須明示）

```
① 本輪用到【么模條件】（Connes 之宣示公設），唔係本輪推導 ⟹ 離散框架之公設集 ≠ 連續框架之 AX1–AX3。
   誠實比較：連續樹 3 條公設；離散樹 = 譜三元組 7 條 + 么模 1 條。
   但離散樹之整數係拓撲後果（R14 D3），連續樹則零容量（R13）⟹ 交換係【划算】的，理由已量化。
② A_F 之 dim-2 和項殘餘 1 bit（ℍ vs M₂(ℂ)），由 order-one 條件鎖定；本輪【未】推導該條件。
③ 未做：order-one 條件之獨立推導；KO-dimension 6 之來源。
```

## §五 更正（2 條，皆我錯）

```
① 首版 dim U(ℍ) 誤用 U(2) = 4（Z25），且複維數公式對 real type 誤給 1/2、3/2。
   改：cdim = n·{ℝ:1, ℂ:1, ℍ:2}；dim U 用 U(ℝⁿ)=n(n−1)/2、U(ℂⁿ)=n²、Sp(n)=n(2n+1)。
   ⟹ 計數由「14 − 2 = 12」改為「13 − 1 = 12」（更乾淨：么模只需一步）。
② §E5 總表殘留舊字串（「1+4+9=14，么模 −2」）⟹ 已改為 13 − 1。
```