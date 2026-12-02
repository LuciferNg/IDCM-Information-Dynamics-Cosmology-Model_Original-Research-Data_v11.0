# M31 docs/03 — append-only 附註 diff（供各 M 自行套用）

> M31 audit-only：**未寫入任何他 M 檔案**。以下 diff 只含**插入行**（無刪除／無改寫），
> 經 `difflib` opcode 檢定（只准 `equal`／`insert`）。套用權屬各記錄自身 session。
> 生成腳本：`scripts/03_build_annotation_diffs.py`；機械證據：`data/03_diffs.json`。
> ⚠ **D1／D2 同檔**（`docs/49`）：兩 diff 各自對「現行原文」獨立生成；先套其一，須以新原文重算另一之 sha。
> anchor 不相交（D1 = §二十五 標題前；D2 = EOF），插入結果等價。

## D1 — `main_problems/m14_uds_assignment/docs/49_final_push.md`

- 目的：S2 §二十四 措辭附註（⊕ 讀法＋Σγ 鏈名）
- 模式：`before`；anchor ×1
- 行數：2401 → 2413（插入 12 行，刪除 0）
- sha256 before：`f3fb185d330b6f4b56a1d5960e4b018be46e94d2ad9ea57ec70d9027acb1b939`
- sha256 after ：`aeae5eb18e6354846681433947a7f9c0328ce729b1ea34c6d31be304cd69e758`
- 檢定：opcodes 只含 equal／insert = PASS；反向還原 = PASS

```diff
--- a/main_problems/m14_uds_assignment/docs/49_final_push.md
+++ b/main_problems/m14_uds_assignment/docs/49_final_push.md
@@ -1220,6 +1220,18 @@
 ```
 data/mrB_w3struct.log（88 簽名、mod 90 分佈、結構計數 c1/c2/c3）｜探針 probe_w3struct.py
 ```
+
+### 24.5 附註（append-only；M31 記錄層審計 2026-11-28）
+
+> 本節數字與結論一律不動；只收緊措辭並補鏈名。
+
+- **⊕ 之讀法**：`88 = 對角 44 ⊕ 反射 44` 之 44＋44 只在【rem 區分之簽名】`(rem; a₁,a₂,a₃)` 下成立。
+  若以 **4-多重集** 讀 `(k,k,45−k,45−k)`，則 `k` 與 `45−k` 給同一多重集 ⟹ 反射族只 22、總數 44＋22 = 66 ≠ 88。
+  精確列舉見 §三十五 §35.4：44 = `(k;k,k,k)`｜22 = `(k;45−k,45−k,k)`｜22 = `(45−k;k,k,45−k)`。
+- **Σγ = 88 之鏈屬**：本節「兩者數值相等（Σγ = 88）」之 Σγ = 88 屬 **Dirichlet /90 鏈**（n = 1..44、4sin²(nπ/90)）；
+  v11 正典 **/88 環鏈** Σγ = 90（k = 1..44、4sin²(kπ/88)）。兩值皆精確（M31 `scripts/02` D1／D2）。
+  同值 88 另有 **/88 半整數扇區** 實現（D3）⟹ 「Σγ 之數值」本身不辨約定，引用必連鏈名。
+- **結構身份不變**：`88 = 2·N_d` ✅（結論不動；本附註只限措辭與加註鏈名）。
 
 ## §二十五 ★ 四腿 W 之完整分類：全部只 16 個遮罩（65,536 中）＋ |w| ≤ 3 之結構理由（2026-11-26）
 
```

## D2 — `main_problems/m14_uds_assignment/docs/49_final_push.md`

- 目的：S1 層級標註 ＋ S3 三層 λ ＋ S4 記法約定（§五十）
- 模式：`append`
- 行數：2401 → 2441（插入 40 行，刪除 0）
- sha256 before：`f3fb185d330b6f4b56a1d5960e4b018be46e94d2ad9ea57ec70d9027acb1b939`
- sha256 after ：`ef484ffebc8a16ed23d7076b1f8ad0982e54d02ed57c05bd9f857e13dfc4b544`
- 檢定：opcodes 只含 equal／insert = PASS；反向還原 = PASS

```diff
--- a/main_problems/m14_uds_assignment/docs/49_final_push.md
+++ b/main_problems/m14_uds_assignment/docs/49_final_push.md
@@ -2400,3 +2400,43 @@
 data/op_dual_chain_nogo.json｜探針 probe_op_dual_chain_nogo.py
 ```
 
+---
+
+## §五十 ★ M31 記錄層審計附註（append-only；2026-11-28）
+
+> 只加註，**不改任何數字／結論**，原文全部保留（判準：M31 `docs/01`；掃描：M31 `docs/02`；精確核：M31 `scripts/02`）。
+
+### 50.1 三類量層級標註（S1；逐處）
+
+| 處 | 原文措辭（保留） | 附註（層級） |
+|:--|:--|:--|
+| §11.2 | `w 之相異值 17 個，範圍 [−10, +30]` | 屬**聚合層**（同一 (T,Q) 多路徑求和 ＋ emb 歸一化）；逐路徑值域只 `{−1,0,1,2,3}`（§二十五／§二十六／§三十七） |
+| §11.4 | `① 頂點權 w ∈ ℤ ∩ [−10, 30]（17 值）` | 「頂點權」措辭過強 ⟹ 應讀作**聚合量**；per-path 頂點權 ∈ `{−1,0,1,2,3}`（§二十六） |
+| §11.3 | `算子負元素比例 33.5765% ≈ 頂點負權比例 32.9260%` | 左 = **元素層**（18,310,100／54,532,500 = 183101/545325）；右 = **路徑層**（19,242,720／58,442,310 = 9296/28233）。兩層不同，`≈` 只作數值對照，非同一量 |
+| §12.3 | `與 §十一 之 32.9260% 負權率直接連通` | 32.9260% 屬**路徑層** | 
+| §15.3 | `（§十一 之 32.9260% 負權 × §十二 之 mod-90 簽名規則）` | 32.9260% 屬**路徑層** |
+| §16.2 | `算子層（58,442,310 非零元）：計數份額 0.329260` | 58,442,310 係**路徑數**（§11.2），非「非零元」；0.329260 係**路徑層**份額。單位／層級誤標（數字不動） |
+| §46.2 | `與 Σγ = 88 差 0.510335` | 該 Σγ = 88 屬 **/90 鏈**（見 50.3） |
+
+> 簽名層（`1162/41745 = 0.02783566894238831`）全庫掃描**零未標**（M31 `docs/02` §二）；本節不列。
+
+### 50.2 三層 λ（S3）
+
+- 三層宣告（§48.2）**正確且已標層**，維持：`λ_C = 2/123`（能量預算層）｜`λ_B = (φ⁴−1)/4`（場值層）｜`1/32 = κ/2`（M₀ 標度層）。
+- **附註（§48.2 括號）**：`1/λ_B = 0.68328157299974763569 = Ω_Λ` 之「**=**」不成立。
+  精確：`1/λ_B = 6√5/5 − 2`（ℚ(√5)）；`Ω_Λ = 41/60`（有理，能量預算）。差 `= 6√5/5 − 161/60 = −5.176033e−5`
+  （相對 **−7.5747e−5**，即 0.0076%）。⟹ 只可寫「**≈ Ω_Λ（0.0076% 內）**」，不可寫「=」。
+- **附註（§48.2 之 90.0068）**：`λ_B/λ_C = 90.0068177310889` 之精確值 `= 615/16 + 369√5/16`（ℚ(√5)）；
+  與 `90 = Σγ(/88)` 差 `(369√5 − 825)/16 = +6.817731089e−3`。**≠ 90**；亦 **≠ `61.5/Ω_Λ`**（後者恰 `3690/41 = 90`）。
+- **附註（16/41 之雙對象）**：`16/41` 同時係 (i) `g₄ = 24λ_C`（自耦合，能量預算層）與 (ii) `Ω_DM/Ω_Λ = (16/60)/(41/60)`（宇宙份額，能量預算層）。
+  兩者皆精確同值（M31 `scripts/02` B1），來源不同 ⟹ 引用必標**對象**（耦合 vs 份額），不得互換。
+- **禁搬字之現況**：全庫掃描未發現把 `1/32` 當 `2/123`、或把 `1.4635…` 直接乘落 `16/41` 之文檔（M31 `docs/02` §四）；唯一跨層「恆等」誤標即上述 §48.2 括號。
+
+### 50.3 γ_n 記法約定（S4）
+
+- §40.2 之 `γ_1 = 0.00487189948035`、`γ₄₄/γ₁ = 820.035002083` 屬 **Dirichlet /90 約定**（四腿 mod 90 側）。
+  v11 正典 **/88 環鏈**：`γ₁ = 0.005095770779492917`、`span = 784.964664442`。兩者各自自洽（Σγ 分別 88／90）。
+  以 /90 為基之差 **−4.27669%**（M31 `scripts/02` D5；與 M26 `docs/02 §三` 一致）。
+- 下游引用同值者：`docs/57 §8.2／§13.2`、`final_result §6.2`、M26 `01_problem_record §〇`（已各自附註／本節同批）。
+- **判詞不動**：M14 §四十／§四十一 之判死對約定穩健（785／820 皆 ≪ 需要之 8e4）⟹ 只加鏈名。
+
```

## D3 — `main_problems/m14_uds_assignment/docs/57_residual_and_physics_application.md`

- 目的：S1 R12 列層級誤標 ＋ S4 820.035 鏈名
- 模式：`append`
- 行數：420 → 430（插入 10 行，刪除 0）
- sha256 before：`f8effce35fbfb7d382c1b14da42d6244ac205111a62a06ea4dc8619a1351e767`
- sha256 after ：`2872a3e189fae8066c32792c3d3f72f50320f340b096c35a57fe081aa37be089`
- 檢定：opcodes 只含 equal／insert = PASS；反向還原 = PASS

```diff
--- a/main_problems/m14_uds_assignment/docs/57_residual_and_physics_application.md
+++ b/main_problems/m14_uds_assignment/docs/57_residual_and_physics_application.md
@@ -419,3 +419,13 @@
 M14 本記錄封定後，上述路線全部轉交對應 M；M14 內不再攻
 ```
 
+---
+
+## §十四 M31 記錄層附註（append-only；2026-11-28）
+
+> 只加註，不改數字／結論。詳見 M14 `docs/49 §五十`、M31 `docs/02`。
+
+- §一 R12 列「元素層符號份額之聚合律（`0.335765` vs `0.329260`）」：`0.335765` = **元素層**（18,310,100／54,532,500）；
+  `0.329260` = **路徑層**（19,242,720／58,442,310）。二者**不同層**；本列併稱「元素層」為層級誤標（數字不動）。
+- §8.2／§13.2 之「天花板 820.035」屬 **/90 約定**（見 `docs/49 §50.3`）；v11 正典 /88 之 span = 784.964664442。
+
```

## D4 — `main_problems/m14_uds_assignment/final_result.md`

- 目的：S4 820.035 鏈名（判詞表）
- 模式：`append`
- 行數：454 → 462（插入 8 行，刪除 0）
- sha256 before：`a7e8f8b479530da5dcc7a84056a45f13ac56e24a7367bfc7d7bf3081e1518779`
- sha256 after ：`a4799a16a052631d74802662c1768c6f6fabd4bf4e30eba9d1635afd462e468c`
- 檢定：opcodes 只含 equal／insert = PASS；反向還原 = PASS

```diff
--- a/main_problems/m14_uds_assignment/final_result.md
+++ b/main_problems/m14_uds_assignment/final_result.md
@@ -453,3 +453,11 @@
 八個下游 M 已開檔註冊（M26–M33）；路線定義處 = docs/57 §十三
 ```
 
+---
+
+## §七 M31 記錄層附註（append-only；2026-11-28）
+
+- §6.2 判詞表之「質量天花板 820.035002083」屬 **Dirichlet /90 約定**（四腿 mod 90 側）；
+  v11 正典 /88 之 span = 784.964664442（以 /90 為基差 −4.27669%，M31 `scripts/02` D5）。判詞（🔴 判死）不變。
+- §4.5「三層須分列」之層級紀律維持；三類量逐處附註見 `docs/49 §五十`（2026-11-28）。
+
```

## D5 — `main_problems/m26_product_spectrum_mass_carrier/01_problem_record.md`

- 目的：S4 820.035 鏈名（M26 歸屬審計引用）
- 模式：`append`
- 行數：278 → 285（插入 7 行，刪除 0）
- sha256 before：`210c6d7c15693ba9ee5d9dc725003b09c1f92ab78a6246bc3bb5420337babe42`
- sha256 after ：`6e96c5753e1b9235f870e0cfc41b5a152d00fec700084c0ce6ad87135e30ee69`
- 檢定：opcodes 只含 equal／insert = PASS；反向還原 = PASS

```diff
--- a/main_problems/m26_product_spectrum_mass_carrier/01_problem_record.md
+++ b/main_problems/m26_product_spectrum_mass_carrier/01_problem_record.md
@@ -277,3 +277,10 @@
 權威檔：docs/09_audit_round.md
 ```
 
+---
+
+## §十一 附註（append-only；M31 記錄層審計 2026-11-28）
+
+- §〇 ① 之「γ₄₄/γ₁ = 820.035002083」屬 **/90 約定**（M14 四腿 mod 90 側）；本 M `docs/02 §三` 已裁定以 **/88** 為主約定。
+  附註只加鏈名；§〇 之承載力判定（裕度 7.73e4×）不變。
+
```

## D6 — `main_problems/m28_wfield_selfcoupling_g4/01_problem_record.md`

- 目的：S4 半整數扇區 ＋ S3 16/41 雙對象 ＋ λ_B/Ω_Λ 標籤
- 模式：`append`
- 行數：457 → 468（插入 11 行，刪除 0）
- sha256 before：`6daacff77fdd0d9ea509665661f5a165bd7cf6b3eba22c998b2583a0e4aabeab`
- sha256 after ：`1c29cb3d42b98511788052f83ebb24bf13e354f17fcfa32a57103c8891f5343c`
- 檢定：opcodes 只含 equal／insert = PASS；反向還原 = PASS

```diff
--- a/main_problems/m28_wfield_selfcoupling_g4/01_problem_record.md
+++ b/main_problems/m28_wfield_selfcoupling_g4/01_problem_record.md
@@ -456,3 +456,14 @@
 殘留：P6 🔴 外部（v10.0 版本閘）｜P12 🔴 外部擱置（M₀ 缺口）
 ```
 
+---
+
+## §十一 附註（append-only；M31 記錄層審計 2026-11-28）
+
+- §10.2「半整數扇區 Σγ = 88」：屬 **/88 鏈之半整數扇區**（n＋½，n = 0..43、4sin²((n＋½)π/88)），**非** Dirichlet /90 之 Σγ = 88。
+  兩者同值且皆精確（M31 `scripts/02` D2／D3）⟹ 引用須寫「同鏈半整數扇區」，免與 /90 混。
+- §三 前置表之 `g₄ = 24λ_C = 16/41`：16/41 **亦等於** `Ω_DM/Ω_Λ`（份額），兩者不同對象（耦合 vs 份額）；
+  引用必標對象，不得互換（M31 `scripts/02` B1）。
+- `λ_B/λ_C = 90.0068177310889`：**≠ 90**（= Σγ/88 鏈）；亦 **≠ 61.5/Ω_Λ**（後者恰 90）。`scripts/00_repro_gate.py` 之 chk 標籤
+  「（= 61.5/Ω_Λ）」為文字誤標（斷言值正確）；建議 M28 於本 M 內自行更正標籤（M31 不改）。
+
```

## D7 — `main_problems/m28_wfield_selfcoupling_g4/SESSION_START.md`

- 目的：S4 半整數扇區 ＋ S3 λ 恆等標籤
- 模式：`append`
- 行數：209 → 217（插入 8 行，刪除 0）
- sha256 before：`8fb707fe0ba41e979245762e49034f8b1a1b8214b5e192a4a4a683512b9c6437`
- sha256 after ：`a1ff200fd1492376ac71cd26b87b919c9bbe0fd30c22888e3316458e98fb98e7`
- 檢定：opcodes 只含 equal／insert = PASS；反向還原 = PASS

```diff
--- a/main_problems/m28_wfield_selfcoupling_g4/SESSION_START.md
+++ b/main_problems/m28_wfield_selfcoupling_g4/SESSION_START.md
@@ -208,3 +208,11 @@
 狀態不變：partial（T1 ✅／T2 🔴／T3 ✅）
 ```
 
+---
+
+## §七 M31 記錄層附註（append-only；2026-11-28）
+
+- §六 之「整數 Σγ = 90／半整數 Σγ = 88」：前者 = **/88 鏈整數扇區**，後者 = **/88 鏈半整數扇區**（n＋½），
+  **非** Dirichlet /90 之 Σγ = 88；三者不要互混（M31 `scripts/02` D1／D2／D3）。
+- `λ_B/λ_C = 90.0068177310889` ≠ 90，亦 ≠ `61.5/Ω_Λ`（恰 90）；見 `01_problem_record §十一` 附註。
+
```

## D8 — `main_problems/m14_uds_assignment/docs/49_final_push.md`

- 目的：S4b 約定標註總表（/90 ↔ /88；回應 M27 handoff）
- 模式：`append`
- 行數：2401 → 2437（插入 36 行，刪除 0）
- sha256 before：`f3fb185d330b6f4b56a1d5960e4b018be46e94d2ad9ea57ec70d9027acb1b939`
- sha256 after ：`4a07ffb5498e4e50b13e6809af58b1c1e3a49c73affaa3b529bff18d3bf3c593`
- 檢定：opcodes 只含 equal／insert = PASS；反向還原 = PASS

```diff
--- a/main_problems/m14_uds_assignment/docs/49_final_push.md
+++ b/main_problems/m14_uds_assignment/docs/49_final_push.md
@@ -2400,3 +2400,39 @@
 data/op_dual_chain_nogo.json｜探針 probe_op_dual_chain_nogo.py
 ```
 
+---
+
+## §五十一 ★ 約定標註總表：`/90`（Dirichlet Z₉₀）↔ `/88`（環鏈）（append-only；M31 記錄層審計 2026-12-03）
+
+> 起因：M27 handoff（2026-11-30 11:53）指出本記錄內 Σγ 兩值（88／90）並存而未標約定。本節只加註，**不改任何數字／判詞**。
+
+### 51.1 事實（機械普查，M31 `scripts/08` S4b）
+
+```
+本記錄 134 檔含 γ 記法：全 /90 = 71｜全 /88 = 16｜兩者並存 = 47
+docs/49 逐節（該節內 /90 次數, /88 次數）：
+  §40 (2,0)｜§45 (3,0)｜§46 (1,0)｜§47 (3,0)｜§48 (8,11)｜§49 (3,4)｜其餘各節 ≤1
+```
+
+### 51.2 兩鏈之定義與歸屬（不可互換）
+
+| 鏈 | 定義 | Σγ(k=1..44) | γ₄₄ | 本記錄用途 |
+|:--|:--|:--:|:--:|:--|
+| **/90 = Dirichlet** | γ_n = 4sin²(πn/90) = \|e^{2πin/90}−1\|²（ℓ²(Z₉₀)，§45.1） | **88** | 3.9951281005 | 四腿頂點之**自身**鏈（mod 90 同餘）；§40／§41 之 span 數字 |
+| **/88 = 環鏈** | γ_k = 4sin²(πk/88)（88-cycle Laplacian） | **90** | 4 | v11 **正典**（M26 `docs/02 §三` 裁定） |
+
+```
+⟹ 「/90 = 舊記法」之措辭 **不成立**（M31 駁回 M27 之標籤建議）：/90 係本記錄四腿頂點
+   所處之鏈（Z₉₀），非被取代之寫法；v11 正典 /88 係另一鏈。兩者並存係【雙鏈結構】，
+   而 §四十九 已證不可譯（45k = 44n 只 m = 0；4 ∤ 90 ⟹ Dirichlet 無 γ = 2）。
+```
+
+### 51.3 引用規則（下游適用）
+
+```
+① 引用任何 γ 數值必連鏈名：/90（Σγ=88、γ₄₄=3.9951…）或 /88（Σγ=90、γ₄₄=4）
+② 不得以任一鏈之 Σγ 反推另一鏈（值 88 另有 /88 半整數扇區實現，M31 `scripts/02` D3）
+③ 跨鏈乘積（如 λ 乘落四腿振幅）屬禁區（§四十九 no-go 未解）
+④ 本記錄之判詞對兩約定皆穩健（span 785／820 皆 ≪ 需要之 8e4）⟹ 判詞不變
+```
+
```

