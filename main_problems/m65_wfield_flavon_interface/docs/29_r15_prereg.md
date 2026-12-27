# M65 docs/29 — R15 預註冊：R-m 收 —— 與 M57 之基映射（intertwiner P ＋ 四次基 2×2）

> 跑前凍結（2026-12-27）｜機核 `scripts/15_r15_basis_map_m57.py`｜數據 `data/15_r15_basis_map_m57.json`
> 觸發：R9 之 G3 失效（α:β 基依賴）；R-m 一直未建映射
> 取式：**只讀** M57 `scripts/m57lib.py`（`w4_of`、`sym2_mat`、`build_v5`、`quartic_basis`、`invariant_form`）—— 依 §③「只係想讀 ⟹ read_file／search_files」；**不寫 M57 任何檔、不執行 M57 目錄內任何命令**

## §一 待判

```text
Q1  M57 之 quartic_basis（rref(Sym⁴ 平均投影矩陣之轉置)）＝ 2 維；其 η² = 1·I₄⁽¹⁾ + (647700/996007)·I₄⁽²⁾ 可重現？
Q2  本 O 之 V₅ 座標（12 維 coset 投影）↔ M57 之 V₅ 座標（Sym²(W₄) + ℚ-Gram–Schmidt）之 intertwiner P（5×5 有理）存在？
Q3  本 O 之 η（B = (1/60)Σ RᵀR）映去 M57 座標是否 = 標量 × MAT_ETA？
Q4  ★ 本 O 之 η² = 6I₁ + (25/9)I₂ 映去 M57 基後之 α:β = 996007 : 647700（= 1 : 647700/996007）？
```

## §二 預註冊 gates（跑前寫死）

```text
G1  重現 M57：dim = 2；η² = αI₄⁽¹⁾ + βI₄⁽²⁾，α/β = 996007/647700（精確）
G2  intertwiner 方程 R5⁵⁷[k] P = P ρ⁶⁵[k]（k = 0..59）之解空間維 = 1；det P ≠ 0
G3  G2 之 P 逐 k 精確滿足（60/60）
G4  P⁻ᵀ B P⁻¹ = c·MAT_ETA（c ≠ 0 精確有理）
G5  ★ 本 O η² 於 M57 基之 (α, β)：α/β = 996007/647700（精確）⟹ 與 M57 R4 一致
G6  判詞：R-m 收（基映射建立；兩 O 之比值一致）
```

## §三 紀律

```text
· 只 Fraction；只讀 M57；不寫 M57；不改 scripts/01–14
· 若 G5 唔中：照實記「不一致」並開新殘留（禁調基湊數）
```
