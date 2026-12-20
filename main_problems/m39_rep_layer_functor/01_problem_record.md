# M39 — 表示層 → Hodge 跨層算子（命題 Π）

狀態：**registered（opened-only；本檔寫定時零推導、零 scripts、零 data）**
版本：v11.0｜開檔日：2026-12-03｜上游：M24（docs/51 甲乙丁、docs/45、docs/40）、M21（docs/32）、M37
PID：M39｜目錄：`main_problems/m39_rep_layer_functor`

---

## 〇、問題（一句）

```
存在一條**零參數**之跨層算子  F : A₅-Mod ⟶ Hodge 分次空間，使
   F(V) 給出 (h11, h21) = (36, 98)，   V = 1 ⊕ 3 ⊕ 3′ ⊕ 4 ⊕ 5
且其移位  2B = m(Λ²V) = 8  可分解為  Π_{2B} = Π_sign ⊗ Π_branch
   （Π_sign 由 88-cycle 之二部性固定 = 2；branch 維待證 = dim V₄ = 4）
```

## 一、已知（**不得重推**；全部有機核）

```
K1  Λ²V ≅ 2B·(3⊕3′⊕4⊕5)，trivial 重數 0；2B = m(Λ²V) = Σdim/2 = 8   [M24 A1–A2]
K2  h11 = 36 = m₄(Sym²V)·dim V₄ = 9·4（tier-1 唯一）                  [M24 A3]
K3  45 = m₅(Λ³V) = Σγ/2；16 = m₁(Sym³V) = Σdim（皆 tier-1 唯一）      [M24 A4–A5]
K4  98 = ½(Σdim² − Σd²) = dim Λ²V − ΣC(d_i,2)（恆等式真，**無判別力**）[M24 A6]
K5  跡不變 h11 + h21 = N_d + Σγ = 134；缺陷對稱 N_d − h11 = h21 − Σγ = 8 [M24 A8–A9]
K6  Aut(C₈₈) = D₈₈（176 = 2⁴·11，元素階無 3、無 5）⟹ A₅ 不可作用於鏈 [M24 A10]
K7  #sign = 2（偶環二部著色恰 2）                                      [M24 A11]
K8  dof 定理：由 (N_d, Σγ, h11, h21) ＋ 跡不變 ⟹ dof = 1，2B 不可由算術定 [M24 A12]
K9  Λ³ 之 98 子集和 = 133,402；36 = 790（零維塊已剔除）                 [M24 A13]
K10 L1 四軸對照式死證：單塊／重數／Schur／次數 —— 36 皆有、98 皆無      [M24 B1]
```

## 二、假設（H）與其 kill 條件（**跑前寫死**）

| 假設 | 內容 | kill 條件 |
|:--:|:--|:--|
| **H1** 分次型 | 存在**零參數** (p,q) 分次，令 deg 2 ↔ (1,1)、deg 3 ↔ (2,1)，36／98 分落兩塊 | 若分次須「揀塊」或引入自由參數 ⟹ H1 死 |
| **H2** 重數型 | `Π_branch` = Λ² 之重數結構 ⟹ 2B = 2 × dim V₄ = 8 | 若 Π 只係數字分解、非自然變換 ⟹ H2 死 |
| **H3** no-go | 於範疇 𝒞（⊗／Λ／Sym／Hom 與 Schur λ⊢n≤4 所生成）內不存在此算子 | 若構造出零參數算子並過 P1–P4 ⟹ H3 死 |

## 三、判準（預註冊，**不可事後改**）

```
P1 零參數：禁 φ 冪、禁擬合、禁見 36/98 後凑算子
P2 免選擇：不得以「揀某塊」實現（M24 docs/40 判準：典範 ⟺ atom 直和，且候選須唯一）
P3 dof 檢定：若方案只由四數算術導出 ⟹ 即刻判死（K8）
P4 可證偽：須給**樣本外**預言（例：對 V′ = 1⊕3⊕4⊕5 預言 (h11′, h21′) 並核）
P5 no-go 須附範疇邊界 𝒞 之精確定義 ＋ 逃生口（外部輸入 ⟹ 明示為新公設）
P6 禁重推 M24 docs/51 丙欄 C1–C9（四數算術／鏈側對稱／塊和宇宙／0 命中作證據 …）
```

## 四、殘留（待執行填寫）

| 編號 | 內容 | 狀態 |
|:--:|:--|:--:|
| R1 | H1：分次之零參數構造或否證 | 🟡 正典 (p,q) 已死（機核：h¹¹=5、h²¹=32、h³⁰=11）；δ-枚舉 blocked-by M37 |
| R2 | H2：自然變換檢定（sign 側已核 = 2） | 🔴 **已死**（Schur 障礙 ＋ 「4」六讀法 ＋ 塊基對 ρ=5 不對稱） |
| R3 | H3：範疇邊界 𝒞 之精確定義 | ✅ **已立**（邊界 ＋ 三逃生口，見 docs/03 §四） |
| R4 | P4 樣本外預言（V′ = 1⊕3⊕4⊕5） | ✅ **已完成**（31 子集；A+B = 134 只命中 V ⟹ 非函子） |
| R5 | 與 M37 分次結果之相容性核對 | ✅ **已核**（M37 已 close no-go；其 𝒪 不含「等型聯集」，本 M 於該類有 4 個 dim-98@n=3 ⟹ 補註 ＋ handoff，見 docs/04） |

## 五、完成定義（DO）

```
DO-1  H1／H2／H3 至少一者以機核判定（scripts ＋ logs ＋ data）
DO-2  若 Π 成立 ⟹ 須過 P4 樣本外預言
DO-3  若 Π 不成立 ⟹ no-go ＋ 𝒞 邊界 ＋ 逃生口（明示新公設）
DO-4  四件套同步；audit 全綠；register 由 registered → partial／closed
```

## 六、誠實標記

```
· 本檔開檔時**未跑任何計算**；一切結論須有 scripts/ ＋ logs/ 機核
· 已知 K1–K10 全部引自上游 docs（有 script 產出），本 M 不重推
· 零 git（由用戶統一 commit）
```

---

## 七、執行結果（2026-12-04；append-only，原文不動）

> 狀態欄由 `registered（opened-only）` 改為 `partial（首輪執行完；H2／H3／R4 已成判，R1 半成、R5 blocked）`。
> 全文見 `docs/03_results.md`；判準見 `docs/00`、`docs/01`、`docs/02`（皆跑前寫死）。水位：16/16、13/15、4/5、9/10、5/7。

```結果
H1（分次）  🟡 正典 (p,q) 分次（Λ^p V ⊗ Λ^q V*，V* ≅ V）機核得
              h¹¹ = 5、h²¹ = 32、h³⁰ = 11 —— 與 (36,98) 不符，且 36/5、98/32 非整（無 rescale）
              另一路線（Schur 次數）：36 於 n=2 有 36 個 canonical 讀法、98 於 n=3 有 4 個
              ⟹ 指派「36↦(1,1)、98↦(2,1)」自由度 ≥ log₂(36·4) = 7.17 bit（目標擬合）
              δ-枚舉屬 M37（已有 prereg ＋ 5 scripts，未出結果）⟹ 本 M 不重推，R1 半成
H2（Π_branch）🔴 死：①Schur：重數空間為平凡模，Hom(triv⁸, V₄) = 0 ⟹ 無等變分支映射
              ②「4」有 6 條讀法（M24 docs/45 §二 已記，本輪逐條數值核）
              ③塊基不對稱：ρ = 3/3′/4 各 8 塊×重數 1；ρ = 5 只 7 塊（V₄⊗V₅ 貢獻 2）
H3（no-go）  ✅ 立：𝒞 邊界（k ≤ 6 之塊／等型／聯集／族全和；子集限制 Λ^k、Sym^k；S_λ λ⊢n≤6）
              ＋ 三逃生口（鏈側數字入場＝新公設／塊子集和 133,402 種無判別力／非等變耦合撞 M34 牆）
R4（樣本外） ✅ 31 個非空 irrep 子集全掃：A+B = 134 只命中 V 本身（次近 115）⟹ recipe 對非函子
R5（M37）    📥 blocked-by
```

```★ 三項自我否證（原文全部保留）
① 首跑 21/25：把 Galois σ:√5↦−√5 當複共軛 —— A₅ 特徵標全實，共軛 = 恆等；σ 係 χ₃↔χ₃′ 之對偶
② scripts/03 首版：p_k 之指數誤用 mod 4（應按類階 1,2,3,5）；n ≥ 5 之 Σm·d 少 4–9，修後 29/29
③ scripts/03 判「n=3 無 canonical 98」→ scripts/05 補完子集限制對象後實測 **4 個**（原文保留，
   判詞改為「有，但與 36 之 36 個讀法合起來 ≳7 bit 目標擬合」）
```

```歸功（不宣稱新結構事實）
· 98 = Λ²V 之非對角塊（cross）、36 之典範家 Λ²(V₄⊕V₅) —— 已見 M24 docs/36 §六、M21 docs/30 §2
· 98 於 deg 3 之塊子集和 133,402 種 —— M24 docs/36 §八（含零維塊 ×16 之更正）
· dof = 1、2B 唯一剩餘參數 —— M24 docs/45；「4」六讀法 —— 同檔 §二
· A₅ 不可作用於 C₈₈（Aut = D₈₈ 無階 3、5）—— M24 A10／M34；本輪獨立機核階分佈
```

---

## 七b、水位與檔案（收尾同步；插於 §七 與 §八 之間，編號不重排原文）

```
state partial｜ledger 78/89（01 16/16｜02 13/15｜03 4/5｜04 9/10｜05 5/7｜06 5/5｜07 10/11｜08 1/3｜09 5/6｜10 3/3｜11 4/5｜12 3/3）
audit：判詞見 data/90_audit_verify.json（不抄數字）
data：01_reconstruction_gate.json、02_block_structure.json、03_grading_gate.json、04_natural_bigrading_and_zoo.json、05_complete_pool.json、06_m37_compat.json、07_sign_side.json、08_dim134_split.json、09_natural_selection.json、10_natural_idempotent_and_carrier.json、11_schur_pool_official.json、12_n8_joint_precheck.json、90_audit_verify.json
logs：01.txt、02.txt、03.txt、04.txt、05.txt、06.txt、07.txt、08.txt、09.txt、10.txt、11.txt、12.txt、90.txt、99.txt
scripts：01_reconstruction_gate.py、02_block_structure.py、03_grading_gate.py、04_natural_bigrading_and_zoo.py、05_complete_pool.py、06_m37_compat.py、07_sign_side.py、08_dim134_split.py、09_natural_selection.py、10_natural_idempotent_and_carrier.py、11_schur_pool_official.py、12_n8_joint_precheck.py、90_audit_verify.py、99_verify_all.py
docs：00_preregistration.md、01_prereg_round2.md、02_prereg_round3.md、03_results.md、04_m37_compat.md、05_results_round2.md、06_scripts_manifest.md、07_audit_report.md、08_residuals_and_open.md、09_prereg_round4.md、10_results_round3.md、11_prereg_round5.md、12_results_round5.md、13_prereg_round6.md、14_results_round6.md、15_handoff_n8.md
```

---

## 八、第二輪加厚（2026-12-04；append-only）—— H2 之二歧定理 ＋ sign 側自機核

> 機核：`scripts/07`（10/11）、`scripts/08`（1/3）→ `docs/05_results_round2.md`。判詞不變，只加硬。

```G15–G16
#sign = 2（C₈₈ labelled proper 2-colouring，自算）
A₅ 單（偶置換顯式：共軛類 [1,12,12,15,20]；正規子群只有 {1}, A₅）⟹ Hom(A₅,ℤ₂) = 1
⟹ Π_sign 之 ℤ₂ 標籤**無 A₅-內容**：「2」與「4」住喺兩個唔可以經 A₅ 溝通嘅層
```

```G17 ★ 二歧定理（H2 之結構級判死）
M = Hom_{A₅}(ρ,Λ²V) ≅ triv⁸（Schur）
  「4」= V₄  ⟹ dim Hom_{A₅}(M, triv²⊗V₄) = 8·2·m₁(V₄) = 0
  「4」= 數值 ⟹ dim Hom_{A₅}(M, triv⁸)     = 8·8        = 64
典範要求 = 1 ⟹ {0, 64} ∌ 1 ⟹ Π_{2B} **無典範分解**（甲：不存在；乙：64 維隨手一點）
```

```G18–G19（含第四項自我否證）
原假設「𝒫 內無 dim 134 ⟹ 36 與 98 從未互補」→ 實測 **13 個** dim-134 canonical 對象
（全在 k = 3／5）⟹ 假設錯，原文保留；逐個核等型分裂：**0/13** 有 (36,98) 分裂
Λ²V 內 Λ²(V₄⊕V₅)=36 與 cross=98 **相交 20**（= V₄⊗V₅）⟹ 非直和
8 = 1·8／2·4／4·2／8·1 —— 4 種分解，無結構準則
```
