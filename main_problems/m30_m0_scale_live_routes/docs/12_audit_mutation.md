# docs/12 — 審計器自身之 mutation test（gate 會唔會睇唔到自己）

> 2026-11-30 ｜ `scripts/17`（沙盒注入 9 種缺陷）｜ `data/17_audit_mutation.json`
> 依 skill `idcm-gate-blindspots`：§1 裸數字水位｜§1b 弱 needle｜§1c 字面 True｜§13① 假計算｜§12 只讀 data 唔夠。

---

## §1 問法

`scripts/13` 報「全綠」有兩種可能：
① 記錄真乾淨；② 閘睇唔到某類缺陷。
判別法只有一種 —— **主動注入缺陷，睇閘會唔會紅**（mutation test）。

## §2 harness 設計

```
每個 mutation：
  ① 把本記錄 copytree → /tmp/m30_mut（沙盒；沙盒內 data/_v11_root.txt 指向真 v11 供跨記錄讀）
  ② 注入一個已知類型缺陷（見 §4 表）
  ③ 以真審計器（scripts/13）重跑沙盒 ⟹ 必須 EXIT≠0，且 FAIL 標籤含預期 tag
  ④ control：未注入沙盒必全綠（否則係 harness artifact）
本支只寫 data/17 與 log；沙盒即用即刪；v11 其他記錄零寫入。
```

## §3 首跑揪出三個**真盲點**（閘確實睇唔到自己）

| 盲點 | 症狀 | 機制 |
|:--|:--|:--|
| **B1 集合完整性** | 刪 `data/12` 後 A3／A4 **全 PASS** | A3／A4 只掃「存在嘅檔」⟹ 缺檔隱形（典型「全綠 ≠ 全覆蓋」） |
| **B2 只讀尾行** | 只改 log「合計 89 PASS」為 88 ⟹ A4 PASS | A4 只解析**最後一行**總結，合計行無人管 |
| **B3 新腳本覆蓋** | `scripts/17` 未入文檔 ⟹ A1 紅（屬紀錄未同步，非閘錯） | 新增腳本須同時入 docs／清冊；否則 L1 覆蓋閘即紅（此為正確行為） |
| **B4 自指假 FAIL** | `scripts/17` 合法用 `/tmp` ⟹ H1 紅 | H1 掃「scripts 內有 `/tmp`」未排除 meta 腳本 |

## §4 修補（已落 `scripts/13`）

```
B1 → 新增 A3b：canonical 集合完整性（data 與 logs 之 00–16 全在；缺檔即點名）
B2 → 新增 A4b：log 內每個「合計 N PASS / F FAIL」須等於 data totals
B3 → docs/12（本文）＋ docs/08 §9 清冊列入 17
B4 → H1 之 META 擴至 {13, 17}（沙盒審計合法用 /tmp）
另：§1b 弱 needle 升級 —— 「3,509」→「3,509×」、「0.057%」＋「5.718e−4」雙針、「11.436」→「11.436×」
另：A7b claim 覆蓋 —— 每份 docs/*.md 須至少引一個 data/NN（防新 doc 零追溯）
```

## §5 注入矩陣（修補後重跑）

| # | 注入 | 預期 tag | 結果 |
|:--:|:--|:--|:--|
| M1 | `data/00` `N_O38` ×(1+1e−3) | A8a | 見 `data/17` |
| M2 | `docs/07` «3,509×» → «4,509×» | A8g | 同上 |
| M3 | `logs/06` 總結行 «9 PASS» → «8 PASS» | A4 | 同上 |
| M3b | `logs/06` «合計 89» → «合計 88» | **A4b** | 同上（修補後新增閘） |
| M4 | `docs/08` 清冊行 15 改名 | A8h | 同上 |
| M5 | 刪 `data/12` | **A3b** | 同上（修補後新增閘） |
| M6 | `docs/10` «5.718e−4» → «5.719e−4» | A8j | 同上 |
| M7 | `README` 移除 «verdict = falsified» | A6b | 同上 |
| M8 | `final_result` 注入漂白句（M₀ 併入零參數） | A9b | 同上 |

## §6 誠實聲明（範圍限定）

```
本 test 覆蓋「數據↔記錄一致」與「標籤規則」兩類注入；
**不覆蓋**「判據本身寫錯」型（如公式錯但數據自洽）—— 依 skill §12，
每輪收尾仍須真跑 chain（`bash run_chain.sh --run`）＋ md5 前後比對，唔可以只靠聚合審計。
```

## §7 水位

```
本支：1 control ＋ 9 注入 = 10 檢查，**10/10 PASS**；注入全數被抓 **9/9**
審計器由 27 檢查 → 29（新增 A3b／A4b；A7b 亦為本輪新增）
修補後各注入之 FAIL 標籤（實跑）：
  M1 A8a｜M2 A8g｜M3 A4｜M3b A4b｜M4 A1+A8h｜M5 A3b｜M6 A8j｜M7 A6b｜M8 A9b
```
---

## §8 操作陷阱（2026-12-04 實錄）

```
手動跑腳本時若把 stdout 轉去 pipe／其他檔（如 `python3 scripts/20_... | grep ...`），
data/NN.json 會更新而 logs/NN.log 仍係舊版 ⟹ 下一輪 A4 報假 FAIL（log↔json 不一致）。
規則：任何手動重跑，必須 `> logs/NN.log`（或一律用 run_chain.sh）；只讀診斷用 `grep logs/NN.log`。
本輪實錄：一次 17 之 control 因此報 A4；重寫 canonical log 後回 10/10。
```

---

## §9 第七輪：新增閘之 mutation 覆蓋（append-only，2026-12-04）

```
本輪注入集由 8 增至 **16** 條，覆蓋第六–八輪新增之閘 A8l–A8r：
  M9  docs/12 9/9 → 8/9（A8l 抓）
  M10 docs/13 Λ 45.284869 → 45.284870（A8m）
  M11 docs/14 μ 尾位改動（A8n）
  M12 docs/15 13.91 h → 13.92 h（A8o）
  M13 docs/16 0/5,600 → 1/5,600（A8p）
  M14 docs/17 2.9837 → 2.9838（A8q）
  M15 docs/09 X/M₀ 「0.091753263289」→ 改一字（A8r）
首跑 **14/16**：M13／M15 漏閘，兩者同屬【同一宣告出現多處／needle 過短】類：
  修：A8p 加「≥2 處 ∧ 無相反值（1/5,600、2/5,600）」；A8r needle 由 8 字加至 12 字 ＋ 加「無 0.0917533」矛盾守衛
⟹ 覆蓋率 16/16。
本節數字（16）用於 A8l（注入總數在冊）；改注入集時必同步本節。
```

## §10 第七輪修正（append-only，2026-12-04）

```
① M9 retarget：A8l 之語義由「字串 9/9」改為「caught == total ∧ 「N/N」在冊」⟹ M9 改為
   docs/12 覆蓋率 «16/16» → «15/16»。
② 自指問題：data/17 係 17 自己之產物，沙盒內若沿用舊值（15/16）⟹ A8l 在 control 假 FAIL。
   修：`run_audit()` 先寫入 synthetic data/17（caught = total = len(MUTS)，pass = N+1）；
       並把 control 移至 MUTS 定義之後（否則 len(MUTS)=0）。
③ A8p／A8r 之漏閘修法（同屬【同一宣告多處／needle 過短】）：
   A8p：≥2 處 ∧ 無相反值（1/5,600、2/5,600）；A8r：needle 8 → 12 字 ∧ 無「0.0917533」矛盾守衛
④ 終態：**16/16 全抓、17 PASS / 0 FAIL**（含 control）
```

## §11 第八輪：重複宣告再破一次閘（append-only）

```
現象：M9（docs/12 «16/16» → «15/16»）在 chain 內漏閘、standalone 抓 —— 因為 docs/12 於 §9、§10
      兩處皆出現「16/16」，單次 replace 只改第一處，A8l 仍見到第二處 ⟹ PASS。
修（兩層）：
  ① A8l 改驗【片語】：「覆蓋率 N/N」而非裸「N/N」⟹ 其他段落之 N/N 不能代答；
  ② M9 改注入片語「覆蓋率 16/16 → 覆蓋率 15/16」。
⟹ 終態：16/16 全抓、audit 36/36、chain 綠。
教訓（第三次同類）：宣告在文檔出現 ≥2 次時，needle 必須綁語境片語，否則 mutation 與閘會互相放水。
```

## §12 機器標記（append-only，2026-12-04）

```
現象（第四次同類，且更深）：§11 之敘述本身含「覆蓋率 16/16」⟹ 文檔【描述 mutation】時
      複製了 mutation 之錨點 ⟹ 注入後仍有第二處可供 A8l 通過 —— 閘被「關於閘的文檔」餵飽。
修：改用【機器標記】而非自然語言片語；敘述段不得複製標記本身。
```

<!-- COVERAGE=26/26 -->

## §13 第九輪：活賬快照令 control 假 FAIL（append-only，2026-12-04）

```
症狀：17 之 control 報 A8o FAIL —— 沙盒嘅 data/20 係上一輪快照（pending 2），而真值已 0
⟹ 凡閘依賴「活賬／語料快照」產物，mutation 沙盒必然帶著舊值入場。
修：run_audit() 內於沙盒重跑 `scripts/20`（讀真 register，寫沙盒 data/20＋log）⟹ control 回綠
通則：沙盒要「重建所有依賴外部狀態之產物」，否則呢類閘在 mutation 下永遠假 FAIL；
      與 §15b ③（自指產物寫 synthetic）互補：自產物寫 synthetic，活賬產物則重跑。
```

## §14 第十輪：核心推導文檔補閘（append-only，2026-12-04）

```
缺口：docs/00–05（判詞凍結／路線轉寫／A／D／C 三路／判詞）原本【無任何數字閘】——
      即最核心之推導文檔，其數字只靠 README 引用，無機器追溯。
補：A8t（docs/02 ↔ data/02：788 候選、目標前綴、0 命中）、A8u（docs/03 ↔ data/03：T_ring、t_true）、
    A8v（docs/04 ↔ data/04：V_Lambda、Λ_eff、Λ_FRW）；並加 M16–M18 三注入驗其會 FAIL。
注入集 16 → **19**；audit 37 → **40** 檢查。
備註：docs/01（路線轉寫）之數字屬結構恆等（F₀ = 1、兩解），由 scripts/01 機核、無獨立數值可漂；
      docs/00／05 為判詞文檔，由 A6b（verdict）與 A9b（漂白句）覆蓋。
```

## §15 第十一輪：溯源／預註冊兩閘（append-only，2026-12-04）

```
新增 A8w（docs/18 ↔ data/25：未溯源 0 ∧ 外部引用 9）、A8x（docs/19 ↔ data/24：三比值＋誤差）
配套 M19／M20 兩注入 ⟹ 注入集 19 → **21**；audit 40 → **42**。
★ 本輪另破一個新類盲點（已記 docs/18 §4②）：以 data/*.json 為池之檢查必須排除【自身輸出檔】，
  否則上輪之未溯源清單會入池、自己餵自己 ⟹ 首跑假全綠。
```

## §16 穩定集分類更新（append-only）

```
volatile（不入 md5 穩定集）：data/13（審計 meta）、data/16／18（語料快照）、data/17（自指）、
                              data/20（活賬）、data/25（逐檔 token 計數隨文檔變）
穩定集：20 份（其餘全部），連跑兩次 md5 逐位一致
★ 協議：md5 快照必須在【一次完整 chain 之後】抽取，否則會把上一輪殘值當基準（本輪曾誤報 1 條 FAILED）
```

## §17 第十二輪：短數閘（append-only，2026-12-04）

```
新增 A8y（docs/20 ↔ data/26）＋ M21 ⟹ 注入集 21 → **22**；audit 42 → **43**
閘迫出三個手算值機核化（0.0503／28.95 dex／3.974×），並揭發 docs/10 §2 之算術錯
  （E 0.0503 → 0.065688、P 4.90% → 6.358%、1/E 19.9 → 15.22）⟹ 已 append 更正
```

## §18 第十三輪：解析 null 一致性閘（append-only，2026-12-04）

```
新增 A8aa（docs/10 之 0.0503／4.90% ↔ data/15 之 E05/p05；並要求 §6 撤回在冊）＋ M23
⟹ 注入集 22 → **23**；audit 43 → **44**
★ 本輪之自我錯誤（已記 docs/10 §7、docs/20 §3）：我由文檔散句重構算式時取錯底集，
  把正確值（E = 0.050248）誤判為算術錯（0.065688）。通則：閘報異常時先用權威腳本定義重建。
```

## §19 第十四輪：A3 null 敏感度閘（append-only，2026-12-04）

```
新增 A8ab（docs/21 ↔ data/27）＋ M24 ⟹ 注入集 23 → **24**；audit 44 → **45**
內容：半整數網格使 rung 密度加倍、底 2 不可達 ⟹ p 由單值 4.90% 改為區間 4.5–6.9%（MC 6.18%）
```

## §20 closeout 時之兩處閘硬化（append-only，2026-12-04）

```
① scripts/26 之 section-number 假陽性：closeout 節標題 §29.1 被當短數（與族值差約 0.2%）
   ⟹ 加 SECT 過濾：行首「整數.整數」與「§＋整數.整數」皆不入池
② M7（README 移除 falsified）漏閘：closeout 令 README 出現第二處「verdict = falsified」，
   sub 只換首處 ⟹ 殘留一處使 A6b 仍綠 ⟹ 改 count = −1（全改）
★ 通則（第三次同類）：文檔新增文字會令既有 mutation 之錨點多義化 ⟹ 每次擴文後必重跑 mutation。
```

## §21 新閘之沙盒盲點：相對路徑讀文檔（2026-12-15）

```
現象：新增 A8ac（docs/22 ↔ data/28）後，mutation M25 改文檔竟【不觸發】A8ac ⟹ 假 PASS
成因：13 之 `rd("docs/…")` 為【相對路徑】，解析於 cwd；17 之 run_audit 起 13 時【無 cwd】
      ⟹ cwd = 真樹，讀到未變之真文檔；DATA／DOCS 皆以 __file__ 為絕對 ⟹ 只有「相對 rd」看不見沙盒改動
判：此為閘之結構盲點（非放寬標準）；凡新閘讀文檔必走 `docs[...]`（絕對），禁 `rd("docs/…")`
驗：M25 修前 got=[]（假 PASS）；修後 got=['A4','A8w','A8ac'] ✓
通則：新增任何「文檔 ↔ data」對一致性閘，必以 mutation 驗其【在沙盒內可被觸發】，不以真樹綠燈推定
```

## §22 沙盒內「舊 log vs 新 data」之假 FAIL（2026-12-20）

```
現象：control C0 rc=1 fail=['A4']；dbg 顯示 bad=[('28','行數 6/1 vs json 7/0'), ('29', …)]
成因：17 之沙盒重跑活產物依賴（20／25／26／27／28／29）時用 capture_output
      ⟹ data/ 被新寫、logs/ 仍是【複製自真樹之舊 log】；活賬（register）持續有新事件
      ⟹ A4（log == json）必然對不上 ⟹ 控制組假 FAIL
處置：依賴一律導向沙盒 logs/NN.log（open(...,'w') + stdout），令 log 與 data 同批產生
判：非放寬標準；A4 之語義（log 與 json 一致）不變，只保證兩者同源
驗：修前 C0 rc=1 fail=['A4']；修後 C0 rc=0 fail=[]，mutation 26/26（27 PASS）
通則：凡沙盒內重跑之活產物，其 log 必須同批寫入；用 capture_output 會令 A4 類閘失去意義
```
