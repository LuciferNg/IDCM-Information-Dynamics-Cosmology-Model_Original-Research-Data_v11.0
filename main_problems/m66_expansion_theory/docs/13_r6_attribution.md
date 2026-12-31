# M66 docs/13 — 2026-12-31：R-6（熱平衡／熱歷史）之歸屬查核

> 調律者問：「R-6 有沒有歸屬或最接近主題」。唯讀查核（v10/v11 ＋ RAG）。

## §一 答：R-6 **沒有 live 歸屬**；但它不是「無人做」——它係**已有一組 no-go 判詞**（v10 四條）＋ v11 兩條 negative 回覆

```text
【最接近 = v10 O264（condensate_rate_ell）★ 主 no-go 持有者】
  v10 O264「Γ_cond(ℓ) 之作用量推導」README：v10 結構下 Γ_cond **冇動力學來源**，三線全 no-go：
    ① bounce 被完美平方定理封死（V(w)−V(w₀)=λ(w²−w₀²)² ⟹ S_E≥0，駐點唯平凡）
    ② **有限溫（dof=1、無 T dial）**
    ③ **主方程（S_ℓ 對角二次 ⟹ 模佔據守恒 ⟹ 無 inelastic 躍遷、無浴）**
  ⟹ 「無浴」＝熱平衡／熱化在 IDCM 結構內無生成機制（此即 R-6 之核心否證）

【次級 no-go 持有者（v10）】
  O243（phase_transition_no_go，🟢 已閉合）：真空三類相變全 no-go；N2「冇 T dial」
       （dof=1、μ²/λ 結構鎖死）⟹ 有限溫有效位能無把手
  O260（bbn_reaction_network，🔴 否證）：**t–T 無結構律**（晶格最快時標 6.735 Gyr vs BBN 180 s，
       差 15.07 dex）；Γ_ab 不可能由 T_pipe 給出（模態基對角⟹無躍遷）⟹ 早期熱歷史無微觀映射
  O207（boson_mass_tower，docs/05 B5）：**Goldstone 熱歷史 → ✅ 閉合（引用 O204 U7）**：
       θ = 時鐘座標，唔係自由熱化標量（ΔN_eff=2.20 之前提不成立）

【v11 側】
  M57（flavon_condensate_dynamics，🟡 partial）：T_c 之唯一持有者 —
       T_c/⟨φ⟩ = √(12/7) 純數可定；T_c = 36.53 MeV 之絕對值需 ⟨φ⟩=M₀ ＋ **熱平衡**（未立）
       → 已於 2026-12-15 發還 M54（resistance_forcer）／M55（tick_cost_conservation）
  M54：判 negative（forcer ∅）｜M55：判「不可得」（只針對 tick）
  M56（cross_version_gap_ledger）：G10 記在 v10 O260@P16(negative)＋P1＋O168 帳上（G10 不另開）

【T 作為輸入（唔係推導）】
  v11 M10 docs/06：環境 ℰ_min = (T, {μ_i}) — T 只作環境輸入（threshold f(Q/kT)=η_b/γ），
       非熱浴動力學；v10 O166 T_CMB 絕對值 / O168 輸入清單同屬「T 為觀測輸入」一類
```

## §二 對 M66 完備性判之更正

```text
docs/12 R-6 原標「🔴 未立／無 worker」→ 更正為：
  R-6 = **已 no-go 判詞（v10 O264 ②③ ＋ O243 N2 ＋ O260 ＋ O207）＋ v11 M54/M55 negative**
  ⟹ 唔係「待做」，係「若要用 T_c 絕對值，須開新部門（新浴/新載體）」；否則 T_c 永為條件值
T4 之更正：T4 之「熱歷史」部分並非空白 —— 上游已判「無熱浴、無 T dial、t–T 無律」；
  剩餘未閉者只有「若引入新部門，成本幾何」（同 M35 之暴脹成本表一樣可量化）
```

## §三 兩條可選後續（未做，等指示）

```text
(1) 已在 register 向 M56 發 note：請把 G10 出處補為 O264/O243/O207（原帳只有 O260/P1/O168）
(2) 若調律者要正式判詞：可在 M66 記「T_c = 條件值（永久）」並把「新浴部門成本」列為新缺口
```
