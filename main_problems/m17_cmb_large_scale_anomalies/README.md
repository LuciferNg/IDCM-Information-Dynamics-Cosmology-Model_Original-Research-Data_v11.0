# M17 — CMB 大尺度異常（v11.0）

## 定位

Planck 2018 確認 CMB 溫度圖在大角度尺度有 11 項統計異常（半球不對稱、低功率、宇稱、四極-八極對齊、低方差、冷斑等）。
M17 問：**v11 現有結構常數之中，邊幾個能對這 11 項異常給出事前可算、事後可證偽的預言？**

本 M 承接 v10 `P4` 之否證結論（A₅ 節點圖像 **0/11** 命中、A₅ 軸對齊全失敗），
**唔係**搶救 A₅ 假說，而係改由觀測清單出發。

> **2026-11-09 重寫**：舊版曾載「A3 冷斑 2.6σ 真信號」，該結論已被 P4 兩次獨立撤回
> （`docs/48` 著色依賴、`docs/55` null 錯），且 P4 從未 handoff 通知本 M。
> 重寫後：A3 回 0/11、CQ5 判死、新增「輸入門」。詳見 `01_problem_record §0`。

## 三件套

| 檔 | 內容 |
|:--|:--|
| `01_problem_record.md` | 前提更正、已立事實、五子問題＋輸入門、判準、收口條件 |
| `SESSION_START.md` | 承接指引：skills、前置資料、陷阱、首步 |
| `README.md` | 本文（定位與索引） |

## 五個子問題

| 碼 | 內容 | 輸入門 | 狀態 |
|:--:|:--|:--|:--:|
| CQ1 | v11 自家 11 異常基線（Planck 官方 mask）| 唔需要（純觀測）| ⚪ 可做 |
| CQ2 | A4/A8 低功率 vs v11 譜結構 | 原初譜 IR 端屬邊個常數？ | ⚪ 待輸入門 |
| CQ3 | A6 宇稱 R^27 vs v11 宇稱 | v11 有無手性／宇稱算子？ | ⚪ 待輸入門 |
| CQ4 | A9 低方差 σ²_16 vs v11 自由度 | M6 dof=1 能否給 σ²_16？ | ⚪ 待輸入門 |
| CQ5 | A1/A5 方向 vs preferred axis | **不存在** | 🔴 結構 no-go |

## 邊界

- 群選擇原理 → `M16`（已 closed，且只給群、不給軸）；DM/DE 身份 → `M10`；味物理 → `M12`–`M14`
- 版本隔離：不引用 v10 數值（方法可參考；引用前必查撤回狀態）
- 跨單元只可用 register handoff

## 狀態

🔴 **否證 — state closed｜verdict falsified**（2026-11-30 收尾）

```
scripts 28 支｜data NN json 28 個（另 3 個 ref／取證檔：abort_14_odd_ladder、27_m22_claims_ref、14_m6_tick_ref；共 31 個 json）｜docs 14 份
判詞：v11「A₅ 不變場」CMB 預言層三通道全否證
      f（模型 ℓ≤5 恰零）4.904702414741901σ｜κ₃ χ²=183.511（7/9 判死）｜零位帶 6/10（ℓ=17 達 5.15σ）
其後填補（docs/07）：不變 Gaussian ⟹ F_lad ≡ 1 亦被否證（觀測 0.3447340095014572，null 0.3249520561051091）；
      三分法：T1 死｜T2 形狀通道已實作（ρ_obs 0.355634090956861 vs 模型 1；上界 17.3%）｜T3 SSB 結構已核（12 真空、66 壁型）
```

> 歷史：`registered`（11-05）→ `retracted/tombstone/reopened`（11-09 前提更正）→ `closed/falsified`（11-30）

## docs 索引

| 檔 | 內容 |
|:--|:--|
| `docs/01_handoff_intake_and_gates.md` | 7 條入向逐條處置；CQ1–CQ5 輸入門判定；三通道規格凍結 |
| `docs/02_cq1_pipeline_and_baseline.md` | 兩處前置資料更正；管線；healpy 三慣例陷阱；CQ1 基線；遮罩耦合實測 |
| `docs/03_null_master_and_verdicts.md` | GRF null（N=10000）；MASTER 校正；三通道判詞 |
| `docs/04_anomaly_ledger.md` | Planck 11 項異常 × v11 狀態 |
| `docs/05_audit_report.md` | 審計器 A1–A10 ＋ H1–H4 判據與結果 |
| `docs/06_residuals_and_new_open.md` | 殘留 6 項、新開放 4 項、下一刀 |
| `docs/07_post_falsification_fill.md` | closed 後填補：不變性層級更正、F_lad／R／u 通道、三分法、SSB 真空流形 |
| `docs/08_residual_push.md` | 殘留攻堅：RA-2 零位帶合併統計量（模型 z = −4.60σ）、RA-1 MASTER 截斷診斷（真殘留 0.9654） |
| `docs/09_invariant_basis_and_na7.md` | NA-7：A₅ 不變多項式基底（ℓ≤48）；高 ℓ 延伸判定 no-go（null floor 0.841） |
| `docs/10_na8_na9.md` | NA-8：L_ring = 2πR_world 由假設升為推導｜NA-9：奇 ladder 通道建成（結果為負） |
| `docs/11_t3_debias.md` | T3 去偏：遮罩耦合校正 ⟹ 域壁上界 6.67% → 8.11%（6.67% 過緊） |
| `docs/12_handoff_round_dec2026.md` | 2026-12-02 入向五封處理：M6（NA-8 降級／NA-10 撤）＋M22（基底至 ℓ=58 交付）＋M16 回執 |
| `docs/13_kappa3_high_l_and_t3_wording.md` | NA-5 判（域壁無載體）⟹ T3 口徑改＋κ₃ 高 ℓ 遮罩版（無判別力、M22 數值不可重現） |
| `docs/14_inbound_dec04.md` | 2026-12-04 六封入向：M31 N_d 誤寫更正／M22 κ₃ 更正（已定位）＋階梯 C3 推翻／M6 tick 真因 |

## scripts 索引

| 支 | 內容 | 產物 |
|:--|:--|:--|
| `01_ingest_maps.py` | 地圖接入／header 驗／RING 統一／beam | `data/01_ingest.json`、`data/01_maps_256.npz` |
| `02_theory_cl.py` | CAMB best-fit C_ℓ（D_ℓ→C_ℓ 慣例更正） | `data/02_theory_cl.json/.npz` |
| `03_baseline_cq1.py` | CQ1 基線（C_ℓ、f、κ₃、零位帶、冷斑…） | `data/03_baseline.json`、`data/03_cl.npz` |
| `04_null_grf.py` | GRF null（分片 N=10000）＋10⁷ 解析族 | `data/04_null.json/.npz`、`data/04_shard_*.npz` |
| `05_a5_invariant_projection.py` | A₅ 不變子空間維數（群表獨立核） | `data/05_a5_invariant.json` |
| `06_master_correction.py` | MASTER 無偏校正＋模型 f≡0 檢定（N=800） | `data/06_master.json/.npz` |
| `07_verdicts.py` | 三通道判詞裝配＋11 異常表 | `data/07_verdicts.json` |
| `08_audit_verify.py` | 自寫審計器（A1–A11、H1–H4） | `data/08_audit_verify.json` |
| `09_a5_rep_theory.py` | A₅ 表示論：ladder、dim Inv、不變兩點維數 | `data/09_a5_rep.json` |
| `10_u_invariant_channel.py` | u_ℓ 通道（orbit-sum 不變向量；MC N=600） | `data/10_u_invariant.json` |
| `11_ladder_coherence.py` | F_lad 與相位相干 R（MC N=200） | `data/11_ladder_coherence.json` |
| `12_trichotomy_ssb.py` | 三分法核：群閉包 60、真空 12、壁型 66、commutant 維數 | `data/12_trichotomy.json` |
| `13_bispectrum_a5_shape.py` | T2 形狀投影 ρ（A₅ 軸三線性；MC N=200） | `data/13_bispectrum_shape.json` |
| `14_domain_scale.py` | T3 解鎖：ℓ_d = 88/2 = 44 = N_d；ℓ=44 帶功率上界（MC N=200） | `data/14_domain_scale.json` |
| `15_defect_type.py` | 缺陷型判定：A₅ 離散（最小角 72°）⟹ 域壁 vs texture 二分支 | `data/15_defect_type.json` |
| `16_u_profile.py` | u_ℓ 剖面（10 個偶 ladder ℓ）＋合成量 U（MC N=200） | `data/16_u_profile.json` |
| `17_bispectrum_wide.py` | T2 形狀通道寬 ℓ 集（186 三線性；Racah 3j）⟹ 上界 7.73% | `data/17_bispectrum_wide.json` |
| `18_zero_band_bandstat.py` | RA-2：零位帶合併統計量 ZF（免多重比較） | `data/18_zero_band_bandstat.json` |
| `19_master_truncation.py` | RA-1：MASTER (ℓ′,ℓ″) 截斷掃描（回收比／f 漂移） | `data/19_master_truncation.json` |
| `20_invariant_basis.py` | NA-7：A₅ 不變多項式基底（ℓ≤48 與字符法全對） | `data/20_invariant_basis.json` |
| `21_shape_subspace.py` | NA-7 判定：子空間形狀統計量 ρ_W（高 ℓ 延伸 no-go） | `data/21_shape_subspace.json` |
| `22_odd_ladder_u.py` | NA-9：奇 ladder ℓ 之不變通道（多項式基底；U_odd z −1.25） | `data/22_odd_ladder_u.json` |
| `23_lring_derivation.py` | NA-8：L_ring = 2πR_world 代數推導（＋T_ring 診斷） | `data/23_lring_derivation.json` |
| `24_t3_band_debiased.py` | T3 去偏：MASTER 校正至 ℓ=44 ⟹ 域壁上界 8.11% | `data/24_t3_band_debiased.json` |
| `25_invariant_basis_58.py` | A₅ 不變基底擴至 ℓ=58（M22 HS5 請求） | `data/25_invariant_basis_58.json` |
| `26_na10_projection_check.py` | NA-10 撤：7.138% 係 h 投影 1−π/44 | `data/26_na10_projection_check.json` |
| `27_kappa3_high_l_masked.py` | κ₃ 高 ℓ 通道遮罩版：模型區間 14–18× GRF sd ⟹ 無判別力 | `data/27_kappa3_high_l_masked.json` |
| `28_invariant_dim_ladder.py` | 核 M22 階梯定理 C1–C4：C3 被推翻（ℓ<60 已有 15 個 m≥2） | `data/28_invariant_dim_ladder.json` |

**收口條件**：CQ1 完成 ＋ CQ2–CQ4 輸入門審計 —— 已全部落定；本 M 以 **falsified** 閉合（見 `final_result.md`）。

---

## 階段性 closeout（2026-11-30）

> 本階段推盡：CMB 側零參數可續推項 = 0。commit `f9a222e`（146 檔，零越界）。
> 判詞不變（closed／falsified）；三通道終值與**重開條件**見 `SESSION_START.md` 末節與 `final_result.md` §7.2。
