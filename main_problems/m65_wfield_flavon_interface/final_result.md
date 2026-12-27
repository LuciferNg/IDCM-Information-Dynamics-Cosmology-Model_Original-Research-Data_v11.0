# M65 — W-field（環側）↔ A₅ flavon（形狀側）之接口：荷、耦合係數、共同起源

## 狀態: 🟡 partial（六輪｜**68/68 gates PASS**｜審計 39/39 PASS）｜T2 🟡 條件性（λ_mix = 0 僅在純模數界面；R4 自更正）、T1 🟡 條件性（q_φ = 1）、T3 🟡 內容（log₂5 bit）

> 版本：v11.0｜判詞日：2026-12-27｜R1(T1 荷)｜R2(T2 λ_mix)｜R3(T3 扇區數)｜R4(自更正＋dim-5/6＋相位)｜R5(穩定性＋dof)｜R6(鞍點＋F2 族＋有界界)
> 機核：`01` 15/15｜`02` 14/14｜`03` 8/8｜`04` 13/13｜`05` 10/10｜`06` 8/8｜`00_audit_verify.py` 39/39
> 審計：三支逐字節重現（L1 復現）；`scripts/00_audit_verify.py` 0 FAIL；無 `__pycache__` 殘留
> 首跑 FAIL 記錄：`logs/01_r1_charge_firstrun.txt`（G6 判準寫錯：平均當 dim；已改，原樣保留）

---

## 結論（一句）

**W 與 flavon 之 dim-4 界面係【空】：λ_mix = 0 由 2λ⟨W⟩² = μ² 之精確飽和鎖死，其餘 6 個 dim-4 混合項由 m_θ = 0 與 tadpole 論證歸零；flavon 之 U(1)_W 荷只 mod 2 可觀測（Schur），判為奇（q_φ = 1）；「恰二扇區」= 內容，最小輸入 log₂5 = 2.32 bit。**

```text
T1【荷】🟡 條件性 derived：q_φ ≡ 1 (mod 2)，最小代表 1；q_φ = 2 判死
    機制 = Schur（End_{A₅}(V₅) = ℝ ⟹ 荷只 mod 2；複數化則任意整數）
         ＋ ℤ₂ = (−1)^q 禁三次（n₃ = 2）＋ K8（偶次＋四次截斷＋b>0＋φ→−φ）
    ★ no-go：A₅ × U(1) 相容性對 q【無限制】⟹ 原「由相容性反推 q∈{1,2}」之路徑死

T2【λ_mix】✅ derived：λ_mix = 0（EXACT）
    2λ⟨W⟩² = 2 = μ² 精確飽和 ＋ ⟨η⟩ ≠ 0（M57 Q1）⟹ λ_mix⟨η⟩ = 0 ⟹ λ_mix = 0
    兩候選皆死：λ_mix = 2/123 → ⟨W⟩² = 41（Ω_Λ 41/90）；1/45 → 3690/101（Ω_Λ 41/101）
    同伴 dim-4 混合項全滅：κ = 0（m_θ ≠ 0）、tadpole 4 個 = 0（C_k(v̂) ≠ 0）
    ⟹ dim-4 界面 = ∅ ⟹ 兩扇區在可重整層完全退耦

T3【扇區數】🟡 內容：最小輸入 = log₂5 = 2.3219280949 bit
    身份 0 bit（μ² = 2 唯一 ⟹ V₅，依 M57 R8 面讀法）；k ≥ 2 = 0 bit（兩角色 ＋ R25 no-go）；
    第三扇區 = log₂5（5 類 A₅ irrep；同值不同身份於 M50 R11）
```

## 判詞表

```text
項 │ 判詞                    │ 層級              │ 機核／依據
───┼─────────────────────────┼───────────────────┼───────────────────────────────
T1 │ q_φ = 1（≡1 mod 2）     │ 🟡 條件性 derived │ G1–G14（15/15）；Schur ＋ ℤ₂
T1a│ 相容性不限制 q          │ ✅ no-go（機核）  │ G4 ⟨χ₅,χ₅⟩ = 1；G5 ν₅ = +1
T1b│ q = 2 判死              │ ✅ 機核           │ G12 實讀法三次活 ⟹ K8 失守
T2 │ λ_mix = 0               │ ✅ derived        │ G3–G5（14/14）；2λ⟨W⟩² = μ²
T2a│ 候選 1/⟨W⟩²、γ₂₂/Σγ 死  │ ✅ 機核           │ G7 代入移位；G9 Ω_Λ 41/60 ⟺ 0
T2b│ dim-4 界面空            │ ✅ derived        │ G10 (κ = 0)＋G11 (tadpole = 0)
T3 │ 內容；min = log₂5        │ 🟡 內容           │ G1–G7（8/8）
T3a│ 形狀側身份 = V₅（0 bit） │ 🟡 條件性         │ G3/G4 μ² = 2 唯一；依面讀法
T3b│ k ≥ 2 = 0 bit           │ ✅ 機核           │ G5 |Aut(C_88)| = 176，3∤5∤60∤
```

## 關鍵公式

```text
⟨χ₅,χ₅⟩ = 1, ν₅ = +1            ⟹ End_{A₅}(V₅) = ℝ ⟹ U(1)_W 荷只 mod 2
n_k(V₅) k=0..4 = [1,0,1,2,2]     ⟹ deg-3 禁、deg-4 中性算子：q=1 → 14、q=2 → 8
2λ⟨W⟩² = 2·(2/123)·(123/2) = 2 = μ²  ⟹ λ_mix⟨η⟩ = 0 ⟹ λ_mix = 0
⟨W⟩²(λ_mix) = μ²/(2λ + λ_mix)     ⟹ λ_mix = 0 ↦ 123/2；2/123 ↦ 41；1/45 ↦ 3690/101
穩定性：|λ_mix| < 2λ = 4/123（λ_mix = 2λ 退化）
C_k(v₅) = (0,1)｜C_k(v₃) = (1,−3/5)｜C_k(D₃ 軸) = (−1/27, 1/45)
log₂5 = 2.321928094887362 bit
```

## 條件／邊界

```text
B1 T1 之判詞依 K8 四項條件（M50 R69/R70；M57 docs/44 §五）⟹ 標 🟡
B2 T2 之論證只需 W 側駐點方程 ＋ ⟨η⟩ ≠ 0；不依賴 λ_eff
B3 T3a 之唯一性依 M57 R8 面讀法（其 R2 讀法歧義未決）
B4 全程 Fraction 精確；float 只作 log₂ 顯示
```

## 殘留（本 M 未閉）

```text
R-a  dim-5／6 混合算子未算（q=1 之 Φ³W̄³、q=2 之 Φ²W̄⁴ 等）——「界面空」只在 dim ≤ 4
R-b  κ = 0 之逃口「⟨Φ²⟩ = 0」：多 flavon 自發 CP 破缺（M50 R45）下未核
R-c  q_φ 之「存在根據」（flavon 為何帶 U(1)_W 荷）= 輸入；本 O 只判其值
R-d  T3 之第三扇區成本口徑（加一模組類）若改「加一整族」須另計
R-e  M57 R8 讀法歧義（面 vs V∪F）對 T3a 之影響未判（屬 M57 殘留）
```

## 交付

```text
docs/01_r1_prereg.md｜02_r1_result.md｜03_r2_prereg.md｜04_r2_result.md｜05_r3_prereg.md｜06_r3_result.md
scripts/m65lib.py｜00_audit_verify.py｜01_r1_charge.py｜02_r2_lambda_mix.py｜03_r3_sector_count.py
data/01_r1_charge.json｜02_r2_lambda_mix.json｜03_r3_sector_count.json
logs/00_audit_verify.txt｜01_r1_charge.txt（＋firstrun）｜02_r2_lambda_mix.txt｜03_r3_sector_count.txt
四件套：01_problem_record.md（§十 輪次）｜SESSION_START.md｜README.md｜final_result.md（本檔）
register：v11.0/M65 verdict = partial；handoff → M57（回執）、M50（回執）
```

## 更正（R4 自更正，2026-12-27；append-only）

```text
★ T2 判詞降級：R2 之「λ_mix = 0（EXACT）／dim-4 界面 = ∅」係【條件性】——其推導隱含
   「其餘 6 個 dim-4 混合項 = 0」。一般情形（docs/07、08；scripts/04，13/13 PASS）：
     V_mix = A v²ρ² + 2B v²ρ²cos2χ + 2d v³ρ cos(χ−φ)（χ = θ_Φ − θ_W）
     駐點 3 方程 / 4 參數 ⟹ 解族 ≥ 1 維；顯式見證 A = 2B（χ = π/2、d = 0，G2）
   ⟹ 正確判詞：真空駐點 ＋ 精確飽和 2λ⟨W⟩² = μ² 只給【3 條精確約束】（7 → 4 維族）；
      λ_mix = 0 與「兩候選判死」只在【純模數界面 B = d = 0】下成立（G4）
★ 另更正：κ（Φ²W̄²）依賴 χ（相對相位），非 Goldstone θ_G；Goldstone 由定理恆無質量（G9）
★ R4 新增：dim-5（q=1）中性算子 = 0；dim-6 首開（70＝純 25 ＋ 混合 45；模數型 7 / χ-型 38）；
   f²(q) = ⟨W⟩² + q²⟨η⟩：q=1 → 123 = 2⟨W⟩² = L₁₀；B = (5/3)I − (1/3)J 正定（⟨ΦᵀBΦ⟩ ≠ 0 實 VEV）
★ 不變：精確飽和本身；單項情形 λ_mix = 0；Ω_Λ 41/60 ⟺ ⟨W⟩² = 123/2
★ scripts/01–03 原文不動（已跑、已凍結）
```

## R5 結果（2026-12-27；append-only）

```text
機核 scripts/05_r5_stability_dofs.py 10/10｜docs/09、10｜殘留 R-f（穩定性）、R-g（dim-6）
Q1 見證穩定性：Hessian = diag(8, 8, 8B·(123/2)²)（非對角 0）⟹ 正定 ⟺ B > 0 ⟹ 見證係真局部極小
   ⟹ R4 之降級（λ_mix = 0 只條件性）成立，唔被穩定性推翻
Q2 有界於下（d = 0）：|A − 2|B|| ≤ 2λ = 4/123；見證 A = 2B ⟹ c = 0 ⟹ 恆滿足（反例 A=0,B=1 無界）
Q3 dim-6（R-g）：45 混合收縮 → 12 型 → 有效 ≥ 12 ⟹ 真空方程 3 ⟹ dof ≥ 9（型數計，未逐項解）
Q4 dof 會計：dim-4 混合 7 算子 → 4 個真空有效實參（A、B、|d|、φ）→ 3 條駐點方程 → ★ 殘餘 1 個自由 dof
   （M57 G4 之「1 dof」同值不同身份：彼計一項係數 λ_mix；本 O 計 4 − 3）
```

## R6 結果（2026-12-27；append-only）

```text
機核 scripts/06_r6_second_witness_saddle.py 8/8｜docs/11、12｜殘留 R-h、R-i
Q1 ★ R4 G5 之第二見證（A=0, d=2B, χ=π/4）Hessian det = −256 B² r³ < 0 ⟹ 鞍點（唔係極小）
   ⟹ 該見證只證駐點存在；「d ≠ 0 可穩定」改由 F2 例支撐（docs/08 §六 已更正）
Q2 F2 族（cos(χ−φ)=0、A=−2Bcos2χ、d=−2B sin2χ/sin(χ−φ)）det = −512Br²cos2χ − 256B²r³sin²2χ
   正定 ⟺ cos2χ < 0 且 2|cos2χ| > B r sin²2χ；例：cos2χ=−4/5、sin2χ=3/5、sin(χ−φ)=−1、B=1/100
   ⟹ A=8B/5、d=6B/5、殘差 0、det=208568394/15625 > 0 ⟹ d ≠ 0 之穩定局部極小存在
Q3 有界界（R-h）：充分條件 B ≥ d²/(2λ) = 123 d²/4（AM-GM 恆等式）
Q4 全局極小（R-i）：見證 V − V_pure = 2Bv²ρ²(1+cos2χ) ≥ 0 ⟹ 全局極小（與純真空等能量）
```
