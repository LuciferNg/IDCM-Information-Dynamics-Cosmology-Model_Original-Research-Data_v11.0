# M1 docs/14 — 腳本清冊（scripts manifest）

**生成日期**：2026-12-01｜**權威**：磁碟實況（`scripts/`、`scripts/oneoff/`）
**用途**：回答「全推導鏈之腳本是否全部落 `/scripts`，且每支之產物與對應文檔節可查」。

## §1 L1 正典（`scripts/[0-9][0-9]_*.py`；L1 逐支雙跑，byte-identical 閘）

| # | 腳本 | 產物 data | 對應文檔節 | 檢查數 |
|:-:|:--|:--|:--|:--|
| 00 | `scripts/00_layer_perturbation.py` | `data/00_layer_perturbation.json` | `docs/01_layer_reduction.md` | 4/4 |
| 01 | `scripts/01_multiplicity_engine.py` | `data/01_multiplicity.json` | `docs/02_multiplicity.md` | 3/3 |
| 02 | `scripts/02_mc_null.py` | `data/02_mc_null.json` | `docs/02_multiplicity.md §MC null` | 3/3 |
| 03 | `scripts/03_canonical_form.py` | `data/03_canonical.json` | `docs/03_canonical_form.md` | 3/3 |
| 04 | `scripts/04_three_chain_presets.py` | `data/04_three_chain.json` | `docs/04_three_chain_presets.md` | 3/3 |
| 05 | `scripts/05_doc_consistency.py` | `data/run_05_doc_consistency.log`（對帳彙總） | `docs/11_audit_verify_report.md §4` | 207/207 |
| 06 | `scripts/06_multiquantum.py` | `data/06_multiquantum.json` | `docs/06_multiquantum.md` | 8/8 |
| 07 | `scripts/07_downstream_propagation.py` | `data/07_downstream.json` | `docs/08_downstream_impact.md` | 13/13 |
| 08 | `scripts/08_handoff_adjudication.py` | `data/08_handoff_adjudication.json` | `docs/09_handoff_adjudication_r2.md` | 6/6 |
| 09 | `scripts/09_canon_table.py` | `docs/10_canonical_values.md`（生成器；輸入 `data/l2_independent_verify.json`） | `docs/10_canonical_values.md` | 生成器 |
| 10 | `scripts/10_doc_index.py` | `01_problem_record.md`／`README.md` 機器索引塊 | `docs/11 §2` | 生成器 |
| 11 | `scripts/11_residual_push.py` | `data/11_residual_push.json` | `docs/13_residual_push.md` | 9/9 |
| 12 | `scripts/12_reference_values.py` | `data/16_reference_values.json` | `docs/16_closeout_r3_audit.md §2` | 4/4 |
| 13 | `scripts/13_residual_push2.py` | `data/18_residual_push2.json` | `docs/17_residual_push_r4.md` | 13/13 |
| 14 | `scripts/14_coverage_tail.py` | `data/19_coverage_tail.json` | `docs/18_coverage_tail_r5.md` | 6/6 |
| 15 | `scripts/15_nq_capacity.py` | `data/20_nq_capacity.json` | `docs/19_nq_capacity_r6.md` | 12/12 |

## §2 分層驗證（非 `[0-9][0-9]` 正典編號，屬 harness）

| 腳本 | 作用 | 產物 | 判據數 |
|:--|:--|:--|:--|
| `scripts/l1_reproducibility.py` | 每支正典腳本跑兩次、stdout byte-identical | `data/l1_reproducibility.json` | 15/15 |
| `scripts/l2_independent_verify.py` | 由 `data/inputs.json` 原始量**獨立重推**（禁 import L1、禁讀 docs）；含 coverage k=1..8 MITM | `data/l2_independent_verify.json`（126 keys） | 10/10 |
| `scripts/l3_doc_crosscheck.py` | 文檔 headline 數字 ↔ L2（唯讀） | `data/l3_doc_crosscheck.json` | 57/57 |
| `scripts/audit_chain.py` | §3.1 六項結構審計＋斷鏈／四件套／正典常數 | `data/audit_chain.json` | 12/12 |
| `scripts/run_chain.sh` | driver（19 步；`--run`／`--full`） | `data/run_*.log` | — |

## §3 oneoff（不入 L1 glob）

| 腳本 | 作用 | 為何不入 L1 |
|:--|:--|:--|
| `scripts/oneoff/watermark.py` | 重生 `01_problem_record §十五`（檔數／mtime／四數） | 會改寫四件套之一 ⟹ 兩跑必不同步，無法 byte-identical |

## §4 缺口誠實聲明

1. **探針（probe）類**：本記錄之一次性維護助手（水位生成、L3 claims 定位、文檔同步）曾在 scratch 執行；scratch 於 24 h 後自動清除。**已把仍具再生價值者固化為 `scripts/oneoff/watermark.py`**；其餘（L3 claims 定位器）之產物已凍結為 `scripts/l3_doc_crosscheck.py` 內之 CLAIMS 常量表 —— **不補寫歷史探針**（事後補寫屬回溯污染）。
2. **doc-only 數值**：無。全部 ≥4 位小數之引用值皆可追溯至 `data/*.json`（`docs/10` 為機器生成表）。
3. **大檔**：本記錄無 `.npy`／`.fits`／runtime 大檔；`data/*.json` 最大為 `data/11_residual_push.json`（< 10 KB）。
4. **`data/run_*.log`**：皆由 driver 或腳本自寫；無 NUL 位元組（`scripts/audit_chain.py` ④ 判據之一）。

---

## §7 重量腳本與併發紀律（2026-12-01 追加）

| 腳本 | 單跑耗時（負載下） | 峰值記憶體 | 紀律 |
|:--|:--|:--|:--|
| `scripts/13_residual_push2.py` | 約 6–12 min | 約 4 GB（§C 建 2.24e8 元素陣列） | 不得與同腳本並跑（會互寫同一 log） |
| `scripts/14_coverage_tail.py` | 約 10–20 min | 約 8 GB（K≤9 全和集 9.33e8 元素） | 同上；且**同一記錄同一時間只准一個 driver** |

**本輪實錄（存證，不刪）**：`scripts/14` 曾因兩個進程同寫 `data/run_14_coverage_tail.log` 產生 NUL／交錯殘留；該 log 已刪，權威結果 = `data/19_coverage_tail.json` ＋ L1 記錄。此事已記於 `docs/18 §附註`。

## §8 非腳本產物之數據（RAW_INPUTS；audit ② 已登記）

| 檔 | 內容 | 產法 |
|:--|:--|:--|
| `data/15_cross_record_quotes.json` | 他記錄數值引文（`rederived:false`） | 手工登記 |
| `data/17_retired_values.json` | 已廢／歷史值 | 手工登記 |
| `data/21_single_mode_window.json` | 存否層 predicate ①（單模窗）之二百點對照量度 | 一次性探針（`f ∈ [0.8,1.25]`、ε 三檔）；**未納入 L1 腳本集**，故不影響 `scripts` 之 16 支認證 |
| `data/22_nq_bound_support.json` | `n_q` 支撐收緊界（`λ_max(8)`、`λ_max(4)`） | 一次性探針；未入 L1 腳本集 |
| `data/23_external_quotes.json` | 跨記錄引用之外部數值（M2 更正後值、M5 反解 `M₀`） | 非本 M 生產；登 `RAW_INPUTS` 以令文檔引用可溯源 |

## §9 認證外生產支（`scripts/oneoff/`）

| 支 | 產物 | 為何必置 oneoff |
|:--|:--|:--|
| `scripts/oneoff/watermark.py` | `01_problem_record.md §十五`、`data/run_watermark.log` | 機器生成水位；非推導支 |
| `scripts/oneoff/nq_window.py` | `data/24_nq_window.json` | R7 容量窗；置 oneoff 以免改動 L1 之 `scripts/[0-9][0-9]_*.py` 掃描集（保 16/16 認證）；15/15 PASS 兩跑 byte-identical |

**audit ② 已納入**：`scripts/audit_chain.py` 之生產者掃描現涵蓋 `scripts/oneoff/*.py`，故 `data/24` 有 producer、不再列孤兒。
| `scripts/oneoff/nq_window_r7d.py` | `data/25_r7_correction.json` | R7-d 攻堅：撤回 R7 之窗上界與空窗（per-file cap vs 共享池跨層誤用）；11/11 PASS 兩跑 byte-identical |
| `scripts/oneoff/m0_sensitivity.py` | `data/26_m0_sensitivity.json` | R7-f：`M₀` 敏感度與安全窗（解析門檻）；6/6 PASS 兩跑 byte-identical |
| `scripts/oneoff/realize_mass.py` | `data/27_explicit_decomposition.json` | R7′-d：meet-in-the-middle 顯式分解（ε=1e−6）；30/30 PASS 兩跑 byte-identical |
| `scripts/oneoff/kstar_existence.py` | `data/28_kstar_existence.json` | R7″-a／b：`k*` 之 F0 解存在性 ＋ 復算 docs/03 簡併度（1／7／4285／513）；9/9 PASS 兩跑 byte-identical |
| `scripts/oneoff/kstar_curve_total_support.py` | `data/29_kstar_curve_and_total_support.json` | R7‴-a／b：`k*(ε)` 曲線與多檔最小總支撐；6/6 PASS 兩跑 byte-identical |
| `scripts/oneoff/min_slots_exact.py` | `data/30_min_slots_exact.json` | R7⁗-a：最小總支撐結構化搜尋（ε=1e−3 四粒子 tight）；8/8 PASS 兩跑 byte-identical |
| `scripts/oneoff/resolution_null_test.py` | `data/31_resolution_null_test.json` | R7⁗-b：`s` 分辨極限之 null test（判巧合，p=0.0784）；4/4 PASS 兩跑 byte-identical |
| `scripts/oneoff/light_sector_nogo.py` | `data/32_light_sector_nogo.json` | R7⁵-a 收口 ＋ `e` 之結構 no-go（11.151336 %）；5/5 PASS 兩跑 byte-identical |
| `scripts/oneoff/light_multislot_exact.py` | `data/33_light_multislot_exact.json` | R7⁵-b：輕區多槽精度 ＋ 近底譜二次結構；5/5 PASS 兩跑 byte-identical |
| `scripts/oneoff/tau_min_slots_deficit.py` | `data/34_tau_min_slots_exact.json` | R7⁗-a 收口：虧量法證 τ@1e−6 = 16 槽 tight ＋ 鏡像恆等式；4/4 PASS 兩跑 byte-identical |
| `scripts/oneoff/zero_residual_nogo.py` | `data/35_zero_residual_nogo.json` | R7⁷-a：零殘差 no-go（`M∩ℚ = ℤ`，9 粒子 t 全非整數）；6/6 PASS 兩跑 byte-identical |
| `scripts/oneoff/kernel_galois_structure.py` | `data/36_kernel_galois_structure.json` | R7⁸-a／b：核非 Galois 生成（7 < 25）＋ 44 模之 7 軌道分層（Σ跡 = 90）；12/12 PASS 兩跑 byte-identical |
| `scripts/oneoff/kernel_explicit_basis.py` | `data/37_kernel_explicit_basis.json` | R7⁹-a：核之顯式基 = `{y^kΦ}`，值/槽數呈 2 之冪次；7/7 PASS 兩跑 byte-identical |
| `scripts/oneoff/kernel_basis_closed_form.py` | `data/38_kernel_basis_closed_form.json` | R7¹⁰-a／b：`Σc = 2^{k−1} + v_k/2` 閉式 ＋ k=24 邊界機制；5/5 PASS 兩跑 byte-identical |
| `scripts/oneoff/f0_f1_crosscheck.py` | `data/39_f0_f1_crosscheck.json` | F0／F1 交叉核：no-go 限整數重數、F1 退化 ⟹ 三節相容；4/4 PASS 兩跑 byte-identical |
| `scripts/oneoff/lambda_max_dual.py` | `data/40_lambda_max_dual.json` | 對偶形 `λ_max(k) = γ₄₄ + Σ_{j<k}γ_{44−j}`（k=1…44 全等，`λ_max(44)=90=Σγ`）；3/3 PASS 兩跑 byte-identical |
| `scripts/oneoff/scale_grid_zero_residual.py` | `data/41_scale_grid_zero_residual.json` | 標度×格式：零殘差 `M₀` 網格密度律 `M₀²/m`、`m* = 4981.652499 MeV`、b／t 窗內可達、多目標 no-go；5/5 PASS 兩跑 byte-identical |
| `scripts/oneoff/m0_window_vs_external.py` | `data/42_m0_window_vs_external.json` | R7¹²-a：δ 傳導至 H₀、約束階層、單位恆等式 γ₄−γ₈+γ₁₂−γ₁₆+γ₂₀=1、p 值、t 之 1551 槽構造；6/6 PASS 兩跑 byte-identical |
| `scripts/oneoff/integer_min_support.py` | `data/43_integer_min_support.json` | R7¹²-d：整數最小支撐（MITM）＋ γ₂₂=2／γ₄₄=4 單模整數；7/7 PASS 兩跑 byte-identical |
| `scripts/oneoff/odd_integer_lower_bound.py` | `data/44_odd_integer_lower_bound.json` | R7¹³-a：支撐 ≤4 ⟹ 值 ∈ 2ℤ（窮盡 2.28M 組合）；4/4 PASS 兩跑 byte-identical |
| `scripts/oneoff/integer_support_le6.py` | `data/45_integer_support_le6.json` | R7¹⁴-a：支撐 ≤6 之整數集（奇數恰自 5 起）；4/4 PASS 兩跑 byte-identical |
| `scripts/oneoff/mstar_structural_adjudication.py` | `data/46_mstar_structural_adjudication.json` | R7¹²-b：`m*` 非結構常數（`t* = 1/窗寬`，候選皆差 >0.1 %；`CAP/4.4` 剔除）；4/4 PASS 兩跑 byte-identical |
| `scripts/oneoff/parity_theorem.py` | `data/47_parity_theorem.json` | R7¹⁵-a：σ 律 σ(u_a)=(−1)^a u_a ＋ 奇索引鏡像抵消 ＋ 偶索引引理 ⟹ 支撐 ≤4 值 ∈ 2ℤ；7/7 PASS 兩跑 byte-identical |
| `scripts/oneoff/even_index_lemma.py` | `data/48_even_index_lemma.json` | R7¹⁶-a：偶索引支撐 ≤4 之有理和 ∈ {−2,0,2}（Fraction 精確）；4/4 PASS 兩跑 byte-identical |
| `scripts/oneoff/even_support_law.py` | `data/49_even_support_law.json` | R7¹³-b：偶 n 支撐律（構造性上界 6…88 ＋ 最小性 n≤20）；2/2 PASS 兩跑 byte-identical |
| `scripts/oneoff/rationality_criterion.py` | `data/50_rationality_criterion.json` | R7¹⁴-b：有理性判準 `N ∧ S`（σ-不變必要非充分）；3/3 PASS 兩跑 byte-identical |
| `scripts/oneoff/kstar_c_input_attribution.py` | `data/51_kstar_c_recheck.json` | 回執核（M19）：k*(c) 差一歸因於 m_c 版本（1270 vs 1273）；4/4 PASS 兩跑 byte-identical |
| `scripts/oneoff/kstar_input_sensitivity.py` | `data/52_kstar_input_sensitivity.json` | R7¹⁸-a／R7¹⁹-a：k* 輸入敏感度全表 ＋ 全 k 精確性與封頂值（39 行）；11/11 PASS 兩跑 byte-identical |
| `scripts/oneoff/floor_k_structure.py` | `data/53_floor_k_structure.json` | R7²⁰-a：floor_k 無閉式（三候選 13/30）＋ 界 Δ ≤ 6；4/4 PASS 兩跑 byte-identical |
| `scripts/oneoff/density_heuristic.py` | `data/54_density_heuristic.json` | R7²¹-a：均勻密度啟發式判否（argmin 0/30、比值跨 13 量級）；4/4 PASS |
| `scripts/oneoff/integer_collisions.py` | `data/55_integer_collisions.json` | R7²¹-a 機制：整數碰撞 4／46／168／1008（累計 1226 ＝ docs/44）；5/5 PASS |
| `scripts/oneoff/separation_bound.py` | `data/56_separation_bound.json` | R7²²-a：和集間隔界 (8k)^{−19}（ill-posed 判否）；3/3 PASS 兩跑 byte-identical |
| `scripts/oneoff/trace_selection_rule.py` | `data/57_trace_selection_rule.json` | R7²³-a：跡同餘律 4a+b≡0 (mod 5) ＋ 值之閉式 q=2A+(9a+11b)/5+4c₄₄；5/5 PASS 兩跑 byte-identical |
| `scripts/oneoff/value_formula_all_supports.py` | `data/58_value_formula_all_supports.json` | R7²⁴-a：值閉式與支撐無關（2,646 零插入例）；3/3 PASS |
| `scripts/oneoff/even_minimality_22.py` | `data/59_even_minimality_22.json` | R7¹⁷-a：n = 22 最小支撐 = 10（MITM ≤10）；2/2 PASS |
| `scripts/oneoff/even_minimality_proof.py` | `data/60_even_minimality_proof.json` | R7¹⁷-a：偶 n 最小支撐 n/2−1 之極值論證（k ≥ n/2−1）；3/3 PASS 兩跑 byte-identical |
| （裁決，無新支） | — | docs/54：入向第五批 —— n=0 三方定論、ΔH₀ 傳導撤回、R7¹²-a 判結 |
| `scripts/oneoff/inbound_round5_verify.py` | `data/61_inbound_round5_quotes.json` | 入向第五批：對方所報數值之獨立重算（容量 1269.64926356、缺口 0.00027617043／2.6322e−3、M₀ 七位差 1.7519e−8）；6/6 PASS |
| `scripts/oneoff/canonical_witness_audit.py` | `data/62_canonical_witness_audit.json` | R3 正規形覆核：真 lex 最小見證（μ 相符；s／τ／c 不符 ⟹ lex 未實現）＋ 18 點 M₀／m 擾動（k* 6/18 變、見證 13/18 變）；4/5 PASS（1 項假設被否證）|
| `scripts/oneoff/canonical_prefix_record.py` | `data/63_canonical_prefix_record.json` | docs/03 修正前見證／dev 之可追溯存檔（備份 sha256）；1/1 PASS |
| `scripts/oneoff/canonical_order_dissolve.py` | `data/64_canonical_order_dissolve.json` | R3-c 判死：deg-first 退化為最大可行 k（11／32／37）＋ 支撐代價 1.947–3.667 倍；6/6 PASS 兩跑 byte-identical |
| `scripts/oneoff/supersession_ledger.py` | `data/65_supersession_ledger.json` | 全域撤回／判死台賬：掃 56 份 docs、11 項、59 處命中；drift = 0（1 附註 ＋ 8 歷史快照）|
| `scripts/oneoff/multiplicity_audit.py` | `data/66_multiplicity_audit.json` | R1／R2 覆核：docs/02 全項重算（ρ_bin／ρ_1p／覆蓋率／MC 3 seed／λ_max）零差異；揪出 `spectrum(N)` 半角錯；14/14 PASS 兩跑 identical |
| `scripts/oneoff/spectrum_family_sweep.py` | `data/67_spectrum_family_sweep.json` | γ 族全掃：66 檔、51 個 γ 式、偏離 0（半角錯無第二例）；13 個族腳本缺正典點閘（資訊項）|
| `scripts/oneoff/r7_index_build.py` | `data/68_r7_index.json` | R7 系機讀索引：docs/12 44 行／41 碼；偵測同碼狀態衝突 3 → 修正後 0 |
| `scripts/oneoff/f1_structural_content.py` | `data/69_f1_structural_content.json` | R7¹¹-a：F1 結構含量 `log₂(90/γ_j)`（上限 14.1083 bits）；最小支撐恆 k=1、S=∅；6/6 PASS 兩跑 identical |
| `scripts/oneoff/orbit_compression.py` | `data/70_orbit_compression.json` | R7⁹-b 判死：7 軌道壓縮 2.65× 但有損（96.8 % 向量多值）；4/4 PASS 兩跑 identical |
