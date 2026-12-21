# dag/ — v11.0 關係圖（事實層）

**唔係內容索引。** 內容／符號索引（邊份文、邊個函數、邊一行、file_sha）由 RAG 負責
（Qdrant `idcm-v11-0`，15,903 points，payload: path/name/type/line/file_sha）。
本目錄只存**關係與完整性**，兩者以 `(path, file_sha)` join。

## 檔案

| 檔 | 內容 | 大小 |
|:--|:--|--:|
| `dag.json` | 節點 + 邊 + 統計 + `content_hash` | ~6.3 MB |
| `dag_state.json` | 摘要：每記錄 docs/scripts/狀態/事件數、斷鏈分類、孤兒清單 | ~80 KB |

## 節點

```
rec:<PID>     記錄（M1…M63；title/status 來自 TOPIC_MAP，缺者由 README H1 + register 補）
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

## 建圖

```bash
/usr/bin/python3 tools/dag_build.py           # 重建
/usr/bin/python3 tools/dag_build.py --check   # 重建 + 完整性檢查
```

- 執行時間：**約 2.6 秒**（7,096 節點 / 17,906 邊）。
- `content_hash` 只覆蓋 sha／結構／邊，剔除 `mtime` 與 `generated_at` ⟹ **重跑必同 hash**（可入 CI）。
- 唔用 LLM、唔用 embedding：確定性、可 diff、可驗。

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

工具未封裝成 CLI；需要時用 10 行 Python 讀 `dag.json` 即可（見根目錄決策記錄）。
