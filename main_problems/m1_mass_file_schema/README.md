# M1 — 質量檔案 schema：帳本編碼（ledger encoding）與判別力

<!-- registry
pid:     M1
title:   質量檔案 schema：帳本編碼（ledger encoding）與判別力（Reality-Architecture; 由 v10 O251 遷移）
state:   partial
verdict: partial
flags:   migrated-from-O251; route-ledger-encoding; format-layer-only; no-flavour-map; first-round-done; r6-nogo; audit-l1l2l3
owner:   M1
created: 2026-10-14
updated: 2026-11-22
prereq:  M2 + M4 + M5 + M6 + M8 + M9 + M10 + M11; O211/O212/O204/O237/O239/O140/O216/O144/O120/O209; O115
source:  調律者2026-10-14 O251→v11 M1；2026-10-28 整合 M2–M11 後重寫起手三件套；同日首輪；2026-11-22 L1/L2/L3/audit 建鏈
-->

## 狀態: 🟡 partial — 三層驗證＋audit 建鏈＋殘留 OA1–OA4 全閉（2026-11-22）

**一句話**：質量檔 = **三件**（`γ_n` 譜表 × `M₀` 單位 × `σ ∈ [0,1]^44`）＋ **兩空層**（topology、labels）；格式層判準全交（正規形／多重性 `ρ(m;k,ε)`／判別力閘）；**跨量子分配律不可識別**（no-go）。

## 關鍵數（正典：`docs/10_canonical_values.md`，機器生成，禁手改）

- `γ_n = 4sin²(nπ/88)`、`Σγ = 90`（EXACT）、`γ_{44−n} = 4 − γ_n`、`CAP = 784.964664442391190282152`；`λ_max(2/4/8) = 7.994904229220507082724612 / 15.92884084492469158645023 / 31.29634821199675781112643`
- 判別力梯度：μ `ρ(k≤2)=1`（1σ 穩 P=1.000）→ s 7（**條件性** P=0.741）→ τ 513 → c 4285；`coverage(k≤4)=17.0396 %`、`k≤8 = 34.2289 %`（uniform）
- 支撐閘（`ε=1e−3`）：身份宣稱需 `coverage ≤ 0.1` 且 `ρ=1` ⟹ uniform `k ≤ 2`；log-uniform `k = 1`
- ★ε 槓桿（R5）：`ε=1e−6` 時 0.1-閘推至 `k ≤ 4`（2.1316 %）；但 `k=8` 仍 28.72 % ⟹ 申報須標 `(k, 測度, ε)`
- ★支撐收緊（R6 §E）：`n_q ≥ ⌈t/λ_max(8)⌉`，`λ_max(8) = 31.296348212` ⟹ c 2、τ 3、b 5、t 198 ⟹ **閘內 c／τ 無單量子**
- ★R7 容量窗（`docs/20`）：`n_q ∈ [⌈t/λ_max(k)⌉, ⌊90/S_k⌋]`；`t` 之齊一支撐上限 **5**、`n_q ∈ [312,323]`
- 守恆域（M2 定）：`Σσγ ≤ 90` ⟹ 池級 `≤ 90M₀ = 2.5111 GeV`；粒子級 `≤ 4M₀`

## 檔案（索引由 `scripts/10_doc_index.py` 機器維持）

水位：L1 15/15｜L2 10/10｜L3 57/57｜audit 12/12（機器生成，權威 = `01_problem_record.md §十五`）

鏈：`scripts/00`–`14` ＋ L1／L2／L3／audit（`scripts/run_chain.sh`）｜原始量正典 `data/inputs.json`｜四件套 4 檔｜腳本清冊 `docs/14_scripts_manifest.md`｜開放清單 `docs/12_open_problems_inventory.md`｜入向 R3 裁定 `docs/15_inbound_r3_adjudication.md`

## 界面契約（對下游）

1. 引用 `17.040 %` 必標測度（uniform；log-uniform 池內 35.155 %、M4 慣例 24.877 %）
2. 「質量 = mode 集」claim 必須報 `(dev, 池/族, coverage(k,ε), 測度)` 四件；`n_q` 只作容量下限
3. 引用 M4 機制用 **K1／K2**（舊稱僅限引述原文）

## 禁區
`φ²` 域外（`ℚ(√5) ⊄ ℚ(ζ₈₈)`）｜γ₁ 整數倍命中無資訊｜單模支撐零實例｜跨量子分配不可反解｜廣義守恆式 `m/M₀ + Σ_q E_sync^(q) = 90·n_q` 只可作簿記（0 bit）

## 未閉（觸發器）
R6 重開條件：① ~~M11 通道算子~~ **已封閉（M11 裁決「無」）**；② M5 多體合成律給份額規則；③ `n_q` 獨立量度（lattice isovector scalar 矩陣元）。

<!-- DOCS:BEGIN -->
| 文檔 | 標題 |
|:--|:--|
| `docs/01_layer_reduction.md` | M1 docs/01 — R1 層約化：五層擾動測試 |
| `docs/02_multiplicity.md` | M1 docs/02 — R2 多重性：判別力梯度與完備性 |
| `docs/03_canonical_form.md` | M1 docs/03 — R3 正規形與等價類：顯式編碼與簡併度 |
| `docs/04_three_chain_presets.md` | M1 docs/04 — R4 三鏈對照：一個骨架，三個退化 preset |
| `docs/05_prereg_results.md` | M1 docs/05 — 預註冊對帳（Q1–Q5）與首輪結論 |
| `docs/06_multiquantum.md` | M1 docs/06 — R6 跨量子組合律：不可識別（no-go） |
| `docs/07_incoming_handoff_audit.md` | M1 docs/07 — 入站 handoff 審計與裁定（2026-10-29） |
| `docs/08_downstream_impact.md` | M1 docs/08 — 下游影響重推（propagation audit） |
| `docs/09_handoff_adjudication_r2.md` | M1 docs/09 — 入站 handoff 裁定（第二輪，2026-11-22） |
| `docs/10_canonical_values.md` | M1 docs/10 — 正典數值表（機器生成） |
| `docs/11_audit_verify_report.md` | M1 docs/11 — audit-verify 報告（本輪：腳本鏈／文檔／斷鏈／四件套） |
| `docs/12_open_problems_inventory.md` | M1 docs/12 — 開放問題清單（OA／OB／OC 三類，權威單一表） |
| `docs/13_residual_push.md` | M1 docs/13 — 殘留攻堅：OA1–OA4 全數處置（2026-11-22） |
| `docs/14_scripts_manifest.md` | M1 docs/14 — 腳本清冊（scripts manifest） |
| `docs/15_inbound_r3_adjudication.md` | M1 docs/15 — 入向第 3 輪（R3）裁定：M11／M13／M15／M19／M6／M2（2026-12-01） |
| `docs/16_closeout_r3_audit.md` | M1 docs/16 — 本輪（八步收尾 R3）審計報告 |
| `docs/17_residual_push_r4.md` | M1 docs/17 — 殘留攻堅第二輪（R4）：重粒子退化度、`M₀` 依賴、ε 依賴 |
| `docs/18_coverage_tail_r5.md` | M1 docs/18 — 殘留第三輪（R5）：coverage 曲線尾段（k = 9 精確、k ≥ 10 不可行） |
| `docs/19_nq_capacity_r6.md` | M1 docs/19 — R6 追攻：閘之 ε 有效帶 ＋ `n_q` 容量下限 |
| `docs/20_nq_window_and_class_feasibility.md` | 20 — 容量窗與支撐類可用性（R7） |
| `docs/21_r7_scope_correction.md` | 21 — R7 範圍更正：per-file cap vs 共享池（R7-d 攻堅） |
| `docs/22_r7d_explicit_decomposition.md` | 22 — R7′-d 閉：顯式檔案分解（存在性構造，ε = 1e−6） |
| `docs/23_kstar_existence_and_degeneracy.md` | 23 — R7″-a／b 閉：最小支撐 `k*` 之 F0 解存在性（並復算 R3 簡併度階梯） |
| `docs/24_kstar_curve_and_total_support.md` | 24 — R7‴：`k*(ε)` 曲線與多檔最小總支撐 |
| `docs/25_min_slots_and_resolution_null_test.md` | 25 — R7⁗：最小總支撐之精確化（部分閉）＋ `s` 分辨極限之 null test（閉：巧合） |
| `docs/26_light_sector_nogo_and_r75.md` | 26 — R7⁵-a 閉（`s` 觸底不再下降）＋ **輕區結構 no-go：`e` 之純 γ 精度下限 11.15 %** |
| `docs/27_light_multislot_and_quadratic_spectrum.md` | 27 — R7⁵-b 閉：輕區（`u`、`d`）純 γ 多槽精度 ＋ **近底譜之二次結構** |
| `docs/28_tau_min_slots_and_mirror_identity.md` | 28 — R7⁗-a 閉：`τ` 於 ε = 1e−6 之最少槽數 = 16（虧量法 ＋ 譜之鏡像恆等式） |
| `docs/29_zero_residual_nogo.md` | 29 — R7⁷-a 閉：零殘差不可能 —— 「精確可表示之有理值 = 整數」 |
| `docs/30_kernel_galois_orbits.md` | 30 — R7⁸：核之 Galois 來源（判：**否**，核係維度必然）＋ 44 模之 Galois 軌道分層表 |
| `docs/31_kernel_explicit_basis.md` | 31 — R7⁹-a 閉：核之顯式基 = `Φ` 之平移，值與槽數皆 2 之冪次 |
| `docs/32_kernel_basis_closed_form.md` | 32 — R7¹⁰-a／b 閉：核基之精確閉式 `Σc = 2^{k−1} + v_k/2` |
| `docs/33_f0_f1_crosscheck.md` | 33 — 交叉核：F0 精度下限 vs F1 退化編碼（`docs/03 §2` × `docs/27` × `docs/29`） |
| `docs/34_m1_phase_closeout.md` | 34 — M1 階段收口報告（2026-12-21） |
| `docs/35_eight_step_closeout.md` | 35 — 八步收尾記錄（2026-12-21，M1） |
| `docs/36_scale_grid_zero_residual.md` | 36 — 標度層 × 格式層：零殘差之 `M₀` 網格 vs 安全窗（原假設被推翻） |
| `docs/37_unit_identity_and_external_compat.md` | 37 — R7¹²-a 閉：窗內零殘差 `M₀` 之外部相容性 ＋ **單位恆等式 `γ₄ − γ₈ + γ₁₂ − γ₁₆ + γ₂₀ = 1`** |
| `docs/38_integer_min_support.md` | 38 — R7¹²-d 閉：整數值之最小支撐 ＋ **`γ₂₂ = 2`、`γ₄₄ = 4` 係單模整數** |
| `docs/39_odd_integer_lower_bound.md` | 39 — R7¹³-a 閉：支撐 ≤ 4 ⟹ 值 ∈ 2ℤ（窮盡證明）⟹ 奇整數需 5 模 |
| `docs/40_support_le6_and_mstar_adjudication.md` | 40 — R7¹⁴-a／R7¹²-b 閉：支撐 ≤6 之整數集（奇數恰自 5 起）＋ `m*` 非結構常數 |
| `docs/41_parity_theorem.md` | 41 — R7¹⁵-a 閉：支撐 ≤4 ⟹ 值 ∈ 2ℤ 之**代數證明**（σ 律 ＋ 兩條引理） |
| `docs/42_even_index_lemma.md` | 42 — R7¹⁶-a 閉：偶索引支撐 ≤4 ⟹ `U ∈ {−2,0,2}`（精確有理算術） |
| `docs/43_even_support_law.md` | 43 — R7¹³-b 閉：偶 `n` 之支撐律 `= n/2 − 1`（構造性上界 ＋ `n ≤ 20` 最小性） |
| `docs/44_rationality_criterion.md` | 44 — R7¹⁴-b 判：二分法**不可**升為定理，改立精確判準 `N ∧ S` |
| `docs/45_inbound_round4_m19_m5_m8_m30.md` | 45 — 回執處理（2026-12-21 第四批）：M19／M5／M8／M30 |
| `docs/46_kstar_input_sensitivity.md` | 46 — R7¹⁸-a 閉：`k*` 之輸入敏感度全表（m 版本 × M₀ 版本 × ε） |
| `docs/47_full_k_exactness_and_floors.md` | 47 — R7¹⁹-a 閉：取消搜尋窗 ⟹ `best(k)` 對 **k = 1…44 全部**精確（附精度封頂值） |
| `docs/48_floor_k_structure.md` | 48 — R7²⁰-a 判：`floor_k` **無閉式**，但得可用界 `Δ ≤ 6` |
| `docs/49_density_heuristic_refuted.md` | 49 — R7²¹-a 判否：均勻密度啟發式失效（0/30），實為「整數尖峰 ＋ 無理雲」混合分佈 |
| `docs/50_separation_bound.md` | 50 — R7²²-a：原命題 ill-posed（判否）＋ 立可證之**間隔界** `(8k)^{−19}` |
| `docs/51_trace_selection_rule.md` | 51 — R7²³-a 閉：**跡同餘選擇律** ＋ **值之閉式** `q = 2A + (9a + 11b)/5 + 4c₄₄` |
| `docs/52_residuals_closed.md` | 52 — 殘留收尾：R7²⁴-a 閉（閉式與支撐無關）＋ R7¹⁷-a 部分收（`n = 22` 已證） |
| `docs/53_even_minimality_proof.md` | 53 — R7¹⁷-a **全閉**：偶 `n` 之最小支撐 `= n/2 − 1`（極值論證，非更大 MITM） |
| `docs/54_inbound_round5_n0_consensus.md` | 54 — 入向第五批（2026-12-21 夜）：`n(M₀)` 三方定論 ＝ 0 ⟹ `ΔH₀` 傳導恆等零 |
| `docs/55_canonical_form_audit.md` | 55 — R3 正規形側覆核（B）：`lex` 步驟未實現（根因已修）＋ 見證與簡併度之不穩定 |
| `docs/56_canonical_order_adjudication.md` | 56 — R3-c 判死：`deg`-first 全序退化為「取最大可行支撐」 |
| `docs/57_supersession_ledger.md` | 57 — 全域撤回／判死台賬（收尾審計）：`drift = 0` |
| `docs/58_multiplicity_and_layer_audit.md` | 58 — 多重性／層約化側覆核（docs/01、docs/02）：14/14 PASS，但揪出一個**半角錯** |
| `docs/59_spectrum_family_sweep.md` | 59 — γ 族全掃：M1 全部 51 個 γ 式，**零偏離**（半角錯無第二例） |
| `docs/60_public_index_r7.md` | 60 — M1 對外索引：R7 系速查 ＋ 引用紀律 ＋ 庫內漂移修正 |
| `docs/61_f1_structural_content.md` | 61 — R7¹¹-a 閉：F1 之結構含量 = `log₂(Σγ/γ_j)`，**與質量反向** |
| `docs/62_residual_closeout_final.md` | 62 — 餘下殘留收口：R7⁹-b 判死、R1-e 加閘（13 → 9）、R7¹²-c 判結 |
<!-- DOCS:END -->
- ★**階段收口（2026-12-21）**：格式層代數六件互證已完備（鏡像／對偶 λ_max／`M∩ℚ = ℤ`／核＝維度必然／7 軌道／槽數閉式）；R3–R7 系列殘留全閉，餘者可選。詳 `docs/34`。
