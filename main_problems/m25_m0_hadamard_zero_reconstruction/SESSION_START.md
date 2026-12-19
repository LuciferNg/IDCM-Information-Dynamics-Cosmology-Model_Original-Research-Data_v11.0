# M25 SESSION_START — M₀ 由零點重構（逆泰勒／Hadamard）推導

<!-- registry
pid:     M25
title:   M₀ 由零點重構（逆泰勒／Hadamard 因子分解）推導 —— 非階梯路線
state:   closed
verdict: falsified
flags:   -
owner:   M25
created: 2026-11-23
updated: 2026-11-25
prereq:  O31, O38, M8, O212, O211
source:  調律者2026-11-23「開新M在其他session推」
-->

> **狀態**: ✅ **已執行完（2026-11-25，唯一輪）** — 本檔已由「起手式」轉為「收官記錄」
> **原狀態（保留）**: 📄 已註冊 — 未開始（只開不推）；原起手內容見 git 歷史與 `SESSION_START.md.pre_patch_*`
> **來源**: 調律者 2026-11-23「開新M在其他session推」
> **觸發**: 2026-11-23 對話 —— 「M₀ 唔係爬上去，而係在零之間循環跳躍 ⟹ 本質係一條逆泰勒展開」

---

## 一、接手起點（新 session 若需覆核，按此序）

1. `final_result.md` —— 一句話結論 ＋ 全部關鍵式 ＋ 禁區（**先讀此檔**）
2. `docs/05_audit_and_verdict.md` —— 判詞總表、殘留、禁區
3. `docs/00_preregistration.md` —— 凍結合約（§1–§7）＋ §8 更正附註
4. `docs/01`–`docs/04` —— 四節推導本體
5. `scripts/00`–`06` + `logs/` + `data/` —— 全鏈可重跑（216/216）

## 二、本輪判詞（三問）

```
H1  質量譜係唔係某生成函數之零點集？        ✅ 係 —— γ_k 恰為 88-cycle Laplacian 之譜
H2  評估點由結構唯一選定？                  🔴 帶內強制點值域 [−4,0]（分類完備）；帶外 rung 空檔 ≥ 1.73 dex
H3  M₀ = 錨 × Hadamard 值 為唯一形式？       🔴 標度定理 T5 ＋ 邏輯二分支 ⟹ 不可能；但 M₀ = 跡歸一化 🟢
```

## 三、唔准做（禁區，本輪新增）

- 🔴 零點重構求 M₀（M25-T5 已封）
- 🔴 以譜帶內任何點爬 > `B = 4`（帶寬界已封）
- 🔴 帶外 Lucas／整數階梯命中 M_Pl/M₀、N_O38、M₀/E_kchain（rung 空檔 ≥ 1.73 dex）
- 🔴 由目標反解 `u` 或評估點 `x`（O136 禁區之 M25 版本）
- 🔴 `φ^x` 事後反解、事後加評估點／候選函數（原禁區，不變）
- 🔴 重推 M8 三路與純計數族；v11 → v10 反向推送
- 🔴 以「0 命中」單獨宣稱否證（本 M null ≈ 6.36352e−7，功率不足）

## 四、已知陷阱（本輪實錄）

```
⚠️ 乘積索引：P(x) = ∏_{k=0}^{87}(x − γ_k) 係 88 因子。寫 k = 0..88 會把 γ_0 = γ_88 重複計入 ⟹ 得 x·P(x)
⚠️ x = 2 係雙根（γ_22 = γ_66 = 2），唔係單根；γ_44 = 4 才係唯一單根
⚠️ 兩套譜勿混：44 譜閉式 4^m/2 + N_d·C(2m,m)（S_1 = 90）vs 88 譜閉式 N·C(2m,m)（S_1 = 176）
⚠️ 逆泰勒母函數要扣 m = 0 項（−1/2），否則差 44.5
⚠️ |P(−φ)| = 6.6e45 對 N_O38 = 1.8e40 只差 5.6 dex —— decade 巧合，禁升格
⚠️ 浮點掃描只用於帶寬界收據；一切恆等式用 mpmath dps ≥ 130 或 Fraction/整數
```

## 五、四件套分工

| 檔 | 角色 |
|:--|:--|
| `README.md` | 對外導引（非賬本） |
| `01_problem_record.md` | §一–§七 註冊原文（未改）＋ §八 推導時序索引 |
| `SESSION_START.md` | 本檔 = 收官記錄 |
| `final_result.md` | 結果摘要（RESULT_TEMPLATE 格式） |
| `docs/` `scripts/` `logs/` `data/` | 推導鏈 ＋ 可重跑 ＋ JSON |
| `problem_register/` | 生命週期（pid `M25`，`close verdict=falsified`） |

## 六、未閉項（屬他處，勿在本 M 重開）

| 項 | 歸屬 |
|:--|:--|
| M₀ 之數值結構（μ = M₀/M_Pl） | M8 open-1（需不含行列式／冪律／一致性／計數族之新算子） |
| `E_kchain` 兩慣例（6.8717e9 vs 6.417006419e9，差 7.09%） | M8／O38（已 register `note` 請求裁正典） |
| 質量算子跡歸一化之物理命名 | 結構完備後另一步（依 SOUL 不命名） |

---

## 七、本 session 完成（2026-11-30 收尾輪／八步協議）

```
① 腳本歸檔      scripts/00–04（L1）·05（L2）·06（L3）·07（audit）·08（入站重算）
                ＋ oneoff/probes_M25 探針 2 支（doc-only，無 JSON）＋ 清冊 docs/06
② audit-verify  scripts/07_audit_verify.py：A1–A10（腳本覆蓋／doc→script／data→doc／log==json／
                引用解析／水位／舊節豁免／關鍵常數／宣稱vs機核／跨記錄字面依賴）＋ H1–H4 衛生
③ 數字無漂移    trace sweep（docs 全部 ≥4 位小數值對 data／logs 數字串）；孤兒 0（見 data/07）
④ handoff 檢查  register status --pid M25：待承接 2（M30 N6；M8 E_kchain 裁決）
⑤ handoff 交付  已 handoff 回 M30（名義已答＋δ 去向）與 M8（收據）⟹ 待承接 0
⑥ 交付後審計    入站影響重算 scripts/08：T3a=variant B（dev 4.1e−6）／T3b=A（dev 1.4e−8）／
                dex 位移 6.1e−9 ⟹ 零重算；0-bit 獨立重算（λ 6 值 ≤1e−40）；標籤覆蓋 4/4
⑦ 四件套        final_result／README／SESSION_START／01_problem_record 已同步（append-only）
⑧ 殘留          本記錄範圍內 = 0；屬他處 4 項已 register 發還（見 docs/08 §6）
```

**缺陷錨申報**：`M₀ = defect anchor（非公理）`；含 M₀ 之量 −1 defect anchor；禁「零參數」（M30 `docs/07` §4 規格）。

## §八 第二輪（2026-12-04）：IN-7 入站與 09 支

```
入向 7 條全回（新增 IN-7 M1 δ 賬本）；待承接 0
新增支 scripts/09_m1_delta_co_propagation.py（10 checks）⟹ ledger 254 / 254 PASS
審計：scripts/07（A6 之 ledger 已改為由 own_checks 動態匯總，禁寫死）
判詞：N1 以「δ 賬本結構性 no-go」閉合；錨定質量集選擇屬 M1 OB9（M6／M8 域）
```

## §九 第三輪（2026-12-04）：範疇不可能

```
scripts/10（10 checks）⟹ ledger 264 / 264 PASS
判詞升級：任何只依賴零點集形狀之泛函不含 M₀（核 1 維）；一個質量即閉合標度
docs/10 = 定理全文；殘留真位置（M₀ 除以 ħω_ring 之純數）屬 O38 域，不在本記錄
```

## §十 第四輪（2026-12-04）：逆泰勒三分

```
scripts/11（13 checks）⟹ ledger 277 / 277 PASS
① 形狀：閉式直接得（逆推冗餘）　② 經驗矩：κ(44) = 1.7e84、δ* = 3.0e−87（不可行）　③ 標度：範疇不可能
docs/11 = 全文；H1 ✅／H2 🔴／H3 🔴 不變
```

## §十一 第五輪（2026-12-04）：M25-T7 平方分解

```
scripts/12（12 checks）⟹ ledger 289 / 289 PASS
P = 4(T₄₄²−1)：帶寬界成恆等式、下界 −4 取到（B 尖銳）、零點 45、重數 43×2+2=88、階梯＝Lucas 加倍
docs/12 全文；docs/03 附註更正（arccosh 僅 m 偶）；判詞不變
```

## §十二 第六輪（2026-12-04）：M25-T8 宇稱分裂

```
scripts/13（18 checks）⟹ ledger 307 / 307 PASS
P = (Q−2)(Q+2)、Q monic deg 44；跡各 88；Res = 2⁸⁸
矩退化：k ≤ 43 兩 sector 矩相同；k = 44 分裂，差 176
J8b 誠實負面：反射 sector 45/43（非 44/44）
```

## §十三 第七輪（2026-12-04）：O38 對齊（唯讀）

```
scripts/14（10 checks）⟹ ledger 317 / 317 PASS
N_O38 重算對齊；缺口秩 1（F_e／f_p⁻¹／M_Pl/M₀ 皆同一 μ）；(T) 定位 ⟹ 譜掃描範疇上註定
v10 零寫入；不代 O38 改判詞
```

## §十四 第八輪（2026-12-04）：M25-T10 sector 矩閉式

```
scripts/15（11 checks）⟹ ledger 328 / 328 PASS
p_k^(±) = N_d·C(2k,k) ± N·C(2k,k−N_d)；分裂於 k = 44；精確界 87；首次失效 k = 88（偏差 +N）
docs/02 之「m ≤ 87」現由 Chebyshev–Gauss 求積精確界導出
```

- **第八輪補充**：`scripts/14` P2e（與 M30 之 μ 於輸入精度一致）；ledger `329 / 329 PASS`。

## §十五 第二輪八步收尾（2026-12-04）

```
支集 16｜ledger 329 / 329｜audit 34/34｜trace 0 孤兒｜待承接 0
記錄層：docs/04、05、07、08 加 §用語更正（除數 90 → 分母 90），依 corpus 正典配對
下游：零重算（標籤級修正）
```

## §十六 階段性 closeout（2026-12-04）

```
本次 session 終止點：全鏈 329 / 329、audit 34/34、域內殘留 0、待承接 1（M30 終端 ack）
交付：scripts 16（00–15）、docs 16、data 16、logs 16、四件套
重開：見 final_result §第十輪 R1–R4；無新結構不重推
```

## §十七 第十一輪（2026-12-20）：三分 → 兩分

```
入向：M8 指正第②層不獨立（γ 定義不含 M₀ ⟹ 任何 γ 函數 0 次齊次）
機核：P3d（差 ≤5.9e−81）、P3e（比值 = λ^d）⟹ 14 = 13 checks，ledger 331 / 331
處置：docs/14 §9 兩分；判詞不變
```
