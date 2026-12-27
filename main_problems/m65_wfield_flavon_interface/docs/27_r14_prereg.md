# M65 docs/27 — R14 預註冊：R-p 是否 PD ∧ 有界之未飽和駐點存在？（解析構造）

> 跑前凍結（2026-12-27）｜機核 `scripts/14_r14_bounded_pd_family.py`｜數據 `data/14_r14_bounded_pd_family.json`
> 觸發：R13 格掃 720 點得 PD∧有界 = 0（但格限 t 有理、√x 有理）；R13 判詞「未飽和極小全無界」是否一般？
> 殘留：R-p

## §一 待判

```text
Q1  能否【解析構造】未飽和（x ≠ y）而 c = 0（⟹ c² = 0 < 4λλ₁ ⟹ 有界）之駐點？
    Ansatz：χ = φ = π/2（cos2χ = −1 ⟹ A = 2B 消去 v²ρ²；sin_off = 0 ⟹ tadpole 只剩 2d v³ρ）
    + x = 2y（t = √(1/2)）
Q2  若有，Hessian 正定之 B 條件？
Q3  能量 vs V_pure = −123
Q4  R13 之「0/720」係格限所致？
```

## §二 預註冊 gates（跑前寫死）

```text
G1  sympy：∂V/∂ρ、∂V/∂v、∂V/∂χ 在 ansatz 點全 = 0（精確，含 √2）
G2  c = A + 2B cos2χ = 2B − 2B = 0 ⟹ c² = 0 < 4λλ₁ = 16/15129 ⟹ 四次型正定（有界）
G3  Hessian：H_ρρ = 76/11、H_vv = 64/11、H_ρv = 12√50/55、minor2 = 4576/121 > 0、
    H_χχ = xy(8B − 2D) > 0 ⟺ B > D/4 = 1/615 ⟹ det > 0 ⟹ PD（B 自由）
G4  x ≠ y（未飽和 ✓）；V = −165 r/121 = −20295/242 ≈ −83.86 > V_pure = −123
G5  判詞：R-p = 【有】；R13 之 0/720 屬格限（t 有理、√x 有理）
```

## §三 紀律

```text
· sympy 精確（√2 符號）；Fraction；不改 scripts/01–13
```
