# M65 docs/15 — R8 預註冊：dim-4 駐點解之完備分類 ＋ 自由度重算（R5 之 1 dof 更正？）

> 跑前凍結（2026-12-27）｜機核 `scripts/08_r8_stationary_completeness.py`｜數據 `data/08_r8_stationary_completeness.json`
> 觸發：R4/R5/R6 只列舉【見到嘅】分支（χ = π/2、F2）；未證完備；且 R5 Q4 之 dof 會計忽略 χ 為未知數 ⟹ 重算
> 殘留：R-j 之前哨

## §一 待判

```text
Q1  駐點方程之【完備解集】：R_v − R_rho = 4 d r cos(χ−φ) ⟹ 分兩情形（d = 0 ／ cos(χ−φ) = 0）
Q2  d = 0 情形：R_chi ⟹ sin2χ = 0 ⟹ χ ∈ {0, π/2}；A = ∓2B（兩支）
Q3  cos(χ−φ) = 0 情形：F2 族 A = −2Bcos2χ、d = −2B sin2χ/sin(χ−φ)
Q4  穩定性：χ = 0 支 ⟹ Dχχ = −8Br² ⟹ 正定 ⟺ B < 0（χ = π/2 支 ⟺ B > 0，對稱）
Q5  ★ dof 重算：未知數 = (A, B, d, φ, χ) = 5；方程 = 3 ⟹ 解族 2 維（F2 顯式 (B, χ)）
    ⟹ 更正 R5 Q4「4 − 3 = 1 dof」（漏計 χ）
```

## §二 精確方法

```text
sympy：符號恆等式（R_v − R_rho = 4 d r cos(χ−φ)）＋ case 分析
Fraction：Hessian 逐點精確核（χ = 0 支、χ = π/2 支）
```

## §三 預註冊 gates（跑前寫死）

```text
G1  sympy：R_v − R_rho − 4 d r cos(χ−φ) ≡ 0
G2  sympy：d = 0 ⟹ R_chi = −4 B r² sin2χ ⟹ 解 sin2χ = 0；χ = 0 ⟹ A = −2B；χ = π/2 ⟹ A = 2B
G3  sympy：cos(χ−φ) = 0 ⟹ A = −2B cos2χ、d = −2B sin2χ / sin(χ−φ)
G4  完備：三分支之聯集（B = 0 退化點另計）覆蓋全部駐點
G5  穩定性表（Fraction）：χ = 0 支 PD ⟺ B < 0；χ = π/2 支 PD ⟺ B > 0；
    F2 支 det = −512 B r² cos2χ − 256 B² r³ sin²2χ（R6 已立）
G6  ★ dof：5 未知 − 3 方程 = 2；F2 族顯式參數化 (B, χ) ⟹ 維數 2（核：A、d 由 B、χ 定）
G7  判詞 ＋ R5 Q4 之更正（1 dof → 2 dof）
```

## §四 紀律

```text
· 不變 scripts/01–07；R5 原文不改，更正只 append（docs/10 §六）
· sympy 只作符號化簡；數值判準全用 Fraction
```
