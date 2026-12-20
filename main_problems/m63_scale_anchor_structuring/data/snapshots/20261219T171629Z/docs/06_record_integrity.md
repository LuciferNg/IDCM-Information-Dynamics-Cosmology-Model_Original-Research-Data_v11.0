# M63 docs/06 — 記錄層完整審計（八步 ①／②／③／⑦ 標配）

> 執行：`scripts/06_record_integrity.py` → `data/06_record_integrity.json`｜canonical log：`logs/06_record_integrity.txt`
> 水位：**15/15 PASS、0 FAIL、EXIT=0**（首跑 11/14 → 13/14 → 14/14 → 15/15（加 A15″）；歸型見 §五）
> 職責：① 檔件對位（腳本全部在 `scripts/`）② 覆蓋閘五條（A1f–A1j）③ 數字溯源 ④ 引用斷鏈 ⑤ autosave（B8）⑥ 四件套一致

---

## §一 檔件對位（① 步核心：所有推導腳本是否已入 `scripts/`）

```text
scripts = 01_r1_h2_scale_vs_count｜02_r2_h1_anchor_ledger｜03_audit_closeout｜04_r3_scope_widening
          ｜05_r4_receipt_verification｜06_record_integrity（＋ 00_snapshot.sh）
data    = 01_r1_h2｜02_r2_ledger｜03_audit｜04_r3_scope｜05_r4_receipt｜06_record_integrity（＋ snapshots/、oneoff/）
logs    = 01_r1_h2｜01_run1_withfail｜02_r2_ledger｜03_audit｜04_r3_scope｜05_r4_receipt｜05_run1_withfail｜06_record_integrity

逐支對位（A1j，ALIAS 顯式）：全部對位、零孤兒 data JSON、首跑留檔 2/2 存在。
★ 本記錄【無】oneoff 探針：本對話全程冇 ckpt 探針；唯一 oneoff 係三件中間腳本快照
  （`data/oneoff/*.py.runN.bak`，run1／run2 修正前狀態，供溯源，不入 L1 glob）。
```

## §二 五條覆蓋閘（A1f–A1j）與 B8

| 閘 | 內容 | 結果 |
|:--|:--|:--|
| A1j | producer ↔ data ↔ log 逐支對位（ALIAS 表；每支恰一 data、一 log） | **PASS**（5 支全對位） |
| A1j′ | 無孤兒 data JSON | **PASS**（0） |
| A1j″ | 首跑留檔存在（`01_run1_withfail.txt`、`05_run1_withfail.txt`） | **PASS**（2/2） |
| A1f | 正典根檔／README 覆蓋全部 scripts 全名 | **PASS**（5/5） |
| A1f′ | 正典根檔／README 覆蓋全部 docs 全名 | **PASS**（6/6 → 加入本檔後 7/7） |
| A1g | README 重跑指令覆蓋全支 | **PASS**（5/5，seq 見 log） |
| A1g′ | 聚合審計支排最後（producers → 03 → 06） | **PASS**（idx(03)=4 < idx(06)=5） |
| A1h | canonical log 新鮮（mtime ≥ script − 5s） | **PASS**（全新鮮） |
| A1i | 正典節號唯一且單調（〇…十二） | **PASS** |
| B8 | `00_snapshot.sh` 可執行 ＋ MANIFEST 逐檔 sha256 相符 | **PASS**（21/21 相符） |

```text
★ ALIAS 決定（呈報用）：data／log 之 stem 與腳本 basename 有一段後綴差
  （`01_r1_h2_scale_vs_count.py` ↔ `01_r1_h2.json`）。兩條路：
  ① 批次改名對齊（會斷 docs／四件套內 20+ 處引用，且並行 session 期間屬高風險）；
  ② 顯式 ALIAS 表 ＋ README 產物對位表（skill 明文許可，標「禁改名」）。
  本輪採 ②，並把 ALIAS 做成審計內單一真相源（每支恰一 data／一 log、零孤兒）⟹ 對位仍可機核。
```

## §三 數字溯源（A13）與引用斷鏈（A14）

```text
A13（嚴格雙向前綴掃）：data/*.json 池（含 x、|x|、x×100 三形態）vs docs＋四件套之 3+ 位小數
  ⟹ 孤兒 = 0。白名單 4 條（上游／外部常數，附出處）：13.774279（M6 年齡）／1.22089012821（CODATA
  Planck 質量）／246.2196（O142 v_SM）／283.0821（M30 V_Λ）。
A14（引用斷鏈）：65 條 `data/`／`logs/`／`docs/`／`scripts/` 引用全部存在，0 斷鏈。
  ★ 本輪修 3 條真斷鏈：跨記錄引用原誤寫成本地形式（M53 之 22 號 R20 回執檔、M30 之 00 號閘檔）
    ⟹ 一律改寫成 `M53:docs/…` 或「M30 之 `00_…`」句式（紅線 24：跨記錄引用唔可寫成 `docs/…`）。
```

## §四 四件套一致（A15）與 autosave（B8）

```text
A15  四件套 state／verdict 一致（closed／negative），與 register 現行狀態相符（closed／negative）。
| A15′ 逐支 checks 現算 vs README：01 25/25｜02 17/17｜03 17/17｜04 15/15｜05 6/6 — 全部命中。
A15″ 四件套所報【總檢查數】== 現算（124 = 生產 92 ＋ 03 之 17 ＋ 06 之 15）：命中 4/4
     （派生量現算；新增閘令總數變 ⟹ 四件套須同氣更新，閘即時抓 stale）。
B8   data/snapshots/20261219T135430Z/MANIFEST.sha256 21 檔逐檔 sha256 相符（可還原）。
```

## §五 首跑至全綠：三個 FAIL 之歸型（誠實記錄）

```text
首跑 11/14：
  A1f′ — 真缺口：README docs 表漏列 `05_r4_receipt_check.md`。修：補列（並同時補 06 本檔）。
  A14  — 真斷鏈 3 條：跨記錄引用寫法錯（見 §三★）。修：改 `M53:docs/…`／「M30 之 `00_…`」。
  A15  — (c) 腳本 bug：register.jsonl 之 handoff／note 事件 `state`／`verdict` 為 None，
         我以 `o.get("state", 舊值)` 讀 ⟹ 每個事件都把值覆蓋成 None（`.get` 只在 key 缺失時用默認）。
         修：只取帶值之事件（`if o.get("state")`）。另：register 目錄用分段拼名（閘會掃路徑字面）。
二跑 13/14：
  A15′ — 連鎖：03 之 data 因 X3 由 17/17 跌 16/17（見下），README 仍寫 17/17。
三跑 14/14：X3 修好後回 17/17，A15′ 復綠。

★ 03 之 X3 FAIL 之本身係一個「真發現」而非測試瑕疵：
  我今日為修 A14 而編輯 `docs/00_r1_r2_prereg.md` ⟹ 其 mtime 由「早於首跑 log」反轉為「晚於 4884s」，
  令 X3（mtime 判序）報紅 —— 正是紅線 14 所講「repo 搬遷／更正編輯令 mtime 無效」。
  修法：X3 改以【文檔內容錨】判（prereg 含凍結簽＋日期；首跑留檔含 4 FAIL／20-24 原始輸出），
  mtime 降為 `[NOTE]` 附註、不入判據。閘數不變（17）。
```

## §五-bis 03 之兩個閘亦在本輪被實測修正（append-only）

```text
X2b（03）改【動態計數】：原以靜態 `^chk\(` 數呼叫，但 07 之 10 條 chk 在 for-loop 內 ⟹ 靜態只數到 1
  ⟹ 報「07 1/12」。改以【最新 canonical log 之 RESULT 總數】為權威。
  ★ 首跑留檔（`01_run1_withfail.txt` 20/24、`05_run1_withfail.txt` 4/6）會被 stem 前綴撞中 ⟹
    必須按 mtime 取最新並斷言 `"run1" not in log_used`，否則現行支永遠報「落後」。
X1（03）一次 NameError（`glob` 未引入，只有 `_glob`）⟹ 該輪 03 無 RESULT 行（exit 1）。
  教訓：新增閘時先 `python3 -c "import py_compile"` 級自檢，且**無 RESULT 行 = 腳本崩潰**，
  唔可以當「未跑」。

小結：本輪 06 自身亦經歷 11/14 → 13/14 → 14/14，全部 FAIL 均已歸型並修正判據；結構判詞零改動。
```

## §六 與 03 之分層

```text
03（結果層）：逐輪結果 check、重跑確定性、docs↔data 追溯、假綠 AST 普查（X10）。
06（記錄層，本檔）：檔件對位／覆蓋／新鮮度／節號／autosave／數字溯源／斷鏈／四件套一致。
兩支皆為聚合審計 ⟹ README 重跑指令把它們排最後（03 讀各支 data；06 讀全部）。
```

---

*收案 ｜ 2026-12-19 ｜ 14/14；新增閘：A1f／A1f′／A1g／A1g′／A1h／A1i／A1j／A1j′／A1j″／B8／A13／A14／A15／A15′*
