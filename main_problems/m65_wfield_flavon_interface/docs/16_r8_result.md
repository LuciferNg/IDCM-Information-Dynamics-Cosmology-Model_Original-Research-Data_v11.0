# M65 docs/16 — R8 結果：dim-4 駐點解完備分類（三分支）＋ dof 重算（1 → 2）

> 機核 `scripts/08_r8_stationary_completeness.py`｜**7/7 PASS**（首跑 5/7：sympy 回傳型別誤判，已修，原樣保留 `logs/08_..._firstrun.txt`）
> `data/08_r8_stationary_completeness.json`｜預註冊 `docs/15_r8_prereg.md`

## §一 判詞

```text
Q1 ★ 完備：R_v − R_rho = 4 d r cos(χ−φ)（sympy 恆等）⟹ 駐點必滿足 d cos(χ−φ) = 0
   ⟹ 分兩情形：{d = 0} ∪ {cos(χ−φ) = 0}；B = 0 子情形坍縮為平凡（A = d = 0）
Q2 d = 0 ⟹ R_chi = −4 B r² sin2χ ⟹ sin2χ = 0 ⟹ χ ∈ {0, π/2}：
      χ = 0  ⟹ A = −2B ；  χ = π/2 ⟹ A = +2B
Q3 cos(χ−φ) = 0 ⟹ F2 族：A = −2Bcos2χ、d = −2B sin2χ / sin(χ−φ)（σ = ±1）
   ⟹ 駐點集 = {χ=0, A=−2B} ∪ {χ=π/2, A=2B} ∪ {F2}（三分支，完備）
Q4 穩定性表（Fraction 精確）：
      χ = 0 支（A = −2B）：Hessian diag = (8, 8, −8 B r²) ⟹ 正定 ⟺ B < 0（B>0 屬鞍點）
      χ = π/2 支（A = 2B）：diag = (8, 8, +8 B r²) ⟹ 正定 ⟺ B > 0（R5 見證族）
      F2 支：det = −512 B r² cos2χ − 256 B² r³ sin²2χ（R6）
Q5 ★ dof 重算：未知數 = (A, B, d, φ, χ) = 5；方程 = 3 ⟹ 解族【2 維】
   F2 顯式 2-參數族（B, χ）：同一 B = 1/100，χ = π/4 ⟹ (A,d) = (0, −1/50)；
   cos2χ = −4/5 ⟹ (A,d) = (2/125, 3/250)（雙殘差皆 0）
```

## §二 更正（R5 Q4 之 dof）

```text
R5 Q4 寫「4 個有效實參 − 3 方程 = 殘餘 1 dof」——漏計 χ（VEV 相位角）為未知數。
正確：5 未知 − 3 方程 = 【2 dof】；F2 之 (B, χ) 雙參數族為證。
⟹ docs/10 §六 已 append；發 M57 之 dof 會計回執要更正（R5 之「1 dof」→「2 dof」）。
```

## §三 邊界

```text
B1 只在 ρ² = v² = 123/2（兩飽和）下分類；未飽和之一般駐點未做
B2 三分支之穩定性條件只對 d = 0 之兩支對 B 符號給出；F2 用 det（R6）
B3 χ = 0 支（B < 0）此前未列 ⟹ 新分支（見 §一 Q4）
B4 dim-6 項未計（R-j）
```
