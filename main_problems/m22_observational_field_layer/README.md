# M22 — 觀測場層（observational field layer）

## 狀態

🟡 **部分閉合（partial）**｜2026-11-20 第一輪 ＋ R6–R16 ＋ 2026-11-30 收尾｜ledger 297 ／ audit 見 data/06_audit.json（本輪 139；全 0 FAIL）
📎 `T1 ✅`｜`T2 🟡→✅形式`｜`T3 🟡`｜`T4 🔴`
📎 輸入門：`CQ2 ✅形式`｜`CQ3 🟡（算子有、簽名空）`｜`CQ4 🔴（絕對值須外部歸一）`

## 一句話

投影算子造得出而且唯一（**A₅ 等型投影**）—— 可算內容 = **支援集 ＋ 逐 ℓ 形狀**；振幅三路（模→格指派／單 ℓ 方向／外部歸一）皆無結構值，最大代價係「手性結構真、觀測簽名空」。

## 為何要開

v11 七層全部止於「結構常數」；M17 `§3` 三項輸入門（CQ2／CQ3／CQ4）全部落空 ⟹ 缺一條「結構 → 天空場」投影。
`v10 P4 docs/73 §4.1` 亦早已點名：突破 60 dof 硬牆唯一路 = 由 IDCM 供出**全域場 `L(n̂)`**，而「P4 側無可推項」。

## 結果摘要

| 項 | 結論 | 出處 |
|:--|:--|:--|
| `P` | 存在、唯一、零參數（除 3 框架 dof ＋ 振幅側 dof）| `docs/02 §三` |
| 支援集 `𝒟` | `{0,6,10,12,15,16,18,20,21,22,24,25,26,27,28,30,…}`；缺 `1–5,7–9,11,13,14,17,19,23,29` | `docs/02 §四` |
| IR 端 | `ℓ = 1..5` 功率**恰零**（`f ≡ 0`）；門檻 `f < 0.1143`（5σ）／`< 0.21659`（Bonf）| `docs/03 §二` |
| 宇稱 | 奇度不變存在（`ℓ_odd^min = 15`）；但 `R^27` 帶 `[0.40, 102]` ⟹ 無預言 | `docs/04 §二` |
| 手性 | A₅ = I（400 反射 0 normaliser）；**觀測簽名空 —— 無條件**（反極點恆等式 ⟹ 鏡像場 = 反極點場∘旋轉）| `scripts/05`／`09` |
| Ω 落格 | **NA4**：3:16:41 **不可** A₅-等變落 60 格（3 與 41 皆非共軛類之並）| `scripts/08` |
| 16／44 | BR1′：`{g:g²=e}=16`、補 `=44` 皆 A₅-穩定 ⟹ 分割典範；但對級 21+1+1 ≠ 22 ⟹ 仍無映射 | `scripts/08` |
| ΛCDM 基準 | 「ℓ≤5 歸零」缺損 = 40.18%（Nside16）；真權重 `f_crit` = 0.23160／0.11948 | `scripts/10` |
| **B1** | MR0 終局：形式唯一（{3,3′}、度量至 dof=1、自由軌道 generic）；**存在不可由 𝒯 導出**（`|Aut 𝒯| = 352`、`5 ∤ 352`）⟹ 列 bridge axiom，全部結果 conditional on B1 | `docs/06`／`scripts/11` |
| **B2** | MR1 終局：四路全封（標號／方向／外部錨／**等變性**）；等變性**約束維數 = 0** ⟹ 振幅 13 全自由 ⟹ 振幅指派 = 第二條 bridge axiom B2 | `docs/07`／`scripts/12` |
| **κ₃（R9）** | 新預言層：**免框架、免振幅**（3j 純量 ＋ 尺度不變）；奇 ℓ `I₃ ≡ 0`（定理）；偶 ℓ 9 個之中 **7 個模型值屬 GRF 極端**（2.7σ–7.8σ）| `docs/08`／`scripts/13` |
| `σ²_16` | 絕對值 🔴（外部歸一）；`σ²_16/σ²_total ∈ [0.83, 0.91]` 🟡 | `docs/03 §四` |
| 60 dof 牆 | 場模型約束 768–779 ≫ 60 ⟹ 牆係**節點表徵**上限，非 `𝒯` 信息上限 | `docs/02 §七` |

## 檔案

| 檔 | 內容 |
|:--|:--|
| `01_problem_record.md` | 章程（§〇–§九 原文）＋ §十 執行結果附註 |
| `SESSION_START.md` | 接手起點、重現閘、紀律、§七 交付記錄 |
| `final_result.md` | 判詞、關鍵式、審計、殘項 3、禁區 5 |
| `docs/01_preregistration.md` | **判準凍結**（投影語法、四統計量定義、Q/T 門檻、剛性）|
| `docs/02_projection_operator.md` | 定理 1–4：存在唯一／支援／形狀／振幅三 no-go |
| `docs/03_statistics_bands.md` | convention F/S/G、統計量帶、GRF null 10⁷ 門檻 |
| `docs/04_input_gates.md` | **交 M17**：CQ2／CQ3／CQ4 答覆 ＋ 操作清單 |
| `docs/05_residuals_r6.md` | R6：MR0 收窄／MR1 加強／MR2 閉（反極點恆等式）／MR3 ΛCDM 基準 |
| `docs/06_mr0_bridge_b1.md` | R7：MR0 終局 —— bridge axiom B1（形式證死、存在不可導出）|
| `docs/07_mr1_equivariance.md` | R8：MR1 終局 —— 等變性零約束、B2；含越界寫入之自我更正 |
| `docs/08_shape_invariant_kappa3.md` | R9：κ₃ 預言表（免框架／免振幅）＋ 奇 ℓ 恆零定理 |
| `docs/09_r10_kappa3_extensions.md` | R10：跨 ℓ κ₃（選擇律）／κ₄ ≡ 0（鏡像本徵態）／聯合 χ² |
| `docs/10_r11_covariance_density.md` | R11：鏡像本徵態升格定理／奇 ℓ 低階全零／𝒟 之 ℓ* = 29 邊界（§五 更正）|
| `docs/11_r12_regime_boundaries.md` | R12：regime 界線更正（29／59／60）／秩獨立核／κ₃ 區間 |
| `docs/12_test_package.md` | 檢定通道電話簿（7 通道：輸入／預言／判死式／成本／狀態）|
| `docs/13_r13_estimator_robustness.md` | R13：κ₃ 估計量公約穩健性（免 3j 求和之實作 ＋ C_ℓ 表）|
| `docs/14_r14_end_to_end.md` | R14：端到端（離散化 1.3e−5／null 校準 1.03／提取 5e−6）|
| `docs/15_r15_frame_freedom.md` | R15：框架自由定理 —— 方向／子空間統計量判死力 ≡ 0 |
| `docs/16_r16_odd_ell_final.md` | R16：奇 ℓ 盲區終局 —— 四點通道只存活 L=6；結構可見、統計不可見 |
| `docs/17_numeric_provenance.md` | 數值溯源台賬（191 tokens；孤兒 14→4；4 個宣告例外附 register 時戳）|
| `docs/18_m21_br1_adjudication.md` | 入站裁定：M21 判 BR1 物死 ⟹ B2 = 振幅全域唯一出處（scripts/21 7/7 獨立核）|
| `docs/19_scripts_manifest.md` | 腳本清冊：23 支 → 產物 data → 對應文檔節（八步協議第①步）|
| `docs/20_ab4_bits_and_b2.md` | M21 AB4（3 bits）獨立核 ＋ B2 自由度上界（scripts/22 4/4）|
| `docs/21_residuals_hs5_nr2.md` | 殘留清剿（一）：NR2 判死（宇稱禁區）／HS5 部分清（scripts/23 6/6、24 3/3）|
| `docs/23_outbound_delivery.md` | 外部交付賬目（6 件：M21／M17×2／M6／M16／M28，逐件讀回）|
| `docs/24_six_replies_t3_rewrite.md` | 六件回覆消化：T3 重寫（U(1) 弦）／B1·B2 永久封閉／κ₃ 至 ℓ=58 收官 |
| `docs/25_t3_final.md` | T3 終局：域壁永久判死（相對 L_W）／環模已檢／弦不可測（**層 D：29.71 量級**）／g₄ ≡ Ω 恆等；§八 層 D 全鏈自算（係數比 = ⟨W⟩² = 61.5 精確）|
| `docs/26_kappa3_kernel_correction.md` | κ₃ 核缺陷更正（像素仲裁 811.5%）：高 ℓ 區間無判別力、撤回 9.454σ；點預言 9/9 保留 |
| `docs/27_residuals_final.md` | 殘留終局：域內 0／域外 4（皆已處置）；觀測通道全否證、結構層保留 |
| `docs/28_multiplicity_staircase_theorem.md` | 多重度階梯定理 m_{ℓ+30}=m_ℓ+1（三界線 29／59／60 升為定理）|
| `docs/29_semigroup_support_theorem.md` | 半群支撐定理 m_ℓ = r(ℓ)−r(ℓ−30)：零位 = ⟨6,10,15⟩ 缺口（genus 15／conductor 30）|
| `docs/30_kappa4_z4_D_sealed.md` | κ₄^(6) 普查（ℓ≤58 全無力，max \|z\| 2.702）／ℤ₄ 不適用／𝒟 已封 |
| `docs/31_eight_step_closeout.md` | 八步收尾（第二輪）：三缺陷定位（M6 字面／1 Mpc 單位／01 耗時欄）＋交付與殘留終局 |
| `docs/32_stage_closeout.md` | **階段性 closeout**（state 保持 partial）：四數、逐項判詞表、域外四項、四條重開觸發器 |
| `docs/33_handoff_adjudication_2026-12-04.md` | handoff 裁定：M31 層 C→D 更正（6 封同議題合一）、M6 投影範圍、S10 圍欄修復、M21 尊重不回 |
| `docs/22_m17_inbound_na7_na8_na9_t3.md` | 入站 M17 三件：NA-7（基底/no-go）／NA-8·NA-9／T3 去偏 8.11% |
| `scripts/00–05,07–20` | 重現閘／A₅＋𝒟／振幅 no-go／comb 統計／null／手性／MR0–MR3／R7–R16 |
| `run_chain.sh` | 全鏈重跑（任一支非 0 即停）|
| `data/00–15` ＋ `*.log` | 機器輸出（json ＋ log）|

## 依賴

```
上游：M16（A₅ 唯一解）· M21（度集 CA1、Σd(d−1)=44、BR1 缺口）· M6（dof=1、對極恆等式）
      M4（γ_n）· M17（§3 輸入門）· v10 P4 docs/72/73（只作約束）
下游：M17 CQ2（可推進）／CQ3、CQ4（記「無判準」）
```

## 註冊

`register.py` pid = `M22`｜state = `partial`｜verdict = `T1-pass; T2-form; T3-partial; T4-fail`

---

## 進展 17（2026-11-30 收尾輪）

- **腳本產物補齊**：`scripts/06` 自此自寫 `data/06_audit.json` ＋ `data/06_audit.log`（此前審計自身檢查不入帳）；`scripts/00–21` 逐支 json＋log 齊。
- **數值溯源**（`docs/17`）：trace_sweep 首掃 191 tokens／20 檔、孤兒 14 → 修 10（f 門檻 4 處位數不足 → `0.21659`、C_ℓ 表 9dp→12dp、CAMB 參數落盤 `data/10`）→ **餘 4 個宣告例外**（docs/07 之 N=50 f 診斷，provenance = register handoff）。
- **入站裁定**（`docs/18`）：M21 判 `BR1` 對象層死（三層死因＋三機制全滅）；本記錄 `scripts/21` 獨立核 7/7（元素層/對層分層對賬、ΣΛ²=22、Λ²+Sym²=60、Σ_(i<j)=98、奇偶閘）⟹ **B2 收緊為全域唯一出處**，零數字改動、下游零重算。
- **水位**：ledger 297（00–05、07–26）／audit 見 `data/06_audit.json`（本輪 139），全 0 FAIL。
- **腳本清冊**（`docs/19`）：`scripts/00–21` 逐支映射產物與文檔節；外部探針零殘留（scratch／ckpt 掃描）。
- **未 commit**（依指示：並行 session，待一次過提交）。


---

## §本輪水位（2026-12-03 第二輪八步；append-only，取代上列同項數字）

```
ledger（00–05、07–33）= **299 PASS / 0 FAIL**（33 另有 1 NEG-RESULT 不計）
audit（scripts/06）= 見 data/06_audit.json 之 own_checks／result_line（不抄自身計數）
全鏈重跑：33 支 rc=0、CHAIN_EXIT=0；決定性 5 檔有變皆屬本輪合法修正（27／30 內容、01 耗時欄）
交付：M17（三項新結果）、M21（收訖 ×2）、M28（認我方錯 ＋ 採納其層級更正）｜incoming 29／待承接 0
殘留：域內 0｜域外 4（B1 ⚫／B2 ⚫／σ²_16 🔴／T3b 🔴）｜新開放 0
詳 docs/31_eight_step_closeout.md
```

---

```
階段狀態（2026-12-03）：🟡 **推盡（state partial）**｜commit c135ba6｜內部殘留 0、域外 4 項皆有終局
重開條件與禁令見 SESSION_START 末節「階段性 closeout」＋ docs/32_stage_closeout.md
```


---

## §水位（2026-12-04 handoff 裁定輪；append-only）

```
ledger = **300 PASS / 0 FAIL**（scripts/27 新增 V13-LayerD現行）｜audit（scripts/06）判詞見 data/06_audit.json
trace_sweep 孤兒 0（576 tokens／37 檔）｜data/30 引述 43 條
handoff：入站待承接 10 → **1**（餘 1 = M21 之終端回執，其明寫「無需再回」，register 無 terminal 旗標）
判詞淨變動 0；機核 ＋1（V13）；文檔更正 3 處（docs/25 §一標記＋§七、docs/24 §八、docs/21 §十）＋圍欄修復 1
詳 docs/33_handoff_adjudication_2026-12-04.md
```


---

## §水位（2026-12-04 層 D 全鏈自算；append-only）

```
ledger = 301 PASS / 0 FAIL（scripts/27 加 V14-層D全鏈自算）｜audit 判詞見 data/06_audit.json
層 D 自算：ξ = 2.50047796 fm｜Gμ = 1.92868e−37｜低 29.71474 級｜係數 2πv²/2πM₀² = ⟨W⟩² = 61.5 精確
判詞淨變動 0；live 位置修正 2（docs/27 T3b 行、README docs/25 行）
詳 docs/25 §八 ＋ docs/33 §九
```


---

## §水位（2026-12-20 T4 no-go 機核；append-only）

```
ledger = 305 PASS / 0 FAIL（scripts/34 新增 4 檢）｜audit 判詞見 data/06_audit.json
T4：`(1−π/44)` 兩路線判死（代數＋幾何 84.03×）⟹ 表述加硬為「兩路線已判死，需新原理」；範圍語不變
判詞淨變動 0；支數 34 → 35
詳 docs/24 §九 ＋ docs/33 §十
```
