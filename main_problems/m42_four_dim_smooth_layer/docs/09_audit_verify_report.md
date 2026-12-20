# M42 docs/09 — audit-verify 報告（2026-12-10 復審）

> 範圍：本主題（M42）全部腳本、文檔、數據、引用、四件套、register handoff。
> 閘：`scripts/run_chain.sh --run` 全鏈 **fail=0**；`scripts/06_audit_verify.py` **9/9 PASS**。
> 本檔為「當前時點量」之唯一權威表；他檔引用舊值一律屬歷史，唔可作現值。

---

## §一 時點量（as-of 2026-12-10T05:40；`data/04`、`data/05`、`data/06`）

| 量 | 值 | 出處 |
|:--|:--|:--|
| `04.docs_scanned` | 4928 | `data/04_route_scan.json` |
| `04.total_hits` | 115 | 同上 |
| `04.hits_outside_M42` | 22 | 同上 |
| `04.owners_outside` | 10 | 同上 |
| `05.v11.md_files` | 1339 | `data/05_gap_chain_ledger.json` |
| `05.v11.hits` | 36 | 同上 |
| `05.v11.hits_external` | 0 | 同上 |
| `05.v10.md_files` | 3661 | 同上 |
| `05.v10.hits` | 33 | 同上 |
| `05.v10.owner_count` | 9 | 同上 |

> ⚠️ `docs/07` §六、`docs/08` §七、`01_problem_record` §十四 所引之 4,926／113／1,337／33 係 **12-10T05:40 首輪讀數**；其後本組新增 .md 已令計數再升，**現值以本表為準**。

⚠️ 以上全部係**時點量**：並行 session 每加一個 .md，`docs_scanned`／`md_files`／`hits` 即變。
判詞依賴嘅係**結構量**（`hits_external = 0`、`owners_outside`、`0 owner-route`），唔係絕對檔案數。

## §二 九項核對（§3.1 ＋ 摘要層閘）結果

| # | 核對 | 結果 |
|:-:|:--|:--|
| A1 | 腳本集對稱 | ✅ `disk=5（排除 06 審計自身）= declared=5`（SESSION_START 重現閘表） |
| A2 | 產物綁定 | ✅ 6 data JSON ↔ 6 producer scripts，0 orphan |
| A3 | 路徑衛生 | ✅ 禁詞命中 0（含修復：審計自身 docstring 誤觸 → 已跳 shebang＋docstring） |
| A4 | driver 覆蓋 | ✅ `run_chain.sh` 跑 6 支 == 磁碟 6 支（含 06） |
| A5 | 四件套一致 | ✅ 四檔 `closed / negative` 一致 |
| A6 | 數字可追溯 | ✅ docs 內 4+ 位小數全部可追至 data 池（JSON＋run log） |
| A7 | 交叉引用 | ✅ 14 個完整檔名引用，broken 0 |
| A8 | 上游存在 | ✅ 7 個上游引用（M6／M8／M12／M38／M41／o86／o221）全部存在 |
| A9 | 摘要層同步 | ✅ `docs/09` §一：**6 個結構量精確相符**（22／10／0／3661／33／9）；4 個時點量只驗行存在＋`時點量` 標記（避免並行 session 造成永久紅燈） |

## §三 本輪發現並修正嘅漂移（三項，全部有機核）

| # | 漂移 | 舊值 | 現值／修法 | 影響 |
|:--|:--|:--|:--|:--|
| D1 | `scripts/05` C6 判準被自身記錄污染 | 「v11 命中 = 0」 | v11 現有 33 命中，**全部來自本組（M42／M43）之討論文本**；改判為 `hits_external == 0`（排除自身，理由寫入腳本） | 判詞不變（外部仍 0），但**原句「0 命中」已失效** → `docs/08`／`01_problem_record`／摘要層全部加註 |
| D2 | `scripts/04` 掃描基數變動（並行 session 新增 .md） | 4,881／76 命中 | 4,926／113 命中；`hits_outside_M42 = 22`、`owners_outside = 10` **不變** | 否證力不變（22／10 為結構量）；僅時點量更新 |
| D3 | `scripts/05` v11 檔數變動 | 1,296 | 1,337→1,340（external 仍 0；v10 3,661／33／9 不變） | 同上 |
| D4 | A9 閘設計缺陷（首版綁死時點量） | 「docs/09 十個 key 全部精確相符」 | 並行 session 每加一個 .md 即紅燈（實測 1,337→1,340 連續兩次漂移）。改為**穩定／時點分離**：6 個結構量精確綁、4 個時點量只驗行存在＋標記 | 閘由「會 flapping」變「只捉真漂移」 |

★ D1 屬**審計器自傷**（`references/audit-tool-self-traps` 同型）：判準若用「絕對命中 = 0」，本組一寫「度規場」就自我否證。已改為**分層判準**：總命中／外部命中／自身命中三個數同時輸出，判詞只綁外部數。

## §四 斷鏈檢查（引用層）

- 14 個完整檔名引用全部存在（A7）；`M12 docs/03` 之實際檔名 = `03_r2_method_gate.md`（F4 拓撲段，含 `H₁(S²) = 0`），引用正確但**簡寫**；已於 A8 以全名核存在。
- 章節簡寫（`docs/03` 之類）不視為路徑引用 → 已從 A7 之 regex 排除（避免 61 個假 broken）。
- 腳本層：6 支腳本互相獨立（無跨腳本 import），故無「改一支動全部」之風險；唯一共享係 `data/*.json` 之讀取（僅 06 讀）。

## §五 Handoff（register）

```
v11.0/M42  closed / negative
incoming (addressed to M42) = 0 ｜ 待承接 0
outgoing = 0
本輪 register note：2026-12-10T05:55:04（audit 摘要，state 不變）
```
**無 handoff 可處理、亦無回送對象。** 唯一跨主題信息（B3 之「缺 5 函數×4 變量」）：
- 屬 v10 `o221` 域；`v11 → v10` 推送被 register 硬拒（版本隔離）⟹ **不推送**，只在本 M 與 register close note 記錄（已於 12-08 完成）。
- v11 內之承接者 = **M43**（秩1嵌入層，`registered`，只開不推），已於 12-08 開檔；本輪不重複 handoff（避免雙重推送）。

## §六 下游影響評估（量化，非「應該不影響」）

| 受影響項 | 依賴 | 影響 | 動作 |
|:--|:--|:--|:--|
| T1 級別（預防性 no-go） | `04.hits_outside_M42`、`owners_outside` | 22／10 **不變** | 無需重算 |
| T2（同形、0 新常數） | `02`／`03` 之恆等式 | 值不變（7/7、5/5+1、5/5 全綠） | 無需重算 |
| L4（方向性不對稱） | 六篇命題（外部、未審核） | 不涉本輪數值 | 無需重算 |
| H4 之「5 函數×4 變量」 | `05` 之 C1–C5、C6 | C1–C5 不變；C6 判準改為 external | 判詞不變，措辭更正 |
| 引用舊值之摘要（README／final_result／SESSION_START） | `04`／`05` 時點量 | 三處數字過時 | 已改為現值＋as-of 指向本檔 |

## §七 殘留與新開放問題（step 8）

**本主題內部殘留：0。**（H1–H4 全解、R1–R3 全結、四件套一致、審計 8/8）

| # | 新開放項 | 類型 | 歸屬 |
|:--|:--|:--|:--|
| N1 | 秩1嵌入場可否由 `𝒯` 生出（L3 缺環） | 真推導問題 | **M43**（v11，已開，只開不推） |
| N2 | 「場缺口 = 5 函數×4 變量」之採納 | 跨版本信息 | **o221**（v10；版本隔離，只 register 記錄，不推送） |
| N3 | 六篇手稿未經同儕審核（2026-10-07 撤回先例；PR #7 Lean 未執行） | 外部驗證狀態 | 外部；本 M 為 watch item（P4） |
| N4 | 若日後出現以 diffeo 類作**輸出**之路線，T1 即由「預防」轉「生效」 | 監測條件 | 任何時點可重跑 `scripts/04` 判別 |
| N5 | 時點量（`docs_scanned` 等）隨並行 session 漂移 | 量測性質 | 已定性為時點量；判詞只綁結構量 |

## §八 附帶產物

```
scripts/run_chain.sh            全鏈驅動（dry-run 預設；--run 寫 data/run_*.log）
scripts/06_audit_verify.py      本審計（A1–A8）
data/run_01..06.log             六支腳本之完整 stdout（provenance）
data/06_audit_verify.json       審計結果（含 failures／宣告集）
```