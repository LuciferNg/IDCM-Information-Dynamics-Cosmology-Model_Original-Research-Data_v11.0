# M65 docs/21 — R11 預註冊：R-k 未飽和之一般駐點（x = ρ² ≠ y = v²）

> 跑前凍結（2026-12-27）｜機核 `scripts/11_r11_general_stationary.py`｜數據 `data/11_r11_general_stationary.json`
> 觸發：R4–R8 一律假設 ρ² = v² = r = 123/2（兩飽和）；未證此假設必要 ⟹ 分類可能不全
> 殘留：R-k

## §一 待判

```text
Q1  一般駐點方程（x ≡ ρ²、y ≡ v²、t ≡ v/ρ、c ≡ A + 2Bcos2χ、D ≡ d cos(χ−φ) t、σ ≡ cos(χ−φ)）
Q2  飽和 x = y 係 D = 0 之必要條件？（即 R4–R8 之族 = D = 0 或 c = 2λ 之切片）
Q3  有冇【x ≠ y】之精確駐點？
Q4  維數：一般 7 未知 − 3 方程 = 4；R8 之 2 = x = y = r 切片
```

## §二 預註冊 gates（跑前寫死）

```text
G1  sympy：E1 = −μ² + 2λx + c y + D y；E2 = −μ² + 2λ y + c x + 3D x；
    E3 = 2B sin2χ + D·(sin(χ−φ)/σ)/t·? → sympy 核 2B sin2χ + d t sin(χ−φ) = 0
G2  E1 − E2 = (x−y)(2λ−c) + D(y − 3x)（λ = λ₁）；x = y ⟹ D = 0（x > 0）
G3  ★ 精確例（x ≠ y）：x = 1/4、y = 1（t = 2）、A = −478/123、B = −1205/656、d = 1205/656、
    cos2χ = −4/5、sin2χ = 3/5、cos(χ−φ) = 4/5、sin(χ−φ) = 3/5 ⟹ E1 = E2 = E3 = 0（Fraction 精確）
G4  維數：7 未知（A,B,d,φ,χ,x,y）− 3 方程 = 4；R8 之 2 = x = y = r 切片（2 條件）
G5  判詞：R-k 收（R4–R8 飽和假設 = 切片，唔係全體）
```

## §三 紀律

```text
· sympy 只符號化簡；數值判準 Fraction；不改 scripts/01–10
```
