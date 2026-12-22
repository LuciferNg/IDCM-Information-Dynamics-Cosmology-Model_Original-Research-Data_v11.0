# dag/ — v11.0 關係圖（事實層）＋ 生成索引

**唔係內容索引。** 內容／符號索引（邊份文、邊個函數、邊一行、file_sha）由 RAG 負責
（Qdrant `idcm-v11-0`，15,903 points，payload: path/name/type/line/file_sha）。
本目錄只存**關係與完整性**，兩者以 `(path, file_sha)` join。

## 主程式與版本閘（2026-12-22）

- 共用主程序：`~/Projects/IDCM-Original/dag_engine/dag_engine.py`（build / render / query）
- 每版本一套 database：`<repo>/dag/dag.json`（v1.0–v11.0，全部已建）
- 版本閘：`ord(target) > ord(caller)` → 拒（`from_version`）；v11 讀 v1–v11，v10 只讀 v1–v10（exit 9）
- `tools/dag_build.py`、`tools/dag_render.py` 只係 shim（轉呼叫主程序）
- cron `692077e67856`「IDCM DAG refresh (all versions)」every 6h、no_agent、script `dag_refresh.py`
  （獨立 session；有 hash 變化才輸出）

## 檔案

| 檔 | 內容 | 誰寫 |
|:--|:--|:--|
| `dag.json` | 節點 + 邊 + 統計 + `content_hash`（~6.3 MB） | `tools/dag_build.py` |
| `dag_state.json` | 摘要：每記錄 docs/scripts/狀態/事件數、斷鏈分類、孤兒 | `tools/dag_build.py` |
| `INDEX.md` | 全版本索引（每記錄一節） | `tools/dag_render.py` |
| `index/<PID>.md` | 單記錄切片（59 份） | `tools/dag_render.py` |
| `index/.render.json` | 每檔 hash + overall（防手改／防過期） | `tools/dag_render.py` |

## 政策（用戶裁示 2026-12-21）

- **斷鏈容許存在，只作警告**，唔阻擋任何流程，亦唔會自動修。
- `register.py check` 尾段印 `[dag]` 行（節點／邊／斷鏈／孤兒／建圖後改動）。
- 只有 `REGISTER_DAG_STRICT=1` 才把 DAG 警告升級為 HARD DRIFT（實測 19 → 20）。

## Hermes tool（`idcm_dag`）

Plugin：`~/.hermes/plugins/idcm-dag`（`hermes plugins enable idcm-dag`；新 enable 要下一個 session 才入 toolset）。

```
idcm_dag op=slice       record=M14       記錄卡：標題/狀態/docs/scripts/派生/孤兒/斷鏈
idcm_dag op=search      query=flavour    按標題或路徑找記錄
idcm_dag op=downstream  record=M50       派生+交接 下游走訪（depth 預設 3）
idcm_dag op=upstream    record=M26       上游走訪
idcm_dag op=refs        path=…/docs/x.md 誰引用它／它引用誰
idcm_dag op=orphans     record=M4        無入邊 docs
idcm_dag op=broken                       斷鏈清單（警告，永不自動修）
idcm_dag op=stats                        節點/邊/hash/過期檔數
idcm_dag op=refresh                     重建 dag/（唯一寫入，只寫 dag/）
```

實測（2026-12-22）：`hermes plugins validate` 9 項全過；新 session 真呼叫回傳 nodes=7097／edges=17908。
改完 plugin 邏輯：**改 `~/.hermes/plugins/idcm-dag/idcm_dag.py` 即時生效**（loader 按 mtime re-import）；只有改 `__init__.py`／SCHEMA 才要 `hermes plugins disable idcm-dag && hermes plugins enable idcm-dag`。

## register 接合（2026-12-22）

DAG 節點帶 register 權威狀態（sqlite 投影 `o_problem`，唯讀）：

```
rec:<PID>.rl_state / rl_verdict / rl_state_source / rl_owner / rl_flags
                     last_kind / last_session（register.jsonl 最新事件）
counts.records_by_state   {closed 30, partial 27, merged 1, open 1}
counts.records_by_verdict {partial 27, falsified 12, negative 12, closed 7}
```

`idcm_dag op=slice` 回傳 `register{...}` 與 `status_conflict`（TOPIC_MAP 狀態欄 vs register state 不一致）；
`op=stats` 列出全部 `status_conflicts`。**實測 9 個不一致**：

```
M41  topic_map closed    vs register open      （README block 寫 state: open｜verdict: falsified）
M53  topic_map registered vs register partial
M54  registered/closed · M55 registered/closed · M56 registered/partial
M57  registered/partial  · M58 registered/closed · M59 registered/closed · M60 registered/closed
```

即 TOPIC_MAP 係 2026-12-14 生成，之後狀態已變 —— DAG 只報告，不改任何一方。

## 建圖 / 渲染

```bash
/usr/bin/python3 tools/dag_build.py            # 事實層（~2.6 s）
/usr/bin/python3 tools/dag_build.py --check    # 建圖 + 完整性檢查
/usr/bin/python3 tools/dag_render.py           # 渲染 INDEX.md + 59 切片
/usr/bin/python3 tools/dag_render.py --check   # 驗 hash（手改或過期 ⟹ FAIL）
```

- `content_hash` 只覆蓋 sha／結構／邊，剔除 `mtime` 與 `generated_at` ⟹ **重跑必同 hash**（已驗）。
- 渲染排序全部確定性（平手按路徑名），否則 INDEX 每次 hash 都會變。
- 唔用 LLM、唔用 embedding：確定性、可 diff、可驗。

## 節點

```
rec:<PID>     記錄（M1…M63；title/status 來自 TOPIC_MAP，表格截斷或未收錄者用 README H1 + register）
file:<path>   .md → doc｜.py → script｜其他 → data
```

## 邊

```
contains      記錄 → 其目錄內檔案
derives       記錄 → 記錄（TOPIC_MAP §二「派生自／派生出」）
handoff       記錄 → 記錄（register handed_off，取每對最新一條，附 ts/note）
refs_doc      檔 → 檔（正文出現路徑；同名唯一者視為跨記錄引用）
refs_script   檔 → .py（同上）
```

## 檢查項（--check）

```
TOPIC_MAP 有但無目錄 / 有目錄但 TOPIC_MAP 無
記錄缺四件套檔
docs 無任何入邊（孤兒；已排除 README/SESSION_START/01_problem_record/final_result）
斷鏈目標（依「同記錄改名 / 跨記錄搬移 / 真缺失」分類）
被引用最多的檔案（indegree）
```

## 查詢範式

```python
# 下游影響（derives + handoff 傳遞）
# 某檔被邊啲檔引用（in-degree）
# 某記錄 docs 有幾多冇入邊
```

## 已知限制

- TOPIC_MAP 生成於 2026-12-14，未收錄 M61–M63（fallback 補，`meta_source=fs+register`）。
- 斷鏈分類中「搬移」用同名唯一啟發式，非真 rename 追蹤。
- 索引「一句」取 docs 首個 H1；未接 RAG 摘要（保持零依賴、零 LLM）。
