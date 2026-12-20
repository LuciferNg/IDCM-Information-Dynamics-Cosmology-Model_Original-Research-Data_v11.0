# M37 SESSION_START — 分次層（bigrading layer）

**狀態**: 🟢 已 close（closed；R1–R15 ＋ 收尾審計）；本檔 §七 為逐輪 append-only 現況
**開檔**: 2026-12-04，由 M21（第十九輪次數互斥定理）發還；register handoff 見 `problem_register` 之 `M21 → M37`

---

## §一 接手第一步

```
1. 本檔 §三「必讀」四份，讀完再動手
2. 寫 docs/00_preregistration.md（判準 E1–E5 落死）
3. 由 H3（Z₂×Z₂ 分次）起步 —— 最易機核、零參數、與 H2 可互校
4. 每輪：判準 → 腳本 → 結果，各自成檔；數字落 data/
```

## §二 範圍與禁區（硬）

```
做   分次結構之存在性／唯一性／自由度；與 𝒯 既有結構（鏈側 ℤ₄、A₅ 子群、irrep 度數）之相容性
不做 ①裁 Hodge 指派（h11 = 36、h21 = 98 屬 v10 O211）②重推 M21 之定理 ③碰 M21 之 .md 內容
禁   ④以 36／98 反推分次（target-fitted）⑤φ 冪凑數 ⑥寫入任何非本 M 資料夾
```

## §三 必讀（只讀，不改）

```
M21 main_problems/m21_algebra_generator/docs/32_round19_degree_exclusion.md   次數互斥定理
M21 main_problems/m21_algebra_generator/docs/30_round17_degree_spectrum.md    層級譜（群 vs 單塊）
M24 main_problems/m24_structural_language_layer/docs/36_pair_selection_equivariance.md  等變選取 no-go
v10 open_problems_fresh/o210_causal_tensor_algebra/docs/11_common_measure_no_go.md      測度層 no-go
```

## §四 起點事實（一句話版）

```
36 與 98 在 𝒯 之 canonical 層**從不同時出現**（K₃₆ = {3,4,5,6}、K₉₈ = {2}，交集空），
且位置恰好對調（98 在 deg 2、36 在 deg 3–6）。
⟹ 若要把兩者放回 Hodge 之位（36 於 deg 2、98 於 deg 3），必須有一個**分次**同時做到兩件互相排斥之事。
本 M 之全部工作 = 判此分次存在抑或不存在，並寫成定理（範圍聲明必附）。
```

## §五 陷阱（由 M21 事故轉移，動手前先讀）

```
①族以目標常數參數化 ⟹ 「族內唯一」作廢（target-fitted）
②ck(tag, True, …) 係假閘 ⟹ 改 lg()、不入水位
③子集和 DP 遇零權重項 ⟹ 計數 ×2^k（實錄 ×16）
④跨記錄數字先自算再互證；needle 須短語級（拒純數值 <6 字）
⑤「族內 0 命中」≠「結構不可能」—— 判詞須寫範疇與範圍
```

## §六 環境

```
python 一律 /usr/bin/python3（background shell 的 python3 係 miniforge，缺 numpy）
PYTHONDONTWRITEBYTECODE=1；terminal timeout ≤ 600
精確算術優先：int／Fraction／ℚ(√5)；浮點只許 MC 與百分比顯示
register 交付：register.py handoff --pid M37 --target-pid X（回執用 note）
```

---

## §七 現況（2026-12-04 第一輪已完成；append-only）

```
判詞  假（no-go）＋分裂：¬∃ 零參數 canonical 分次使 (2,36) ∧ (3,98)；
      於 𝒪 內 (3,98) 不可能（T3），於 𝒪′ 內可到位但須揀 ≥ 6.858 bit（R8；docs/10）
      (2,36) 有 canonical 精確解（H2：δ = (0,0,0,1,1) ⟹ deg-2 piece 恰 = Λ²(V₄⊕V₅) = 36）
      (3,98) 對所有此類分次不可能（98 內稟二體 ⟹ deg 恆偶；t = 3/2 則 36 需 k = 4/3 ∉ ℤ）
閘    scripts 00–20 = 313 / 313 PASS，0 FAIL（…｜12｜8｜7｜10｜8｜5｜9｜14｜10 ＝ 313）
R6   已撤「加性／單元／單一載體」三假設 ⟹ 98 側升範疇否定（docs/06 預註冊、docs/07 定理 T3）
R7   兩線判別：degree 配置 A 0 解、配置 B 唯一（98@2 ∧ 36@3，δ≡1）；count 層 hits/ρ = 0.91/1.36（誘餌級）⟹ docs/08
R8   M39 handoff 核實：等型聯集 7 個 dim-98（k=3 四個、k=5 三個）⟹ 範圍收窄為 𝒪-相對；𝒪′ 內須揀 6.858 bit ⟹ docs/09–10
R9   M40 奇模扇區：chain ℤ₂＋單模張量可令 (2,36)∧(3,98) 同時到位 ⟹ 主判詞條件化（module 假／聯合真）⟹ docs/12–13
R10  N5 判死：反射 ℤ₂（Rψ_k=(−1)^{k+1}ψ_k）canonical ⟹ deg=k+s(ε) 令 36@2、98@3 同時到位；自由度 = 1 bit 定向 ⟹ 存在性＝真（docs/14 §8 更正）
R11–R14  N7 判死（1 bit = mirror，結構內不可歸零）｜σ=+1 去留（接納作命名約定、σ=−1 被 A2 判死）｜N10 否（CY₃ 菱陣不可實現）｜R5 否（ℤ/n 退化）⟹ docs/15–18
R15  **判詞翻轉**：1 bit = **mirror gauge**（σ·sign(J) = −1）⟹ **物理自由度 = 0**；N4 三讀法全死（62／31／(70,64) 之 64 非 canonical）⟹ docs/19
收尾  scripts/19 收尾審計 14/14；stem 對齊 2 處（05、15）＋ docs/15 補 31 之陳述 ⟹ docs/20
R16  入向 M39 R1 自算重現（19/29、6/8、四型向量、n=4–6）⟹ 口徑定案 6.8329 bit；N8 三問已答（docs/21）
產物  docs/00 預註冊（E1–E5 凍結）→ docs/20｜final_result.md｜01_problem_record §8–§20｜data/logs 00–19
接手  本記錄域內殘留 = 0（R2 屬判準裁決、R1／N3 已 handoff M39、N2／N4 屬 O211／p10）
```
