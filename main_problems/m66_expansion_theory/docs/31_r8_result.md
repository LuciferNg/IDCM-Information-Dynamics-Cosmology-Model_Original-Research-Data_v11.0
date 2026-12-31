# M66 docs/31 — R8 結果（2026-12-31）：cascade 動力學模型 6/6 PASS

> 腳本 `scripts/12_r8_cascade_dynamics.py`（dps=60）→ `data/12_r8_cascade_dynamics.json`｜`logs/12_r8_cascade_dynamics.txt`
> 判據見 `docs/30_r8_prereg.md`

## §一 模型（已寫成動力學）

```text
殘響 r(ℓ) ≡ 4^{−mℓ}（未屏蔽部分）；turn-on u(ℓ) ≡ 1 − r = 1 − 4^{−mℓ}
  dr/dℓ = −Γ·r        （Γ = m·ln4）
  du/dℓ = Γ·(1 − u)   u(0)=0，u(∞)=1
級聯讀法：m 級串聯，每級透射 x = 4^{−ℓ} = ω_obs/ω_emit ⟹ 總透射 x^m ⟹ f = 1 − x^m
量化：Γ/ln4 = m ∈ ℤ  ⟹ Γ ∈ {6.9315（m=5）, 8.3178（m=6）, 9.7041（m=7）}
```

## §二 機核（S1–S6）

```text
S1  dr/dℓ = −Γr：max|res| = 6.2e−61（m=5,6,7 × ℓ 網格）
S2  du/dℓ = Γ(1−u)：max|res| = 6.2e−61；u(0)=0；u(∞)=1
S3  x^m = Π_{j=1..m} x（z=0.3,1,5；m=5,6,7）
S4  χ²_DESI 重現 O169 docs/16：4.4557 / 3.6256 / 3.2264（m=5/6/7）
S5  Γ 量化：Γ/ln4 = m ∈ ℤ（6.9315/8.3178/9.7041）
S6  DESI-only：χ² 單調下降至 affine 極限 2.63092（m=30 已 2.631）
    ⟹ DESI 單獨唔揀 m（偏大 m）；SH0ES 拉低 ⟹ 聯合 m* ≈ 6.2（O169）
```

## §三 判

```text
動力學模型形式封閉：turn-on 為單指數（率 Γ），Γ 以 ln4 為單位量化（m 整數）
m 仍係模型唯一整數參數（Γ = m ln4）—— model 未自行固定 m
⟹ ⑥ m ∈ {5,6,7}：🟡 不變（數據門檻 σ_E 0.25–0.33%）
本輪新增：m 之物理意義 = 「級聯階數（衰減率 Γ/ln4）」
```
