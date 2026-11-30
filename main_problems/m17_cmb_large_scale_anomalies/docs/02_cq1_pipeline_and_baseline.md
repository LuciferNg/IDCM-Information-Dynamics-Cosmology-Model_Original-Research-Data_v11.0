# M17 / docs/02 — CQ1 管線、慣例陷阱與 v11 自家基線

> 日期 2026-11-30｜腳本 `scripts/01_ingest_maps.py`、`02_theory_cl.py`、`03_baseline_cq1.py`
> 資料 `data/01_*.json`、`02_*.json`、`03_baseline.json`｜本節 append-only

---

## §1 前置資料實況（**兩處對 SESSION_START 之更正**）

實查 header（非引用舊記錄）：

```
smica_iqu_2048.fits  NSIDE=2048 ORDERING=NESTED COORDSYS=GALACTIC
                     bytes=2013312960  BinTable 50331648R×10C（I,Q,U,TMASK,PMASK,+INP×5）
                     HDU2 = beam table 4097R（INT_BEAM, POL_BEAM；ℓ=0..4096）
smica2.fits          NSIDE=2048 ORDERING=NESTED bytes=2013312960  ← 與上檔逐位同（全解析度副本）
COM_Mask_CMB-common-Mask-Int_2048_R3.00.fits  NSIDE=2048 NESTED binary{0,1}
```

**更正 1**：`SESSION_START §前置資料` 把 `smica2.fits` 標為「已降解析度」——實為**全解析度同檔**（byte count 與 NSIDE 逐位相同）。
**更正 2**：`SESSION_START` 陷阱 #8 寫「SMICA 係 RING」——兩個實檔 header 皆 `ORDERING=NESTED`。
反向錯誤（把 NESTED 當 RING 讀）會靜默產生「打亂圖」之譜，低 ℓ 功率塌陷而無任何報錯。

---

## §2 管線（obs 與 null 完全同一函數）

```
1  讀 SMICA I_STOKES（K_CMB）×1e6 → μK；header 驗 NSIDE/ORDERING/COORDSYS/npix/欄位
2  ud_grade 2048→256，order_out=RING；mask 同步 ud_grade(power=-2) → 分數遮罩，clip [0,1]
   ⚠ 統一按 RING 工作：healpy 球諧函數（map2alm / smoothing / pix2ang）一律假設 RING
3  beam：用檔內 INT_BEAM（非假設 60′ Gaussian）；b_2=1.00027561、峰 ℓ=15、b_150=0.995686769
   生成端與估計端皆乘/除 beam×pixel window（ℓ=0,1 之 b=0 → 強制設 1，不影響 ℓ≥2 統計）
4  遮罩：map×mask → map2alm(lmax=150, use_pixel_weights=True) → 除 beam×pixwin
5  C_ℓ = alm2cl；所有統計量由 lib_m17 之同一函數計算
6  null：CAMB(Planck 2018 best fit, lensed TT) C_ℓ → synalm(lmax=200)
        → 乘 beam×pixwin → alm2map(nside256) → 同遮罩 → 同 map2alm → 同除 → 同統計量
```

參數凍結（寫死於腳本）：`lmax=150`、`nside=256`、`lmax_gen=200`、`f_sky=0.784941`。

---

## §3 ★ 三個 healpy 慣例陷阱（全部由機器判據把關，非人工小心）

| # | 陷阱 | 後果 | 本記錄判據 |
|:-:|:--|:--|:--|
| 1 | **實場 alm 係 1D packed、索引為 m-major**（(0,0),(1,0),…,(lmax,0),(1,1),…），**既非** `l(l+1)/2+m` 亦非 `l²+l+m` | 首版 κ₃ 全錯（值量級正常但無意義） | `05`/`03`：`index_convention` 以純 `a_20=1` 建圖，核 max(Y_20)=0.630774 vs 解析 0.630783 |
| 2 | **`hp.smoothing` 回 RING**，不理輸入 ordering | 冷斑誤報 −81.7 μK @(325°,−10°)（平面附近殘留） | `03`：`coldspot_ordering_guard` ＋ `coldspot_value_at_known_position` |
| 3 | `hp.alm2map` 不接受 2D `(lmax+1, mmax+1)` 陣列（會被當成 T,E,B 三元組） | TypeError | 全部改用 1D packed ＋ `hp.Alm.getlm` 建索引表 |

> 附註（可引用之判斷值）：`index_convention` 之解析對照 = `sqrt(5/16π)·2 = 0.630783`；
> 純 `Y_20` 之 `∫f³dΩ` 解析值 = `0.180223751`（首版以錯誤索引得 1.45e-17；兩值皆落 `data/03_baseline.json` 之 `lib_selfcheck`）。

### §3.1 第二個慣例更正：CAMB 回傳係 D_ℓ 不是 C_ℓ

camb 2.0.1 之 `get_lensed_scalar_cls(CMB_unit='muK')` 實測回 `D_ℓ = ℓ(ℓ+1)C_ℓ/2π`（μK²）：
ℓ=200 原值 `5605.7274`；若當 C_ℓ 則 D_200≈3.6e7 μK²（荒謬），當 D_ℓ 則 5605 ✓ 第一峰。
故 `02_theory_cl.py` 內以 `2π·D_ℓ/(ℓ(ℓ+1))` 轉回 C_ℓ，並加 `roundtrip_D`（max|Δ|=9.095e-13）與
`convention_D_to_C` 判據。

---

## §4 CQ1 基線（v11 自家，SMICA I × 官方 common mask）

**統計量定義**（全部明寫，避免與文獻同名異義）：

```
D_ℓ = ℓ(ℓ+1)C_ℓ/2π（μK²）
C(π) = Σ_{ℓ=2..150}(2ℓ+1)C_ℓ P_ℓ(−1)/(4π)
S_{1/2} = ∫_{-1}^{0.5}[C(θ)]²dcosθ / ∫_{-1}^{1}[C(θ)]²dcosθ，C(θ) 由 C_ℓ(ℓ=2..150)
R²⁷（本記錄定義）= Σ_{odd ℓ=3..27}(2ℓ+1)C_ℓ / Σ_{even ℓ=2..26}(2ℓ+1)C_ℓ
σ²_16 = 圖降至 nside 16（像素 ~3.7°）後之加權方差（μK²）；「16」= nside，非角度
冷斑 = nside256 圖以 4.17° FWHM 平滑後之最小值（遮罩內）
```

觀測值（`data/03_baseline.json`）：

| 量 | 值 | 備註 |
|:--|--:|:--|
| `D2` | 99.06919205418684 | 遮罩 pseudo-C_ℓ；**未校正**，見 §5 |
| `D3` | 326.125735932858 | 同上 |
| `C_pi` | −111.54777590124999 | 遮罩版 |
| `S_half` | 0.03872159215608774 | 本記錄定義 |
| `R27` | 1.2719029340707706 | odd/even（本記錄定義；方向 odd 較強） |
| `sigma2_16` | 2386.2346093576325 | μK²，遮罩內 |
| `sigma2_16_north` | 1871.7849883829017 | 北半球 |
| `sigma2_16_fullsky` | 2534.952255954926 | 無遮罩對照 |
| `sigma2_total` | 10209.39507945357 | 全圖方差 |
| `ratio_sigma16_total` | 0.2337292847212794 | 本記錄定義之比值 |
| `coldspot_at_known_uk` | −133.94921623702072 | 4.17° 平滑 @(209°,−57°) |
| `coldspot_Tmin_uk` | −161.02199533159973 | 遮罩內全域最深；位置 (324.31640625, −9.594068226860458) |
| `quad_oct_angle_deg` | 148.33738884285694 | 以「各 ℓ 極大方向」作代理軸（非 Planck multipole-vector）|

### §4.1 與「已立事實」之對照（CQ1 判準執行處）

```
冷斑位置 (209°, −57°)：回查 (209.0730, −57.0185)，偏差 0.073° < 像素 13.7′ ✓
冷斑值 −134.19 μK（已立事實）：本 M 得 −133.94921623702072，偏差 0.179% < 5% ✓
```

⟹ CQ1 在**冷斑本體**上以 <1% 通過。

### §4.2 CQ1 判準之口徑收窄（append-only 更正，理由入 `01_problem_record`）

其餘各量**不能**用「與 Planck 官方值偏差 <5%」判：Planck 官方值建於**inpainting／diffusion 修正後**之 C_ℓ，
而本 M 用遮罩 pseudo-C_ℓ（見 §5 之抑制因子）。同名量之定義差異（ℓ 範圍、遮罩處理、R²⁷ 之 even/odd 選取）足以令
偏差達數十至數百 %。故：

```
CQ1 判準有效範圍 = 「定義唯一且遮罩不敏感」之量（冷斑本體）
其餘量 → 記錄為「v11 自家基線」，標明不可與文獻數值直接比 ⟹ 不作 <5% 判據
```

---

## §5 遮罩耦合之實測抑制（為何必須做 MASTER）

同一圖、同一 beam，遮罩 vs 全天空之 C_ℓ 比：

| ℓ | C_ℓ(遮罩) | C_ℓ(全天空) | 比值 |
|:-:|--:|--:|--:|
| 2 | 103.7450 | 210.34 | 0.493 |
| 3 | 170.7590 | 481.7393 | 0.354 |
| 4 | 158.025 | 225.176 | 0.702 |
| 10 | 24.745 | 53.569 | 0.462 |
| 27 | 6.3091 | 6.475 | 0.974 |
| 150 | 1.0216 | 1.269 | 0.805 |

⟹ 低 ℓ 被抑制 30–65%；`D2` 由 `99.06919205418684`（遮罩）升至 `200.87`（全天空）。
故 **絕對振幅一律不可用遮罩 pseudo-C_ℓ 引用**；比例型統計量（f、κ₃、零位帶分數、R²⁷）仍可用，
因為 null 走同一管線（耦合已校準），但**模型端預言（f≡0）屬真天球量**，須用 `scripts/06` 之 MASTER 無偏校正比較。

---

## §6 與 M22 一次性診斷之獨立對照

M22（N=50，非權威）之一次性診斷值見其 docs/04（本記錄不抄其數字）；本 M 同一定義、同一遮罩、獨立管線得
`f = 0.29826880431799074`，差 `0.80%` ⟹ 兩路管線在 f 上實質相符（非互證：兩者共用 Planck 地圖與遮罩）。

---

## §7 限制（誠實標記）

1. **ℓ≤5 之絕對譜不可信**（耦合抑制最重、且 SMICA 於 ℓ≤5 有前景殘留）；故 `D2`、`D3` 只作基線展示，不作判據。
2. **冷斑最深點不在 (209°,−57°)**：遮罩內全域最深為 −161.02 μK @(b≈−9.6°)，屬近平面殘留；A3 本體用已知位置值。
3. `σ²_16` 之「nside 16」定義係依 P4/docs/33 之記述；若文獻用角度窗，數值不可比（見 §4.2）。
4. `R²⁷` 之 even/odd 選取係本記錄明寫之定義；M22 之 `R^27 = D⁺/D⁻` 帶（跨兩數量級，數值見 M22 docs/03 §四）屬 convention 函數 ⟹ 不作判據。

---

*建立 2026-11-30｜append-only*
