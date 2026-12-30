# M66 docs/09 — 無所屬缺口補全 U1–U5（2026-12-30）

> 依 docs/08：7 項無所屬（VA1、VA8、VB1、VB2、VC1、VC2、VC3）→ 本 M 補。
> 全部機核：`scripts/01`（U1，7/7）、`scripts/04`（U5，5/5）、`scripts/05`（U2＋U3，6/6）。

## U1（VA1＋VC2）— (1+z) 時間膨脹之結構推導：**🟢 導出（零參數）**

```text
前提（皆 v10 已閉合，只讀）：
  P1  O213 L7：1+z = B^ℓ，B = φ³−φ⁻³ = 4（4:1 自相似細化流）
  P2  O213：c_ℓ = a_ℓ√J_ℓ = c EXACT（細化不動點）
推導：λ_ℓ/λ_0 = B^ℓ（P1）⟹ T_ℓ/T_0 = (λ_ℓ/c)/(λ_0/c) = B^ℓ（P2）
     ⟹ b ≡ dlnΔt/dln(1+z) = 1 精確（零新參數）
判據（scripts/01，7/7 PASS）：
  G1 B = (4,0) 精確｜G2 ℓ=0..6 逐項精確｜G3 |b−1| < 1e−40｜G5 β = 0 精確
  G4 b_obs = 1.003 ± 0.011（v10 O76 註冊 DES 值）⟹ vs b=1：0.27σ；vs b=0（疲勞光）：91.18σ
  G6 兩因子 ⟹ D_L = (1+z) D_M（自洽；D_A 慣例已由 O76 docs/09 定）
  G7 v11 md（排除 m66）「時間膨脹」命中 0（語料普查）
判詞：疲勞光否證（>10σ）對 IDCM 無效力 —— IDCM 之 b = 1 由 P1＋P2 導出，非沿用 ΛCDM。
界線：若 P1 或 P2 被否證，判詞退回「Δt=(1+z) 屬輸入」。
```

## U2（VB1）— v11 ℓ 流：**已承接（機核 6/6）**

```text
scripts/05 G1–G5：
  B = φ³−φ⁻³ = 4 精確（ℚ(φ) pair）
  1+z = 4^ℓ（ℓ=0..4 ⟹ z = 0, 3, 15, 63, 255）
  w(ℓ) = ln4·4^{−ℓ}：∫₀^L w dℓ = 1 − 4^{−L}（L=1,2,3；|Δ| < 1e−30）
  Σγ(1..44) = 90｜Σγ(1..87) = 176（γ_n = 4 sin²(πn/88)）
  c_ℓ = c（O213 不動點，前提引用）
另（不改 E(ℓ) 形狀，屬 O169）：D_M(ℓ) = R_world (1−4^{−ℓ}) E(ℓ)，D_L = (1+z) D_M（O76 docs/09 口徑）
⟹ v11 由此有 ℓ 流記錄（v11 內 0 命中 → 現有 1 條：本檔＋scripts/05）
```

## U3（VC1）— 翻譯層定義：**已立（運動學級）**

```text
H_eff(z) ≡ c / D_M'(z)                                   （FLRW 運動學反解；非 IDCM 動力學）
q_eff(z) ≡ −1 + (1+z) dln H_eff/dz = −1 − (1+z) D_M''/D_M'
自檢（scripts/05 G6）：D_M = R z ⟹ q_eff = −1；D_M = R z² @z=1 ⟹ q_eff = −3（解析一致）
w_eff：需 FLRW 閉合假設（單一流體＋Ω_m）⟹ 本輪【不定義】，留 T3（有主：O243／G9）
註：任何 q_eff／H_eff 數值（例如舊 R3 之 −0.289／64.86）一律【不作數】——
    一因 E(ℓ) 形狀屬 O169 待判（VA3），二因撤回（§十一）。
```

## U4（VC3）— v11 之 zHD 更正引文（**只記，不推**）

```text
源：v10 O76 docs/08（第 10–12 輪，2026-12-29；zHD ≡ zCMB − VPEC/c，probe 核對 corr = 1.00000000）
正典值（v11 引用時用此欄，禁再引 zCMB 舊值）：
  IDCM 1763.058｜ΛCDM best 1752.511（Ωm 0.3610）｜ΛCDM Planck 1759.030
  Δ(best−IDCM) = −10.55｜Δ(Planck−IDCM) = −4.03｜ΔAIC −8.547｜ΔBIC −3.108
  α = +0.05357 ± 0.01458（3.67σ）；b_SN = 1.1071 ± 0.0292（vs DES 3.34σ）
撤回（v10 已撤回，v11 不得再引）：1989.9／「零參數勝 ΛCDM 12.2」／ΔAIC +3.10／ΔBIC +13.98／
  「剔低 z anchor 反轉」
```

## U5（VA8＋VB2）— 外部數據備用（`scripts/04`，5/5 PASS；`data/external/MANIFEST.json`）

```text
檔                                           bytes      sha256（首 16）
pantheonplus/Pantheon+SH0ES.dat                579,283  1cb0fc379ef066af
pantheonplus/Pantheon+SH0ES_STAT+SYS.cov    33,284,960  abf806d966485e64
desi_dr2/src.tar.gz（arXiv:2503.14738）     16,023,020  154d53541d09cc85
sn_timedilation/goldhaber_src.gz（astro-ph/0104382） 273,280  1ac550ec4c3d86af
quasar_timedilation/src.gz（arXiv:2306.04053） 824,448 318c4d08628e005f
解析產物（scripts/04 產出）：
  goldhaber2001_table1.csv（Table 1 SCP：42 行，可用 35）＋ table2.csv（Calán/Tololo：18 行）
  desi_dr2_bao.csv（9 行：7 基準＋LRG3／ELG1 相關；有 D_M/r_d 者 8 行；★新增 BGS D_V/r_d = 7.942±0.075）
  cmb_tz_8pts.csv（8 點，T₀ = 2.72548 K；T₀(1+z) 與表列值一致）
  jwst_highz_record.csv（MoM-z14 z_spec = 14.44±0.02，OJA 9（2026）／arXiv:2505.11263；
                        截至 2026-12：無已確認 z > 17 ⟹ O76 之 z_max=17 預言仍未受考驗）
未得（記錄在案）：QSO 時延逐對象表（論文只給 n = 1.28 +0.28/−0.29）；DES-SN5YR 寬度樣本；DESI DR2 VAC 全量
```

## 殘留

```text
U1 判詞依賴 P1／P2（v10 closed）
U3 未定義 w_eff（需 FLRW 閉合；有主）
U5 三份未得數據（QSO 逐對象／DES 寬度／DESI VAC 全量）
有主 14 項仍待上游（docs/08 §一）
```
