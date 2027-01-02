# M67 — 寄生在場（field-bound charge）

**狀態：closed（verdict=negative，2027-01-02；R1＋R2 已推，Q1–Q4 全判）｜開檔日 2026-12-31｜開檔 session：M57**

## 一句話

```text
荷／味可否為【場束縛】量 —— 缺陷束縛費米零模（Jackiw–Rebbi）、相位 winding 之分數費米荷
（Goldstone–Wilczek）、或高維指數（2D flux／4D instanton）—— 而唔係譜函數（已 no-go）
或群論標籤（已永久輸入）？
```

## 為何開

```text
M57 R29（docs/54）判 C_88 自由手徵 Dirac index ≡ 0；
M65 R17／R22 判 ℤ₂ 荷之存在 = 永久輸入；M10 docs/04 H1 判 荷 ≠ γ_n 譜函數。
⟹ 剩「寄生在場」三路未封，全部需【新輸入】：① fermion↔凝聚相 Yukawa ② kink／winding 背景 ③ 2D／4D 指數
```

## 四問（未執行）

```text
Q1 Jackiw–Rebbi 零模（88-site 環 + 空間依賴 Yukawa mass）
Q2 Goldstone–Wilczek 分數費米荷（Q = Δθ/2π；環 winding k ⟹ 整數）
Q3 高維指數（2D K_chain⊗K_tree；flux 有無）
Q4 可否對上 colour／charge／flavour（禁事後凑）
```

## 判準（盲預言，已凍結）

```text
P1 週期環 + kink–antikink 對 ⟹ net index 0
P2 週期環 + winding k ⟹ Q = k（整數）
P3 開放鏈單 kink ⟹ Q = 1/2（對照）
P4 2D Dirac 無 flux ⟹ index 0
```

## 下一手

```text
見 SESSION_START.md §0（第一動作）與 01_problem_record.md §三 K1–K10、§六 Z1–Z9
來源：M57 docs/53、54、56｜M65 R1／R17／R22｜M10 docs/04｜M58 final_result｜v10 O265
```

## R1（2027-01-02）— 已推，partial

```text
docs/01_r01_prereg.md（含 §七 勘誤 前置）→ scripts/01–03 → docs/02_r01_result.md
機核 16/16 PASS｜預測 8 HIT / 2 MISS
Q1 index ≡ 0；精確零模只在對稱保護（B5 ker=(2,2)）；平滑壁近零模指數小
Q2 Q_GW = wind = k（整數，週期環）；開放鏈 ½（對照）
Q3／Q4 → R2
```

## R2 ＋ 收口（2027-01-02）— closed，verdict=negative

```text
docs/03_r02_prereg.md → scripts/04–06 → docs/04_r02_result.md → final_result.md
機核 12/12（總 28/28）｜預測 2 HIT / 0 MISS（總 10 HIT / 2 MISS）
Q3 無 flux index 0；語料無 flux／instanton；naive flux n=1 index 0（doubling）
Q4 winding／flux 皆自由拓撲整數 ⟹ 不可認領 colour／charge／flavour
保留開放 FB1–FB4（見 final_result.md）
```
