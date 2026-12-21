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
<!-- DOCS:END -->
- ★**階段收口（2026-12-21）**：格式層代數六件互證已完備（鏡像／對偶 λ_max／`M∩ℚ = ℤ`／核＝維度必然／7 軌道／槽數閉式）；R3–R7 系列殘留全閉，餘者可選。詳 `docs/34`。
