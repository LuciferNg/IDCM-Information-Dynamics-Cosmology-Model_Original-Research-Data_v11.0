# M32 docs/01 — 溯源：`dim 40` 由何而來（逐檔:行）

> 工具證據：`scripts/05_provenance_scan.py` → `logs/05.log`、`data/05_provenance_scan.json`
> （全 v11.0 corpus 掃描 30 條命中，排除本 M32 自身）

## 一、結論（一句）

**`dim 40` 從未由任何計算產生。** 它首先以「宣告」形式出現於 **M3 `scripts/09` 之檔頭 docstring 第 11 行**，
且**與同一 script 之實際輸出矛盾**（輸出 deg = 20）；M14 `docs/49 §二十一` 將其轉抄為 OOS-1 凍結預言之前提，
之後全部 corpus 敍述皆由此轉抄。

## 二、鏈條（時間序）

```
① 原創宣告源（1 條）
   m3_omega_ratio_lock/scripts/09_round9_gamma1_identity.py:11
       §5 γ_1 之代數次數 = φ(176)/2 = 40（非有理 ⟹ 唔屬 ℚ(B, N_gen, L₅)）
   ✗ 同 script 之 §5 實算輸出（data/09_round9.out）：
       γ_1 = 2 − α , α = 2cos(π/44)；φ(88) = 40 ⟹ deg(α) = 20
       共軛數 = 20；相異 = 20
       [PASS] 共軛數 = 20 = φ(88)/2
       [PASS] deg q = 20
   ⟹ 檔頭宣告 40，正文實算 20 並 PASS；宣告係殘留錯句（16 PASS / 0 FAIL 之 script 只有此句未被閘檢）

② 下游宣告（3 條，全部轉抄自 ①）
   m14_uds_assignment/docs/49_final_push.md:1028
       OOS-1：鏈 B（m=88，dim = φ(176)/2 = 40，44 值塞 40 維）預言 distinct δ ≥ 40
   m14_uds_assignment/scripts/oneoff/probes_m14/probe_oos_dim.py:7
       ★ 事前凍結預言（鏈 B，/88）：γ_n = 4sin²(πn/88)，γ ∈ ℚ(ζ₁₇₆)^+，dim = φ(176)/2 = 40
   m14_uds_assignment/scripts/oneoff/probes_m14/probe_oos_dim2.py:6
       m=88（dim=φ(176)/2=40）              ⟹ distinct δ = 28

③ 資料檔（9 條，皆非維數計算值）
   m14 data/mrB_oos_dim2.log:18  對照：…｜m88 dim40 = 28        ← δ 計數之標籤字串
   m14 data/mrB_oos_dim2.json:417  "ref_m88_dim40": 28           ← 同上
   m31 data/01_scan_layer_tags.json（5 條）                       ← M31 索引快照（轉錄）
   ⟹ 資料檔只記錄「28 個 distinct δ」與標籤字串；冇任何檔記錄「維數算得 40」

④ 引用／摘要（17 條）
   M14 01_problem_record.md:162／:192、README:554、final_result.md:299、
   docs/49:1036/1057/1067/2257/2258/2266、docs/56:74、docs/57:306/373/398、
   M31 索引快照 … ⟹ 全部可追溯至 ③→②→①
```

## 三、為何「γ ∈ ℚ(ζ₁₇₆)⁺」係真命題卻引出錯數字

```
真：γ_n^{(88)} = γ_{2n}^{(176)}      （M3 §4 已精確驗；本 M scripts/02 G3 逐座標再驗，n=1..43 違例 0）
    ⟹ ℚ(γ_n^{(88)}) ⊆ ℚ(ζ₈₈)⁺ ⊂ ℚ(ζ₁₇₆)⁺
誤：由「落於 ℚ(ζ₁₇₆)⁺」跳到「dim = [ℚ(ζ₁₇₆)⁺:ℚ] = φ(176)/2 = 40」
    ⟹ 用【環境域次數】冒充【span 之維數】；實際 span 維數 = [ℚ(ζ₈₈)⁺:ℚ] = φ(88)/2 = 20
```

## 四、T1 判定

| 判準 | 結果 |
|:--|:--|
| 找到原始【計算】 | 🔴 **無**。40 無計算者；唯一「算得」之數係 M3 §6 之 `e₁ = 40`（γ₁ 最小多項式 20 個共軛之和 = 2·20），屬**另一對象**（多項式係數，非維數） |
| 是否屬「來源不明」 | ✅ 否 —— 來源**明確可指**（M3 script 檔頭第 11 行），只是該句與其自身輸出矛盾 |
