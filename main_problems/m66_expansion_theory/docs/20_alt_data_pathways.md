# M66 docs/20 — ⑥ m 之替代數據通道（Roman／Euclid／CMB-S4 之外）

> 2026-12-31。計算：`scripts/09_alt_pathways.py`（dps=60）→ `data/09_alt_pathways.json`｜`logs/09_alt_pathways.txt`
> 資料級別：靈敏度為本 M 自算；各調查能力為公開規劃值（非擬合、非預言）。

## §一 先核事實：CMB-S4 已取消

```text
2025-07-09（10 日公開）：DOE + NSF 聯合聲明「can no longer support the CMB-S4 Project」
（cmb-s4.org 公告；項目 orderly shutdown）
替代資助軸（AAAC 2026 report）：Advanced Simons Observatory (ASO)、SPT-3G+（South Pole）、
BICEP/SPO、CLASS；LiteBIRD（B-mode，JAXA）；CMB-HD（提案）
⟹ 但 **CMB 域對 ⑥ 無直接幫助**：⑥ 要嘅係低 z（z≈0.2–0.3）距離精度，CMB 幫唔到
```

## §二 ⑥ 之需求（本 M 自算）

```text
∂E/∂m |_{z=0.295, m=6} = 0.00649（相對 = 0.507% / 每單位 m）
⟹ σ_m = 1.0 需 σ_E ≈ 0.51%｜σ_m = 0.5 需 σ_E ≈ 0.25%｜σ_m = 0.33 需 σ_E ≈ 0.17%
現狀：DESI DR2 BGS z=0.295 σ(D_V/r_d)/D_V = 0.944%（data/external）
      聯合 σ_m = 2.004（O169 第 25 輪）⟹ 要分開 5/6/7 需再收窄 ~3–4×
```

## §三 替代通道清單（按可用性）

```text
A. 真能達 σ_E ≈ 0.25–0.3% @ z≈0.2（⑥ 之直接替代）
 1. DESI DR3／final（2027；累積體積↑）— 低 z 主要希望；DR2 0.94% → 估 ~0.5–0.6%（仍差 2×）
 2. DESI-II／Spec-S5（2030 年代）— 規劃 ~0.2% 級 ⟹ σ_m ≈ 0.4 ✓
 3. 4MOST／4HS（2025–2030，z<0.8）— 低 z BAO 補充（聯合可收窄）
 4. TAIPAN（z<0.2 專案）— 低 z 錨點
 5. SKA 21cm／WALLABY（z<0.4）— 現精度 2–3%（未夠）；SKA 遠期或可 ~0.3%
B. 幫「步階測試」（z>1.2，K 21→22，ΔE/E = 0.677% @ z=2.33）——非低 z 但同屬 ⑥ 族
 6. Euclid DR1 完整（2027-06）／DR2：BAO z 0.9–1.8，規劃 ~0.3%
 7. Roman（2027 發射）：高 z BAO ＋ 高 z SN
 8. DESI DR3 之 Lyα／QSO：現 Lyα 1.36%、QSO 2.49% ⟹ 需 2–6×
 9. SN 步階：每 SN 0.16σ（0.0146 mag vs 0.0915 mag）⟹ 3σ 需 N ≈ 384 粒 z>1.214
    （現 Pantheon+ 只有 19 粒）— Roman 高 z SN（~10⁴）可一擊定
C. 唔夠用（明確排除，免得再碰）
 10. Cosmic chronometers H(z)：σ 1–2% ✗
 11. 強透鏡時延 TDCOSMO：z~0.5、σ ~1% ＋ 系統 ✗
 12. SNIa 標準化：σ_μ ~0.05 mag（需 0.0036 mag）✗
 13. 重力波標準警笛：~10% ✗
D. CMB 側（幫 VB4／透鏡／早期，非 ⑥）
 14. ASO（Simons Observatory 升級）＋ SPT-3G+ ＋ ACT DR6 ＋ CLASS（＋ LiteBIRD B-mode）
```

## §四 判

```text
⑥ 之最短替代路徑 = **DESI DR3（2027）已知未必夠 ⟹ DESI-II／Spec-S5（2030s）**；
步階測試之最短 = **Roman 高 z SN（N≈384 粒即可 3σ）或 Euclid BAO**；
CMB-S4 之取消唔影響 ⑥（不同域）；CMB 替代 = ASO／SPT-3G+／ACT DR6／CLASS。
```
