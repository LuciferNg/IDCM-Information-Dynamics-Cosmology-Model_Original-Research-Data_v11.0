# docs/14 — audit-verify 報告（2026-12-16，全鏈）

> **性質**：本輪為 M61 之**首次全鏈審計**（此前記錄零 L1/L2/L3/audit 閘）
> **四數**：`L1 8/8`｜`L2 18/18`（＋IDENTITIES 15/15 精確）｜`L3 41/41`｜`audit 17/17`（A1–A17）
> **data 水位**：`78/78`（scripts 01–08 之檢核總和）
> **唯讀紀律**：本輪只寫本記錄內檔案；未碰上游任何檔；**零 git 指令**（依 2026-12-16 指示，統一由用戶 commit）

---

## §1 檢查範圍與方法

```text
層   檔案                        內容                                    結果
L1   scripts/01–08（8 支）       原樣可重現：每支兩跑、rc=0、stdout sha256 相同   8/8
L2   scripts/l2_independent_verify.py  零 import L1、零讀 docs；由 a5_nodes.txt ＋
                                 frustration_edges.txt ＋上游已封常數獨立重算    18/18
     IDENTITIES（15 條，Fraction 精確，diff = 0）                            15/15
L3   scripts/l3_doc_crosscheck.py  唯讀 docs 對賬；期望值「只可」來自 L2 JSON；
                                 細整數 claim 用 anchor 窗口（±240 字）          41/41
audit scripts/audit_chain.py       A1–A17 結構閘（腳本↔log↔data↔docs↔四件套）    17/17
```

**L2 獨立重算之內容**（18 項，全部由原始輸入重做）：60 點、4-NN 圖 4-regular／|E|=120／kNN 對稱、
阻挫邊 32／Σfrust 64／分佈 `{0:8,1:40,2:12}`／⊆E、面結構 `20△+30□+12⬠`／F=62／Euler=2、
補圖 88 邊二部、對稱群階 60／orbit 60／自由、階分佈 `{1:1,2:15,3:20,5:24}`／共軛類 5／2-torsion 16、
V₄ 子群 5、isotypic 維度 `[1,9,9,16,25]`、`m_ρ=[1,0,0,1,2]`／`Σ m_ρ d_ρ=15`、
`Σd=16／Σd²=60／Σd(d−1)=44／Σ(d−1)=11／Σ(d−1)²=33`、`Σγ=90／K_tree=33／⟨W⟩²=123/2／60`、
`Ω_b:Ω_dm:Ω_Λ = 3:16:41`、三路 `B=4` 皆 41、剛性交點 `{4}`／`E=H` 根 `{4,11}`／子群階集
`D={1,2,3,4,5,6,10,12}`、41 原子分解唯一 `{16,25}`、標籤存活 2、單一排序 `(1,18,41)`、`|A₂|` slip 三例。

## §2 本輪發現與處置

| # | 發現 | 判型 | 處置 |
|:-:|:--|:--|:--|
| 1 | 記錄**從未有** L2／L3／audit 閘（只有 L1 之 `RESULT n/m`） | 基建缺口 | 建 `l2_independent_verify.py`／`l3_doc_crosscheck.py`／`audit_chain.py`；L2 首輪 16/17、17/18 兩次 FAIL 均為**本檔自身 bug**（`npass` 先於最後一條 chk 計算；多重數按「值」而非「導出條目」去重），已修並記於 log |
| 2 | `final_result.md` 含**歷史字樣**（「首跑 6/7 另存留檔」「密度更正 1/30 ⟹ 1/8」「新（R4）」） | 四件套反模式（final_result 零歷史） | 重寫為「現行結果 ＋ 四態標記」；歷史只留 `01_problem_record` append 段 |
| 3 | `final_result.md` 邊界句仍寫「Tier-1 密度 1/4–1/9」 | **數值漂移**（R4 已改 1/8，R5 已收窄為兩分） | 改為「兩分、密度 1/8」 |
| 4 | A15/A17 首跑報 4 個 docs 斷鏈 ＋ 1 個 data 斷鏈 | **假 FAIL**（跨記錄引用：M15 `docs/17`／`docs/25`／`docs/28`、v10 `p11/data/a5_routing_weighted.json`） | 加「前文 60 字含 `M15 `/`M3 `/`v10`/`p11`/`O137` ⟹ 判外部」之判別；真斷鏈 0 |
| 5 | A7 首跑誤報 `01_problem_record.md` 殘留舊狀態 | 假 FAIL（命中 §八 之 2026-12-14 歷史狀態句） | 收窄為只認 machine block 之 `state:` 行 |
| 6 | A3/A4 首跑全 FAIL | 假 FAIL（log 檔名為簡寫，`stem+".txt"` 不存在） | 改以「編號 glob ＋ 排除 `run1`/`withfail`」定位 canonical log |
| 7 | A10 首跑 FAIL | 假 FAIL（`l1_reproducibility.json` 之鍵為 `n_scripts`/`n_fail`/`rows`） | 改讀實際鍵並逐支核 `identical`／`rc` |
| 8 | A14 首跑報 5 份 prereg doc 未被 L3 覆蓋 | 覆蓋缺口（真） | 為 5 份 prereg 各加一條真 claim（凍結判準／預註冊預測） |

★ 判型紀律：8 項中 **2 項係真缺陷**（#2、#3，#8 屬覆蓋缺口）＋ **5 項係本輪審計自身之假 FAIL**（已逐項修 predicate，唔係放寬門檻）。

## §3 結構閘清單（A1–A17，全 PASS）

```text
A1  L1 腳本皆有 canonical log（排除 run1/withfail）        A10 L1 可重現 8/8（rc=0、identical）
A2  每支皆有 data JSON 且含 n_pass/n_total                 A11 無 *_probe* 殘留腳本
A3  log 內皆有 RESULT n/m                                  A12 final_result 零歷史字樣
A4  log n/m == data n_pass == n_total                      A13 final_result 含 🟢/🟡 四態標記
A5  每支腳本被 ≥1 份 doc 引用                              A14 L3 claim 覆蓋全部 14 份 doc
A6  README ↔ docs 雙向引用（dangling 0、未列 0）           A15 docs/*.md 引用無真斷鏈
A7  四件套 machine block 皆 state=closed（舊狀態 0）       A16 scripts/*.py 引用無斷鏈
A8  scripts=8、docs=14、data=8，README 有宣稱              A17 data/*.json 引用無真斷鏈
A9  L2、L3 皆滿分                                          A18 logs/MANIFEST 覆蓋全部 L1（2026-12-17 新增）
```

## §4 檔案閉合水位（本輪）

| # | 檔案 | 已驗範圍 | 依據 | 狀態 |
|:-:|:--|:--|:--|:--:|
| 1 | `scripts/01_reproduce_fractions.py` … `08_r5_label_assignment.py`（8 支） | 全文＋原樣兩跑 | L1 8/8 | ✅ |
| 2 | `scripts/l2_independent_verify.py` | 全文 | L2 18/18、IDENT 15/15 | ✅ |
| 3 | `scripts/l3_doc_crosscheck.py` | 全文 | L3 41/41 | ✅ |
| 4 | `scripts/audit_chain.py` | 全文（兩跑 JSON 相同） | audit 17/17 | ✅ |
| 5 | `docs/01`–`docs/14`（14 份） | headline 數值＋判詞 | L3 逐檔命中 100% | ✅ |
| 6 | `01_problem_record.md` | machine block、§十–§十八、水位 | A7／A12／A15 | ✅ |
| 7 | `SESSION_START.md` | machine block、§六–§十 | A7 | ✅ |
| 8 | `README.md` | 狀態行、檔案表、腳本鏈、註冊行 | A6／A8 | ✅ |
| 9 | `final_result.md` | 全文（重寫後） | A12／A13／L3 | ✅ |

## §5 進出站 handoff（本輪核查）

```text
入站（register → M61）：**0 條**（status --pid M61：incoming 0、待承接 0）
出站（M61 → 上游，全部只 register）：
  · M15 ×2（R1：3 之身份多重性；R3：引用更正 ＋「25+16」判準衝突）
  · M3  ×1（Ω_m 升級建議 ＋ 三分帳記帳警示 ＋ RH 圖三重核）
上游回應：0 條（M15／M3 log 未見提及 M61 之事件）⟹ 三條仍為「待對方裁決」，本輪不重發、不代判。
```

## §6 下游影響評估（handoff 內容 vs 本 M 內部推導）

```text
· 三條出站 handoff 之內容全部指向 M15／M3 之**判詞與記帳**，不改任何 M61 數值；
  本 M 之 18 項 L2 重算、39 條 L3 claim 在 handoff 前後一致 ⟹ 本 M 內部零重算需求。
· 反向：本輪掃 M15／M3／M27 之相關段落（docs/17、docs/25、docs/28、M3 R6），
  未見任何會改動本 M 所用常數（Σγ=90、N_d=44、K_tree=33、⟨W⟩²=123/2、B=4）之更新。
· 若 M15 日後改判「25+16」（接受 M61 之 V₄ 判準），影響面 = 本 M docs/03 §8、
  docs/04 §6、docs/05 §10 之措辭（非數值）；已列為 UX7 之觸發條款（上游變動 ⟹ 重檢）。
```

## §7 本輪邊界

```text
· 未改上游任何檔案；未執行任何 git 指令（依指示統一由用戶 commit）。
· README 90 行（skill 建議 ≤60）—— 列為資訊項，不作 FAIL；內容已按「狀態／一句／結果／檔案／依賴／註冊」組織。
· L2 之 INPUTS 含一項上游已封常數 N_GEN = 3（M3 docs/05），其餘全部由原始點集重算。

---

## §8 append（R6 後複測，2026-12-16）

```text
R6 加入 scripts/09–11（31 檢核）與 L2 之 I19–I21 後，全鏈複測：
四數：L1 11/11（兩跑）｜L2 21/21｜L3 46/46｜audit 17/17（A1–A17）｜data 109/109
§1／§4 之數字為當時水位（L1 8/8、L2 18/18、L3 41/41），原文保留；現行以本節為準。
docs 16 份、scripts 15 支（L1 11 ＋ 審計 4）。
```

## §9 append（記錄層殘留結案 ＋ A18 新增，2026-12-17）

```text
四數（現行）：L1 11/11｜L2 22/22｜L3 46/46｜audit 18/18（A1–A18）｜data 109/109
· UY1 結案：logs/ 檔名為 prereg 已凍結之簡寫 ⟹ 不改名；權威對照改由 logs/MANIFEST.md 承載，
  並加機器閘 A18（11 支 L1 逐支在 MANIFEST 內、路徑全部在場）。
· UY2 結案：README 由 99 行壓至 59 行（≤60）；十六份 docs 仍全部列名（A6 覆蓋不變）。
· UY3 結案：L2 之 ID5（N_d = N_GEN·A₂ − 1）標為 kind="definitional"，IDENT 變 14 獨立 ＋ 1 定義性；
  N_gen = 3 仍屬上游輸入，M61 無獨立推導（候選 60/#△ = 3 只係「三角形有三頂點」，非世代推導，已排除）。
· L2 新增 I22：平方層 2⁵ = 32 個子集和窮盡 —— 41／19／16 各唯一、3 不可表 ⟹ 與 M3 R9 之機核獨立同值。
· 首跑記錄：L2 加 I22 與 kind 後一次 22/22；L3、audit 於文件改動後重跑仍全綠（46/46、18/18）。
```
```
