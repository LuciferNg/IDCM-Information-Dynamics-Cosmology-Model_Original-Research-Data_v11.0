# M66 R3 — T3 預註冊：加速之翻譯層身份（q_eff(z) 自 D_M(z) 反解）（跑前凍結）

> 凍結時間：2026-12-29（跑 `scripts/03_r3_accel_translation.py` 之前）
> 任務：T3（`01_problem_record.md` §四）｜承接 R1（docs/02）、R2（docs/04）

## 一、問題

IDCM 無膨脹動力學；Λ 只以 41/60 份額存在（v10 p10 §7.1、K5）。
「加速膨脹」在 IDCM 有無實體？若無，由已閉合之 `D_M(z)`（R2 判 D_A ≡ D_M）反解之
有效 `q_eff(z)` 係咩？與 ΛCDM 之 q₀ 可唔可分辨？

## 二、前提（只讀，已閉合）

```text
P1  D_M(ℓ) = R_world (1−4^{−ℓ})(ℓ+b)，b = 22/Σcos(πn/88) = 1.11911398203（v10 O76/O169）
P2  z = 4^ℓ − 1（v10 O76）
P3  ΛCDM q₀ = Ω_m/2 − Ω_Λ；v11 M61/M3：Ω_m = 19/60、Ω_Λ = 41/60
```

## 三、定義（翻譯層；明標非 IDCM 動力學）

```text
H_eff(z) ≡ c / D_M'(z)          （FLRW 運動學下 D_M'(z) = c/H(z)）
q_eff(z) ≡ −1 + (1+z) d ln H_eff/dz = −1 − (1+z) D_M''(z) / D_M'(z)
```

## 四、假設

```text
H1  q_eff(0) < 0（表觀加速係階梯形狀之副產物，零參數）
H2  |q_eff(0) − q₀^ΛCDM| > 0.1（與 ΛCDM 可分辨 ⟹ 有預言力，非「同 ΛCDM」）
```

## 五、判據（G1–G5）

```text
G1  q_eff(0) = −1 − D_M''(0)/D_M'(0) 由解析式算出（mpmath 40 dps），並報 H_eff(0)（km/s/Mpc）
G2  q_eff(0) < 0（H1）
G3  q₀^ΛCDM = 19/120 − 41/60 = −0.525（Fraction 精確）
G4  |q_eff(0) − q₀^ΛCDM| > 0.1（H2）
G5  兩「H」唔混：H_eff(0) = c/D_M'(0) vs v10 O76 之 H_eff(0) = c/R_world = 72.59
    ⟹ 報兩值並標口徑（禁互相換算）
```

## 六、禁區

```text
Z1 禁把 q_eff / H_eff 稱作 IDCM 動力學量（必須標「翻譯層重建」）
Z2 禁引入 Λ 實體或新參數；禁手調
Z3 禁以 ΛCDM 擬合曲線作 kill criterion（Z8）
Z4 禁改 v10 任何檔
```
