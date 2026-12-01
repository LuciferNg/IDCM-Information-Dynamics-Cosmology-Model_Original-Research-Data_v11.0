# M2 — 同步態 ↔ 脫同步態互換公式（質能公式）

## 狀態: 🟡 **partial — 階段性 closeout（2026-12-01）**｜域內未推項 0；觸發器只四類（`docs/05` §五）

互換律 `m/M₀ + E_sync = Σγ = 90`（零新常數）；P1✅ P2✅ P3✅（能量量子精確／速率=對稱非過程＋界 p<1.955e-3）P4✅（c 結構位置／c²=N_O38 重寫）；絕對標度 ⚪ 外部錨。L1 21/21 · L2 80 keys · L3 78/78 · audit 18/18；開放問題見 `docs/04`。詳見 `docs/01_exchange_law.md`。

## 檔案

| 檔案 | 描述 | 狀態 |
|:----|:-----|:----:|
| `01_problem_record.md` | 問題陳述 + 已確立結構 + 攻堅路線 | 已註冊 |
| `SESSION_START.md` | 起手式 + 接手起點 | 已註冊 |
| `docs/01_exchange_law.md` | 帳本/算子/測試 ＋ `§13–§24` 判詞鏈 | 🟡 |
| `docs/05_stage_closeout.md` | **階段性 closeout 權威摘要**（四數／判詞／殘留／觸發器四類） | 🟡 |
| `scripts/01_ledger_exact.py` | 帳本精確核對 (16/16) | ✅ |
| `scripts/02_exchange_operator.py` | 互換算子 + 質量泛函 (11/11) | ✅ |
| `scripts/03_null_rigidity.py` | 尖截斷/MC null/剛性/Planck (7/7) | ✅ |
| `scripts/04_uniqueness_scaleblind.py` | p-族唯一性/標度盲/beat 恆等式 (7/7) | ✅ |
| `scripts/05_beat_duality.py` | 振幅讀法互換律＋對偶 (6/6) | ✅ |
| `scripts/06_rate_bound.py` | 速率上界＋值 no-go (5/5) | ✅ |
| `scripts/07_phase_slip_link.py` | O7 相位滑移鏈接 (7/7) | ✅ |
| `scripts/08_p4_c2_position.py` | c² 結構位置 (5/5) | ✅ |
| `scripts/09_p3_frozen_split.py` | 破缺序參量＋p 界 (5/5) | ✅ |
| `scripts/10_p_family_completeness.py` | 非可分族完備性審計 (5/5) | ✅ |
| `scripts/11_domain_and_literal_reading.py` | 守恆域＋讀法裁決 (9/9) | ✅ |
| `scripts/12_operator_form_and_orbit_doubling.py` | 加性定理／軌道／f_amp 不等式 (11/11) | ✅ |
| `scripts/13_all_mask_exclusion_theorem.py` | 全遮罩排除定理 (7/7) | ✅ |
| `scripts/14_cross_record_registry.py` | 跨記錄引用登記 (7/7) | ✅ |
| `scripts/15_weakest_violation_mim.py` | 最弱違反點／子集和下限 (10/10) | ✅ |
| `scripts/16_m7_receipt_20261201.py` | M7 回執口徑核（無 90 因子）(7/7) | ✅ |
| `scripts/17_ob1_p_single_count_nogo.py` | `p` 非單計數比 (6/6) | ✅ |
| `scripts/18_second_moment_closed_form.py` | 二階矩 `B^B` 閉式／有理 `W_full`、`λ_min` (9/9) | ✅ |
| `scripts/19_oa1prime_103_verdict.py` | `OA1′` 撤銷：`103` 係算術質因子 (8/8) | ✅ |
| `scripts/20_ob1b_mixing_superselection.py` | 混合項 no-go ⟹ `p ≡ 0`、`σ` 超選擇 (8/8) | ✅ |
| `scripts/21_sigma45_reachable.py` | `S_σ=45` 可達／真下限閉式（修 `scripts/15` bug）(6/6) | ✅ |
| `docs/02_m7_handoff_adjudication.md` | M7 三封 handoff 裁定 | ✅ |
| `docs/03_inbound_adjudication_20261122.md` | M7 修正／M1 域／M3 回執／M15 | ✅ |
| `docs/04_open_problems_inventory.md` | 開放問題權威清單 OA／OB／OC | ✅ |
| `final_result.md` | 結果摘要（無歷史） | ✅ |
| `audit/l1_run.py` · `l2_recompute.py` · `l3_docs.py` · `audit.py` | 全鏈審計基建 | ✅ |
| `scripts/run_chain.sh` | driver（L1→L2→L3→audit） | ✅ |
| `data/01-12_*.json` | 十二腳本輸出 | ✅ |

## 依賴

O121 (sync sector E_sync=61.5) + O237 (質量=脫相位) + O204 (⟨W⟩²=61.5) + O212 (dof=1) + O73 (c 第一性原理) + O215 (Ω 預算) + M1 (質量檔案 schema)

## 註冊

pid `M2`（created 2026-10-15）

---

**錨標籤申報（M30 慣例，2026-11-30 入站）**：含 `M₀` 之式記 **−1 defect anchor**（`Δm_n = M₀·γ_n`、`m = M₀·E_proj`、§8 預註冊質量數值、§13 之 `9.1094`／`2.0404`／`1213.3798 MeV`）；純無量綱式記 **0**（守恆式 `m/M₀ + E_sync = Σγ = 90` 因 `M₀` 相消、`Σγ=90`、`E_sync=61.5`、`f_E=19/60`、`176`、`f_amp`）。逐式表見 `docs/01 §14`；`audit/audit.py` `C17` 機核。
