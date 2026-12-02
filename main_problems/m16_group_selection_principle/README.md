# M16 — 群選擇原理（Group Selection Principle）

**狀態**: 🟢 已閉合（2026-11-03；追加輪 1–4 ＋ 全鏈審計後仍 closed）｜ **version** v11.0
**性質** 公理層缺口 → 已歸約至上游 ｜ **本 O 自身殘項**: 0（剩餘 3 項全部屬 `O171`）
**四數**: L1 18/18 ｜ L2 18/18 ｜ L3 68/68 ｜ audit 33/33（FAIL 0）（2026-12-03 NA-5 輪；27 支腳本）

---

## 定位

`M15` 已把宇宙預算分母由「凑數」升級為「A₅ 之 irrep 恆等式」：

```
Σd² = Σd + Σd(d−1)   ⟺   60 = 16 + 44      （d = [1,3,3,4,5]）
```

本 O 處理下一步：**為何係 A₅？**

## 結論

```
C(G) := [∏(相異非平凡 irrep 維數) = |G|] ∧ [Σ(相異非平凡 irrep 維數) = 12]
C(G) ⟺ G ≅ A₅          （覆蓋所有階；零自由度、零新增假設）
```

**A₅ = 條件導出，非公理輸入。** 缺口搬遷至上游（`MR1–MR3`，全部屬 `O171`）。

推導鏈之最終輸入（4 項，3 項已 🟢）：

```
① Σ_{表面三扇區} d = 12 = γ_max(γ_max−1)   唯一數字級輸入（來源 = O171 家族識別，MR3）
② 非平凡（trivial channel 不作區分）        M15 docs/17 §4 🟢
③ 層閉合 ∏ = |G|                            k = |G:G'| = 1.0142；k≥2 兩 σ 慣例皆 >50σ 排除 ⟹ 🟡
                                            （「+0.80σ 無張力」已撤回：殘餘 = R2 H₀ 張力，見 docs/12）
④ Burnside（|G| = Σχ(1)²）                  定理
⟹ DNT = {3,4,5} ∧ |G| = 60 ⟹ G ≅ A₅
```

| 已閉 | 出處 |
|:--|:--|
| `C(G) ⟺ DNT = {3,4,5} ∧ \|G\| = 60`（算術引理） | `docs/01` |
| 92,570 群全域掃描 → 唯一 A₅ | `docs/02` |
| 修飾詞承重 ＋ look-elsewhere | `docs/02 §3–4` |
| `∏ = \|G\|` 之真內容 = 排除 abelian 膨脹（11 群族） | `docs/03 §3` |
| 判詞 ＋ R5 ＋ 發還 M3 | `docs/04` |
| 最低成本原理 = 同一選擇定理之另一形式（|G| = k·∏DNT，k = \|G:G'\|） | `docs/05` |
| 變分公理 MF1 被反證並撤回；唯一真極值 = Nyquist γ_max | `docs/06` |
| MF2：perfect 判別成立（k=2 排除 −55.9σ／−145.0σ）；「無張力」撤回、殘餘 = R2 | `docs/07`（附註）＋`docs/12` |
| MF1′ 撤回：γ-AP／三帶連續係**結果**非前提（Σ=12 → 8 集 → L2 殺 7） | `docs/08` |
| 開放問題權威清單（OA 空集／OB1–7／OC1–10） | `docs/09` |
| 全鏈審計記錄（四閘定義、三真缺陷、漂移檢查） | `docs/10` |
| M18 三向張力裁決（置換 vs 線性載體；E3 判死） | `docs/11` |
| M3 反駁裁決（σ 慣例；「定義式」指控反駁；錯誤歸因自我更正） | `docs/12` |
| 腳本清冊（每支 ↔ 產物 ↔ 文檔節；缺口聲明） | `docs/13` |
| 四條入向回執吸收 ＋ M16-2 升格為非枚舉定理（M3 五步，本方 21/21 機核） | `docs/14` |
| NA-5 裁決：`V(W)` 對稱群 = U(1)（非 A₅、非 SO(3)）；π₀ = 0 ⟹ 無域壁，缺陷為弦 | `docs/15` |
| OB8 判結：`W` 之標量性係推導（零參數）⟹ T3 域壁永久判死；復活需新結構 | `docs/16` |

## 目錄

```
m16_group_selection_principle/
├── 01_problem_record.md     問題、缺口、參考集、推導時序
├── SESSION_START.md         承接指引（已閉合；殘項指向 O171）
├── README.md                本檔
├── final_result.md          🟢 判詞（一句話 ＋ 關鍵式 ＋ 審計 ＋ 已否證）
├── docs/01_r5_and_arithmetic_reduction.md
├── docs/02_global_scan_and_modifiers.md
├── docs/03_criterion_source_and_verdict.md
├── docs/04_verdict_r5_and_status.md
├── docs/05_minimum_cost_principle.md
├── docs/06_variational_axiom_attack.md
├── docs/07_mf2_closed_mf1prime_narrowed.md
├── docs/08_mf1prime_dissolution.md
├── docs/09_open_problems_inventory.md
├── docs/10_audit_round.md
├── docs/11_m18_faithfulness_adjudication.md
├── docs/12_m3_sigma_convention_adjudication.md
├── docs/13_scripts_manifest.md
├── docs/14_m3_round22_absorption.md
├── docs/15_na5_potential_symmetry_verdict.md
├── docs/16_ob8_w_representation_verdict.md
├── scripts/00_gap_named_degrees.g   具名群維數（GAP 權威）
├── scripts/01_arithmetic_reduction.py
├── scripts/02_gap_full_scan.g ｜ 02b_chunk_driver.py ｜ 02c_order_counts.g
├── scripts/03_variants_and_lookelsewhere.py
├── scripts/04_gap_alternative_principles.g
├── scripts/05_candidate_principles.py
├── scripts/06_minimum_cost_principle.py ｜ 07_variational_axiom_attack.py
├── scripts/08_mf1prime_mf2_attack.py ｜ 09_mf1prime_dissolution.py
├── scripts/12_m18_faithfulness_adjudication.py ｜ 12_gap_m18_facts.g
├── scripts/13_m3_sigma_convention.py ｜ 14_m3_non_enumerative_uniqueness.py ｜ 14_gap_m3_uniqueness.g
├── scripts/15_na5_potential_symmetry.py ｜ 15_gap_a5_12points.g
├── scripts/16_ob8_w_representation.py
├── scripts/l2_independent_verify.py ｜ l3_doc_crosscheck.py ｜ 10_audit_verify.py
├── scripts/11_l1_reproducibility.py ｜ run_chain.sh
├── scripts/gap_setup.sh ｜ gap_run.sh ｜ run_02_parallel.sh
└── data/                    全部 run 記錄（含 92,570 群掃描原始檔）
```

## 使用方式

1. 想知結論 → `final_result.md`；
2. 想核證明 → `docs/01`（算術）＋ `docs/03`（定理）；
3. 想核掃描／look-elsewhere → `docs/02` ＋ `data/run_02_scan_all_500.txt`；
4. 想接殘項 → `SESSION_START.md §四`（MR1–MR3，全屬 O171）；
5. 想一次跑完全鏈 → `bash scripts/run_chain.sh`（L1 → L2 → L3 → audit）。

## 環境備註

GAP 4.14.0 + SmallGrp 1.5.4 由 Debian deb 解包至**記錄內持久位** `data/gap/root`（無 root；
版本釘見 `scripts/gap_setup.sh`，二進位被 `.gitignore` 排除、可重建）。
⚠️ 舊版曾指向 `/home/wsl/.hermes/cache/scratch/`（會被 24h prune 清走 ⟹ 重跑失效），已修。
`scripts/gap_run.sh` 為啟動器；`data/gap/` 缺席時它會報錯並提示先跑 `gap_setup.sh`。
掃描以 11 進程並行分片執行（`scripts/run_02_parallel.sh`），片段按其階之子區間切分。