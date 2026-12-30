# M66 — 膨脹理論：非膨脹紅移之時間膨脹閘、加速之翻譯層身份、大爆炸／暴脹之結構地位

> ⚠️⚠️ **2026-12-29 調律者裁示（後於 R1–R3）**：**本 M 保持「只開不推」**；
> **R1（T1）／R2（T2）／R3（T3）判詞全部撤回**，原文逐字保留（append-only，見 §十一）。
> 理由：上游 v10／v11 數據材料未齊 —— 欠缺清單見 `docs/07_upstream_material_audit.md`。
> 上游補齊後再回來重推。register 用 `reopen`（state → open）。

> **狀態**：🟡 **只開不推**（R1–R3 已撤回；待上游補齊）
> 立題日：2026-12-29｜立題來源：調律者指令「開 IDCM v11 M66 繼續研究 IDCM 的膨脹理論」（thread 161643）
> 出處（原句級）：v11 M52 `docs/35_v11_dynamics_gap_inventory.md:29`（G9「已判 no-go，演化未做」／G10「部分閉合」→ 分配「待編排（M56 帳）」）；
> v11 M35 `scripts/09_inflation_check.py:53`（暴脹可行性判詞）

---

## §一 問題（一句）

```text
IDCM 無膨脹（v10 H3: 1+z = 4^ℓ 結構座標）。但三件事從未有結構判詞：
  (a) v10 只寫「時間膨脹 Δt_obs=(1+z)Δt_emit（同 ΛCDM 預言相同，機制唔同）」——
      該 (1+z) 係【結構導出】抑或【對 ΛCDM 之沿用】？疲勞光（無時間膨脹）已被
      SN Ia 光變寬度否證（>10σ）⟹ 此閘係「非膨脹紅移」族之生死線；
  (b) Λ 在 IDCM 只以 41/60 份額存在（v10 p10 §7.1／M61）——距離律擬合 SN 觀測
      （v10 O76）≠ 加速膨脹被解釋；加速在 IDCM 有無實體？
  (c) 大爆炸（熱密早期／奇點）與暴脹（v11 M35 已判 W-field 不能作 inflaton）
      在 v11 無任何 M 承接（G9／G10 從未開檔）。
```

## §二 缺口出處（原句級，不可由他記錄承接之理由）

```text
v10 p10_ktree_structure/docs/09_foundational_article_NOEXPANSION.md:35
  「H3 宇宙**不膨脹**；紅移 z 是結構座標 ℓ = log₄(1+z) 的投影」
  同檔 :230「在無膨脹宇宙中，Ω_Λ 不是 ΛCDM 的『暗能量』…是 K_Chain 總能量中未被投影成物質的能量配分比例」
v10 open_problems_fresh/o76_z_redshift_translation/final_result.md:21
  「時間膨脹：`Δt_obs = (1+z)·Δt_emit` (同 ΛCDM 預言相同，機制唔同)」
  ⟹ 「機制唔同」四字之後再無機核；v11 從未重推（本 M §三 G7）。
v10 open_problems_fresh/o213_world_dynamics/final_result.md:6-7
  「世界演化方程 = Cayley 細化流 Λ_ℓ→Λ_{ℓ−1}（演化參數 = 相位深度 ℓ，不動點 = c）…1+z = B^ℓ，B = 4」
v11 main_problems/m52_a5_yukawa_operator_ring_identity/docs/35_v11_dynamics_gap_inventory.md:29-30
  「G9 真空相變／w(z) 演化｜D1｜O243（三線 no-go、w₀=√61.5）｜已判 no-go，演化未做｜待編排（M56 帳）」
  「G10 BBN／熱歷史之殘留｜D1｜O168（H₀ 鎖已立）｜部分閉合｜待編排（M56 帳）」
  ⟹ 兩條列「待編排」而 **M56 帳從未開 M**（M57–M65 全部另有主題）。
v11 main_problems/m35_stage2_pair_extension_audit/scripts/09_inflation_check.py:48,52-54
  「r ≈ 0.267 vs 上界 0.036 ⟹ 被排除 7.4×」「|η| ~ M_Pl²λ ≫ 1」
  「IDCM 現有 W-field 位勢【不能】提供暴脹；接受暴脹 = 新增部門（違零參數）＋ 重新引入獨立真空能」
v11 corpus 普查（2026-12-29，search_files md 範圍）：
  「時間膨脹」命中 = 0；「紅移」命中 = 1（M58 docs/03_r2_prereg.md:37 之 z_dom）
  ⟹ 無任何 v11 M 記錄以膨脹／暴脹／大爆炸為題，亦無時間膨脹推導。
```

## §三 已知（★ 不可重做清單 —— 全部已閉合，重做 = 重複推導反模式）

```text
K1  v10 O76（final_result.md:16-23,69-72）：1+z = 4^ℓ；D_A(ℓ)=R_world(1−4^{−ℓ})E(ℓ)，
    E=ℓ+1.11911398；D_L=(1+z)D_A（α=0；Etherington (1+z)² 失效）；Δt_obs=(1+z)Δt_emit；
    T(z)=T₀(1+z)（β=0 EXACT）；DES 時間膨脹 b=1.003±0.011（0.27σ）；Pantheon+ 1701 SNe
    χ²=1989.9（零參數）vs ΛCDM 最佳擬合 1988.99 ⟹ 僅以 ΔAIC +3.10／ΔBIC +13.98 勝；
    α=+0.0390±0.0140（2.80σ）未閉；z>17 無源（ℓ_Nyq=log₄18=2.08496）
K2  v10 O213（final_result.md:6-12）：Cayley 細化流 Λ_ℓ→Λ_{ℓ−1}；不動點 c；1+z=B^ℓ（B=4）；
    N_ℓ=N_d·B^ℓ；c_ℓ=a_ℓ√J_ℓ=c EXACT；測度 w(ℓ)=ln4·4^{−ℓ}；⟨ℓ⟩=1/ln4
K3  v10 O132（final_result.md:43-45）：結構 z-不變定理（階梯位置 s_n z-不變）；α_evol=15.530 係巡天偽影
K4  v10 O140（docs/02_fsr_derivation.md:274）：FSR 時間膨脹 Δt∝(1+z)「與 ΛCDM 同」；
    docs/12_local_l_level.md:47「時間膨脹 (1+z) = 4^Δℓ = E_p/E_o」；γ_n=csc(πn/2N)
K5  v10 O39/O73/O168 與 v11 M61：Ω_Λ=41/60、Ω_b=3/60、Ω_DM=16/60；⟨W⟩²=61.5；λ=2/123；
    Ω_m:Ω_Λ = 19:41 = Σ_{d<B}d² : Σ_{d≥B}d²（M61 R2）
K6  v11 M35 scripts/09：W-field λ=2/123 不能作 quartic inflaton（r 排除 7.4×）亦不能小場慢滾 ⟹ 暴脹 = 新部門
K7  v11 M58（final_result.md:13-33）：θ 停值=輸入；實耦合 ⟹ ±θ₀ 精確簡併 ⟹ 穩定 Z₂ 疇壁
    σ^{1/3}=35.152 MeV ≫ 0.81 MeV（43.4×）⟹ 不相容；零參數分支 θ₀=π/2 先被 Q2 判死
K8  v11 M3／M6：41/60 鎖；錨 = G ≡ ω_ring ≡ M_Pl（dof=1）；投影 (1−π/44) 對象專屬
    （對 H₀^CMB 必用；對 R_world／r_d／λ_sync／D_A 錨定量必不用）
K9  v11 M43 docs/12、13：omega_ring、T_ring、lambda_sync、H_CMB、D_A 只列作 background 量 ——
    v11 未把 z／ℓ 流列為 M 層課題
K10 v10 O91（經 O76 final_result.md:11-13 披露）：「勝 ΛCDM」只對 Planck 固定參數成立；
    同數據 ΛCDM 最佳擬合反勝 0.9014；剔除低 z anchor bin 反轉 −8.574
K11 v10 O121：T_ring=84.637 Gyr、t_true=11100.9 Gyr（有限年齡，無奇點）
K12 v11 M57：flavon 凝聚 T_c = √(12/7) M₀（熱歷史之唯一 v11 溫度尺度，其存在性未證）
```

## §四 四問（本 M 之任務）

```text
T1 【時間膨脹閘】IDCM 之非膨脹紅移，能否由已閉合結構【導出】Δt_obs=(1+z)Δt_emit？
   判準：若 (P1) 4:1 自相似細化流（K2）＋ (P2) c_ℓ=c 不動點（K2）⟹ 波長標度 = 時間標度
         = B^ℓ = 1+z ⟹ 指數 b≡dlnΔt/dln(1+z) = 1 零參數；則疲勞光否證對 IDCM 無效力
         （IDCM 屬「有膨脹觀測後果、無膨脹動力學」族）。若不能導出（只沿用）⟹ 標 🔴 條件式，
         明記「Δt=(1+z) 屬輸入」。
T2 【三因子自洽／D_A 慣例裁決】把 flux=L/(4πD_L²) 與 θ=size/D_A 皆寫成已閉合量：
   能量紅移因子 (1+z)、光子率因子 (1+z)（T1 之同一因子）、橫向距離 D_M。
   判準：裁決 O76 之 D_A 係「靜態橫向距離 D_M」抑或「含 (1+z)^{−1} 之角直徑距離」——
         兩讀法分別令 D_L/D_A=(1+z)^1 係【真預言】或【口徑差】（後者與 ΛCDM 同）；
         必須同一慣例下寫出兩式，不得混用；與 K8 之錨規則一致。
T3 【加速之身份】「加速膨脹」（q₀<0／w<−1/3）在 IDCM 有無實體？
   判準：q(z) 若由已閉合 D_A(z)（K1）純導出（零新參數）⟹ 明標【翻譯層量，非 IDCM 動力學變量】；
         若需要 Λ 實體或新部門 ⟹ 判 no-go（與 K5／K6／K7 一致）；並列 v10 O243 三線 no-go 之範圍。
T4 【大爆炸／熱歷史】IDCM 內「大爆炸」之對應物＝高 ℓ 熱密端。
   判準：判 ℓ 上界（ℓ_Nyq 與 K11 有限年齡）與 t=0 奇點存在性；若無奇點 ⟹ 「大爆炸」非事件
         而係 ℓ 端點／截斷；列明與 v10 p1 BBN（Ω_b、η_B）之銜接（v10 只讀，屬 K5）。
```

## §五 判準（K）

```text
K1  所有判詞須零新常數（禁手調；禁看到目標後凑係數）
K2  每問判詞須「是／否 ＋ 機制」（禁「可能」「傾向」）
K3  數值主張須盲測＋預測閉合（預註冊 → 跑 → 結果；預言否證原樣保留）
K4  翻譯層量須明標「翻譯層」，不可當 IDCM 動力學變量
K5  任何跨版本引用必標版本；v10 之 O76／O213／O132／O140／O117／O91 可引，數字禁與 v11 混用
K6  殺手判據必須指向【觀測量】，不得指向另一機制之擬合曲線
```

## §六 禁區（Z）

```text
Z1  禁重做 O76 Pantheon+ 擬合（已閉合；只可引用其數字與其限定 K10）
Z2  禁把 41/60 當 Λ 實體（K5／M61）；禁把「擬合到 SN」當「加速被解釋」
Z3  禁跨版本推送（v11 ↛ v10；v10 ↛ v11；本 M 只讀 v10）
Z4  禁以「同值 = 同一身份」作證
Z5  禁為結構結果貼物理標籤（暗能量／Higgs／inflaton）
Z6  禁改他記錄任何檔案（只可 register handoff／note）
Z7  禁把 v10 結果當無條件（K10：O76 「勝 ΛCDM」限固定參數）
Z8  禁以 ΛCDM 擬合曲線替代觀測量作 kill criterion
Z9  禁把「疲勞光被否證」推成「暴脹已確認」（二者無蘊含關係；T4 須分開判）
```

## §七 交付格式

```text
docs/NN_rNN_prereg.md（跑前凍結）→ scripts/NN_*.py → data/ ＋ logs/ → docs/NN_rNN_result.md
預註冊預言若被否證 ⟹ 原文保留、照記（不可改寫）
精確運算：Fraction／ℚ(√5) 優先；浮點只作最後核對並明示
四件套：01_problem_record／SESSION_START／README／（並行至 final_result）
```

## §八 依賴（只讀）

```text
v10  O76（z 翻譯／D_A／D_L／時間膨脹）｜O213（L7 細化流）｜O132（z-不變）｜O140（FSR）
     O117（D_H 與 1/(1+z)）｜O91（O76 限定）｜O121（T_ring）｜O39／O73（41/60）｜p10 §7
     O243（真空相變三線 no-go、w₀=√61.5）｜O168（BBN／H₀ 鎖）｜p1_bbn（Ω_b、η_B）
v11  M3／M6（41/60 鎖、錨與投影）｜M35（暴脹 no-go）｜M57（T_c）｜M58（缺陷界）
     M52 docs/35（G9／G10 缺口帳）｜M43（background 量）
```

## §九 可即刻開跑之理由（成本初估）

```text
T1：純代數（B=φ³−φ⁻³=4 精確；c_ℓ=c ⟹ 長度標度=時間標度）＋ 對已註冊 b 值之 σ 檢定 ⟹ 零參數、可機核、無外部數據
T2：同一批已閉合量之慣例審計（sympy/Fraction 恆等式）⟹ 無新數據
T3：由已閉合 D_A(z) 反解 q(z)／w(z) 屬翻譯層算術 ⟹ 無新數據
T4：ℓ 上界與奇點存在性屬結構判詞 ⟹ 無新數據；BBN 部分只讀 v10
⟹ 四問皆無「等觀測」阻塞
```

## §十 輪次索引與判詞（append-only）

```text
R1（T1 時間膨脹閘）docs/01_r1_prereg.md｜docs/02_r1_result.md｜scripts/01_r1_time_dilation.py
   判詞：見 docs/02（G1–G7 全 PASS）⟹ b ≡ 1 由 (P1)+(P2) 零參數導出；tired-light 零假設 91.2σ 排除

R2（T2 D_A 慣例裁決）docs/03_r2_prereg.md｜docs/04_r2_result.md｜scripts/02_r2_convention.py 4/4
   （首跑 3/4：漏 v10 O171 之 421/420 因子，已修，log 保留）
   判詞：D_A ≡ comoving D_M（6 DESI tracer χ²=2.45283 重現）；H2（D_A=d_A）χ²=70086.7 被排除
        ⟹ D_L=(1+z)D_M 與 ΛCDM 同式；「Etherington (1+z)² 失效」撤回作物理預言（口徑 artifact）

R3（T3 加速翻譯層）docs/05_r3_prereg.md｜docs/06_r3_result.md｜scripts/03_r3_accel_translation.py 5/5
   （首跑 4/5：差分自變量用 ℓ 而非 z，已修，log 保留）
   判詞：加速 = 翻譯層重建（非動力學）；q_eff(0) = −0.289140（ΛCDM −0.525，Δ 0.236；
        H_eff(0)=c/D_M'(0)=64.8638 vs c/R_world=72.59 兩口徑）；附加診斷 z_trans 0.566085 vs 0.628121
```

---

## §十一 撤回附註（2026-12-29，append-only；原文不動）

```text
調律者裁示：「本重新檢查所有上游 v10 及 v11 材料，列出上游欠缺內容，我先搞掂上游的數據材料再回來推，
本 M 保持只開不推」
⟹ ① R1（T1）／R2（T2）／R3（T3）判詞【全部撤回】—— 原文（docs/01–06、scripts/01–03、data、logs）逐字保留
   ② 撤回理由：
      · R1 所需之前提（Δt=(1+z) 之結構推導）上游只有斷言（O76 final_result:44；O213 命中 0）⟹ 屬上游缺口 VA1
      · R2 之判詞（D_A ≡ D_M）已同日出現於 v10 O76 docs/09（第 13 輪）⟹ 屬重推（VC1）
      · R3 之 H_eff(0)=64.86 已被 O169 docs/16 取代（E(0)=1 後兩口徑同一 c/R=72.5900）⟹ 屬重推
   ③ 上游欠缺清單 → docs/07_upstream_material_audit.md（VA1–VA10／VB1–VB8／VC1–VC3）
   ④ register：reopen（state → open）；verdict 欄保留歷史 partial（append-only 不可改）
⟹ 本 M 現時 = 只開不推：四問 T1–T4 保留，等上游補齊後重推
```

---

*版本：v11.0｜狀態：只開不推（R1–R3 撤回，見 §十一）*

---

## §十二 2026-12-30 裁示：歸屬表 ＋ 只補無所屬（append-only）

```text
調律者：「列出各項目歸屬及缺口，4. 所需數據下載至本 M 備用，5. 缺口無所屬者才在本 M 補全」
⟹ ① 歸屬表 → docs/08_ownership_map.md（21 項：上游有主 14／無所屬 7）
   ② 數據下載（U5）→ scripts/04（5/5 PASS）＋ data/external/（5 檔下載源＋MANIFEST sha256＋4 CSV）
   ③ 無所屬補全（U1–U4）→ docs/09_unowned_gaps.md：
        U1（VA1＋VC2）(1+z) 時間膨脹推導：🟢 導出（scripts/01 7/7；b=1 由 4:1 自相似＋c_ℓ=c）
        U2（VB1）v11 ℓ 流：承接＋機核（scripts/05 6/6；1+z=4^ℓ、B=4、w(ℓ)=ln4·4^{−ℓ}、Σγ=90/176）
        U3（VC1）翻譯層定義：H_eff ≡ c/D_M'、q_eff ≡ −1−(1+z)D_M''/D_M'（w_eff 留 T3）
        U4（VC3）v11 之 zHD 更正引文（正典值；舊 zCMB 值列為禁引）
   ④ 上游有主 14 項【不補、不動、不發還】（VA2–VA7、VA9、VA10、VB3–VB8）
⟹ M66 現時：只開不推（T1–T4 待上游）＋ 無所屬補全 U1–U5 已落
```

*版本：v11.0｜狀態：只開不推（R1–R3 撤回）＋ 無所屬補全 U1–U5（§十二）*

---

## §十三 2026-12-30：v11 有主缺口已發還（register handoff）＋ v10 清單成文

```text
調律者：「v10 的在這裏說清楚，同是 v11 的缺口可以直接用 register 發還」
⟹ ① v10 七項（VA2–VA7、VA9、VA10）→ docs/10_v10_asks.md「要你補乜」逐項可執行清單
   ② v11 六項 → register handoff（--request，v11↔v11 同版本）：
        M61（VB3 三分標籤 UX1/UZ4）
        M3 （VB4 Ω_b R2 新 likelihood）
        M35（VB5 暴脹新部門成本表）
        M57（VB6 凝聚存在性／T_c）
        M52（VB8 缺口清單未窮盡）
        M56（VB7 G9／G10 編排）
   ③ 未發還者 = 本 M 已補 U1–U5（無所屬）
```

*版本：v11.0｜狀態：只開不推（R1–R3 撤回）＋ 無所屬補全 U1–U5 ＋ v11 六項已發還（§十三）*

---

## §十四 2026-12-31：handoff 六回覆已處理 ＋ v10 最新推導（T1/T2 上游完備）

```text
調律者：「檢查並處理 handoff 及 v10 的最新推導內容，是否已完成上游語料所需，並總結仍未處理的上游」
⟹ ① register incoming 6 條（M57／M35／M61／M3／M52／M56）全部已回覆，待承接 **0**；
     已吸納入 docs/11 §一，並逐個發 receipt 收訖
   ② v10 最新（12-30／31）：O76 第 30–66 輪（O12 閉合／O13 閉合：4^ℓ 兩條 K_tree 來源 ⟹ b=1、
     D_L=D_A(1+z)；O1·O2 閉合：聯合 DES-Dovekie α=+0.00299±0.01548、b=1.0060±0.0310；
     O5／O8／O14 閉合；殘留 🟢9／🟡1／🔴3，本域可續推 = 0）；O169 第 9–21 輪（裁定 ⟨sec⟩ 權威）
   ③ 上游完備性：T1 🟢｜T2 🟢｜T3 🟡（待 O169 ⑥ m 抉擇＋①③殘）｜T4 🔴（G9／G10 不開；熱平衡未立）
   ④ 仍待上游：U-1 O169 ①②③｜U-2 O169 ⑥ m＋f 底層｜U-3 O76 O6｜U-4 熱歷史／熱平衡（T_c 定值）｜
     U-5 O7·O9（已 handoff O169）｜U-6 p1_bbn 輸入 T_γ、m_p
```

*版本：v11.0｜狀態：只開不推（R1–R3 撤回）＋ 無所屬補全 U1–U5 ＋ 六發還已回 ＋ v10 最新已吸納（§十四）*
