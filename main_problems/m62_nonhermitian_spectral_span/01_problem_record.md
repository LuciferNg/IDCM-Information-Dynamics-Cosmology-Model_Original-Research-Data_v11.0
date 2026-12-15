# M62 — 非厄米／開放譜能否承載 `M_Pl/M₀` 之零參數標度？

> v11.0 ｜ 開檔 2026-12-15 ｜ 狀態：**registered（只開不推，等新 session 接）**
> 上游：M59（`m59_discrete_rg_mera_scale_flow`）R9 殘留 **EL2**
> 下游：若判死 ⟹ handoff M30（`m30_m0_scale_live_routes`）；若判生 ⟹ 新載體入 M30 缺口清單

---

## §一 一句話

```text
M59 十輪把【厄米】譜類全部封死（Δ^m／Hodge／Dirac／f(Δ)／defect／gap 族），
唯一未觸及之譜類 = 非厄米（non-Hermitian）／開放系統譜。
問：非厄米譜能否在不引入連續參數之前提下，給出 T = M_Pl/M₀ = 4.375806772681111e20（20.641058 dex）之標度比？
```

## §二 為何 EL2 係真正未封之門（不是湊數）

```text
(1) 非厄米譜係唯一「譜半徑」與「算子模」可以相差指數級嘅結構：
    非正規性（non-normality）令 ‖e^{Lt}‖ 可 ~ e^{cN}，而 sup|λ| 只 O(1)。
    ⟹ 理論上係唯一「唔靠連續參數都能造出巨大比值」嘅機制候選。
(2) 但呢個巨大比值係【範數／動力學量】，唔係【譜比／態數】。
    標度是否可由範數量承載，本身就係一個必須先判嘅概念問題（K2／Q4）。
(3) M59 之所有 no-go 都建立在「γ_max/γ_min 為厄米譜之極值比」之上；
    非厄米下 γ_min 可為 0（零模）、可為複數、且特徵向量非正交 ⟹ 舊論證不自動遷移。
```

## §三 輸入（只讀，全部已落庫）

```text
T           = 4.375806772681111e20（20.641058136129 dex）｜M59 R1 docs/02
N_need      = 6.571718328e10 站（±5e−4 窗）｜M59 R1／R5
厄米上界    span(88) = 784.9646644（2.895 dex）｜M59 R1
            最高可達（填面 Δ₁）= 17,269.2226 = 22·span（22 = N/4 = W）｜M59 R10
判定框架    R3 之 E7（被迫唯一性）＋ K4（禁 fit 凑 10–18 dex）｜M59 docs/07
缺口清單    M30 docs/06（ZK1 已死；M0 = defect anchor）｜M30
```

## §四 範圍（Q1–Q5）

```text
Q1 定義凍結：非厄米譜之「reach」有三種自然推廣，須先判何者具容量意義：
   (a) 譜半徑比  sup|λ_i| / inf|λ_i|
   (b) 實部範圍  (max Re λ − min Re λ)
   (c) 奇異值比  σ_max / σ_min（≡ 條件數／非正規性度量）
Q2 零參數非厄米族是否存在？（PT-對稱鏈、Hatano–Nelson 固定非對稱 g、skin effect、開放邊界）
Q3 若需 g 或 t，該量係結構值抑或自由參數？（對照 R3 E7）
Q4 【概念閘】範數放大（Kreiss constant／‖e^{Lt}‖）可否作標度載體？
   —— 它依賴 t（連續）且屬算子模而非態數計數；必須給出明確 no-go 或明確建構
Q5 若 Q2 有命中，是否落 T 之 0.1% 窗（tol 1e−3，沿用 R1）？
```

## §五 判準（K1–K7）

```text
K1 Q1 之三種 reach 必須【先寫死定義】再算，禁中途換定義救結果
K2 禁把 t 依賴量當作零參數結構量（時間係連續參數；違此即 dof ≥ 1）
K3 精確算術或明示精度：mpmath dps ≥ 50；複數譜排序須用 |λ| 並明示 tol
K4 禁 fit：任何「調 g／調 t 命中 T」一律判死（同 M59 K4）
K5 若判死 ⟹ 須寫明「非厄米路線亦死」並 register handoff → M30
K6 【層次分離】必須把「譜（代數）」與「範數（分析）」當兩個不同對象分別判，不得混用
K7 盲測：若提出新族，先凍結族與候選集再掃；λ（look-elsewhere）須計
```

## §六 禁區（Z1–Z7）

```text
Z1 禁 φ-power 或任何連續標度錨（M8 已封）
Z2 禁重開 M9（φ 冪）／M34（A₅ 破缺）／M42（4D diffeo）／M54（forcer）／M55（tick 率層）
Z3 禁跨版本推送（v11 ↛ v10）
Z4 禁以「量子重力一般會給階層」等外部理由代替本框架推導
Z5 禁改 M59／M30 檔案；跨 O 只可 register handoff／note
Z6 禁在未證前把 non-normal 放大與標度混為一談（見 K2／K6）
Z7 禁以隨機矩陣（Ginibre 等）之統計結論冒充結構結果；只准確定性族
```

## §七 交付（DO-1–DO-5）

```text
DO-1 定義凍結文檔（Q1 三種 reach 之關係與選定）
DO-2 Hatano–Nelson 精確譜（週期／開放邊界）× 譜半徑比
DO-3 非正規性指標（Kreiss／numerical abscissa／條件數）之 N 標度
DO-4 零參數族掃描（g 由已註冊結構數固定；候選集凍結）
DO-5 判詞 ＋ register（handoff M30 或新載體入帳）
```

## §八 參考集（路徑皆已存在）

```text
M59：docs/02_r1_results.md（容量界）｜docs/07_r3_prereg.md（E7／K4）｜docs/12_r5_results.md（16 律）
     docs/14_r6_results.md（支配）｜docs/16_r7_results.md（A_m 閉式）｜docs/18_r8_results.md（defect 上界）
     docs/20_r9_results.md（三分法）｜docs/22_r10_results.md（22 = N/4）
M30：docs/06_cross_record_absorption.md（ZK1 已死；缺陷清單）
M8 ：01_problem_record.md（連續錨禁區）
```

---

## §九 ✅ 推導結果（2026-12-16 收案；verdict = falsified）

> 六支腳本 **71 檢查 0 FAIL**（`02b` 21／`03` 8／`04` 11／`05` 10／`06` 審計 21；`02` 首跑 12/17 保留，
> 5 FAIL 全屬判據層 → `docs/01 §9`）。另加 `09` 文檔-數據一致 **32/32** ⟹ 全記錄 **103 檢查 0 FAIL**。
> 凍結與勘誤：`docs/01_prereg.md`（§8 前置 C1–C6、§9 後置 D6–D14）。

```text
Q1 定義凍結  ✅ 完成。(a) 譜模比為主判；(b) 定義層死（R_Re ≤ 2）；(c) 歸範數層另判。       → docs/02 §1
Q2 零參數族  🔴 否。四族（HN-PBC／HN-OBC／PT／非互易 SSH）× 15 結構 g × 16 站數 = 240 組合，
             sup R_λ = 5,157.2564（3.7124 dex），缺口 16.9286 dex，0 命中（λ = 0.0562）；
             且 sup 比 M59 厄米上界 17,269.2226（4.2374 dex）【低 0.5250 dex】。      → docs/03 §4、docs/05
Q3 需 g 或 t  🔴 是。範數層反解 N=88 需 g* = 0.489440284890 ∉ 𝒢（最近 1/2 偏 237%）⟹ K4 死。
Q4 範數放大  🔴 概念 no-go。σ(S H S⁻¹)=σ(H) 但 R_σ／κ(V)／K(H) 皆變（Δ譜 1.11e−14 vs R_σ 5.27e+09）；
             且 Kreiss 含連續 Re z 之 sup ⟹ dof ≥ 1 ⟹ 不可作標度載體。            → docs/04 §5
Q5 0.1% 窗   n/a（Q2 無候選）。
```

**新定理（可引）**

```text
定理 A  R_Re ≤ 2（(b) 可達上限 0.301 dex）—— 120 實例 max = 2.000000000000
定理 B  HN-PBC：R = max_k|E(θ_k)|/min_k|E(θ_k)|，4|N ⟺ R = 1/g，**與 N 無關**（worst rel 4.25e−14）
定理 C  HN-OBC：S=diag(t_R^n) ⟹ S H S⁻¹ = T（純鄰接，4.4e−16）⟹ 譜 2cos(kπ/(N+1))、與 g 無關；
        R ≈ 2(N+1)/π（N=8100 → 5157.256420）；N 奇 ⟹ 精確零模（受保護）⟹ R 未定義
定理 D  相似不變性 no-go：譜不變、範數層變；κ(S) = e^{γ(N−1)}；R_σ 可達 1.036e+32（超 T 11.4 dex）
定理 E  R_PBC(g = sin²(π/88)) = csc²(π/88) = span(88) **精確**（環相位零增益）
定理 F  sup R_λ(F1–F4) = 5157.2564 < 厄米上界 17,269.2226
```

**收案**：register `close --verdict falsified`；handoff → **M30**（殘留 `R62-a` 內積唯一性／`R62-b` K2↔M55／
`R62-c` 多體態數範疇）。總述：**十輪（M59）＋本輪（M62）⟹ 標度缺口 = 1 外部量測（M₀ = defect anchor）**。

