# M65 docs/11 — R6 預註冊：第二見證之穩定性（鞍點？）＋ d ≠ 0 有界界 ＋ 全局極小

> 跑前凍結（2026-12-27）｜機核 `scripts/06_r6_second_witness_saddle.py`｜數據 `data/06_r6_second_witness_saddle.json`
> 觸發：R4 G5 之第二見證（A = 0、d = 2B、χ = π/4）未做 Hessian；R5 之穩定性只做 d = 0
> 殘留：R-h（d ≠ 0 有界界）、R-i（全局極小）

## §一 待判（三項）

```text
Q1  R4 G5 之第二見證（純 tadpole 型，d = 2B）係極小抑或鞍點？
Q2  一般 F2 族（cos(χ−φ) = 0、A = −2Bcos2χ、d = −2B sin2χ/sin(χ−φ)）之穩定性條件？
Q3  d ≠ 0 時之有界界（R-h）；見證（A = 2B、d = 0）之全局極小性（R-i）
```

## §二 方法

```text
· Hessian 需 r^{3/2}（因 ∂²ρχ 含 v²ρ = v³）⟹ 用二次域 ℚ(√r)（r = 123/2）精確算 det
· 行列式公式（手推）：F2 族 det = −512 B r² cos2χ − 256 B² r³ sin²2χ
· 有界界：min over χ 於固定 t = ρ/v 之頂點公式 ＋ AM-GM 恆等式
· 全局極小：V − V_pure = 2B v²ρ²(1 + cos2χ) ≥ 0
```

## §三 預註冊 gates（跑前寫死）

```text
G1  R4 G5 見證 Hessian det = −256 B² r³ < 0 ⟹ 鞍點（唔係極小）
G2  F2 族 det 公式 = −512 B r² cos2χ − 256 B² r³ sin²2χ（以 ℚ(√r) 精確核）
G3  F2 穩定例（d ≠ 0）：cos2χ = −4/5、sin2χ = 3/5、sin(χ−φ) = −1、B = 1/100
    ⟹ A = 8B/5、d = 6B/5；三條駐點殘差 = 0；det > 0 ⟹ 局部極小（d ≠ 0 可穩定）
G4  見證（d = 0、A = 2B）全局極小：V − V_pure = 2B v²ρ²(1 + cos2χ) ≥ 0（等號 ⟺ cos2χ = −1）
G5  dim-6 混合 12 型之分類：模數型（c = e）2 型、χ-型 10 型
G6  d ≠ 0 有界界（A = 2B、φ = 0）：充分條件 B ≥ d²/(2λ) = 123 d²/4
    由 AM-GM 恆等式：λt⁴ + ((d/√λ)t − √λ)² ≥ 0（精確核，以 t 取有理樣本）
G7  判詞
```

## §四 紀律

```text
· 一切精確（ℚ 或 ℚ(√r)）；禁浮點
· 不改 scripts/04、05；R4 G5 之「第二見證」若判鞍點，須 append-only 更正註明
```
