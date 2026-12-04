# M40 — 關係格層：結構可否供質量之乘性關係（sum rule），而唔係數值比

<!-- registry
pid:     M40
title:   關係格層：結構可否供質量之乘性關係（sum rule），而唔係數值比
state:   partial
verdict: -
flags:   opened-from-M36-M38; relation-lattice; round1-done
owner:   M40
created: 2026-12-04
updated: 2026-12-05
prereq:  M36 docs/08 §四（復活規格）｜M38 final_result §⚪ R3（非𝒜 族未枚舉）｜M38 定理 F/D/N
source:  調律者 2026-12-04「繼續推新結構」
-->

## §〇 圍欄

**本 M 只做**：質量比之**關係**（relation）層——即「結構可否強制質量之間嘅方程」，而唔係「結構可否算出某個比值」。
**本 M 不做**：乘積譜（M26）、換載體（M36）、代數恆等型精確比（M38）——全部已判死，不得重推。

## §一 為何係「關係」而唔係「數值」（類型改變之理由）

```
M36 定理 C：數值命中成本 C = Σ_k log₂(L/2w_k) ≈ 111 bit（M 相消）⟹ 任何載體都付得起同一成本
M38 定理 F：𝔽 = ℚ(ζ₈₈,ζ₅) 內精確有理比只有 {1,1/2,2,3/2,3,4,8} ⟹ 目標 0/9
⟹ 兩個「數值」路線都封。但【關係】係 codimension-1 約束，唔需要命中一個數：
   一條關係（如 m_k = m_i m_j / M₀）只要有 1 條獨立，就係零參數預言（成本 ~0 bit，非 111 bit）。
問：結構可否供 ≥1 條獨立乘性關係？
```

## §二 判準（跑前凍結，寫死）

```
R1 非𝒜 算子族（整數係數、≤88 維）之【有理】特徵值必為整數，且 |λ| ≤ ‖T‖∞ ≤ 88
   ⟹ 精確有理比 span ≤ 88 < 79949.5（t/u 阈）⟹ T1 死。 （收 M38-R3）
R2 乘性關係掃描：全部 ordered triples (i,j,k)（504 個），檢
       r = m_i·m_j/(m_k·M₀) = 1 ？   dev = |r−1|，σ = √(σ_i²+σ_j²+σ_k²)，pass ⟺ dev ≤ 3σ
   空模型：E = Σ min(1, 6σ/ln-range)（解析）；MC 作量級核。
   判：b1 若命中而 E > 0.01 ⟹ 彩票，不得作證據；b2 結構性命中 ⟺ 最佳 dev/(3σ) ≤ 0.3。
R3（若 R2 有結構性命中）樣本外第二關係 ＋ 結構一致性（doubling／duality 映射）。
```

禁區：① 以 1% 命中作證據；② 為命中而加常數（M₀φ^n、γ 比等）——每加一族都要重算 E；
③ 重推 M26／M36／M38 已死路線；④ 跨版本引用。

## §三 首輪結果（2026-12-04，8/8 PASS）

```
R1 ✅ 88-cycle 見證：有理特徵值 {2,−2,0}（皆整數）；max|λ| = 2 ≤ 88；span ≤ 88 < 79949.5
   ⟹ M38-R3（非𝒜 族系統性枚舉）由【譜半徑＋整性】兩行封死，無需枚舉。
R2 ✅ 504 triples：3σ 命中 4 個；最佳 = u·c/s（r = 1.05266978，dev = 5.267e−02，dev/(3σ) = 0.857）
   空模型 E = 0.843（ln-range 38.19）⟹ 4 個命中係預期內（彩票）
   ⟹ 乘性關係族（常數 = M₀）對 9 質量【無內容】：最佳仍差 5.3%（0.86×3σ）。
```

**判**：🟡 首輪兩支皆空。**關係族（M₀ 型）無結構性命中**；R3 不觸發。
未試：其他常數族（φ^n、γ 比、整數 n）——每族須獨立預註冊並重算 E（否則 = 擬合）。
本 M 暫 `partial`，唔 close：留一條可續路線（非 M₀ 型關係族）供調律者裁定是否值得做。

## §四 與上游之關係

| 上游 | 本 M 增量 |
|:--|:--|
| M38 R3（非𝒜 族未枚舉） | ✅ 封：整數算子譜半徑 ≤ 88 ⟹ 精確有理比 span ≤ 88（兩行定理，免枚舉） |
| M38 定理 F（𝔽-閉合） | 互補：F 講「精確比只有 7 個有理值」，本 M R1 講「整數算子更差：span ≤ 88」 |
| M36 定理 C（成本守恆） | 互補：C 管【數值命中】，關係命中成本 ~0；本 M 測關係，結果為空（非成本問題） |
| M33 Z4／M1 帳本 | 關係族若存在本應在此層現形；本 M 顯示 M₀ 型關係唔存在 |

## §五 殘留

| # | 項 | 狀態 |
|:-:|:--|:--|
| MQ1 | 非 M₀ 型關係族（m_i m_j = C m_k，C ∈ {φ^n, γ_a/γ_b, 整數}）之系統掃描 | 🔴 未做；每族須預註冊＋E 重算 |
| MQ2 | 質量「加性」關係（m_k = m_i + m_j）——與 M26 §六 差值讀法同型 | 🔴 疑重推，須先核 M26 判詞 |
| MQ3 | 三體以上關係（4 質量）——自由度高，E 爆炸 | 🔴 不建議 |
| MQ4 | 記錄位置：scaffold 曾誤建 `IDCM-v11.0--Reality-Architecture/M40/`（theme-pid 行為）；正典 = 本目錄 | ⚠ 待有 v11-root 寫權之 session 清理 |

### §五·附註（2026-12-05，append-only；MQ4 已清）

```
✅ 殘留目錄 v11-root/M40/ 已刪（刪前取證：兩檔與 _templates 重跑渲染逐字元相同、docs/ data/ scripts/ 三空；
   sha256 01_problem_record.md=91a5ef8b…、SESSION_START.md=3ae776e7…；tar 存
   ~/backups/v11_root_M40_scaffold_residue_20261205_023718.tgz，1921 B）
✅ register pid 正名：新 row pid=M40（version=v11.0）；舊 row 5872 pid="v11.0/M40" 保留不改（append-only），
   以 alias global:v11.0/M40 → M40 記兩者等價；舊 row ref 經 register.py REF_PATH_FIX 翻譯層指本目錄
   （歷史 event 一字未改）
✅ R1 首輪結果入 ledger：progress --verdict partial（2026-12-05），此前只在檔內、register 只見 registered
✅ 入口檔 registry block：pid v11.0/M40 → M40、state registered → partial、updated 2026-12-05
根因保留：register.py 之 scaffold 對 M 系 pid 仍會誤建（num_of 只認 O\d+ → theme 分支 → theme_dir(版本號)=
   version root）；本 M 未改該行為，M 系一律手建 main_problems/m<NN>_<slug>（見 skill idcm-register-discipline §3.8）
```

## §六 R2 輪：非 M₀ 型族（2026-12-05，逐字見 docs/01_r2_prereg.md ＋ docs/02_r2_result.md）

**判：🔴 掃描式無內容；判準層封死。** 17/17 PASS（`scripts/02_relation_scan_r2.py`）。

```
F1 φ^n（24）      ：12,096 combos｜3σ 命中 42｜E = 17.3 ｜best z3 = 0.0039（s·tau/t, φ^-7）
F2 γ_a/γ_b（1892）：953,568 combos｜命中 3,160｜E = 1,314｜best z3 = 0.0001（d·t/tau, γ42/γ7）
F3 n（12）        ：6,048 combos｜命中 28｜E = 10.9 ｜best z3 = 0.0950（s·b/c, 11）
null 10⁷ 抽：MC 換算命中 41.9 ≈ F1 實掃 42（3σ 容差 19.4）⟹ 命中全部可由隨機解釋
```

三條結構性結論（本輪增量）：

```
T1  C 抵銷 ⟹ 單常數族之 L（= ln r-range）與 C 無關 ⟹ E 與選邊個常數無關
T2  E_single = Σ_504 min(1, 6σ_rel/L0) = 0.974685 ≫ 0.01（L0 = 33.029240508130，i≠j 真界）
    ⟹ 任何掃描式族之命中皆彩票；此閘與族無關 ⟹ 掃描形式整體不可作證據
T3  單一 triple 之 E_ind ∈ [9e−06, 4.050e−03] ⟹ 504/504 可驗
    ⟹ 關係層唯一可驗形式 = 【指名關係】（fixed i,j,k, fixed C）
★ b2（best z3 ≤ 0.3）對掃描式零鑑別力：三族全部 ≤ 0.095 而全部係彩票；只有 b1（E）能判生死
```

**更正 R1 §三 之 E**（append-only，原文保留）：R1 用 `L = ln(m_max³/m_min³) = 38.192`（容許 `i = j`
之寬鬆界 ⟹ 高估 L ⟹ 低估 E）；以 `i≠j` 真界 `L0 = 33.029` 重算 `E = 0.9747`（低估 15.6%）。
判詞不變（兩者皆 ≫ 0.01），更正後更強。

**新增殘留**

| # | 項 | 狀態 |
|:-:|:--|:--|
| MQ5 | 指名關係之入口：質量 ↔ 站／味指數之結構指派 | 🔴 阻塞於外部域（M14 判 ill-posed；M15 `3 = rank(P_κ)` 未給指派）—— 本 M 內禁推，只 register |