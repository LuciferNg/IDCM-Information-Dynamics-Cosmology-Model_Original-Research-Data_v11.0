# M22 docs/19 — 腳本清冊（每支 → 產物 data → 對應文檔節）

> **用途**（八步協議第①步）: 證明「所有推導腳本已存於 `scripts/`」且「所有產物與結果已落文檔」。
> **掃描範圍**: `scripts/[0-9][0-9]_*.py`（34 支 → **2026-12-20 起 35 支**，加 `scripts/34`，見 §十一）｜`data/`（21 個 script json ＋ 各支 log）｜`docs/01–19`。

---

## §一 L1 正典（`scripts/NN_*.py`，逐支附產物與文檔）

| # | 腳本 | 產物 `data/NN_*.json` | 對應文檔節 |
|--:|:--|:--|:--|
| 00 | `00_reproduction_gate.py` | `00_reproduction_gate.json` | `docs/01_preregistration.md`（重現閘；35 檢查）|
| 01 | `01_a5_invariants.py` | `01_a5_invariants.json`（`m_ℓ`、`𝒟`、`I_ℓ` 係數）| `docs/02 §二`（支援定理 m_ℓ）|
| 02 | `02_amplitude_nogo.py` | `02_amplitude_nogo.json` | `docs/02 §四`（NA1／NA2／NA3）|
| 03 | `03_comb_field_stats.py` | `03_comb_field_stats.json` | `docs/03 §二–§五`（三 convention／C(π)／S½／R²⁷／σ²₁₆）|
| 04 | `04_null_and_sensitivity.py` | `04_null_and_sensitivity.json` | `docs/03 §四`（GRF null 10⁷；f_crit）|
| 05 | `05_chirality.py` | `05_chirality.json` | `docs/04 §2.2`＋`docs/05 MR2` |
| 06 | `06_audit.py` | `06_audit.json`／`06_audit.log`／`06_fingerprints.json` | 自審（docs↔data 互核；見 `data/06_audit.json` 之 `own_checks`，本輪 90）|
| 07 | `07_mr0_carrier.py` | `07_mr0_carrier.json` | `docs/05 §MR0`＋`docs/06 §二`（載體二值）|
| 08 | `08_mr1_partition.py` | `08_mr1_partition.json` | `docs/05 §MR1`（BR1′／BR1″／NA4）|
| 09 | `09_mr2_chirality_test.py` | `09_mr2_chirality_test.json` | `docs/05 §MR2`（反極點恆等式）|
| 10 | `10_mr3_lcdm_baseline.py` | `10_mr3_lcdm_baseline.json`（含 `lcdm_params`）| `docs/03 §七`（CAMB 真權重）|
| 11 | `11_mr0_r7.py` | `11_mr0_r7.json` | `docs/06`（T-A／T-B／T-C／T-D）|
| 12 | `12_mr1_equivariance.py` | `12_mr1_equivariance.json` | `docs/07`（等變性零約束）|
| 13 | `13_shape_invariants.py` | `13_shape_invariants.json` | `docs/08`（κ₃ 預言表；奇 ℓ 恆零）|
| 14 | `14_shape_invariants_r10.py` | `14_shape_invariants_r10.json` | `docs/09`（跨 ℓ／κ₄≡0／聯合 χ²）|
| 15 | `15_r11_covariance_and_density.py` | `15_r11_covariance_and_density.json` | `docs/10`（共變性／奇 ℓ 普查／𝒟 延伸）|
| 16 | `16_r12_regime_b.py` | `16_r12_regime_b.json` | `docs/11`（界線 29／59／60；秩獨立核）|
| 17 | `17_r13_estimator_robustness.py` | `17_r13_estimator_robustness.json` | `docs/13`（公約穩健；`C_ℓ` 表）|
| 18 | `18_r14_end_to_end.py` | `18_r14_end_to_end.json` | `docs/14`（離散化／null 校準／提取）|
| 19 | `19_r15_frame_freedom.py` | `19_r15_frame_freedom.json` | `docs/15`（框架自由定理）|
| 20 | `20_r16_kappa4_L_odd.py` | `20_r16_kappa4_L_odd.json` | `docs/16`（L=6 唯一存活通道）|
| 21 | `21_m21_adjudication_check.py` | `21_m21_adjudication_check.json` | `docs/18`（M21 裁定之獨立核）|
| 22 | `22_ab4_bits_bound.py` | `22_ab4_bits_bound.json` | `docs/20`（AB4 = 3 bits 獨立核；B2 上界）|
| 23 | `23_hs5_kappa3_42_59.py` | `23_hs5_kappa3_42_59.json` | `docs/21`（HS5：κ₃ 區間 ℓ=42/45/46）|
| 24 | `24_nr2_kappa5_odd.py` | `24_nr2_kappa5_odd.json` | `docs/21`（NR2：宇稱禁區定理）|
| 25 | `25_hs6_exact_basis.py` | `25_hs6_exact_basis.json` | `docs/21 §五`（HS6：精確基底；NA-9 交叉核）|
| 26 | `26_kappa3_to_58.py` | `26_kappa3_to_58.json` | `docs/24 §三`（κ₃ 至 ℓ=58 收官）|
| 27 | `27_t3_final.py` | `27_t3_final.json` | `docs/25`（T3 終局：VEV 均勻／g₄ 恆等／弦不可測）|
| 28 | `28_kappa3_discrepancy.py` | `28_kappa3_discrepancy.json` | `docs/26`（κ₃ 核缺陷更正）|
| 29 | `29_kappa3_spec_example.py` | `29_kappa3_spec_example.json` | `docs/26 §五`（規範定義＋ℓ=42 示例）|
| 30 | `30_cross_record_quotes.py` | `30_cross_record_quotes.json` | `docs/17 §二～二⁗`（跨記錄引述值之登記家；trace_sweep 孤兒歸零）|
| 31 | `31_multiplicity_staircase.py` | `31_multiplicity_staircase.json` | `docs/28`（階梯定理 m_{ℓ+30}=m_ℓ+1）|
| 32 | `32_semigroup_support.py` | `32_semigroup_support.json` | `docs/29`（m_ℓ = r(ℓ) − r(ℓ−30)；半群支撐）|
| 33 | `33_kappa4_power_z4.py` | `33_kappa4_power_z4.json` | `docs/30`（κ₄ 普查／ℤ₄ 適用性／𝒟 已封；4 PASS＋1 NEG）|

## §二 非正典（不入 L1 glob）

```
scripts/oneoff/backup_M22/*.pre_patch_*   patch 前備份（本輪建立；唔參與任何計數）
外部探針掃描：/home/wsl/.hermes/cache/scratch（M26／M30 之探針，非本 M）
              /home/wsl/idcm_ckpt/*（e7／e8／m0／m14／m29／mnew，非本 M）
              ⟹ 本 M **零**外部探針殘留，無需 `scripts/oneoff/probes_M22/`
```

## §三 缺口水位（誠實聲明）

```
① 每支正典腳本皆自寫 data/NN_*.json 與 data/NN_*.log（本輪補齊 06 之 json＋log；
   此前 06 只寫 06_fingerprints.json ⟹ 其自身檢查唔入帳，屬舊口徑缺陷，已修）
② runtime 大檔（Planck fits／null .npy）不入 git，只留碟；本 M 之 data 全為 json/log（無大檔）
③ 本清冊不列 docs 之逐一產物（文檔本身即產物）；docs 覆蓋由 scripts/06 之 A6/A7 類檢查核
```


---

## §九 ⚠ κ₃ 核缺陷之受影響腳本（2026-12-03）

```
16_r12_regime_b.py｜23_hs5_kappa3_42_59.py｜25_hs6_exact_basis.py｜26_kappa3_to_58.py
  ⟹ 其 κ₃ 數值**作廢**（實基底套複 3j 之缺陷核；見 docs/26）
  ⟹ 檔案保留（artifact 誠實）；判詞一律以 scripts/28 為準
不受影響：13_shape_invariants.py（點預言 ＋ GRF null 皆用 real_to_complex）
```

---

## §十 判據更正（2026-12-03；append-only）

```
scripts/00  G2-B3：原以字面 "帳本 ≤9" 斷言 M6 之 B3 條文 → M6 於 12-03 把帳本由 ≤9 改 ≤10
            ⟹ 改為解析式 `帳本 ≤(\d+)` 並斷言 ≥9（真檢查，未放寬；detail 內印實際值）
scripts/27  L_mpc_fm：原 `3.0856775814913673e22` 係**米**（誤當 fm）⟹ 改為「米 × 1e15」
            V9 判據改為「實算 vs 83.346419 逐位相符 ∧ 引述值差 ≡ ln10」＋新增 V11（M28 新層恆等式自核）、
            V12（新層 Gμ 之 1e−7 ／ 1e−6 兩個參考並列）⟹ 該支由 10 項增至 12 項
scripts/30  引述登記由 28 條增至 37 條（新增 9 條 M28 新層值，全部 rederived=False）
```

```
同日再補（append-only）：scripts/30 引述登記最終 **40 條**（再加「層 C 之 83.346415」「其 ln(L_ring/1Mpc) 10.163894」
「其自述錯誤常數 3.0857e38」三條，令 docs/25 §六 之引述值全部可溯）；scripts/27 另加 `ln10`、`ln_1e15` 兩欄
```

---

## §十一 追加支（2026-12-20）：`scripts/34_t4_nogo_check.py`

```
支：scripts/34_t4_nogo_check.py（4 檢查）｜產物：data/34_t4_nogo.json／data/34_t4_nogo_check.log
用途：獨立機核 M6 於 2026-12-10T02:34 之 T4 結果（判死 `(1−π/44)` 之代數與幾何兩路線），不引用其腳本輸出
  T1 γ_n 最小多項式次數（20／10／2／1／1）⟹ ℚ(ζ88) 實子環 ⟹ f(γ) 必代數
  T2 有限搜尋 2184 組無命中（標明非證明，證明由 T1 ＋ Lindemann 承擔）
  T3 幾何路線 84.03×（面積比）／168.07×／336.13×
  T4 Δ 之絕對 2.287904e−5 vs 相對 2.463820e−5 同源；偶階候選 rel 0.0712
run_chain.sh 已加入（35 支）；06 A1 合計 301 → **305**
```
