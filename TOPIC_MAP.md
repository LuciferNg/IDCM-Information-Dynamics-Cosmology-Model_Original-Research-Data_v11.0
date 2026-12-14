# IDCM 主題總表與上下游樹狀圖 — v11.0（含 v10.0 上游）

> 生成：2026-12-14｜主題：**326**｜有向邊：**834**｜來源：各記錄 `前置`／`prereq`／`來源`／§依賴 欄
>
> 標題與狀態取自 `problem_register`（權威）；`層` 依 README §研究路線 L1–L8，落層方式見 §四。
>
> 橙／藍之分請見圖；本表覆蓋兩版全部主題。

## 一、總覽

| 層 | 名稱 | 主題數 |
|:--|:--|--:|
| L1 | 生成層 | 6 |
| L2 | 譜層 | 62 |
| L3 | 拍頻層 | 4 |
| L4 | 幾何投影層 | 16 |
| L5 | 選擇律層 | 19 |
| L6 | 質量讀數層 | 34 |
| L7 | 宇宙學閉合層 | 90 |
| L8 | 驗證層 | 57 |
| — | 未定 | 38 |
| **合計** | | **326** |

邊密度 = 834 / 326 ≈ 2.56 條／主題；無上游（in-degree 0）= 96。

## 二、骨幹樹（節點級；只展有 ≥4 下游者，`└─` 為下游）

```text
O1 🔗 60 節點 A₅ 軌道（冷斑自由軌道，一般位置）邊長…
├─ O72 🟢 O72 — K_Chain ⊗ K_Tree 現實性
│  ├─ O73 🟢 ω_ring 第一性原理
│  │  ├─ O212 🟢 錨定理 (Anchor Theorem)
│  │  │  ├─ M6 🟡 尺度自由度定理：複合投影 ⟹ dof=1（絕對標度非…
│  │  │  ├─ O222 🟡 求值語義層：Lazy Load → 量子態 (Eva…
│  │  │  ├─ M4 🟡 質量 = 譜讀數差值：全費米子譜差閉合（差值閉合力學…
│  │  │  ├─ O213 🟢 動力學層：世界演化方程（World Dynamics…
│  │  │  ├─ M2 🟡 同步態 ↔ 脫同步態互換公式（質能公式；只開不推）
│  │  │  └─ O240 🟢 真空能閉合攻堅: V_Λ 鏈審計 + 5 殘餘 (Δ…
│  │  │  └─ …
│  │  ├─ O76 ⚪ z 紅移翻譯 (非膨脹紅移)
│  │  │  ├─ O86 🟡 SM × IDCM × GR 耦合 Lagrangi…
│  │  │  ├─ O121 ⚪ 黑洞熵微態計數：IDCM 中的黑洞解釋
│  │  │  ├─ O169 🟢 問題記錄: D_A(ℓ) 譜第一原理 — δ 群延遲…
│  │  │  ├─ O100 🟢 O100 — C_ℓ → P_3D(k) 逆投影算符…
│  │  │  ├─ O118 🟢 高 z DESI 殘差：局部阻抗修正
│  │  │  └─ O141 🟡 O141 — 數據源偏好分析 (Data Sourc…
│  │  │  └─ …
│  │  ├─ O121 ⚪ 黑洞熵微態計數：IDCM 中的黑洞解釋
│  │  │  ├─ O151 🟢 全息信道容量 (Holographic Channe…
│  │  │  ├─ M3 🟡 Ω 比例硬性鎖定：Ω_b=3/60、Ω_dm=16/…
│  │  │  ├─ O241 🟡 量子漲落實證現象之 IDCM 推導: Casimir…
│  │  │  ├─ O243 🟢 三重相變 No-Go 盲測: 真空一階/二階/拓撲相…
│  │  │  └─ P12 ⚪ UHECR 超高能宇宙射線
│  │  ├─ M4 🟡 質量 = 譜讀數差值：全費米子譜差閉合（差值閉合力學…
│  │  │  ├─ M5 🟡 01_problem_record
│  │  │  ├─ M7 🟡 強子模基展開：多夸克態 w_k(h) ⟹ ⟨O⟩ =…
│  │  │  ├─ M9 🔴 輕子扇區獨立攻：比值算子身份唯一化（譜讀數 vs φ…
│  │  │  ├─ M19 🟢 模式指數註冊：夸克模式指數 k_q 之結構來源、三讀…
│  │  │  ├─ M21 🟡 代數產生器層：N_d = 44 之生成機制，及 10…
│  │  │  └─ M1 🟡 質量檔案 schema：譜點/標度/算子/拓撲/標籤…
│  │  │  └─ …
│  │  ├─ M2 🟡 同步態 ↔ 脫同步態互換公式（質能公式；只開不推）
│  │  │  └─ M54 📄 抗性判別層：真空「恆在計算」抑或「有 demand …
│  │  └─ O167 🟢 CMB 家族 H₀ 真張力 (H3): 早宇宙尺度 …
│  │     └─ O171 🟢 問題記錄: 60-頂點群配分理論 — A₅ ↔ 88…
│  │  └─ …
│  ├─ O76 ⚪ z 紅移翻譯 (非膨脹紅移)
│  ├─ O86 🟡 SM × IDCM × GR 耦合 Lagrangi…
│  │  ├─ O84 🟢 真空能統一 (90/88/283.0821) + r…
│  │  │  ├─ O242 🟢 量子漲落可觀測性判定: 差分譜量 vs 絕對真空能密…
│  │  │  └─ O229 🟢 μ² 與 B = 4 在粒子對賬中之具體實現（μ² …
│  │  ├─ O142 🟡 玻色子質量推導（問題記錄 + 推導時序索引）
│  │  │  ├─ O152 🟡 數字即算子 (Numbers as Operator…
│  │  │  ├─ O144 🟡 基本玻色子身份 (Fundamental Boson…
│  │  │  ├─ O157 🟢 能量泛函第一原理 (邊界條件能量泛函)
│  │  │  └─ O153 🟡 降級數字重新研究 (Legacy Numbers R…
│  │  ├─ O221 🟡 連續化層：低能極限過渡 (Continuum / L…
│  │  ├─ O242 🟢 量子漲落可觀測性判定: 差分譜量 vs 絕對真空能密…
│  │  ├─ M55 📄 tick 成本守恆：Λ_eff 之率層（每 tick…
│  │  └─ O229 🟢 μ² 與 B = 4 在粒子對賬中之具體實現（μ² …
│  │  └─ …
│  ├─ O85 🟢 SU(12) → SM Breaking Chain
│  │  ├─ O114 🟢 O114 — SU(12)→SM 完整粒子物理現象學…
│  │  │  ├─ O115 🟡 O115 — SM/QM/ΛCDM 完整框架替代的完…
│  │  │  ├─ O136 🟡 A₅ 投影動差準則給出質量無關的模式選擇律（9 模式…
│  │  │  └─ O124 🟡 v9.0 推導在 v10.0 中失效（存活率 5/1…
│  │  ├─ O88 🟢 Anomaly + Fermion Represen…
│  │  │  ├─ O216 🟢 Δn_color 色荷纏繞 (Color-Charg…
│  │  │  └─ O89 🟢 O89 — Mass Hierarchy + Gau…
│  │  └─ O89 🟢 O89 — Mass Hierarchy + Gau…
│  └─ O84 🟢 真空能統一 (90/88/283.0821) + r…
├─ O115 🟡 O115 — SM/QM/ΛCDM 完整框架替代的完…
│  ├─ O210 🟢 代數層：因果張量代數 (Causal Tensor …
│  │  ├─ O211 🟢 生成層：幾何生成算子 (Geometry Gener…
│  │  │  ├─ M8 🟡 M₀ 重新推導（脫 O38 框架）：標度 = 江恩角…
│  │  │  ├─ M34 🔴 非等變標籤層：「SM 標籤 → (n,ℓ)」cano…
│  │  │  ├─ M25 🔴 M₀ 由零點重構（逆泰勒／Hadamard 因子分解…
│  │  │  └─ M24 🟡 結構語言層：分次標籤代數（L2）／上同調-Hodge…
│  │  └─ M24 🟡 結構語言層：分次標籤代數（L2）／上同調-Hodge…
│  ├─ O209 🟡 識別層：選擇律代數 (Selection Algeb…
│  │  └─ M12 🟡 CY₃ 投影層之 flavour index：⟨O⟩…
│  │     ├─ M26 🔴 乘積譜質量載體：λ_{n,m}=γ_n·μ_m 能否…
│  │     ├─ M42 🔴 四維光滑結構層：2026 OpenAI 四維光滑 P…
│  │     ├─ M22 🟡 觀測場層：結構常數 → 天空場投影（原初譜 IR 端…
│  │     ├─ M35 🟢 階2有向價對之跨粒子延展審判：概念層瓶頸 vs 否證…
│  │     └─ M23 🟡 讀數來源結構：單核 ansatz 之替代（同一 G …
│  └─ O120 🔴 夸克質量 (u, d) — 18-50% 偏差
│     └─ O233 🟡 C_f 結構身份：生成器 hunt → 鋸齒/Z₂ …
├─ O136 🟡 A₅ 投影動差準則給出質量無關的模式選擇律（9 模式…
│  ├─ O137 ⚪ CY₃(36,98) 鏡像 polytope 之 G…
│  │  ├─ M10 🟡 存在性 vs 合法性：threshold funct…
│  │  ├─ O218 ⚪ IDCM 有咗單一可執行嘅目錄身份判準 —— 一個純…
│  │  └─ O154 🟡 常溫超導體預言 (Room-Temperature …
│  └─ O206 ⚪ 逐模式頻率 (Per-Mode Frequency:…
│     └─ O207 🟢 玻色質量塔 (Boson Mass Tower: m…
├─ O124 🟡 v9.0 推導在 v10.0 中失效（存活率 5/1…
├─ P14 🟡 A5 晶網全域路由 + W-field 通信
└─ O118 🟢 高 z DESI 殘差：局部阻抗修正
   └─ O71 🟢 O71 — Σm_ν 實驗驗證（O57 移交）— 更…
└─ …
O34 🟢 觀察者算子與內觀程序（Observer Operat…
├─ O54 🟢 O54 — 宇宙反物質豐度：反物質去咗邊？
├─ O143 🟢 相位選擇機制：從現象學到結構推導 (Phase Se…
│  └─ O223 🟢 「node 0」係規範標籤（頂點傳遞），但拓撲位元圖…
├─ O56 🟢 CY₃ Moduli 鎖定機制
│  ├─ O57 ⚪ O57 — CY₃ 投影生成機制
│  │  └─ O62 🟢 O62 — Λ 第一性原理推導
│  └─ O59 ⚪ Z₃ 12 維不變子空間
│     └─ O155 🟡 K_Tree 本徵算子化 (K_Tree Eigen…
│        └─ O159 🟢 Dirichlet 場論第一原理 (邊界條件場論)
├─ P2 🟡 問題2: ⟨W⟩ 凝聚機制 SU(12)→S(U(3…
└─ O172 🟢 問題記錄: v_SM 機制詮釋攻堅 — 88×71×…
O140 🟡 有限譜化相對論（FSR）｜root 索引
├─ O173 ⚪ 問題記錄: 應變能循環閉合 — 星系創造/吸收鏈
│  └─ O175 🟢 問題記錄: 正式熵定理 (寫入-耗散平衡)
├─ O164 🟢 世界 = 拍子: K_chain 頻率標度嘅終極本體…
│  └─ O203 🟢 W 場同步速率: R_world 嘅缺失維度 (Sy…
│     └─ O199 ⚪ 觀測錨: TDE 延遲噴流喺 Lcrit ≈ 0.0…
├─ O203 🟢 W 場同步速率: R_world 嘅缺失維度 (Sy…
└─ O251 ✖ 質量檔案 schema：譜點/標度/算子/拓撲/標籤…
O41 ⚪ 真空能 = 觀察者預算 (Vacuum Energy…
M14 🟢 u,d,s 之味標籤與站指派：結構來源與可固定性（M…
O39 🟢 ⟨W⟩ 凝聚動力學 (W-Field Condens…
└─ O163 🟢 DM 真身：觀測約束先導 (DM Identity:…
O38 🟢 κ 有獨立結構來源：κ̃² = 88 = Σγodd…
O204 🟢 W-field 唔係新引入嘅基本場 —— 佢係 Kc…
O51 🟢 K_Chain 有冇起始？(Origin of K_…
O5 🟢 除大冷斑（節點 0）外，其餘 59 個 A₅ 節點冇…
O37 🟢 W-Field 完整 Lagrangian 建構 (…
P1 🟡 問題1: U_i ∈ SU(12) 具體形式 (44…
O3 🟡 A₅ 60 節點網絡喺 Planck SMICA 4…
O7 🟢 32 條阻挫邊（16 冷-冷 + 16 熱-熱）完全…
M16 🟡 群選擇原理（公理層缺口）：為何係 A₅ 而非其他群
O147 🟢 528 全息信道嘅結構必要性
O148 🟢 真空預算雙標度閉合審計 (Dual-Scale Va…
P6 🟡 中微子質量 — W-field p6 模式
O110 🟡 O110 — SESSION START: 宇宙資訊…
O239 🟡 挫阻缺陷張力凝聚體：A₅ 幾何層 → 質量層嘅生成機…
```

## 三、全量清單

🔴 negative/falsified；🟡 partial；🟢 closed；📄 registered；⚪ open；🔗 merged。`上游`／`下游` 逐個列 id（超 8 個以 `+N` 標示）。

| 編號 | 標題 | 層 | 狀態 | 上游 | 下游 |
|:--|:--|:--:|:--|:--|:--|
| P15 | 早期推導三件套 (2026-08 atlas) | L1 | ⚪ open | — | M56 O176 |
| O81 | free lattice scalar (KChain 88-site) 同 sine-Gordon 調… | L1 | ⚪ open | — | M8 |
| O138 | IDCM 有限譜結構推導(非公設)標準 QM 四問之完整結構回答: ① 觀察者 = 88-site 對偶… | L1 | 🟢 closed | O115 | O172 O221 O222 O241 O242 |
| O139 | 88-site 有限 QFT 在原子尺度退化到標準 QED —— KChain 有限譜只產生費米子質量譜… | L1 | 🟢 closed | O115 | O221 O250 |
| O171 | 問題記錄: 60-頂點群配分理論 — A₅ ↔ 88-site 譜 | L1 | 🟢 closed | O10 O53 O163 O167 | M34 O174 O199 O202 O212 O223 |
| O211 | 生成層：幾何生成算子 (Geometry Generation) | L1 | 🟢 closed | O53 O56 O57 O208 O209 O210 | M8 M24 M25 M34 |
| O1 | 60 節點 A₅ 軌道（冷斑自由軌道，一般位置）邊長 26.0913° 係群理論閉合：由 A₅ 群 12… | L2 | 🔗 merged | — | P14 M35 O72 O79 O115 O116 O118 O122 **+12** |
| O3 | A₅ 60 節點網絡喺 Planck SMICA 4.17° 平滑圖嘅溫度統計完成：冷斑（節點 0, -… | L2 | 🟡 partial | — | P14 O21 O22 O23 O24 O25 O26 |
| O4 | A₅ 60 節點網絡嘅數學閉合成立：λ₂ = φ⁻²（8.33e-16）→ 波主模 ω₂ = φ⁻¹（6… | L2 | 🟡 partial | — | M35 |
| O5 | 除大冷斑（節點 0）外，其餘 59 個 A₅ 節點冇對應任何公開冷斑/熱斑目錄 — 命中率同隨機冇分別；… | L2 | 🟢 closed | — | O27 O28 O29 O30 O44 O45 O46 O52 |
| P9 | K_Chain 數域 — 946 拍頻無理數結構 | L2 | ⚪ open | — | P10 |
| P10 | K_Tree 結構 — 33 層 | L2 | ⚪ open | P9 | M34 O155 |
| O17 | SN Ia 峰值光度與 Maser 幾何偏移皆為 KChain 全鏈/譜投影的結構量：MB 零點閉合 0… | L2 | ⚪ open | — | — |
| O19 | Planck 低 ℓ CMB 異常 (60° 尺度、奇偶缺失、四極-八極對齊、功率低) 全部由 A₅ 6… | L2 | ⚪ open | — | — |
| O21 | Node 9（l=214.92°, b=-31.16°, hop=1, color=0）位於 A₅ 晶格… | L2 | 🟡 partial | O3 | O52 |
| O22 | 30 對近對徑 (174.66°, 同色, hop 和=8) 溫度無顯著相關 — H1 (無相關) 接受… | L2 | ⚪ open | O3 | — |
| O23 | ΔE=0 節點符號匹配率 75% vs 非 ΔE=0 58% 無統計顯著差異 (Fisher p=0.3… | L2 | ⚪ open | O3 | — |
| O24 | 冷端 8/10 vs 熱端 6/10 匹配率不對稱無統計意義 (Fisher p=0.17)。冷端 8/… | L2 | ⚪ open | O3 | — |
| O25 | CMB 節點溫度信號嘅完整尺度譜 (0.3°-30°) 已表徵: 冷熱差 = 雙指數衰減, 主導權由冷斑… | L2 | ⚪ open | O3 | O52 |
| O26 | 節點 57 係普通區域局部值 (H1+H3)；衍生閉合咗 A₅ 對徑右乘定理、k 值不變量、三角形完美匹… | L2 | ⚪ open | O3 | O43 |
| O27 | 節點 47 (l=313.47°, b=-8.58°) 嘅 -135.7 μK (3.0° SMICA)… | L2 | ⚪ open | O5 | — |
| O29 | O29: mean-nearest p=0.072 剩餘信號分解 — 有冇第二結構貢獻? | L2 | ⚪ open | O5 | — |
| O30 | 「全部 60 節點有溫度異常」假說被否定 — 60 節點 mean −1.25 μK vs 隨機 z=−… | L2 | ⚪ open | O5 | — |
| O43 | O26 衍生嘅 6 個全息框架未測試項目全部執行完畢: M=33 相干截斷被 Planck 數據否定 (… | L2 | 🟢 closed | O26 | — |
| O44 | p=0.072 剩餘信號分解 (Residual Signal Decomposition) | L2 | ⚪ open | O5 | — |
| O69 | O69 — γ_n 譜深層意義（O57 移交） | L2 | 🟢 closed | O54 O57 O68 | — |
| O108 | O108 — SESSION START: VL 質量譜 72→48 | L2 | ⚪ open | O34 O35 O85 O89 O110 | O114 |
| O122 | O122 — Feynman 規則從 W-field 晶格推導 | L2 | 🟢 closed | O1 O114 | O230 |
| O131 | v9.0 stackingtoolbox/01stackedwaveform.py（唯一檔案，239 行… | L2 | ⚪ open | O1 O114 | — |
| O133 | P(k) 鏈譜分析 | L2 | 🟢 closed | O76 O100 | — |
| O135 | v9.0 structuralforcing.py 喺 v10.0 非膨脹框架下：只有純代數結構骨架遷移… | L2 | 🟢 closed | O1 O114 | — |
| O140 | 有限譜化相對論（FSR）｜root 索引 | L2 | 🟡 partial | — | M1 M12 O141 O153 O154 O156 O160 O164 **+7** |
| O145 | 22 同 11 係 L₅ 階梯 {11..88} = L₅×{1..8} 嘅第 1、2 級，有完整譜身份… | L2 | 🟢 closed | — | — |
| O152 | 數字即算子 (Numbers as Operators)：譜幾何算子字典 | L2 | 🟡 partial | O142 O147 O148 O149 O151 | O153 O154 O155 O156 O157 O159 O160 O164 |
| O156 | θ₂₃ 殘差與尺度流 (RGE 第一性原理) | L2 | 🟡 partial | O140 O152 | O157 O250 |
| O159 | Dirichlet 場論第一原理 (邊界條件場論) | L2 | 🟢 closed | O152 O155 O157 | O150 O161 O162 O170 O173 O190 O191 O192 **+2** |
| O160 | 全數字譜掃描 (Full-Spectrum Number Scan) | L2 | 🟢 closed | O140 O152 O155 O157 O158 | — |
| O161 | 離散作用量 + Noether 電荷 + 鏈變數結構 | L2 | 🟢 closed | O159 | O173 O190 O191 |
| O162 | 物質投影時的光學缺陷 (Optical Defects in Matter Projection) | L2 | 🟢 closed | O159 | — |
| O164 | 世界 = 拍子: K_chain 頻率標度嘅終極本體 (World as Beat: Origin of… | L2 | 🟢 closed | O140 O152 O163 | O166 O167 O203 O207 |
| O169 | 問題記錄: D_A(ℓ) 譜第一原理 — δ 群延遲修正嘅 K_Chain 起源 | L2 | 🟢 closed | O51 O76 O167 | O71 O201 O203 O206 |
| O174 | 凝聚率 4^{−ℓ} = Noether 電荷稀釋 (代數精確, 零新常數)。衍生攻堅: D13 🟢, … | L2 | 🟢 closed | P1 O171 O173 | O179 |
| O181 | 問題記錄: LRD 質譜/窗口可分辨性攻堅 (Mass-Window Resolution) | L2 | ⚪ open | O173 O175 O177 | — |
| O183 | 問題記錄: A₅↔鏈投影對應 v2 (W(i) 位置權重框架) | L2 | 🟡 partial | O179 O180 | — |
| O192 | 問題記錄: Lucas−1 對偶家族 + 譜和預算量子定理 | L2 | 🟢 closed | O159 O191 | O193 |
| O193 | 問題記錄: 冪和閉式精確域 + Nyquist-atom 機制 + arcsine 譜定理 | L2 | 🟢 closed | O157 O159 O190 O192 | — |
| O194 | 累積量譜系閉合 (Cumulant Hierarchy Closure) | L2 | 🟢 closed | — | — |
| O195 | 累積量整數性定理 (Cumulant Integrality Theorem) | L2 | 🟢 closed | — | — |
| O201 | 「譜分解 = 宇宙語言」四項核心宣稱 (C1 完備性 / C2 唯一性 / C3 判準 / C4 自指)… | L2 | 🟢 closed | O169 | M55 O199 O203 O218 |
| O202 | IDCM 嘅譜測度存在但住喺譜軸 (γ) 而唔係多極矩軸 (ℓ): 44 個奇模態係 44×arcsin… | L2 | 🟡 partial | O171 | O221 O256 |
| O210 | 代數層：因果張量代數 (Causal Tensor Algebra) | L2 | 🟢 closed | O115 O208 | M7 M24 O211 O213 O221 O222 O237 O253 |
| O215 | 質量譜 → 宇宙能量預算第一性原理（3/60, 16/60, 41/60 唯一解） | L2 | 🟢 closed | O206 O214 | M2 M3 |
| O220 | 自旋唔係額外自由度，而係鏈 transport 之 holonomy 類：由譜由零導出 W = Π{k=… | L2 | ⚪ open | — | — |
| O238 | 質量 = 代價^{φ²}：逆推質量譜 (mass as geometric cost) | L2 | 🟡 partial | O136 O209 | — |
| O239 | 挫阻缺陷張力凝聚體：A₅ 幾何層 → 質量層嘅生成機制承接（mass ↔ A₅-tension brid… | L2 | 🟡 partial | — | M1 O247 O248 O251 |
| O241 | 量子漲落實證現象之 IDCM 推導: Casimir/零點譜差 + 量子-經典動力學 | L2 | 🟡 partial | P3 O36 O38 O41 O84 O86 O121 O138 **+2** | O242 O243 |
| O242 | 量子漲落可觀測性判定: 差分譜量 vs 絕對真空能密度 (可測/不可測分層) | L2 | 🟢 closed | O36 O41 O84 O86 O138 O212 O240 O241 | O243 |
| O246 | tan 家族開譜掃描：sin/cos → tan²(nπ/88) 全開放問題探針 | L2 | 📄 registered | — | M8 |
| O251 | 質量檔案 schema：譜點/標度/算子/拓撲/標籤五層格式規範 (讀數 reframe, 承接 O23… | L2 | ✖ retracted | O140 O144 O212 O216 O237 O239 O248 | — |
| O256 | C_ℓ 連續譜包絡 (lensed Silk 複合形式) — 由 K_Chain/K_Tree 推出, … | L2 | 🟡 partial | O48 O180 O202 O214 | — |
| M19 | 模式指數註冊：夸克模式指數 k_q 之結構來源、三讀裁決與登記制度 | L2 | 🟢 closed | M4 M12 M13 M14 O137 O233 | M20 M23 M35 |
| M21 | 代數產生器層：N_d = 44 之生成機制，及 10^38 = f_M0·f_R/N_d 之兩因子缺口 | L2 | 🟡 partial | M4 M6 M8 M15 M16 O38 | M24 M34 M36 |
| M24 | 結構語言層：分次標籤代數（L2）／上同調-Hodge 函子（L1）／測度傳輸層（L3）＋ count-i… | L2 | 🟡 partial | M6 M12 M16 M21 M22 O210 O211 | M34 |
| M28 | W-field 自耦合 g₄ = 24λ = 16/41（環側零參數）之 2→2 散射預言 | L2 | 🟡 partial | M14 O37 O39 O204 | — |
| M29 | E₈（V^{9→7}）3,679,075,400 態分塊全枚舉（未剪枝） | L2 | 🟢 closed | M14 | — |
| M32 | R14 溯源：m=88 之 dim 40 vs φ(88)/2 = 20 上界 | L2 | 🟢 closed | M14 | — |
| M37 | 分次層（bigrading layer）：`𝒯` 上是否存在 canonical (p,q) 分次令 3… | L2 | 🔴 closed | — | M41 |
| M39 | 表示層 → Hodge 跨層算子（命題 Π） | L2 | 🟡 partial | — | M41 M42 M43 |
| P13 | 拍頻周期表 — 946 無理數可分離三角表 | L3 | 🟡 partial | — | — |
| O35 | 拍頻 → 三角質量公式 Link-Up（Beats → Sin/Cos/Tan Mass Formula… | L3 | ⚪ open | — | P2 M9 O108 |
| O146 | 拍頻與 N_d 的存在性驗證（數學 × 觀測 多層次） | L3 | 🟢 closed | — | O151 |
| M2 | 同步態 ↔ 脫同步態互換公式（質能公式；只開不推） | L3 | 🟡 partial | M1 O73 O121 O204 O212 O215 O237 | M1 M3 M6 M54 |
| P14 | A5 晶網全域路由 + W-field 通信 | L4 | 🟡 partial | O1 O3 O7 | O154 O254 |
| O50 | CY₃(36,98) 真實相交數 (True Intersection Numbers) | L4 | ⚪ open | — | O53 |
| O53 | CY₃(36,98) 真實性 + 開放性問題 | L4 | 🟢 closed | O50 | P2 O54 O55 O56 O57 O58 O59 O168 **+3** |
| O56 | CY₃ Moduli 鎖定機制 | L4 | 🟢 closed | O34 O53 | O57 O58 O59 O103 O211 |
| O57 | O57 — CY₃ 投影生成機制 | L4 | ⚪ open | O53 O56 | M4 O61 O62 O63 O64 O65 O66 O67 **+5** |
| O58 | O58 — (36,98) 真實 Toric 構造 (PALP) | L4 | ⚪ open | O53 O56 | — |
| O59 | Z₃ 12 維不變子空間 | L4 | ⚪ open | O53 O56 | O74 O88 O89 O103 O154 O155 |
| O61 | A_ij(z) pre-factor + Moduli stabilization | L4 | 🟢 closed | O57 | O62 O64 O65 O87 O154 |
| O67 | O67 — 66 態 → SM 粒子標籤（O57 移交） | L4 | ⚪ open | O57 | O64 O119 |
| O70 | O70 — 155 curves facet 結構（O57 移交） | L4 | 🟢 closed | O57 | — |
| O123 | SESSIONSTART.md 指定路線（CY₃ 投影 / Z₅ twisted sector）經兩個獨… | L4 | 🟡 partial | O1 O114 | — |
| O137 | CY₃(36,98) 鏡像 polytope 之 GKZ φ 結構剛性鎖定 KChain 44-site… | L4 | ⚪ open | O136 | M10 M15 M19 M23 O154 O185 O187 O209 **+7** |
| O155 | K_Tree 本徵算子化 (K_Tree Eigen-Operatorization) | L4 | 🟡 partial | P10 O10 O59 O152 | O157 O159 O160 |
| M12 | CY₃ 投影層之 flavour index：⟨O⟩_ch 之算子身份（route A） | L4 | 🟡 partial | M5 M7 M11 O140 O209 | M18 M19 M20 M22 M23 M24 M26 M34 **+2** |
| M13 | 味讀數之近正交性：零參數算子之建構與註冊（M12 殘餘類） | L4 | 🟡 partial | — | M19 M20 M23 M27 |
| M59 | 離散 RG／MERA 標度流：以遞歸深度定義 d_eff，可否供 O86 之 M_Pl/M₀ 階層缺口 | L4 | 📄 registered | — | — |
| O64 | 9 費米子質量階層：sector-dependent 幾何（O57 移交） | L5 | 🟡 partial | O57 O61 O67 | O142 O247 |
| O136 | A₅ 投影動差準則給出質量無關的模式選擇律（9 模式 = 3 輕子 + 6 夸克 = L₄+L₀）， 並… | L5 | 🟡 partial | O1 O114 | M25 M26 O137 O187 O206 O209 O234 O238 **+1** |
| O209 | 識別層：選擇律代數 (Selection Algebra) | L5 | 🟡 partial | O115 O136 O137 O208 | M1 M9 M12 O211 O216 O238 |
| M14 | u,d,s 之味標籤與站指派：結構來源與可固定性（M13 殘餘） | L5 | 🟢 closed | — | M19 M20 M23 M26 M27 M28 M29 M31 **+4** |
| M15 | 跨載體味結構：「3」之身份（A₅ 幾何／CY₃／M45 帶；M14 發還） | L5 | 🟡 partial | O137 | M20 M21 M22 M27 M34 |
| M16 | 群選擇原理（公理層缺口）：為何係 A₅ 而非其他群 | L5 | 🟡 partial | — | M21 M22 M24 M54 M55 |
| M20 | 第三因子載體：非二部、帶 ±1 阻挫、帶味之新結構因子（味讀數殘餘之範疇外物件） | L5 | 🟡 partial | M12 M13 M14 M15 M19 | M23 |
| M34 | 非等變標籤層：「SM 標籤 → (n,ℓ)」canonical map 之 A₅ 破缺源（M26 P6 … | L5 | 🔴 closed | P10 M12 M14 M15 M21 M24 M26 O171 **+1** | M35 M36 M38 |
| M35 | 階2有向價對之跨粒子延展審判：概念層瓶頸 vs 否證（橫向） | L5 | 🟢 closed | O1 O4 M9 M12 M14 M19 M26 M34 | M38 |
| M36 | 替代載體之味源：非乘積譜載體上，零參數味源可否令 ≥8/9 質量比落 3σ | L5 | 🔴 closed | M21 M26 M34 | M38 M40 M43 |
| M38 | 代數恆等型載體層：質量比可否成為某算子之精確特徵值比（可達集脫離 γ×φ^k） | L5 | 🔴 closed | M26 M33 M34 M35 M36 | M40 M41 M42 M43 |
| M40 | 關係格層：結構可否供質量之乘性關係（sum rule），而唔係數值比 | L5 | 🔴 closed | M1 M33 M36 M38 | M41 M42 |
| M41 | 非交換算子層：非交換算子之【無理】譜比可否命中質量比（𝔽-閉合與有理譜界之外） | L5 | 🔴 closed | M37 M38 M39 M40 | M42 M43 |
| M43 | 秩1嵌入層：由 𝒯 生座標／嵌入場 e（秩1），使拉回度量達 6 函數×4 變量並重現 L4 之 34/… | L5 | 🔴 closed | M6 M8 M26 M36 M38 M39 M41 M42 | — |
| M44 | 樹側離散索引層：K_tree 分支資料能否供 9 味之 0 參數索引（質量讀出） | L5 | 🔗 merged | — | — |
| M45 | 自洽讀出層：零自由係數隱式方程能否恰給出 9 個質量解（M40 未封形態） | L5 | 🔴 closed | — | — |
| M50 | 場論重推層：棄全部扇區假設、由連續場論公設集從零重推（與舊 M 平行，互不取代） | L5 | 🟡 partial | — | M51 M52 M54 |
| M52 | A₅ 不變量環 → Yukawa 算子全集：紋理 6 條關係之身份（恆等式 vs 擬合）與 v₅ 盲測預… | L5 | 🟡 partial | M50 M51 | — |
| M57 | flavon 凝聚動力學：既有 44-集 5-plet（重數 20）可否凝聚、何時凝聚、凝聚後殘餘對稱 | L5 | 📄 registered | — | — |
| P2 | 問題2: ⟨W⟩ 凝聚機制 SU(12)→S(U(3)xU(2)xU(1)^7) | L6 | 🟡 partial | O34 O35 O53 | O55 |
| P6 | 中微子質量 — W-field p6 模式 | L6 | 🟡 partial | — | M4 O49 O63 O257 |
| O49 | 中微子絕對質量標度 (Neutrino Absolute Mass Scale) | L6 | ⚪ open | P6 | O71 |
| O55 | c_f = n/3：SM 規範群中心 Z₃ 投影 | L6 | 🟢 closed | P2 O34 O53 | — |
| O63 | O63 — 中微子 m_ββ 預言驗證追蹤 | L6 | 🟢 closed | P6 O57 O66 | O71 |
| O65 | O65 — CKM/PMNS 混合角第一性原理（O57 移交） | L6 | 🟢 closed | O57 O61 | O68 O187 |
| O120 | 夸克質量 (u, d) — 18-50% 偏差 | L6 | 🔴 closed | O54 O115 | M1 M9 M33 O233 O234 |
| O142 | 玻色子質量推導（問題記錄 + 推導時序索引） | L6 | 🟡 partial | O34 O64 O85 O86 | O144 O151 O152 O153 O157 O231 |
| O144 | 基本玻色子身份 (Fundamental Boson Identity) | L6 | 🟡 partial | O37 O40 O85 O96 O114 O142 | M1 O157 O229 O230 O231 O251 |
| O187 | Deterministic Selection Rule & LOOCV（原 O143 duplicat… | L6 | ⚪ open | O65 O136 O137 | — |
| O207 | 玻色質量塔 (Boson Mass Tower: m_n = M₀√γ_n) | L6 | 🟢 closed | O37 O38 O39 O82 O83 O164 O204 O206 | — |
| O230 | ⚠️ O208 規則: 冇分位數 = 未閉合（docs/01densitybaselinespec.md… | L6 | 🟡 partial | O122 O144 | — |
| O231 | 超楊-米爾斯 IDCM 解 vs QFT | L6 | 🟡 partial | O85 O142 O144 | O189 O250 |
| O234 | 質量公式檢驗方法反推: RG-invariant 質量比驗證協議 (FLAG/PDG 凍結觀測層) | L6 | 🟢 closed | O120 O136 O137 O233 | — |
| O236 | 質量來源整合路線 (Mass Origin Integration: n槽位 × γ階梯 × C_f代際… | L6 | 🟡 partial | O235 | — |
| O237 | 質量路線圖:由K-Chain駐波到質量測量/感知(全鏈步驟+未知數盤點) | L6 | 🟡 partial | O210 | M1 M2 O251 |
| O248 | 相位橋: W-field 相位模 → 觀測質量污染 (相位同步污染框架形式化, 承接 O247 Q3) | L6 | 🟢 closed | O73 O204 O239 O247 | O251 |
| M1 | 質量檔案 schema：譜點/標度/算子/拓撲/標籤五層格式規範 (v11 Reality-Archit… | L6 | 🟡 partial | M2 M4 M5 M6 M8 M9 M10 M11 **+10** | M2 M40 |
| M4 | 質量 = 譜讀數差值：全費米子譜差閉合（差值閉合力學 v2, R7 定案承接；只開不推） | L6 | 🟡 partial | P6 O57 O66 O73 O85 O89 O212 O257 | M1 M5 M7 M9 M10 M18 M19 M21 |
| M5 | 01_problem_record | L6 | 🟡 partial | M4 O85 O124 O216 | M1 M7 M10 M12 M18 M33 |
| M6 | 尺度自由度定理：複合投影 ⟹ dof=1（絕對標度非獨立自由度） | L6 | 🟡 partial | M2 O38 O121 O212 O213 | M1 M8 M9 M18 M21 M22 M24 M26 **+5** |
| M7 | 強子模基展開：多夸克態 w_k(h) ⟹ ⟨O⟩ = w_1 − w_4 | L6 | 🟡 partial | M4 M5 O210 O216 | M10 M12 M18 M33 |
| M8 | M₀ 重新推導（脫 O38 框架）：標度 = 江恩角度線反向交疊（fan／tan 譜） | L6 | 🟡 partial | M6 O38 O81 O124 O211 O246 | M1 M21 M25 M26 M30 M42 M43 |
| M9 | 輕子扇區獨立攻：比值算子身份唯一化（譜讀數 vs φ-冪） | L6 | 🔴 closed | P1 M4 M6 O34 O35 O38 O120 O209 | M1 M26 M35 |
| M11 | em 通道算子層（U5 攻堅）：通道級電荷讀數算子之結構存在性 | L6 | 🟡 partial | — | M1 M12 |
| M18 | 強子束縛態層：束縛態譜之零參數構造 | L6 | 🟡 partial | M4 M5 M6 M7 M12 | — |
| M23 | 讀數來源結構：單核 ansatz 之替代（同一 G 供三個 δ 之解除） | L6 | 🟡 partial | M12 M13 M14 M19 M20 O137 O233 | — |
| M25 | M₀ 由零點重構（逆泰勒／Hadamard 因子分解）推導 —— 非階梯路線 | L6 | 🔴 closed | M8 O31 O38 O136 O211 O212 | M30 |
| M26 | 乘積譜質量載體：λ_{n,m}=γ_n·μ_m 能否承載質量比（選模律為真缺口） | L6 | 🔴 closed | M6 M8 M9 M12 M14 O136 | M34 M35 M36 M38 M43 |
| M27 | Δ 結構之三-代分解（43 軌含唯一單元軌 Δ=43；餘 42=3×14） | L6 | 🔴 closed | M13 M14 M15 | — |
| M30 | M₀ 標度兩活路線（R9）之判生判死 | L6 | 🔴 closed | M6 M8 M25 O38 | M42 |
| M33 | 質量通道重立：C_f 三通道非結構 ⟹ 單一 scheme 結構通道存在性 | L6 | 🔴 closed | M5 M7 M14 O120 | M38 M40 |
| M51 | Yukawa 1-loop 反常維度第一性導出與 quasi-IRFP 判準（F7 解封；判層三可否由輸… | L6 | 🔴 closed | M50 | M52 |
| M60 | see-saw 重微中子扇區：M_ν=-m_D M_N^-1 m_Dᵀ 之結構、重扇區 CP、lepto… | L6 | 📄 registered | — | — |
| P1 | 問題1: U_i ∈ SU(12) 具體形式 (44 鏈站 × 12 維纖維, 528 = 44×12) | L7 | 🟡 partial | — | M9 O54 M56 O73 O174 O176 O253 |
| P3 | G8/σ 裁決: QCD 禁閉-退禁閉相變預言 + 禁閉弦張力 σ 連結能量泛函 (O243 R8 G8… | L7 | 🟢 closed | — | O73 O241 |
| P4 | CMB 冷斑 + A5 拓撲 | L7 | 🟡 partial | — | M22 |
| P5 | 晶格應力 + UHECR 各向異性 | L7 | ⚪ open | — | O173 O176 |
| P7 | 再電離 + 光學深度 | L7 | ⚪ open | — | — |
| P8 | H0 張力 (Hubble) | L7 | ⚪ open | — | — |
| O8 | 節點影響半徑 = 節點間距/2π = 約化波長 λ̸ = 4.1526°。 冷斑 FWHM 4.17° … | L7 | 🟢 closed | — | — |
| P11 | Little Red Dots (JWST) | L7 | ⚪ open | — | — |
| P12 | UHECR 超高能宇宙射線 | L7 | ⚪ open | O7 O110 O121 O173 | — |
| O14 | Ωb 直接由 KChain 結構推導: Ωb = 2φ⁻¹/(5(φ⁴-1)) = 2φ⁻¹/(5(3φ… | L7 | ⚪ open | — | — |
| O15 | IDCM ⁷Li/H = ηB × 2ε(1-ε) 閉合觀測 0.25%（零自由參數，ΛCDM 40 年… | L7 | ⚪ open | — | O229 |
| O18 | IDCM 預測 H(z) ∝ (1+z)^1.0 由 Dapp(ℓ) 零參數拓撲映射在 47 個 H(z… | L7 | ⚪ open | — | — |
| O28 | Planck 2013 第二冷斑 gp10 (l=32°, b=-8°) 喺 SMICA 中尺度 (4.… | L7 | ⚪ open | O5 | O52 |
| O32 | 星系旋轉曲線唔需要暗物質 — 佢係 KChain 44-site 拓撲結構嘅幾何投影， a₀ = c²/… | L7 | ⚪ open | — | — |
| O38 | κ 有獨立結構來源：κ̃² = 88 = Σγodd（觀察者維度）。ωscale = 88·H₀ 由 R… | L7 | 🟢 closed | — | M6 M8 M9 M21 M25 M30 O168 O172 **+3** |
| O39 | ⟨W⟩ 凝聚動力學 (W-Field Condensate Dynamics) | L7 | 🟢 closed | — | M3 M28 M55 O80 O84 O90 O111 O163 **+4** |
| O41 | 真空能 = 觀察者預算 (Vacuum Energy as Observer Budget) | L7 | ⚪ open | — | O45 O46 O47 O150 O151 O154 O175 O182 **+5** |
| O42 | 冷斑 A 獨立量度方案 (Independent Measurement of Cold Spot Am… | L7 | ⚪ open | — | O45 O46 |
| O45 | SMHW 小波獨立驗證冷斑 A=134.2μK | L7 | ⚪ open | O5 O7 O41 O42 | O223 |
| O46 | 多頻段穩定性 + ISW 解耦 (Multifrequency & ISW) | L7 | ⚪ open | O5 O41 O42 | — |
| O47 | R_H ↔ Ω_Λ 比例閉合 (Projection Pipeline Link) | L7 | ⚪ open | O33 O34 O41 | O143 |
| O48 | CMB 質數峰機制 (Prime Peak Mechanism) — 🟢 完整閉合 | L7 | ⚪ open | O9 O10 O31 | O256 |
| O52 | 60 節點系統性微冷/微熱檢驗 (Node Systematics) | L7 | 🟢 closed | O5 O7 O21 O25 O28 | O143 |
| O54 | O54 — 宇宙反物質豐度：反物質去咗邊？ | L7 | 🟢 closed | P1 O13 O34 O37 O53 | O69 O88 O114 O119 O120 O157 O166 |
| O60 | O60 — 星系合併歷史與中小尺度自洽性：IDCM 檢驗 | L7 | 🟢 closed | — | — |
| O62 | O62 — Λ 第一性原理推導 | L7 | 🟢 closed | O57 O61 | O66 O68 O84 O87 O89 O90 O111 O240 |
| O66 | O66 — M_comp 第一性原理（O57 移交） | L7 | 🟢 closed | O57 O62 | M4 O63 O257 |
| O68 | O68 — γ₆ 2 冪幾何來源（O57 移交） | L7 | 🟢 closed | O57 O62 O65 | O69 O216 O229 |
| O73 | ω_ring 第一性原理 | L7 | 🟢 closed | P1 P3 O72 | M2 M4 M54 M55 O74 O75 O76 O77 **+11** |
| O74 | O74 — 投影幾何與相位相移機制 | L7 | 🟢 closed | O34 O59 O73 O88 | O143 |
| O75 | O75 — 命名規範統一 | L7 | ⚪ open | O73 | — |
| O76 | z 紅移翻譯 (非膨脹紅移) | L7 | ⚪ open | O51 O72 O73 | O77 O83 O86 O91 O92 O93 O100 O118 **+5** |
| O77 | O77 — Occam 對照深化 | L7 | ⚪ open | O72 O73 O76 | — |
| O79 | O79 — Post-diction vs Blind Prediction | L7 | 🟢 closed | O1 O72 O73 | — |
| O80 | O80 — W-field Lagrangian (L_W ↔ QFT) | L7 | 🟢 closed | O37 O39 O72 | O83 O84 O86 |
| O83 | propagator → Cℓ 橋接形式成立（mode expansion + Gn(0) + 熱態）；… | L7 | 🟡 partial | O72 O76 O80 | O100 O207 |
| O84 | 真空能統一 (90/88/283.0821) + renormalization | L7 | 🟢 closed | O39 O62 O72 O80 O86 | O111 O229 O240 O241 O242 O250 |
| O86 | SM × IDCM × GR 耦合 Lagrangian | L7 | 🟡 partial | O72 O76 O80 | M55 O84 O91 O94 O100 O142 O188 O221 **+4** |
| O87 | O87 — 1496 模式物理 (或者放棄) | L7 | 🟢 closed | O61 O62 O72 | — |
| O88 | Anomaly + Fermion Representations ✅ | L7 | 🟢 closed | O54 O59 O85 | O74 O89 O114 O216 O229 |
| O89 | O89 — Mass Hierarchy + Gauge Coupling Unification | L7 | 🟢 closed | O59 O62 O85 O88 | M4 O90 O108 O114 |
| O90 | O90 — 6 Extra U(1) ↔ V_Λ = 283.0821 | L7 | 🟢 closed | O39 O62 O85 O89 | O107 O114 |
| O91 | O91 — S8 張力 (σ₈ Normalization) | L7 | 🟢 closed | O10 O76 O86 | O92 O93 |
| O94 | O94 — SESSION START | L7 | 🟢 closed | O86 | — |
| O100 | O100 — C_ℓ → P_3D(k) 逆投影算符 (Inverse Projection Opera… | L7 | 🟢 closed | O76 O83 O86 O99 | O128 O133 O141 |
| O103 | O103 — SESSION START: N_gen=3 機制推導 | L7 | 🟢 closed | O56 O59 O95 O110 | O229 |
| O107 | 6 extra U(1) 物理意義 | L7 | 🔴 closed | O85 O90 O96 | O114 |
| O110 | O110 — SESSION START: 宇宙資訊出納運作流程 | L7 | 🟡 partial | — | P12 O103 O108 O163 |
| O111 | O111 — V_Λ 殘留閉合 (Δ, 19 機制, γ VEV 穩定性) | L7 | ⚪ open | O39 O62 O84 | — |
| O112 | O112: 968 ↔ T_CMB 交叉驗證 | L7 | 🟢 closed | — | — |
| O114 | O114 — SU(12)→SM 完整粒子物理現象學鏈 | L7 | 🟢 closed | O54 O85 O88 O89 O90 O107 O108 | O115 O116 O118 O122 O123 O124 O125 O126 **+9** |
| O115 | O115 — SM/QM/ΛCDM 完整框架替代的完備性檢查入口 | L7 | 🟡 partial | O1 O114 | M1 O120 O138 O139 O208 O209 O210 O212 **+1** |
| O116 | 非膨脹框架無需 freeze-in/freeze-out — DM 豐度是 KChain Σγ 能量的幾… | L7 | 🟢 closed | O1 O114 | O163 O165 |
| O118 | 高 z DESI 殘差：局部阻抗修正 | L7 | 🟢 closed | O1 O51 O73 O76 O114 | O71 O141 |
| O119 | 正電子超出 (AMS-02)：W-field 衰變通道 | L7 | 🟡 partial | O36 O37 O54 O67 | O163 |
| O121 | 黑洞熵微態計數：IDCM 中的黑洞解釋 | L7 | ⚪ open | O33 O73 O76 | M2 M3 M6 P12 O151 O185 O222 O241 **+3** |
| O125 | v9.0 散射振幅推導 (連續 φ⁴ + dim-reg) 在 v10.0 非膨脹框架中整體失效 (6 … | L7 | 🟢 closed | O1 O114 | — |
| O126 | v9.0 runtimeisa 推導在 v10.0 大部分失效 (膨脹機制鏈全斷) — 需重建而非遷移;… | L7 | 🟢 closed | O1 O114 | O222 |
| O127 | O127 — 宇宙網各向異性 ξ(s) | L7 | 🟢 closed | O1 O114 | — |
| O129 | O129 之 σsync 係 v9.0 諧波尺度變異數算子 σsync²(Rn) = ∫ ξ(s)·W(… | L7 | 🟡 partial | O1 O114 | — |
| O130 | v9.0 wavelettoolbox/ 只有方法層 + 純結構骨架遷移 (P: γn=4sin²(πn… | L7 | ⚪ open | O1 O114 | — |
| O132 | v9.0 redshiftevolution/01deriveevolution.py（180 行，唯一… | L7 | ⚪ open | O1 O114 | — |
| O134 | v9.0 cy3topologicaloperator.md (304 行) 喺 v10.0 非膨脹框架… | L7 | 🟢 closed | O1 O114 | O185 |
| O143 | 相位選擇機制：從現象學到結構推導 (Phase Selection Mechanism) | L7 | 🟢 closed | O34 O47 O52 O74 | O150 O151 O217 O222 O223 O252 |
| O148 | 真空預算雙標度閉合審計 (Dual-Scale Vacuum Budget Closure) | L7 | 🟢 closed | — | O152 O153 O163 O218 O240 |
| O157 | 能量泛函第一原理 (邊界條件能量泛函) | L7 | 🟢 closed | O54 O142 O144 O152 O155 O156 | O159 O160 O182 O193 |
| O163 | DM 真身：觀測約束先導 (DM Identity: Observational Constraints… | L7 | 🟢 closed | O37 O39 O110 O116 O119 O148 | O164 O165 O171 |
| O166 | T_CMB 絕對值: 世界環熱力學量 (Absolute Value of the CMB Temper… | L7 | 📄 registered | O54 O82 O164 O165 | O168 O172 |
| O167 | CMB 家族 H₀ 真張力 (H3): 早宇宙尺度 (The Real H₀ Tension) | L7 | 🟢 closed | O11 O73 O164 | O169 O170 O171 O232 |
| O170 | 問題記錄: 本徵徑向距離 (Phase-Depth Distance) — D_H 嘅 IDCM 定義 | L7 | 📄 registered | O34 O76 O78 O159 O167 | O71 |
| O173 | 問題記錄: 應變能循環閉合 — 星系創造/吸收鏈 | L7 | ⚪ open | P5 O140 O159 O161 | P12 O174 O175 O176 O177 O179 O181 O253 |
| O179 | 問題記錄: 新節點出現機制 — 4^{−ℓ} 層級點樣產生新星系位置 | L7 | ⚪ open | O173 O174 | O183 O252 O257 |
| O184 | 「冷斑到 dodecahedron 3-fold 軸距離 15.109° ≈ 60°/4」係座標系依賴假… | L7 | 🟢 closed | — | — |
| O186 | TRGB 負偏移與 Miras 正偏移的 ± 符號 = 能量流方向（收縮向內 / 膨脹向外），4:1 幅… | L7 | 🟢 closed | — | — |
| O212 | 錨定理 (Anchor Theorem) | L7 | 🟢 closed | O38 O73 O115 O171 O200 O204 | M1 M2 M3 M4 M6 M25 O213 O221 **+6** |
| O214 | 物質/暗物質/真空能定義統一（宇宙能量預算比較之先決條件） | L7 | 🟢 closed | O206 | O215 O256 |
| O216 | Δn_color 色荷纏繞 (Color-Charge Winding) | L7 | 🟢 closed | O68 O88 O137 O209 | M1 M5 M7 O251 |
| O221 | 連續化層：低能極限過渡 (Continuum / Low-Energy Limit: GR & QM 還… | L7 | 🟡 partial | O86 O138 O139 O140 O202 O210 O212 O213 | O188 O222 |
| O223 | 「node 0」係規範標籤（頂點傳遞），但拓撲位元圖案唔係規範不變量（60 anchor → 30 個相… | L7 | 🟢 closed | O45 O140 O143 O171 O182 O213 | M3 O222 |
| O232 | 恆星年齡下界 vs IDCM 因果視界 (rendering window) — 13.8 Gyr 宇宙… | L7 | 🟢 closed | O51 O73 O167 O213 | — |
| O240 | 真空能閉合攻堅: V_Λ 鏈審計 + 5 殘餘 (Δ/19/γ-VEV/V_Λ-SSB) + 標籤審計 | L7 | 🟢 closed | O39 O41 O62 O84 O86 O148 O212 | O242 O243 |
| O243 | 三重相變 No-Go 盲測: 真空一階/二階/拓撲相變結構排除 + Gemini 反駁 | L7 | 🟢 closed | O39 O41 O121 O204 O212 O213 O240 O241 **+1** | — |
| O253 | HI→H2 相變瓶頸與宇宙恆星形成率衰減 — 轉換效率算子身份及宇宙時間演化 | L7 | 🟡 partial | P1 O121 O173 O210 | — |
| O254 | 晶體拓撲同步 — 兩塊分離晶體之間嘅拓撲非局域同步(共享陳數)可行性 | L7 | 📄 registered | P14 | O255 |
| O255 | c 結構上限 → no-signaling: 色散結構必然 v≤c, 非時空公設 | L7 | 🟡 partial | O73 O254 | — |
| O257 | 1/76 log10 修正機制: 點解 M_comp = M_pl·10^{-(1/γ₆−1/76)} … | L7 | 🟡 partial | P6 O66 O121 O179 O212 | M4 |
| M3 | Ω 比例硬性鎖定：Ω_b=3/60、Ω_dm=16/60、Ω_Λ=41/60（只開不推） | L7 | 🟡 partial | M2 O39 O121 O212 O215 O223 | M22 M55 |
| M17 | v11 M17 — CMB 大尺度異常：由觀測清單出發的零參數預言檢驗 | L7 | 🔴 closed | — | M22 |
| M22 | 觀測場層：結構常數 → 天空場投影（原初譜 IR 端、宇稱／手性、低方差通道） | L7 | 🟡 partial | M3 P4 M6 M12 M15 M16 M17 | M24 |
| M58 | 多凝聚相對相位之宇宙學演化與 CP 之源：θ 之 EOM、缺陷譜、δ_CKM/δ_PMNS 可否由同一 … | L7 | 📄 registered | — | — |
| O71 | O71 — Σm_ν 實驗驗證（O57 移交）— 更新版 | L8 | 🟢 closed | O49 O51 O57 O63 O118 O169 O170 | O72 O141 |
| O72 | O72 — K_Chain ⊗ K_Tree 現實性 | L8 | 🟢 closed | O1 O71 | O73 O76 O77 O78 O79 O80 O83 O84 **+3** |
| O78 | O78 — 觀察者 re-framing (90/88 形而上學?) | L8 | ⚪ open | O34 O72 | O170 |
| O85 | SU(12) → SM Breaking Chain | L8 | 🟢 closed | O72 | M4 M5 O88 O89 O90 O107 O108 O114 **+3** |
| O92 | O92 — KiDS-1000 弱透鏡 S8 驗證 | L8 | 🟢 closed | O76 O91 | O93 O128 |
| O93 | O93 — Cosmic Chronometers H(z) 驗證 | L8 | 🟢 closed | O76 O91 O92 | — |
| O124 | v9.0 推導在 v10.0 中失效（存活率 5/13，驗證空洞：15/15 PASS 全屬自指或恆真）… | L8 | 🟡 partial | O1 O114 | M5 M8 O229 O244 O250 |
| O128 | σ8 歸一化驗證 | L8 | 🟢 closed | O92 O99 O100 | — |
| O141 | O141 — 數據源偏好分析 (Data Source Preference Map) | L8 | 🟡 partial | O51 O71 O76 O100 O117 O118 O140 | — |
| O150 | 正確算子 = I-covariant 局部取樣算子 𝒫₆₀fi = (Kσ f)(n̂i)，形式零自由參… | L8 | 🟡 partial | O7 O34 O41 O143 O159 O182 | — |
| O151 | 全息信道容量 (Holographic Channel Capacity) | L8 | 🟢 closed | O41 O121 O142 O143 O146 O147 | O152 O153 O154 O185 O218 O249 |
| O153 | 降級數字重新研究 (Legacy Numbers Redig)：CLT、N_h、42、domain_EW… | L8 | 🟡 partial | O34 O73 O95 O140 O142 O148 O151 O152 | O154 |
| O154 | 常溫超導體預言 (Room-Temperature Superconductor Prediction)… | L8 | 🟡 partial | P14 O34 O41 O59 O61 O137 O140 O149 **+3** | — |
| O158 | ×41 聚類算子驗證 (N_d ± k·N_gen 家族) | L8 | 🟡 partial | — | O160 |
| O165 | e⁻ⁿ 權重嘅本體: κ 閘極「比較尺」嘅起源 (Origin of the Exponential V… | L8 | 🟢 closed | O116 O163 | O166 O168 |
| O168 | 問題記錄: G 嘅結構推導 vs 最後輸入審計 | L8 | 🟡 partial | O38 O53 O165 O166 | M10 |
| O172 | 問題記錄: v_SM 機制詮釋攻堅 — 88×71×(1−2/1575) 結構強迫 | L8 | 🟢 closed | O34 O37 O38 O39 O40 O138 O147 O166 | — |
| O175 | 問題記錄: 正式熵定理 (寫入-耗散平衡) | L8 | 🟢 closed | O7 O41 O173 | O177 O180 O181 O182 |
| O176 | 問題記錄: 觀測裁決跟進 (O173 R1-R4 執行) | L8 | 🟢 closed | P1 P5 P15 O173 | O199 |
| O177 | 問題記錄: 池/圈 = 364 算子身份 (Pool-Turnover Operator Identit… | L8 | 🟢 closed | O173 O175 | O181 |
| O180 | 問題記錄: 相位繞數 → 空間投影嚴格場論翻譯 (D15) | L8 | ⚪ open | O175 | O183 O203 O206 O252 O256 |
| O182 | 問題記錄: 88 格幾何 (B₅ 補集) — 11/45 轉正嘅數據缺口 | L8 | 🟢 closed | O41 O157 O175 | O150 O217 O223 |
| O185 | IDCM ↔ 弦論家族結構對應（全弦論/M理論/AdS-CFT） | L8 | 🟢 closed | O121 O134 O137 O147 O151 O222 | — |
| O188 | IDCM ↔ LQG 結構對應 | L8 | 🟡 partial | O86 O213 O221 O222 | O245 |
| O189 | IDCM ↔ 細胞自動機結構對應 | L8 | 🟡 partial | O222 O231 | — |
| O190 | 問題記錄: RS1 vs 晶格傳輸模型 (Randall–Sundrum ↔ K_Chain Latti… | L8 | 🟢 closed | O140 O159 O161 | O191 O193 |
| O191 | 問題記錄: 數場定律形式化 (Number-Field Law: F_m − 1 家族與二模量定理) | L8 | 🟢 closed | O159 O161 O190 | O192 |
| O199 | 觀測錨: TDE 延遲噴流喺 Lcrit ≈ 0.02 LEdd 發射（Goodwin & Mummer… | L8 | ⚪ open | O73 O171 O176 O197 O201 O203 | M10 |
| O203 | W 場同步速率: R_world 嘅缺失維度 (Sync Rate & the R_world Stru… | L8 | 🟢 closed | O51 O73 O140 O164 O169 O180 O201 | O199 O206 |
| O206 | 逐模式頻率 (Per-Mode Frequency: Breaking the Common-Frequ… | L8 | ⚪ open | O51 O136 O159 O169 O180 O203 | O207 O214 O215 O229 O233 O247 O249 |
| O208 | 驗證架構標準 (Verification Architecture) | L8 | 🟢 closed | O115 | O209 O210 O211 O213 O218 |
| O213 | 動力學層：世界演化方程（World Dynamics） | L8 | 🟢 closed | O115 O208 O210 O212 | M6 O188 O217 O221 O223 O232 O241 O243 |
| O217 | O217 SESSION_START — 4-正則必要性 | L8 | 🟢 closed | O137 O143 O182 O213 | — |
| O218 | IDCM 有咗單一可執行嘅目錄身份判準 —— 一個純函數 criterion(候選式, 目標, 容差; … | L8 | ⚪ open | O137 O148 O151 O200 O201 O204 O208 | — |
| O219 | 輸入：O137 docs/36 §十二 審計項 A3 — 「docs/19 §發現 2 之 pt↔mod… | L8 | ⚪ open | O53 O137 | — |
| O222 | 求值語義層：Lazy Load → 量子態 (Evaluation Semantics: Lazy Lo… | L8 | 🟡 partial | O41 O121 O126 O138 O143 O210 O212 O221 **+1** | M54 O185 O188 O189 O224 O225 O226 O227 **+2** |
| O224 | amplitude／複相位層之構造（Complex-Phase / Amplitude Layer） | L8 | 🟡 partial | O222 | — |
| O225 | 機制層 Born 權重／概率結構之強制（Mechanism-Level Born Forcing） | L8 | 🟡 partial | O222 | — |
| O226 | 回滾與退相干之時間結構（Rollback & Decoherence Time Structure） | L8 | 🟡 partial | O222 | — |
| O227 | 連接通道：對映表、無信號與糾纏熵（Mapping Channel / No-Signalling） | L8 | 🟡 partial | O222 | — |
| O228 | 求值語義之資源幾何與最小性（Resource Geometry & Minimality） | L8 | 🟡 partial | O222 | — |
| O229 | μ² 與 B = 4 在粒子對賬中之具體實現（μ² & B=4 in Particle Accounti… | L8 | 🟢 closed | O15 O68 O84 O86 O88 O95 O103 O113 **+4** | — |
| O233 | C_f 結構身份：生成器 hunt → 鋸齒/Z₂ → lepton 槽 n≡1 (mod 4) | L8 | 🟡 partial | O120 O137 O206 | M19 M23 O234 O235 |
| O235 | 「Cf 鋸齒嘅 Z₂ = tick 宇稱（時間處理）」假説：值層嚴格形式 ⚰️ 假咗；pattern/機… | L8 | 🟡 partial | O233 | O236 |
| O244 | FSR-QFT 費曼圖求值與通用張量 (承接 O137 R23 尾巴) | L8 | 🟢 closed | O124 O137 O140 | — |
| O245 | 2I ⊂ SU(2) finite-subgroup 身份驗證（IDCM↔LQG 升格收斂） | L8 | 🟢 closed | O188 O222 | — |
| O247 | 天然污染階梯：三水平簇生成規則 + 核子原子層缺口 + 相位同步污染框架 | L8 | 🟡 partial | O64 O136 O206 O239 | O248 |
| O249 | 觀測飽和容量 (Observation Saturation Capacity) | L8 | 📄 registered | O147 O151 O206 | — |
| O250 | 重整化次數與 K-Tree 關聯性：IDCM-native running 階數對應探針 | L8 | 🟡 partial | O84 O124 O139 O156 O231 | — |
| O252 | 視線遮蔽算子 τ(v): 世界環幾何 → 視線光深 (零新常數, 盲測 dip) | L8 | 🟡 partial | O143 O179 O180 | — |
| M10 | 存在性 vs 合法性：threshold functional（合法 = 全通道 x<0 ∧ 面型守恆） | L8 | 🟡 partial | M4 M5 M7 O137 O168 O199 | M1 |
| M31 | 記錄層級審計（三層量標註／§二十四 措辭／三層 λ 搬字全庫掃描） | L8 | 🟢 closed | M14 | — |
| M42 | 四維光滑結構層：2026 OpenAI 四維光滑 Poincaré 反例群（Khovanov／單極子）能… | L8 | 🔴 closed | M6 M8 M12 M30 M38 M39 M40 M41 | M43 |
| M53 | IR／跨標度外推層（M50 殘留 E：M50 全結論皆 matching scale；M51 判跑動→固… | L8 | 📄 registered | — | — |
| M54 | 抗性判別層：真空「恆在計算」抑或「有 demand 才計算」（forcer 存在性） | L8 | 📄 registered | M2 M6 M16 M50 O73 O222 | M56 |
| M55 | tick 成本守恆：Λ_eff 之率層（每 tick 最小 bit 成本 × tick 數） | L8 | 📄 registered | M3 M6 M16 O39 O73 O86 O201 | M56 |
| M56 | 跨版本缺口整合與求解編排（v10 P/O ↔ v11 M 單一帳） | L8 | 📄 registered | P1 P15 M54 M55 | — |
| O2 | Planck 三地圖 (SMICA/NILC/Commander) 確認 F₆=277.7μK 熱斑 @… | — | 🟡 partial | — | — |
| O6 | 節點 57 (對徑點, hop=8, 冷色) 喺 4.17° 平滑係 +8.21 μK (正溫) —「冷… | — | 🟢 closed | — | — |
| O7 | 32 條阻挫邊（16 冷-冷 + 16 熱-熱）完全由奇面數結構決定：20Δ-□ + 12⬠-□ = 2… | — | 🟢 closed | — | P12 P14 O45 O52 O150 O175 |
| O9 | CAMB 高ℓ峰 (1129/1427) 係殘餘假峰；真實觀測 (Planck/SPT-3G/ACT D… | — | ⚪ open | — | O48 |
| O10 | Planck 2018 binned 真峰只有 5 個 — 對應 IDCM 質數位置 {1,2,3,5,… | — | 🟢 closed | — | O48 O91 O155 O171 |
| O11 | 「Maser +1.80% 偏移」= 0.44σ 統計漲落 + peculiar velocity 模型… | — | 🟢 closed | — | O167 |
| O12 | 2026 年止 ³He/H primordial 觀測分辨唔到 IDCM (9.76×10⁻⁶) vs … | — | 🟡 partial | — | — |
| O13 | n/p = γ₇/γ₂₀ = 0.142618 (0.17%) 係結構常數比，唔係 freeze-out… | — | ⚪ open | — | O54 |
| O16 | Cepheid 週光關係 (PL) 由 KChain 44-tone 振盪器基本模式 (n=1) 嘅投影… | — | 🟡 partial | — | — |
| O20 | EE 極化峰由 KChain 速度模式投影直接生成：整數部分為純等差數列（公差 L₄=7），相位為半節點… | — | ⚪ open | — | — |
| O31 | IDCM ξ(s) 零點精確位於半整數諧波干涉節點 sn = λsync/(n+0.5)，建立 88 不… | — | 🟢 closed | — | M25 O48 |
| O33 | 誠實標記問題：未被投影機制的必然性 | — | 🟢 closed | — | O47 O121 |
| O34 | 觀察者算子與內觀程序（Observer Operator & Introspection Program… | — | 🟢 closed | — | P2 M9 O47 O54 O55 O56 O74 O78 **+8** |
| O36 | W-Field 共振響應動力學（Resonance Response Dynamics） | — | ⚪ open | — | O119 O241 O242 |
| O37 | W-Field 完整 Lagrangian 建構 (W-Field Lagrangian Constru… | — | 🟢 closed | — | M28 O54 O80 O119 O144 O163 O172 O207 |
| O40 | W-Field 剩餘未閉合項目攻堅 (W-Field Remaining Unclosed Items) | — | ⚪ open | — | O144 O172 |
| O51 | K_Chain 有冇起始？(Origin of K_Chain) | — | 🟢 closed | — | O71 O76 O118 O141 O169 O203 O206 O232 |
| O82 | O82 — SESSION START (已閉合) | — | 🟢 closed | — | O166 O207 |
| O95 | Nd = 44 係唯一滿足所有結構約束嘅自然數 (7 層獨立證明 L1-L7; N=1..200 窮舉 … | — | 🟢 closed | — | O103 O153 O229 |
| O96 | O96 — SESSION START (已閉合) | — | 🟢 closed | — | O107 O109 O144 |
| O97 | O97 — SESSION START | — | 🟢 closed | — | — |
| O98 | O98 — SESSION START | — | 🟢 closed | — | — |
| O99 | O99 — 光實質不存在 (Light as Ontological Fiction) — 已閉合 | — | 🟢 closed | — | O100 O128 |
| O101 | Session Summary — 2026-08-28: O100-O113 重排 + O101 正式… | — | 🟢 closed | — | — |
| O102 | O102 | — | ⚪ open | — | — |
| O104 | o104_i_star_d_app_bridge — SESSION START (已閉合) | — | 🟢 closed | — | — |
| O105 | o105_pi144_structure — SESSION START | — | ⚪ open | — | — |
| O106 | o106_i_star_decomposition — SESSION START | — | 🟢 closed | — | — |
| O109 | O109 — SESSION START | — | ⚪ open | O96 | — |
| O113 | O113: 88/90 → σ8 Lagrangian 入口 | — | 🟢 closed | — | O229 |
| O117 | O117 — SESSION END (2026-09-01) | — | ⚪ open | — | O141 |
| O147 | 528 全息信道嘅結構必要性 | — | 🟢 closed | — | O151 O152 O172 O185 O249 |
| O149 | 群速度鎖定（v_g Locking）：由 K_Chain 色散結構推出混合角 | — | 🟡 partial | — | O152 O154 |
| O196 | k_odd 主導閉合: 11-adic 證明 + D_n 增長閉式 + 觀測對應裁決 | — | 🟢 closed | — | — |
| O197 | δ̂ × δ_env 合成卷積 (Density Fluctuation Synthesis) | — | 🟢 closed | — | O199 |
| O200 | 維度收束: 有量綱 → 無量綱（Dimensional Collapse） | — | 🟡 partial | — | O212 O218 |
| O204 | W-field 唔係新引入嘅基本場 —— 佢係 Kchain (形狀/相位扇區) ⊗ Ktree (標度… | — | 🟢 closed | — | M1 M2 M28 O207 O212 O218 O229 O241 **+2** |
| O258 | m_ββ Majorana 相位理論: 由 dim-5 算符推導 (α,β) 相位結構, 帶 [6.10… | — | ✖ retracted | — | — |

## 四、方法與局限（必讀）

```text
① 邊只由記錄自報嘅 前置／prereq／來源／§依賴 欄抽取 —— 冇寫就冇邊，唔補推。
② 96 個主題 in-degree = 0（前置欄空白或真係種子）；
   其中連 來源 都空白者，層級標 `—`。
③ 全圖有 2 個非平凡強連通分量（互相引用）；層級取 SCC 凝聚後最長路。
④ 落層三級：對照表（P／M 表）→ 標題關鍵詞 → 上游繼承（取最高有層上游，不 +1）。
   第 3 級係自動推得，非人工核定 —— 引用前請以本表逐行核。
⑤ 本表只含【主題↔主題】，不含數值推導鏈；數值見各記錄 scripts/data。
```
