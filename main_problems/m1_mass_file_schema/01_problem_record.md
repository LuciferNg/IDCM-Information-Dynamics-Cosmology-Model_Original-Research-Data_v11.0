# M1 — 質量檔案 schema：帳本編碼（ledger encoding）與判別力

<!-- registry
pid:     M1
title:   質量檔案 schema：帳本編碼（ledger encoding）與判別力（Reality-Architecture; 由 v10 O251 遷移）
state:   partial
verdict: partial
flags:   migrated-from-O251; route-ledger-encoding; format-layer-only; no-flavour-map; first-round-done
owner:   M1
created: 2026-10-14
updated: 2026-11-22
prereq:  M2 (互換律/質量泛函) + M4 (譜代數/單模界/密度閘) + M5 (束縛態) + M6 (容量/支撐定理/dof 定理) + M8 (M₀=單位) + M9 (判別力門檻) + M10 (合法性) + M11 (通道算子); O212/O204/O237/O239/O140/O216/O144/O120/O209; O115 (v11 遷移協議)
source:  調律者2026-10-14 O251→v11 M1；2026-10-28「讀取M2-M10現階段結果，整合並選擇一條和現有M系列不衝突的路線，結合M1原有路線，重寫起手三件套」
-->

> **狀態**: ⚪ **registered — 路線已定（2026-10-28 重寫），未開推**
> **定位**: **格式層（format layer）**——唔產生新物理數值，只決定「一個質量檔係咩、兩個檔幾時係同一檔、一個檔有幾多判別力」。
> **原文**: 2026-10-14 版三件套完整存於 `backups/*.20261028_1150.bak`（不刪；本檔為路線重整後之正文）。
> **路線**: 帳本編碼（ledger encoding）＝ 以 M2 已證質量泛函 `m = M₀Σσ_nγ_n` 為唯一骨幹，攻「完備性／正規形／判別力」三件格式問題。

---

## 一、問題陳述

**原 reframe 保留**：唔問「夸克在時空如何存在」，問「質量檔案嘅函數結構同變量」。經 M2–M11 四個月推演，骨幹已被上游釘死，剩低嘅**只有格式問題**：

> 給定 `Σγ = 90`（O211）、`M₀`（O212 唯一錨）、`γ_n = 4sin²(nπ/88)`（O204/O140），
> **一個質量檔 = 邊個 σ？同一質量值有幾個合法 σ？幾時 σ 有判別力？**

三問全部屬**編碼層**：唔需要新算子、唔需要新常數、唔碰任何 M 之攻堅範圍。M1 交出嘅係**判準**，唔係質量值。

**與原大綱之對應（唔推倒，只收窄）**

| 原 | 現 | 變化理由 |
|:--|:--|:--|
| P1 五層 audit | **R1 層約化表** | 五層已被上游壓成「3 可運算 + 1 外部」；audit 變成證明層數約化係被迫（M2 合併 transform+operators、M4 判死 labels 運算化、M5 佔束縛態） |
| P2 topology／faces（c(n) 家族） | **R2 編碼多重性** | 「9 點相連」需 flavour→vertex 映射（O140 docs/19 明言不存在；M5 docs/07 A₅ 非二部再證）⟹ 拓撲改問「等價類／多重性」，唔問家族歸屬 |
| P3 O54 vs O239 鏈統一 | **R4 三鏈＝三 preset** | 唔止兩條：加 M4 `Δm²+R`；且 M9 已判 `|Δm|^{φ²}` 428.4σ 死 ⟹ 統一結論係「一格式多 preset」＋一死兩活之分工 |
| P4 「schema 完整」判準 | **R3 正規形 + 判別力判準** | 「完整」若無判別力即等於「標籤」；判準改為可數之 ρ（編碼多重性）≥/≤ 門檻 |

---

## 二、已確立嘅結構（上游，逐項附出處；本 M 只引用不重推）

```
🟢 質量泛函（M2 §2，11/11）：m = M₀·Σ σ_n γ_n，σ ∈ [0,1]^44；零新常數
🟢 守恆帳本（M2 §1，16/16）：m/M₀ + E_sync = Σγ = 90；E_sync = 61.5；E_proj = 28.5；K_tree = 33
🟢 partial 被迫（M2 §4①）：S(k)=Σ_{n≤k}γ_n 對 k=0..44 無值 = 28.5（最近 k=27，dev 0.61546309）
                             ⟹ σ 必含 ≥1 個 partial；f_proj = 0.771960195963；
                             ‖P²−P‖ = f_proj(1−f_proj) = 0.1760376518118（T_pipe 係收縮，非冪等投影）
🟢 譜代數（M4 docs/10；M8 R8′）：γ_n = 2−2T_n(cos π/44) ≡ 4sin²(nπ/88)（實算 max|Δ| = 1.07e−29，n=1..44）
                                  γ_{n+1} = 2cγ_n − γ_{n−1} + 2γ₁；全譜 ∈ ℤ[γ₁]（sympy 0 差）
                                  γ_n + γ_{44−n} = 4；Πγ = 4N_d = 176
🟢 單模界（M4 docs/19 B；M9 獨立）：CAP = γ₄₄/γ₁ = 784.9646644 ⟹ 任何單模比值 ≤ CAP
🟢 容量定理（M6 docs/07）：λ_max(k) = 4k − Σ_{j<k}γ_j（偏差 < 1e−40，44/44）→ **措辭更正見 §十六 C1**
                           λ_max(1,2,3,4,8,12,22,44) = 4 / 7.994904 / 11.9745471129823725474768 / 15.92884084492469158645023 / 31.29634821199675781112643 / 45.50565047058945257313879 / 72.999369 / 90
                           推論：支撐每 +1 mode，質量上界只升 ~4M₀ ⟹ 「身份清晰」止於 λ < 8
🟢 多量子（M6 docs/07 §3）：每量子 λ ≤ Σγ = 90 ⟹ n_q ≥ ⌈λ/90⌉（m_p: 1；v_SM: 99；M_Pl/M₀: 4.86e18）
🟢 標度（M8 R3′，20/20）：M₀ 只係**單位**，唔係獨立標度 ⟹ dof_scale = 1；μ 係模型唯一自由無量綱參數
🟢 標籤（O216/O144；M4 docs/22）：色荷 = 嵌入層標籤非譜量；標籤加性 41.5σ 否證 ⟹ 標籤層只可分類
🟢 判別力門檻（M9）：同一量唔可以有兩個合法身份；判準 = 事前性／族可落空／dof 成本／域論
🟢 功率判準（M8 R7′）：null 可作證據 ⟺ ρ ≥ 3；命中可作證據 ⟺ ρ ≤ 0.1；單目標掃描證據上限 ≈ 1 bit
🟢 完備性觀察（M10 W5；O120）：質量值層 dof=0（9! 精確解）⟹ 零預言力（本 M 之 T1 要把觀察升為定理）
🔴 層缺口：拓撲層「faces」冇結構定義；標籤層已死；束縛態屬 M5（外部）；合法性屬 M10（外部）
```

---

## 三、未確立（🔴 本 M 開放問題）

```
🔴 P1（層約化）: 五層 → 幾層係被迫？每層係「可運算／只可標註／外部」邊一類？
                  判準：一層若改動唔改變任何預言 ⟹ 空層（擾動測試，見 §五④）
🔴 P2（多重性）: 給定質量 m，容差 ε 下支撐 ≤ k 嘅編碼數 ρ(m;k,ε) 有幾多？可否精確計數？
                  猜想：ρ 對 m 單調增；清晰區止於 λ_max ≲ 8（與 M6 同界）⟹ 重粒子公式必屬後驗凑數
🔴 P3（正規形）: 「同一質量檔」嘅等價關係係咩？canonical = (n_q, partial 數 p, 支撐 k, lex) 全序下唯一？
                  若唔唯一 ⟹ 檔案格式不完備（同一物兩個編碼不可判別）
🔴 P4（三鏈分工）: O54 投影鏈／O239 |Δm|^{φ²}／M4 Δm²+R —— 是否同一格式之三個 σ-選擇規則？
                  已知：φ² 已 428.4σ 死（M9）；Δm²+R 僅代內；投影鏈 = σ 遮罩
🔴 P5（判別力成本）: partial 數 p = dof 成本？若 9 費米子只需 p = 1（M2 f_proj），則 M1 交出「零額外自由度」證書
```

---

## 四、攻擊路線

```
R1 層約化表（成本 low、零新推導）: 五層逐層標「可運算／只可標註／外部」，每格附 O/docs/腳本編號；
   擾動測試判空層。產物 docs/01_layer_reduction.md（表格 + 反例檢查）

R2 計數引擎（成本 medium，本 M 核心）: meet-in-the-middle 精確子集和計數（44 模，support ≤ 4 可全枚舉），
   輸出 ρ(m;k,ε) 表（9 費米子 × k=1..4 × ε=1e−3/1e−4）+ MC null 10⁷ + 與 M6 λ_max 界對照。
   產物 scripts/01_multiplicity_engine.py、docs/02_multiplicity.md

R3 正規形／等價類（成本 medium）: 定義 canonical 全序，證明存在＋唯一；等價類 = 同 (m, labels) 下之 σ 集合；
   若出現兩檔不可判別 ⟹ 記 format no-go 並判「標籤層必須攜帶 σ」。產物 docs/03_canonical_form.md

R4 三鏈對照（成本 medium）: O54／O239／M4 三鏈逐項落同一泛函，判「同格式不同 preset」或「異格式」；
   φ² preset 以 M9 之 428.4σ 判死（不重推），Δm²+R 判為代內差值算子。產物 docs/04_three_chain_presets.md

R5 界面契約（成本 low）: 對 M2/M5/M6/M8/M10/M11 各寫一行輸入/輸出契約 + 不重推清單（§十）。
   任何跨 M 訴求只經 register handoff，不在他人目錄寫檔。
```

---

## 五、驗證標準

```
✅ P1: 層約化表完成，且每層有擾動測試（改該層 ⟹ 預言改變，否則標「空層」）
✅ P2: ρ(m;k,ε) 精確可重現（data 與 stdout 逐位一致）＋ MC null 10⁷ ＋ 與 M6 界一致或明確矛盾
✅ P3: 正規形存在／唯一證明（精確全序，非浮點排序）；反例搜索 0 命中
✅ P4: 三鏈判定為「同格式多 preset」或「異格式」，附逐項輸入輸出對照表
⚠️ 免死金牌閘（O239 R36 遺留）: schema 未完**唔可以**當 O239 60% 殘差之解釋；殘差歸屬仍在 O239/O136
⚠️ 判別力門檻（M9/M8）: 任何「命中」必須 ρ ≤ 0.1；任何「落空」當證據必須 ρ ≥ 3；單目標證據上限 1 bit
```

**四道硬測試**（閉合宣稱必過）：① 自由度成本（零參數；本 M 之 dof = partial 數 p）② MC null（10⁷，5σ）③ 可證偽＋樣本外盲測 ④ 結構剛性（微擾）

---

## 六、預註冊預言（先寫死，後對數）

| # | 預言 | 判死條件 |
|:-:|:--|:--|
| **Q1** | ρ(m;k=2,ε=1e−3) ≤ 10² 對 e、μ；ρ(m;k=3) ≥ 10³ | 若 e/μ 之 ρ(k=2) > 10² ⟹ 「輕粒子身份清晰」不成立 |
| **Q2** | 9 費米子只 e、μ 落入 λ<8 清晰區（k ≤ 2） | 若有第三粒落入 ⟹ M6 支撐界與 M1 計數不一致，須對帳 |
| **Q3** | canonical 編碼 9/9 存在且唯一 | 任何一粒歧義 ⟹ 格式完備性 no-go |
| **Q4** | 全 9 費米子只需 p = 1 個 partial（即 M2 f_proj 為唯一連續自由度） | 若需 p ≥ 2 ⟹ 發還 M2（泛函唯一性受挑戰），本 M 記 🔴 |
| **Q5** | τ 之 k_min = 19（λ ≤ 4k 界）、b 之 n_q = 2、t 之 n_q = 69 | 與 M6 §3 表不符 ⟹ 上游數字錯，先對帳後續推 |

**Q1–Q5 於 R2/R3 首輪一次過檢定；命中與落空都要寫入 `docs/05_prereg_results.md`（不改預言原文）。**

---

## 七、推導時序索引

> ⚠️ **只可 append 新行，禁回溯污染舊行。**

| # | 日期 | 事件 | 產物 |
|:-:|:-----|:-----|:-----|
| 1 | 2026-10-14 | 註冊 M1（由 v10 O251 遷移；blender 類比 reframe；只開不推） | v10 O251 記錄（史料）；M1 起手檔 |
| 2 | 2026-10-28 | 整合 M2–M11（10 個 M 之現階段結果）⟹ 路線定為「帳本編碼／判別力」；重寫起手三件套（原文存 `backups/*.20261028_1150.bak`） | 本檔 §一–§十；README；SESSION_START |
| 3 | 2026-10-28 | 上游核實：`γ_n = 2−2T_n(cos π/44) ≡ 4sin²(nπ/88)`（max\|Δ\| 1.07e−29）；`M₀` 兩義（O204 27.9009145112 MeV vs O239 0.033331 MeV）確認 | §二；§八 禁區 T1/T2 |
| 4 | 2026-10-28 | **R1 層約化**：鏡射恆等 4.2169e−81；N=86/88/90 令 9/9 最佳編碼改變；L2 比值全不變、L4 置換 200/200 不變 ⟹ 三件 + 兩空層 + 三外部 | `docs/01`、`scripts/00`、`data/00`（4/4） |
| 5 | 2026-10-28 | **R2 多重性**：ρ_bin（μ k*=2 ρ=1；s k*=3 ρ=7；其餘 7 粒 k≤12 為 0）；ρ_1p 爆炸至 285,784；coverage k≤4 = 17.040 %；MC 10⁷ null p(μ)=0.113 | `docs/02`、`scripts/01–02`、`data/01–02`（3/3、3/3） |
| 6 | 2026-10-28 | **R3 正規形**：顯式編碼（μ {11,31}、s {2,5,31}、τ 19 模、c 13 模）；簡併度 1／7／513／4285；退化解定理（t<4 ⟹ S=∅, σ₄₄=t/4）；跨量子 b n_q=2／t n_q=69 | `docs/03`、`scripts/03`、`data/03`（3/3） |
| 7 | 2026-10-28 | **R4 三鏈**：一骨架三 preset；φ² 域外（√5 conductor 5 ∤ 88）＋M9 428.4σ；Δm²+R 只代內 | `docs/04`、`scripts/04`、`data/04`（3/3） |
| 8 | 2026-10-28 | **預註冊對帳**：Q1 🟡 半、Q2/Q3/Q4 🔴、Q5 ✅ ⟹ state=partial；全鏈重跑 JSON byte-identical（5/5）；文檔↔數據 89/89 | `docs/05`、`scripts/05`、`scripts/run_chain.sh` |
| 9 | 2026-10-28 | **R6 跨量子**：E／F 兩律皆零參數精確重現 b、t ⟹ 不可識別；六含量 k_min 7–39、ρ 19–1393、k≤2 零命中；R6-Q1／Q2 皆 FAIL ⟹ **no-go**；新禁區 D1／D2 | `docs/06`、`scripts/06`、`data/06`（8/8） |
| 10 | 2026-10-28 | 全鏈 7 支重跑 exit 0、JSON byte-identical（6/6）；文檔↔數據 **149/149**；register 仍 partial（不 close，觸發器見 README） | `scripts/05`、`scripts/run_chain.sh`、register note |
| 12 | 2026-11-22 | **殘留攻堅 OA1–OA4 全閉**：coverage 精確至 k=8（34.2289 %，嚴格單調）｜質量 1σ 敏感度（μ P=1.000、**s P=0.741 ⟹ 降級**）｜退化域定理＋1e4 格網 0 反例｜7/9 無編碼成因分解（有解 2／容量 2／密度 3／多量子 2） | `docs/13`、`scripts/11`、`data/11`（9/9） |
| 11 | 2026-10-29 | **入站 handoff 審計**：jsonl 3565 行＋sqlite 交叉 —— 入境 1 條（2026-10-20 `merged` m1→M1，無 ask）判 **closed-moot**；出境 2 條（M4 改名請求、M10 W5 供給）**皆不追**（M4 改單邊消歧）；check HARD/BLOCK-DRIFT 0；來源目錄零寫入 | `docs/07` |

---

## 八、禁區（已否證／已判死／符號陷阱，不得重推）

```
T1 符號：M₀ 在 corpus 有兩義 —— O204/O212/M4/M6/M8 = 27.9009145112 MeV（錨）；O239 之 M₀ = 0.033331 MeV（1 參數 fit）。
          本 M 一律用錨值，引用 O239 數字必先標「O239-M₀」。
T2 符號：M4 docs/13、docs/15 之「機制 M1／機制 M2」係 *機制代號*（γ₁ per-level / dim su(8)），**唔係問題 M1/M2**；
          引用時寫「機制 M1（M4）」。（改名請求已由本 M register handoff 提出，不在 M4 目錄改字。）
T3 flavour→mode/vertex 映射 = 不存在（O140 docs/19；M5 docs/07 A₅ 非二部）⟹ 不得由家族分組反推譜身份
T4 單模跨代 = 結構不可能（M4 docs/19 B；M9 獨立：τ/e = 3477.23 = 4.43×CAP）
T5 φ 冪族（含 |Δm|^{φ²}、φ^{11+7/88}）= 已否證（M9：428.4σ；K_φ 閘 FAIL）；禁 φ-power fitting
T6 ℤ[γ₁] 多項式框架 = 無鑑別力（M4 Q5 判死）；禁以多項式命中冒充身份
T7 質量值預言 = 零預言力（M10 W5；O120 9! 精確解 dof=0）；本 M 唔預言任何質量數值
T8 M₀ 之推導 = 屬 M8/O38（本 M 只接受「M₀ = 單位」）；4.095e38 之生成已判非 on-chart 比值
T9 束縛態／⟨1/r⟩ 重疊 = M5 擁有；em 通道算子 = M11（W1）；合法性判準 = M10；dof 定理 = M6；Ω 比例 = M3
T10 味標籤核（含 Z₂ 號核）= 四層全否證（M5；D/D* 8.48σ 樣本外）
T11 hadron 模基 ⟨O⟩ = w₁−w₄ = 雙重死（M7 verdict negative）；且加性強制 ⟨O⟩≡1 與 BMW 3.36σ 衝突（已 handoff）
```

---

## 九、相關文件

```
- 本 M 原文（2026-10-14 三件套）: backups/README.md.20261028_1150.bak 等三檔
- v10 O251 — 遷移來源（v10 凍結唯讀；register state=merged → v11 M1）
- M2 docs/01 §1–§4 — 帳本、算子身份、互換律、partial 被迫（本 M 之骨幹）
- M4 docs/10（譜代數）、docs/19（單模界）、docs/13/15（機制代號）、docs/22（標籤加性）
- M5 docs/01–09（束縛態／1/r⟺w=b／on-site 接觸項）— 外部
- M6 docs/07（支撐定理 λ_max(k)、身份清晰 λ<8）、docs/14（尺度軸定理）
- M8 docs/05/07/08（M₀=單位、雙因子、功率判準 ρ）
- M9 README（CAP、428.4σ、判別力四判準）
- M10 README（W1–W6 牆、最輕態定理、合法集 90/90）
- M11 README（em 通道算子層，U5）
- O211（Σγ=90）、O212（dof=1）、O204（γ_n/M₀）、O237（質量=脫相位）、O239（閉合式/殘差/c(n)）、
  O140（階梯正典）、O216/O144（標籤層）、O120（質量層 dof=0）、O209（u/d 角色=觀測輸入）
```

---

## 十、界面契約（跨 M，只讀不寫）

| 上游 | 本 M 從佢取 | 本 M 回佢 | 紀律 |
|:--|:--|:--|:--|
| **M2** | 泛函 `m = M₀Σσγ`、帳本 90/61.5/28.5、`f_proj` 唯一 partial | 若 Q4 需 p ≥ 2 ⟹ handoff 挑戰泛函唯一性 | 不重推互換律 |
| **M5** | 束縛態／重疊層存在（外部層） | 檔案格式預留 `bound_state` 欄（只佔位，不填） | 不推 ⟨1/r⟩、不推味標籤核 |
| **M6** | `λ_max(k)`、`n_q ≥ ⌈λ/90⌉`、身份清晰 λ<8 | 獨立計數 ρ 對照其支撐界 | 不重推 dof 定理 |
| **M8** | 「M₀ = 單位」、μ 唯一自由參數、功率判準 | 判別力 ρ 之門檻套用其規則 | 不推 M₀ 絕對值 |
| **M9** | CAP、四判準（事前性／可落空／dof／域論） | 多重性計數作為「族可落空」之量化工具 | 不重推輕子比 |
| **M10** | 「存在 ≠ 合法」、W5 牆（dof=0） | T1 定理把 W5 由觀察升為結構必然 | 不重推合法性判準 |
| **M11** | em 通道算子層為外部缺口 | 檔案格式預留 `channel` 欄 | 不碰通道算子 |
| **M3** | Ω 41:19:3（帳本宏觀面） | 無 | 不碰 Ω |
| **M7** | hadron 模基 negative（禁區） | 無 | 不重推 w_k(h) |

---

## 十一、首輪結果（2026-10-28；append-only，不改 §三 原文）

**狀態更新**（§三 P1–P5 之處置）

| 原 | 處置 | 結果 |
|:--|:--|:--|
| P1 層約化 | ✅ 完成（擾動測試） | 五層 ⟹ 三件（γ_n／M₀／σ）＋兩空層＋三外部 |
| P2 多重性 | ✅ 完成（ρ_bin／ρ_1p／coverage／MC 10⁷） | 7/9 無二值編碼；ρ_1p 至 2.86e5；μ 證據 0.15–0.19 bit |
| P3 正規形 | ✅ 完成（顯式編碼） | 唯一者僅 μ（deg=1）；τ 513、c 4285 |
| P4 三鏈 | ✅ 完成 | 一骨架三 preset；φ² 域外；Δm²+R 只代內 |
| P5 判別力成本 | ✅ 完成（反證） | 「p = 1」對 t < 4 恆真 ⟹ 退化解，唔係結構（dof 唔可以咁計） |

**關鍵數字**（全部由 `data/00–04` 產生；文檔↔數據 89/89）

```
γ₁ = 0.00509577077949　γ₄₄ = 4　Σγ = 90（精確）
μ  t=3.78691442023  F0 k=2  deg=1   enc {11,31}      dev 6.7935e−04
s  t=3.34756052396  F0 k=3  deg=7   enc {2,5,31}     dev 0.0007610093
τ  t=63.6846508844  F0 k=19 deg=513                  dev 0.00096471916
c  t=45.6257446145  F0 k=13 deg=4285                 dev 9.99999e−04
e／u／d  F1 退化：σ₄₄ = 0.004578693557／0.01935420431／0.04184450655（S = ∅）
b  n_q=2（每量子 74.90793892）　t  n_q=69（每量子 89.63915831）
coverage(k≤4, 1e−3) = 17.040 %　MC null：mean ρ 26.58、P(ρ=0) 0.8297、p(μ) 0.113
```

**三條定理級輸出**

1. **完備性 ⟹ 零判別力**：連續 σ 令任何 t ≤ 90 可表；二值池 k≤4 已覆蓋 17.04 % ⟹ 質量值唔可能係身份（M10 W5 之機制）
2. **退化解定理**：`t < γ₄₄ = 4 ⟹ S = ∅, σ₄₄ = t/4` 恆為 F1 解，與譜無關 ⟹ 輕扇區係連續輸入
3. **簡併度爆炸**：deg 隨 t 由 1 → 7 → 513 → 4285 ⟹ 重粒子公式必屬事後選擇（與 M4 密度閘、M6 身份枯竭一致）

**新開放（唯一）**：跨量子組合律（b／t）——見 `docs/05 §5` R6 預註冊。

**下一步**：R6 跨量子攻堅（下一 session）；判死線 = 需 ≥2 個新參數之律。

---

## 十二、R6 跨量子組合律：no-go（2026-10-28 同日續推）

**結果**：🔴 **不可識別**

```
E 等分       b: 2 × 74.90793892 = 149.815877839 ✓    t: 69 × 89.63915831 = 6185.10192312 ✓
F 滿載+餘額  b: 90 + 59.815877839 ✓                  t: 68 × 90 + 65.10192312 ✓
⟹ 兩律皆零新常數精確重現；σ 連續 ＋ n_q 不可觀測 ⟹ 任意分配等價 ⟹ 質量值層不可判定
```

**六個量子含量之譜測試（ε = 1e−3）**

| 量 | 值（M₀） | k_min | 單模 dev | ρ(k_min) | k≤2 |
|:--|--:|--:|--:|--:|:--:|
| h_b | 30.184122161227 | 8 | 0.86748 | 117 | 0 |
| r_b | 59.815877838773 | 17 | 0.9331 | 25 | 0 |
| h_t | 24.898076881069 | 7 | 0.8393 | 1393 | 0 |
| r_t | 65.101923118931 | 19 | 0.937191 | 19 | 0 |
| c_b | 74.907938919387 | 23 | 9.466e-01 | 1 | 0 |
| c_t | 89.639158306071 | 39 | 0.955377 | 7 | 0 |

⟹ 全部無譜身份（ρ ≥ 19 ⟫ 0.1；k≤2 全零命中）。

**預註冊對帳**：R6-Q1 🔴（「每量子 ≥ 86」係由 t 單一均值外推，b 一測即 74.9079）、R6-Q2 🔴（常數虧損律要求 h_b/2 = h_t/69，實測 15.092061 vs 0.36084169，比 41.824604）。

**新禁區**：D1 不得由 b／t 質量反解量子分配；D2 不得以 γ₁ 格點命中（整數倍）當結構。

**狀態**：維持 **partial**（不 close）。重開觸發器：① M11 通道算子提供量子分配；② M5 束縛態多體合成律；③ 可直接量度 n_q／量子含量之獨立觀測。

---

## 十三、下游影響重推（2026-10-29，`docs/08`）

**指令**：任何下游影響必須重推。掃 M1 所擁有之量（`n_q`／`⌈λ/90⌉`／`17.040`／`20.61`／CAP／`Σγ=90`／`Σσ_nγ_n`／`密度閘`／`coverage`）於 11 個同版本 M ⟹ **7 受影響／4 不變**。

| # | 判 | 重算結果（`scripts/07`，13/13 PASS） |
|:-:|:--|:--|
| P1 | M₀ 兩義**解除** | `27.9009145112 / 0.033331 = 837.0860314`；`0.033331` 係 v10 O239 `m=M₀|Δm|^φ²` 之 1 參數 fit（標度被式吸收），非矛盾；比值 ≈ 27×31 屬單位 artifact 巧合，不作結構 |
| P2 | M6 `n_q` 欄 | 全復現（1／99／4.86e18；`M_Pl=1.220890e22` ⟹ 4,862,007,099,802,766,857）；須改 `n_q ≥`，T3′ 更强 |
| P3 | coverage **慣例依賴** | k≤4：uniform **17.040 %**／log-uniform 池內 **35.155 %**／M4 慣例 **24.877 %** ⟹ 三池數字不可互換 |
| P4 | 支撐閘 | `coverage(k,1e−3) ≤ 0.1` ⟹ uniform 只到 **k=2**（5.535 %；k=3 12.269 % 不合格）；log-uniform 只 **k=1**（0.882 %） |
| P5 | M2 守恆式推廣 | `m/M₀ + Σ_q E_sync^(q) = 90·n_q`；單量子式對 b、t 不成立 |
| P6 | D2 定量 | 目標 30.1841 之 γ₁ 整數倍在容差內命中 **12** 個 ⟹ 格點命中必然多重 |

**已推送**（register handoff，ref `docs/08`）：M2／M4／M5／M6／M10／M11／M12。
**不推送**（附證據）：M3（零命中）、M7（代數依賴）、M8（`4.3758e20` 與兩義無關）、M9（CAP 單量子判死）。
**M1 自身更正**：T1「M₀ 兩義」降級為已解除；`17.040 %` 補標慣例（原文不改，附本節）。

**驗收**：全鏈 **8 支 exit 0**、`data/*.json` 重跑 **7/7 byte-identical**、文檔↔數據 **171/171**；來源目錄（M2/M4/M5/M6/M8/M10/M11/M12）**零寫入**。

**後續（2026-10-29，append）**：M4 於 `docs/46` E3 **接受改名** 機制M1/M2 → **K1/K2**，並修正範圍（只 `docs/15` 6 處；`docs/13` 零命中）⟹ M1 於 `docs/07 §7` 記錄自查錯（原請求範圍過寬），此後引用一律 K1／K2。M10 亦於同日自行重推（`docs/19`）。

---

## 十四、入站 handoff 裁定（第二輪，2026-11-22；`docs/09`）

`incoming 7（含 merged 1）｜已回覆 7｜出向待覆 0`

| 來源 | 判 |
|:--|:--|
| M15 | ✅ ACK closed-moot（其 `N_gen` 掃描不動 M1 任何數字；M1 只在 K2 標籤提及） |
| **M13** | ✅ 裁：**身份閘 vs 比值閘**分離 —— 比值型預言豁免身份閘（「只作比值預言」係合規形式）；但受比值閘。M1 獨立重算 M4 F1：±0.1 % **20.595 %**（M4 20.61 %，差 0.07 %）、±1e−6 0.0266 %、±1e−8 0.000266 %。α=(1,2,4) 若作 3 模式身份 ⟹ **不合格**（k=3 coverage 12.269 % uniform／28.398 % log） |
| M10 | ✅ ACK（慣例表已落地：17.040 % 標最樂觀，另 35.155 %／24.877 %） |
| **M19** | ✅ 裁：`ρ(m;k=1,1e−3)` **9/9 = 0** ⟹ 支撐坍縮零實例；ε=1e−2 只 μ（ρ=**2**，模 37／38）⟹ `k_q` 最高只可寫「μ 之 1 % 級近似標籤」。另納入**層位標記**：assignment 表＝帳本層標籤、非雙射（n=1 三粒子）、不可反查 |
| M6 | ✅ ACK（`n_q ≥`）；位數源釘死：`M_Pl/M₀` 之 `n_q` 差 1.752e−8 ＝ M₀ 位數（27.9009145112 vs 27.9009145112） |
| **M2** | 🔴 **接受其反向修正**：`m/M₀ + Σ_q E_sync^(q) = 90·n_q` 係**簿記恆等式**（0 bit），守恆域 = `Σσγ ≤ 90`（池級 ≤ 2.5111 GeV），粒子級 ≤ 4M₀ ⟹ b／t／核素屬域外 ⟹ `docs/08 §6` append 更正 |

**驗收**：`scripts/08` **6/6 PASS**；全鏈 **9 支 exit 0**；`data/*.json` **8/8 byte-identical**；文檔↔數據 **211/211**；來源目錄零寫入。

<!-- SCRIPTS:BEGIN -->
| 腳本 | 用途 | 產物 |
|:--|:--|:--|
| `scripts/00_layer_perturbation.py` | 五層擾動測試（R1） | `data/00_layer_perturbation.json` |
| `scripts/01_multiplicity_engine.py` | ρ／多重性引擎（R2） | `data/01_multiplicity.json` |
| `scripts/02_mc_null.py` | MC null 10⁷（R2） | `data/02_mc_null.json` |
| `scripts/03_canonical_form.py` | 正規形枚舉（R3） | `data/03_canonical.json` |
| `scripts/04_three_chain_presets.py` | 三鏈 preset 對照（R4） | `data/04_three_chain.json` |
| `scripts/05_doc_consistency.py` | 文檔↔數據逐數對帳 | `—（stdout）` |
| `scripts/06_multiquantum.py` | R6 跨量子不可識別 | `data/06_multiquantum.json` |
| `scripts/07_downstream_propagation.py` | 下游影響重推 P1–P6 | `data/07_downstream.json` |
| `scripts/08_handoff_adjudication.py` | 入站裁定所需獨立重算 | `data/08_handoff_adjudication.json` |
| `scripts/09_canon_table.py` | 正典數值表生成（docs/10） | `docs/10_canonical_values.md` |
| `scripts/10_doc_index.py` | 索引塊生成（本檔） | `01/README 索引塊` |
| `scripts/11_residual_push.py` | 殘留攻堅 OA1–OA4 | `data/11_residual_push.json` |
| `scripts/12_reference_values.py` | 參考值表（衍生純量落盤） | `data/16_reference_values.json` |
| `scripts/13_residual_push2.py` | 殘留攻堅 R4（重粒子／M0／ε） | `data/18_residual_push2.json` |
| `scripts/14_coverage_tail.py` | coverage 尾段（k=9 精確／k≥10 不可行） | `data/19_coverage_tail.json` |
| `scripts/15_nq_capacity.py` | R6：ε 有效帶與 n_q 容量下限 | `data/20_nq_capacity.json` |
| `scripts/audit_chain.py` | §3.1 六項核對＋斷鏈＋四件套 | `data/audit_chain.json` |
| `scripts/l1_reproducibility.py` | L1 原樣可重現（每支兩跑） | `data/l1_reproducibility.json` |
| `scripts/l2_independent_verify.py` | L2 獨立重推導 | `data/l2_independent_verify.json` |
| `scripts/l3_doc_crosscheck.py` | L3 文檔交叉核 | `data/l3_doc_crosscheck.json` |
| `scripts/run_chain.sh` | 全鏈 driver（L1→L2→L3→audit→數值） | `data/run_*.log` |
<!-- SCRIPTS:END -->

---

## 十六、推導輪次索引（append-only；本節置於 §十五 之前，因 §十五 為機器生成、其替換區塊延伸至檔尾）

| # | 日期 | 輪 | 內容（一句） | 產物 |
|--:|:--|:--|:--|:--|
| 12 | 2026-11-30 | R3 | 判別力梯度、完備性、正規形；reference values | `docs/13`、`docs/15`、`scripts/11`、`scripts/12`、`data/16` |
| 13 | 2026-12-01 | R4 | 重粒子 `ρ(k*)`＝4285／513；`M₀` ±20 % 二百點；coverage 至 k=8 | `docs/17`、`scripts/13`、`data/18` |
| 14 | 2026-12-01 | R5 | coverage 尾段 k=9 = 38.32157255 %；k≥10 材料化不可行 | `docs/18`、`scripts/14`、`data/19` |
| 15 | 2026-12-01 | R6 | ε 有效帶 `k_max`＝2／2／3／5；飽和指數 S；`n_q ≥ ⌈t/90⌉`（b 2、t 69） | `docs/19`、`scripts/15`、`data/20` |
| 16 | 2026-12-04 | R6 §E | 支撐收緊 `n_q ≥ ⌈t/λ_max(8)⌉`（c 2、τ 3、b 5、t 198）⟹ 閘內 c／τ 無單量子；存否層敏核（124↔127 之單一因＝網格） | `docs/19 §E`、`docs/08 §8`、`data/21`、`data/22` |

---

| 17 | 2026-12-21 | R7 | 容量窗：`n_q ∈ [⌈t/λ_max(k)⌉, ⌊90/S_k⌋]`；判據 `λ_max(k)/S_k ≥ t/Σγ`；`t` 之齊一支撐上限 **5**、`n_q ∈ [312,323]`；八粒子 k≤9 全可行 | `docs/20`、`scripts/oneoff/nq_window.py`、`data/24` |
| 18 | 2026-12-21 | R7-d／R7-f | 範圍錯自查（per-file cap ≠ 共享池）⟹ 撤回上界與空窗；`M₀` 安全窗 **[−0.40093522 %, +0.15913826 %]** | `docs/21`、`data/25`、`data/26`、`scripts/oneoff/nq_window_r7d.py`、`scripts/oneoff/m0_sensitivity.py` |
| 19 | 2026-12-21 | R7′-d | 顯式分解：`b` 2 檔、`t` 69 檔 **tight**；F0 可表示集 `{μ,s,τ,c}` | `docs/22`、`data/27`、`scripts/oneoff/realize_mass.py` |
| 20 | 2026-12-21 | R7″-a／b | `k*` 必附 ε（`c` 13／`τ` 19@1e−3、`τ` 20@1e−6）；簡併度 1／7／4285／513 **雙方法互證** | `docs/23`、`data/28`、`scripts/oneoff/kstar_existence.py` |
| 21 | 2026-12-21 | R7‴-a／b | `k*(ε)` 全曲線（`μ` 於 1e−2 得 1；`s` 觸底 6.423704e−07）；多檔最小總支撐 | `docs/24`、`data/29`、`scripts/oneoff/kstar_curve_total_support.py` |
| 22 | 2026-12-21 | R7⁗-a／b | 最小槽數結構化搜尋；`s` 分辨極限 null test **判巧合**（p = 0.0784）| `docs/25`、`data/30`、`data/31`、`scripts/oneoff/min_slots_exact.py`、`scripts/oneoff/resolution_null_test.py` |
| 23 | 2026-12-21 | R7⁵／R7⁶ | `s` 觸底於 `k > 10` 不再降；輕區 `u` **1.266205 %**、`d` **3.377212e−04**；`d` 最少槽 = 4；`e` 之 **11.151336 %** no-go（完全枚舉）| `docs/26`、`docs/27`、`data/32`、`data/33` |
| 24 | 2026-12-21 | R7⁷／R7⁸ | 零殘差**不可能**（`M∩ℚ = ℤ`）；核非 Galois 生成（7 < 25，維度必然）；7 軌道跡 `{40,20,9,11,4,2,4}`，Σ = 90 | `docs/29`、`docs/30`、`data/35`、`data/36` |
| 25 | 2026-12-21 | R7⁹／R7¹⁰ | 核基 `{y^kΦ}`；槽數閉式 **`Σc = 2^{k−1} + v_k/2`**；`k = 24` 邊界機制（偏量 = `S_0`）| `docs/31`、`docs/32`、`data/37`、`data/38` |
| 26 | 2026-12-21 | 交叉核＋收口 | F0／F1 三節相容（各加限定：no-go 限整數重數）；對偶 `λ_max`（`λ_max(44) = 90 = Σγ`）；四封發還；階段收口 | `docs/33`、`docs/34`、`data/39`、`data/40`、`scripts/oneoff/lambda_max_dual.py`、`scripts/oneoff/f0_f1_crosscheck.py` |

## 十五、檔案閉合水位（機器生成；`scripts/oneoff/watermark.py` 重生，禁手改）

**三層驗證＋audit 四數**：`L1 16/16` ｜ `L2 10/10` ｜ `L3 57/57` ｜ `audit 12/12`

| # | 檔案 | mtime | 類 | 狀態 |
|:-:|:--|:--|:--|:--|
| 1 | `01_problem_record.md` | 2026-12-22 13:33 | 文檔 | ✅ 已驗 |
| 2 | `README.md` | 2026-12-22 13:33 | 文檔 | ✅ 已驗 |
| 3 | `SESSION_START.md` | 2026-12-21 14:49 | 文檔 | ✅ 已驗 |
| 4 | `final_result.md` | 2026-12-22 13:32 | 文檔 | ✅ 已驗 |
| 5 | `docs/01_layer_reduction.md` | 2026-12-22 04:15 | 文檔 | ✅ 已驗 |
| 6 | `docs/02_multiplicity.md` | 2026-11-30 15:34 | 文檔 | ✅ 已驗 |
| 7 | `docs/03_canonical_form.md` | 2026-12-22 03:01 | 文檔 | ✅ 已驗 |
| 8 | `docs/04_three_chain_presets.md` | 2026-11-30 15:26 | 文檔 | ✅ 已驗 |
| 9 | `docs/05_prereg_results.md` | 2026-11-30 15:51 | 文檔 | ✅ 已驗 |
| 10 | `docs/06_multiquantum.md` | 2026-11-30 16:10 | 文檔 | ✅ 已驗 |
| 11 | `docs/07_incoming_handoff_audit.md` | 2026-11-22 19:07 | 文檔 | ✅ 已驗 |
| 12 | `docs/08_downstream_impact.md` | 2026-12-21 04:04 | 文檔 | ✅ 已驗 |
| 13 | `docs/09_handoff_adjudication_r2.md` | 2026-12-21 01:57 | 文檔 | ✅ 已驗 |
| 14 | `docs/10_canonical_values.md` | 2026-12-22 13:33 | 文檔 | ✅ 已驗 |
| 15 | `docs/11_audit_verify_report.md` | 2026-12-03 22:59 | 文檔 | ✅ 已驗 |
| 16 | `docs/12_open_problems_inventory.md` | 2026-12-22 13:32 | 文檔 | ✅ 已驗 |
| 17 | `docs/13_residual_push.md` | 2026-11-23 03:19 | 文檔 | ✅ 已驗 |
| 18 | `docs/14_scripts_manifest.md` | 2026-12-22 13:32 | 文檔 | ✅ 已驗 |
| 19 | `docs/15_inbound_r3_adjudication.md` | 2026-12-01 01:44 | 文檔 | ✅ 已驗 |
| 20 | `docs/16_closeout_r3_audit.md` | 2026-11-30 23:59 | 文檔 | ✅ 已驗 |
| 21 | `docs/17_residual_push_r4.md` | 2026-12-21 04:04 | 文檔 | ✅ 已驗 |
| 22 | `docs/18_coverage_tail_r5.md` | 2026-12-01 01:45 | 文檔 | ✅ 已驗 |
| 23 | `docs/19_nq_capacity_r6.md` | 2026-12-21 04:02 | 文檔 | ✅ 已驗 |
| 24 | `docs/20_nq_window_and_class_feasibility.md` | 2026-12-21 04:10 | 文檔 | ✅ 已驗 |
| 25 | `docs/21_r7_scope_correction.md` | 2026-12-21 04:11 | 文檔 | ✅ 已驗 |
| 26 | `docs/22_r7d_explicit_decomposition.md` | 2026-12-21 04:19 | 文檔 | ✅ 已驗 |
| 27 | `docs/23_kstar_existence_and_degeneracy.md` | 2026-12-21 04:19 | 文檔 | ✅ 已驗 |
| 28 | `docs/24_kstar_curve_and_total_support.md` | 2026-12-21 22:02 | 文檔 | ✅ 已驗 |
| 29 | `docs/25_min_slots_and_resolution_null_test.md` | 2026-12-21 12:26 | 文檔 | ✅ 已驗 |
| 30 | `docs/26_light_sector_nogo_and_r75.md` | 2026-12-21 05:20 | 文檔 | ✅ 已驗 |
| 31 | `docs/27_light_multislot_and_quadratic_spectrum.md` | 2026-12-21 14:47 | 文檔 | ✅ 已驗 |
| 32 | `docs/28_tau_min_slots_and_mirror_identity.md` | 2026-12-21 12:26 | 文檔 | ✅ 已驗 |
| 33 | `docs/29_zero_residual_nogo.md` | 2026-12-21 14:47 | 文檔 | ✅ 已驗 |
| 34 | `docs/30_kernel_galois_orbits.md` | 2026-12-21 12:54 | 文檔 | ✅ 已驗 |
| 35 | `docs/31_kernel_explicit_basis.md` | 2026-12-21 13:07 | 文檔 | ✅ 已驗 |
| 36 | `docs/32_kernel_basis_closed_form.md` | 2026-12-21 13:11 | 文檔 | ✅ 已驗 |
| 37 | `docs/33_f0_f1_crosscheck.md` | 2026-12-21 14:48 | 文檔 | ✅ 已驗 |
| 38 | `docs/34_m1_phase_closeout.md` | 2026-12-21 14:50 | 文檔 | ✅ 已驗 |
| 39 | `docs/35_eight_step_closeout.md` | 2026-12-21 17:03 | 文檔 | ✅ 已驗 |
| 40 | `docs/36_scale_grid_zero_residual.md` | 2026-12-21 17:03 | 文檔 | ✅ 已驗 |
| 41 | `docs/37_unit_identity_and_external_compat.md` | 2026-12-22 00:40 | 文檔 | ✅ 已驗 |
| 42 | `docs/38_integer_min_support.md` | 2026-12-21 17:33 | 文檔 | ✅ 已驗 |
| 43 | `docs/39_odd_integer_lower_bound.md` | 2026-12-21 17:58 | 文檔 | ✅ 已驗 |
| 44 | `docs/40_support_le6_and_mstar_adjudication.md` | 2026-12-21 19:42 | 文檔 | ✅ 已驗 |
| 45 | `docs/41_parity_theorem.md` | 2026-12-21 19:49 | 文檔 | ✅ 已驗 |
| 46 | `docs/42_even_index_lemma.md` | 2026-12-21 19:56 | 文檔 | ✅ 已驗 |
| 47 | `docs/43_even_support_law.md` | 2026-12-21 20:01 | 文檔 | ✅ 已驗 |
| 48 | `docs/44_rationality_criterion.md` | 2026-12-21 20:03 | 文檔 | ✅ 已驗 |
| 49 | `docs/45_inbound_round4_m19_m5_m8_m30.md` | 2026-12-22 00:40 | 文檔 | ✅ 已驗 |
| 50 | `docs/46_kstar_input_sensitivity.md` | 2026-12-21 22:41 | 文檔 | ✅ 已驗 |
| 51 | `docs/47_full_k_exactness_and_floors.md` | 2026-12-21 22:56 | 文檔 | ✅ 已驗 |
| 52 | `docs/48_floor_k_structure.md` | 2026-12-21 23:28 | 文檔 | ✅ 已驗 |
| 53 | `docs/49_density_heuristic_refuted.md` | 2026-12-21 23:33 | 文檔 | ✅ 已驗 |
| 54 | `docs/50_separation_bound.md` | 2026-12-21 23:44 | 文檔 | ✅ 已驗 |
| 55 | `docs/51_trace_selection_rule.md` | 2026-12-21 23:44 | 文檔 | ✅ 已驗 |
| 56 | `docs/52_residuals_closed.md` | 2026-12-22 03:22 | 文檔 | ✅ 已驗 |
| 57 | `docs/53_even_minimality_proof.md` | 2026-12-22 00:20 | 文檔 | ✅ 已驗 |
| 58 | `docs/54_inbound_round5_n0_consensus.md` | 2026-12-22 00:41 | 文檔 | ✅ 已驗 |
| 59 | `docs/55_canonical_form_audit.md` | 2026-12-22 03:01 | 文檔 | ✅ 已驗 |
| 60 | `docs/56_canonical_order_adjudication.md` | 2026-12-22 03:14 | 文檔 | ✅ 已驗 |
| 61 | `docs/57_supersession_ledger.md` | 2026-12-22 03:28 | 文檔 | ✅ 已驗 |
| 62 | `docs/58_multiplicity_and_layer_audit.md` | 2026-12-22 04:15 | 文檔 | ✅ 已驗 |
| 63 | `docs/59_spectrum_family_sweep.md` | 2026-12-22 04:32 | 文檔 | ✅ 已驗 |
| 64 | `docs/60_public_index_r7.md` | 2026-12-22 05:36 | 文檔 | ✅ 已驗 |
| 65 | `docs/61_f1_structural_content.md` | 2026-12-22 12:44 | 文檔 | ✅ 已驗 |
| 66 | `docs/62_residual_closeout_final.md` | 2026-12-22 13:37 | 文檔 | ✅ 已驗 |
| 67 | `scripts/00_layer_perturbation.py` | 2026-12-22 04:13 | 腳本 | ✅ 已驗 |
| 68 | `scripts/01_multiplicity_engine.py` | 2026-11-30 15:48 | 腳本 | ✅ 已驗 |
| 69 | `scripts/02_mc_null.py` | 2026-10-28 13:23 | 腳本 | ✅ 已驗 |
| 70 | `scripts/03_canonical_form.py` | 2026-12-22 02:52 | 腳本 | ✅ 已驗 |
| 71 | `scripts/04_three_chain_presets.py` | 2026-10-28 13:41 | 腳本 | ✅ 已驗 |
| 72 | `scripts/05_doc_consistency.py` | 2026-11-22 19:22 | 腳本 | ✅ 已驗 |
| 73 | `scripts/06_multiquantum.py` | 2026-10-28 14:22 | 腳本 | ✅ 已驗 |
| 74 | `scripts/07_downstream_propagation.py` | 2026-10-29 01:47 | 腳本 | ✅ 已驗 |
| 75 | `scripts/08_handoff_adjudication.py` | 2026-11-22 01:08 | 腳本 | ✅ 已驗 |
| 76 | `scripts/09_canon_table.py` | 2026-11-30 15:54 | 腳本 | ✅ 已驗 |
| 77 | `scripts/10_doc_index.py` | 2026-12-01 18:26 | 腳本 | ✅ 已驗 |
| 78 | `scripts/11_residual_push.py` | 2026-11-23 03:15 | 腳本 | ✅ 已驗 |
| 79 | `scripts/12_reference_values.py` | 2026-11-30 16:53 | 腳本 | ✅ 已驗 |
| 80 | `scripts/13_residual_push2.py` | 2026-11-30 18:37 | 腳本 | ✅ 已驗 |
| 81 | `scripts/14_coverage_tail.py` | 2026-11-30 20:58 | 腳本 | ✅ 已驗 |
| 82 | `scripts/15_nq_capacity.py` | 2026-12-01 18:25 | 腳本 | ✅ 已驗 |
| 83 | `scripts/audit_chain.py` | 2026-12-21 04:01 | 腳本 | ✅ 已驗 |
| 84 | `scripts/l1_reproducibility.py` | 2026-12-02 12:49 | 腳本 | ✅ 已驗 |
| 85 | `scripts/l2_independent_verify.py` | 2026-11-23 03:17 | 腳本 | ✅ 已驗 |
| 86 | `scripts/l3_doc_crosscheck.py` | 2026-11-23 03:21 | 腳本 | ✅ 已驗 |
| 87 | `scripts/run_chain.sh` | 2026-12-01 18:26 | 腳本 | ✅ 已驗 |
| 88 | `data/00_layer_perturbation.json` | 2026-12-22 13:32 | 數據 | ✅ 已驗 |
| 89 | `data/01_multiplicity.json` | 2026-12-22 13:33 | 數據 | ✅ 已驗 |
| 90 | `data/02_mc_null.json` | 2026-12-22 13:33 | 數據 | ✅ 已驗 |
| 91 | `data/03_canonical.json` | 2026-12-22 13:33 | 數據 | ✅ 已驗 |
| 92 | `data/04_three_chain.json` | 2026-12-22 13:33 | 數據 | ✅ 已驗 |
| 93 | `data/06_multiquantum.json` | 2026-12-22 13:33 | 數據 | ✅ 已驗 |
| 94 | `data/07_downstream.json` | 2026-12-22 13:33 | 數據 | ✅ 已驗 |
| 95 | `data/08_handoff_adjudication.json` | 2026-12-22 13:33 | 數據 | ✅ 已驗 |
| 96 | `data/11_residual_push.json` | 2026-12-22 13:34 | 數據 | 🔁 自指產物（每次審計更新） |
| 97 | `data/15_cross_record_quotes.json` | 2026-12-01 01:53 | 數據 | ✅ 已驗 |
| 98 | `data/16_reference_values.json` | 2026-12-22 13:34 | 數據 | ✅ 已驗 |
| 99 | `data/17_retired_values.json` | 2026-12-01 18:27 | 數據 | ✅ 已驗 |
| 100 | `data/18_residual_push2.json` | 2026-12-22 13:35 | 數據 | ✅ 已驗 |
| 101 | `data/19_coverage_tail.json` | 2026-12-22 13:36 | 數據 | ✅ 已驗 |
| 102 | `data/20_nq_capacity.json` | 2026-12-22 13:36 | 數據 | ✅ 已驗 |
| 103 | `data/21_single_mode_window.json` | 2026-12-21 01:39 | 數據 | ✅ 已驗 |
| 104 | `data/22_nq_bound_support.json` | 2026-12-21 01:57 | 數據 | ✅ 已驗 |
| 105 | `data/23_external_quotes.json` | 2026-12-21 01:57 | 數據 | ✅ 已驗 |
| 106 | `data/24_nq_window.json` | 2026-12-22 13:31 | 數據 | ✅ 已驗 |
| 107 | `data/25_r7_correction.json` | 2026-12-22 13:31 | 數據 | ✅ 已驗 |
| 108 | `data/26_m0_sensitivity.json` | 2026-12-22 13:31 | 數據 | ✅ 已驗 |
| 109 | `data/27_explicit_decomposition.json` | 2026-12-22 13:31 | 數據 | ✅ 已驗 |
| 110 | `data/28_kstar_existence.json` | 2026-12-21 04:19 | 數據 | ✅ 已驗 |
| 111 | `data/29_kstar_curve_and_total_support.json` | 2026-12-21 04:55 | 數據 | ✅ 已驗 |
| 112 | `data/30_min_slots_exact.json` | 2026-12-21 05:19 | 數據 | ✅ 已驗 |
| 113 | `data/31_resolution_null_test.json` | 2026-12-21 05:08 | 數據 | ✅ 已驗 |
| 114 | `data/32_light_sector_nogo.json` | 2026-12-21 05:19 | 數據 | ✅ 已驗 |
| 115 | `data/33_light_multislot_exact.json` | 2026-12-21 11:33 | 數據 | ✅ 已驗 |
| 116 | `data/34_tau_min_slots_exact.json` | 2026-12-21 12:25 | 數據 | ✅ 已驗 |
| 117 | `data/35_zero_residual_nogo.json` | 2026-12-21 12:48 | 數據 | ✅ 已驗 |
| 118 | `data/36_kernel_galois_structure.json` | 2026-12-21 12:53 | 數據 | ✅ 已驗 |
| 119 | `data/37_kernel_explicit_basis.json` | 2026-12-21 13:07 | 數據 | ✅ 已驗 |
| 120 | `data/38_kernel_basis_closed_form.json` | 2026-12-21 13:12 | 數據 | ✅ 已驗 |
| 121 | `data/39_f0_f1_crosscheck.json` | 2026-12-21 14:47 | 數據 | ✅ 已驗 |
| 122 | `data/40_lambda_max_dual.json` | 2026-12-21 14:50 | 數據 | ✅ 已驗 |
| 123 | `data/41_scale_grid_zero_residual.json` | 2026-12-21 17:03 | 數據 | ✅ 已驗 |
| 124 | `data/42_m0_window_vs_external.json` | 2026-12-21 17:22 | 數據 | ✅ 已驗 |
| 125 | `data/43_integer_min_support.json` | 2026-12-21 17:33 | 數據 | ✅ 已驗 |
| 126 | `data/44_odd_integer_lower_bound.json` | 2026-12-21 17:59 | 數據 | ✅ 已驗 |
| 127 | `data/45_integer_support_le6.json` | 2026-12-21 19:41 | 數據 | ✅ 已驗 |
| 128 | `data/46_mstar_structural_adjudication.json` | 2026-12-21 19:41 | 數據 | ✅ 已驗 |
| 129 | `data/47_parity_theorem.json` | 2026-12-21 19:49 | 數據 | ✅ 已驗 |
| 130 | `data/48_even_index_lemma.json` | 2026-12-21 19:56 | 數據 | ✅ 已驗 |
| 131 | `data/49_even_support_law.json` | 2026-12-21 20:02 | 數據 | ✅ 已驗 |
| 132 | `data/50_rationality_criterion.json` | 2026-12-21 20:03 | 數據 | ✅ 已驗 |
| 133 | `data/51_kstar_c_recheck.json` | 2026-12-21 22:02 | 數據 | ✅ 已驗 |
| 134 | `data/52_kstar_input_sensitivity.json` | 2026-12-21 22:40 | 數據 | ✅ 已驗 |
| 135 | `data/53_floor_k_structure.json` | 2026-12-21 22:55 | 數據 | ✅ 已驗 |
| 136 | `data/54_density_heuristic.json` | 2026-12-21 23:27 | 數據 | ✅ 已驗 |
| 137 | `data/55_integer_collisions.json` | 2026-12-21 23:28 | 數據 | ✅ 已驗 |
| 138 | `data/56_separation_bound.json` | 2026-12-21 23:35 | 數據 | ✅ 已驗 |
| 139 | `data/57_trace_selection_rule.json` | 2026-12-21 23:44 | 數據 | ✅ 已驗 |
| 140 | `data/58_value_formula_all_supports.json` | 2026-12-22 00:09 | 數據 | ✅ 已驗 |
| 141 | `data/59_even_minimality_22.json` | 2026-12-22 00:11 | 數據 | ✅ 已驗 |
| 142 | `data/60_even_minimality_proof.json` | 2026-12-22 00:20 | 數據 | ✅ 已驗 |
| 143 | `data/61_inbound_round5_quotes.json` | 2026-12-22 00:40 | 數據 | ✅ 已驗 |
| 144 | `data/62_canonical_witness_audit.json` | 2026-12-22 02:52 | 數據 | ✅ 已驗 |
| 145 | `data/63_canonical_prefix_record.json` | 2026-12-22 03:01 | 數據 | ✅ 已驗 |
| 146 | `data/64_canonical_order_dissolve.json` | 2026-12-22 03:13 | 數據 | ✅ 已驗 |
| 147 | `data/65_supersession_ledger.json` | 2026-12-22 03:27 | 數據 | ✅ 已驗 |
| 148 | `data/66_multiplicity_audit.json` | 2026-12-22 04:20 | 數據 | ✅ 已驗 |
| 149 | `data/67_spectrum_family_sweep.json` | 2026-12-22 13:32 | 數據 | ✅ 已驗 |
| 150 | `data/68_r7_index.json` | 2026-12-22 13:37 | 數據 | ✅ 已驗 |
| 151 | `data/69_f1_structural_content.json` | 2026-12-22 12:38 | 數據 | ✅ 已驗 |
| 152 | `data/70_orbit_compression.json` | 2026-12-22 13:31 | 數據 | ✅ 已驗 |
| 153 | `data/audit_chain.json` | 2026-12-22 13:37 | 數據 | 🔁 自指產物（每次審計更新） |
| 154 | `data/inputs.json` | 2026-11-22 18:50 | 數據 | ✅ 已驗 |
| 155 | `data/l1_reproducibility.json` | 2026-12-22 13:36 | 數據 | 🔁 自指產物（每次審計更新） |
| 156 | `data/l2_independent_verify.json` | 2026-12-22 13:37 | 數據 | 🔁 自指產物（每次審計更新） |
| 157 | `data/l3_doc_crosscheck.json` | 2026-12-22 13:37 | 數據 | 🔁 自指產物（每次審計更新） |
| 158 | `data/run_00_layer_perturbation.log` | 2026-11-30 16:10 | 數據 | ✅ 已驗 |
| 159 | `data/run_01_multiplicity_engine.log` | 2026-11-30 16:11 | 數據 | ✅ 已驗 |
| 160 | `data/run_02_mc_null.log` | 2026-11-30 16:11 | 數據 | ✅ 已驗 |
| 161 | `data/run_03_canonical_form.log` | 2026-11-30 16:12 | 數據 | ✅ 已驗 |
| 162 | `data/run_04_three_chain_presets.log` | 2026-11-30 16:12 | 數據 | ✅ 已驗 |
| 163 | `data/run_05_doc_consistency.log` | 2026-11-23 03:28 | 數據 | ✅ 已驗 |
| 164 | `data/run_06_multiquantum.log` | 2026-11-30 16:13 | 數據 | ✅ 已驗 |
| 165 | `data/run_07_downstream.log` | 2026-10-29 01:47 | 數據 | ✅ 已驗 |
| 166 | `data/run_07_downstream_propagation.log` | 2026-11-30 16:13 | 數據 | ✅ 已驗 |
| 167 | `data/run_08_handoff_adjudication.log` | 2026-11-30 16:13 | 數據 | ✅ 已驗 |
| 168 | `data/run_09_canon_table.log` | 2026-11-30 16:15 | 數據 | ✅ 已驗 |
| 169 | `data/run_10_doc_index.log` | 2026-11-30 16:15 | 數據 | ✅ 已驗 |
| 170 | `data/run_11_residual_push.log` | 2026-11-30 16:15 | 數據 | ✅ 已驗 |
| 171 | `data/run_12_reference_values.log` | 2026-11-30 16:15 | 數據 | ✅ 已驗 |
| 172 | `data/run_audit.log` | 2026-12-22 13:37 | 數據 | ✅ 已驗 |
| 173 | `data/run_audit_chain.log` | 2026-11-23 03:28 | 數據 | ✅ 已驗 |
| 174 | `data/run_chain_final.log` | 2026-11-22 19:25 | 數據 | ✅ 已驗 |
| 175 | `data/run_chain_final2.log` | 2026-11-23 03:28 | 數據 | ✅ 已驗 |
| 176 | `data/run_chain_r3.log` | 2026-11-30 16:15 | 數據 | ✅ 已驗 |
| 177 | `data/run_full_chain.log` | 2026-11-22 19:42 | 數據 | ✅ 已驗 |
| 178 | `data/run_l1_reproducibility.log` | 2026-12-03 20:43 | 數據 | ✅ 已驗 |
| 179 | `data/run_l2.log` | 2026-12-22 13:37 | 數據 | ✅ 已驗 |
| 180 | `data/run_l2_independent_verify.log` | 2026-12-02 05:01 | 數據 | ✅ 已驗 |
| 181 | `data/run_l3.log` | 2026-12-22 13:37 | 數據 | ✅ 已驗 |
| 182 | `data/run_l3_doc_crosscheck.log` | 2026-11-30 17:20 | 數據 | ✅ 已驗 |
| 183 | `data/run_r7_battery.log` | 2026-12-21 04:05 | 數據 | ✅ 已驗 |
| 184 | `data/run_trace_r7d.log` | 2026-12-21 14:50 | 數據 | ✅ 已驗 |
| 185 | `data/run_unit_check.log` | 2026-12-21 17:20 | 數據 | ✅ 已驗 |
| 186 | `data/run_watermark.log` | 2026-11-30 19:31 | 數據 | ✅ 已驗 |
| 187 | `data/sha_baseline.sha` | 2026-11-23 03:50 | 數據 | ✅ 已驗 |
| 188 | `data/sha_recheck_final.log` | 2026-11-23 03:50 | 數據 | ✅ 已驗 |
| 189 | `scripts/oneoff/canonical_order_dissolve.py` | 2026-12-22 03:13 | 腳本 | ✅ 已驗 |
| 190 | `scripts/oneoff/canonical_prefix_record.py` | 2026-12-22 03:00 | 腳本 | ✅ 已驗 |
| 191 | `scripts/oneoff/canonical_witness_audit.py` | 2026-12-22 00:50 | 腳本 | ✅ 已驗 |
| 192 | `scripts/oneoff/density_heuristic.py` | 2026-12-21 23:27 | 腳本 | ✅ 已驗 |
| 193 | `scripts/oneoff/even_index_lemma.py` | 2026-12-21 19:56 | 腳本 | ✅ 已驗 |
| 194 | `scripts/oneoff/even_minimality_22.py` | 2026-12-22 00:10 | 腳本 | ✅ 已驗 |
| 195 | `scripts/oneoff/even_minimality_proof.py` | 2026-12-22 00:19 | 腳本 | ✅ 已驗 |
| 196 | `scripts/oneoff/even_support_law.py` | 2026-12-21 20:00 | 腳本 | ✅ 已驗 |
| 197 | `scripts/oneoff/f0_f1_crosscheck.py` | 2026-12-21 14:47 | 腳本 | ✅ 已驗 |
| 198 | `scripts/oneoff/f1_structural_content.py` | 2026-12-22 12:38 | 腳本 | ✅ 已驗 |
| 199 | `scripts/oneoff/floor_k_structure.py` | 2026-12-21 22:55 | 腳本 | ✅ 已驗 |
| 200 | `scripts/oneoff/inbound_round5_verify.py` | 2026-12-22 00:40 | 腳本 | ✅ 已驗 |
| 201 | `scripts/oneoff/integer_collisions.py` | 2026-12-21 23:28 | 腳本 | ✅ 已驗 |
| 202 | `scripts/oneoff/integer_min_support.py` | 2026-12-21 17:30 | 腳本 | ✅ 已驗 |
| 203 | `scripts/oneoff/integer_support_le6.py` | 2026-12-21 19:39 | 腳本 | ✅ 已驗 |
| 204 | `scripts/oneoff/kernel_basis_closed_form.py` | 2026-12-21 13:11 | 腳本 | ✅ 已驗 |
| 205 | `scripts/oneoff/kernel_explicit_basis.py` | 2026-12-21 13:07 | 腳本 | ✅ 已驗 |
| 206 | `scripts/oneoff/kernel_galois_structure.py` | 2026-12-21 12:53 | 腳本 | ✅ 已驗 |
| 207 | `scripts/oneoff/kstar_c_input_attribution.py` | 2026-12-21 22:02 | 腳本 | ✅ 已驗 |
| 208 | `scripts/oneoff/kstar_c_recheck.py` | 2026-12-21 21:50 | 腳本 | ✅ 已驗 |
| 209 | `scripts/oneoff/kstar_curve_total_support.py` | 2026-12-21 04:54 | 腳本 | ✅ 已驗 |
| 210 | `scripts/oneoff/kstar_existence.py` | 2026-12-21 04:19 | 腳本 | ✅ 已驗 |
| 211 | `scripts/oneoff/kstar_input_sensitivity.py` | 2026-12-21 22:38 | 腳本 | ✅ 已驗 |
| 212 | `scripts/oneoff/lambda_max_dual.py` | 2026-12-21 14:50 | 腳本 | ✅ 已驗 |
| 213 | `scripts/oneoff/light_multislot_exact.py` | 2026-12-21 11:33 | 腳本 | ✅ 已驗 |
| 214 | `scripts/oneoff/light_sector_nogo.py` | 2026-12-21 05:19 | 腳本 | ✅ 已驗 |
| 215 | `scripts/oneoff/m0_sensitivity.py` | 2026-12-22 13:31 | 腳本 | ✅ 已驗 |
| 216 | `scripts/oneoff/m0_window_vs_external.py` | 2026-12-21 17:22 | 腳本 | ✅ 已驗 |
| 217 | `scripts/oneoff/min_slots_exact.py` | 2026-12-21 05:18 | 腳本 | ✅ 已驗 |
| 218 | `scripts/oneoff/mstar_structural_adjudication.py` | 2026-12-21 19:41 | 腳本 | ✅ 已驗 |
| 219 | `scripts/oneoff/multiplicity_audit.py` | 2026-12-22 04:20 | 腳本 | ✅ 已驗 |
| 220 | `scripts/oneoff/nq_window.py` | 2026-12-22 13:31 | 腳本 | ✅ 已驗 |
| 221 | `scripts/oneoff/nq_window_r7d.py` | 2026-12-22 13:31 | 腳本 | ✅ 已驗 |
| 222 | `scripts/oneoff/odd_integer_lower_bound.py` | 2026-12-21 17:58 | 腳本 | ✅ 已驗 |
| 223 | `scripts/oneoff/orbit_compression.py` | 2026-12-22 13:31 | 腳本 | ✅ 已驗 |
| 224 | `scripts/oneoff/parity_theorem.py` | 2026-12-21 19:49 | 腳本 | ✅ 已驗 |
| 225 | `scripts/oneoff/r7_index_build.py` | 2026-12-22 05:35 | 腳本 | ✅ 已驗 |
| 226 | `scripts/oneoff/rationality_criterion.py` | 2026-12-21 20:02 | 腳本 | ✅ 已驗 |
| 227 | `scripts/oneoff/realize_mass.py` | 2026-12-22 13:31 | 腳本 | ✅ 已驗 |
| 228 | `scripts/oneoff/resolution_null_test.py` | 2026-12-21 05:06 | 腳本 | ✅ 已驗 |
| 229 | `scripts/oneoff/scale_grid_zero_residual.py` | 2026-12-21 17:03 | 腳本 | ✅ 已驗 |
| 230 | `scripts/oneoff/separation_bound.py` | 2026-12-21 23:34 | 腳本 | ✅ 已驗 |
| 231 | `scripts/oneoff/spectrum_family_sweep.py` | 2026-12-22 13:32 | 腳本 | ✅ 已驗 |
| 232 | `scripts/oneoff/supersession_ledger.py` | 2026-12-22 03:27 | 腳本 | ✅ 已驗 |
| 233 | `scripts/oneoff/tau_min_slots_deficit.py` | 2026-12-21 12:25 | 腳本 | ✅ 已驗 |
| 234 | `scripts/oneoff/trace_selection_rule.py` | 2026-12-21 23:42 | 腳本 | ✅ 已驗 |
| 235 | `scripts/oneoff/value_formula_all_supports.py` | 2026-12-22 00:09 | 腳本 | ✅ 已驗 |
| 236 | `scripts/oneoff/watermark.py` | 2026-11-30 15:22 | 腳本 | ✅ 已驗 |
| 237 | `scripts/oneoff/zero_residual_nogo.py` | 2026-12-21 12:48 | 腳本 | ✅ 已驗 |

> 檔數 = 237；標 🔁 者為審計自身產物（每次審計必然更新），不作漂移信號。
> 其餘檔案改動即屬「增量待驗」，須重跑 L1→L3→audit。
