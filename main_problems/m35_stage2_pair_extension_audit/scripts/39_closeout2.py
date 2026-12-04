#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M35 scripts/39 — 第二輪八步收尾：四件套追加節（冪等，標記式）
產物: data/39_closeout2.json
"""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DA = os.path.join(ROOT, "data")
S = os.path.join(ROOT, "scripts")
D = os.path.join(ROOT, "docs")
n_s = len([f for f in os.listdir(S) if f.endswith(".py")])
n_d = len([f for f in os.listdir(D) if f.endswith(".md")])
n_j = len([f for f in os.listdir(DA) if f.endswith(".json")])
n_l = len([f for f in os.listdir(DA) if f.endswith(".log")])
LEDGER = f"ledger {n_s} 支"

SECTIONS = [
    ("01_problem_record.md", "## 收尾輪 2（2026-12-04）", f"""
## 收尾輪 2（2026-12-04）

| 輪 | 腳本 | 文檔 | 要點 |
|:-:|:--|:--|:--|
| 30 | `scripts/30` | `docs/27 §十` | handoff 賬目審計（出/入/斷鏈/重複/逆向/待承接） |
| 31 | `scripts/31` | `final_result` | §終態（四）區塊移至檔尾（時序） |
| 32 | `scripts/32` | `docs/28` | 殘留清單定義處（RA/RB/RC） |
| 33 | `scripts/33` | `README` | 索引去重（移除 2 重複行） |
| 34 | `scripts/34` | `docs/28 §7.1` | RA2 決定性：c–τ 恆等式分解 ＋ 36 對 rank ＋ S2 對照 ⟹ RC9 |
| 35 | `scripts/35` | `docs/28 §7.2` | registry 擴充 43 值全綁來源 ⟹ RC10；新閘 A13 |
| 36 | `scripts/36` | `docs/28 §8.1` | 自我攻擊：容量論證測度依賴 ⟹ RC12；支柱改列四條 |
| 37 | `scripts/37` | `docs/28 §8.2` | 孤兒 26 全歸類（R 21／X 5／U 0）⟹ RC11；新閘 A14 |
| 38 | `scripts/38` | `docs/19` 追註 | 內文比值機器重算（查出 4 處顯示漂移） |
| 39 | `scripts/39` | 四件套 | 本輪四件套追加（本節由它寫入） |

```text
{LEDGER}｜docs {n_d} 份｜data {n_j} json ＋ {n_l} log
```
"""),
    ("SESSION_START.md", "## 第二輪八步收尾（2026-12-04）", f"""
---

## 第二輪八步收尾（2026-12-04）

- 入向 7 條全回執：新增 M31 `S9` 跨檔傳播（m_h 舊值 10.0629631／m_δW 13.9505）
  ⟹ `docs/11`／`docs/12`／`docs/13` 三處 append 追註標作廢；下游零重算（正典 78.91570479）
- 殘留：`RB3`（n = 22 閾值共振）因 M28 `docs/13` 閉環 ⟹ **RC13**；RA 0／RB 3／RC 13
- 審計 15 判據全 PASS（A1–A14）；handoff 待承接 0
{LEDGER}｜docs {n_d} 份
"""),
    ("README.md", "## 進展 08（2026-12-04 第二輪收尾）", f"""
## 進展 08（2026-12-04 第二輪收尾）

- M31 傳播 `S9` 已處置：`docs/11`／`12`／`13` 舊 m_h 標度追註作廢（層 D = 78.9157048 MeV）
- `RB3` 結案為 `RC13`（M28 已裁 n = 22 閾值共振）；清單 RA 0／RB 3／RC 13
- 審計新增兩閘：A13（registry 綁定）、A14（孤兒歸類）⟹ 15 判據全 PASS
- {LEDGER}｜docs {n_d} 份
"""),
    ("final_result.md", "## §終態（五）：第二輪八步收尾（2026-12-04）", f"""
---

## §終態（五）：第二輪八步收尾（2026-12-04）

```text
① 入向 7 條全回執；本輪新增 M31 S9（m_h 舊標度 10.0629631／m_δW 13.9505）
   ⟹ docs/11、docs/12、docs/13 追註作廢；正典 m_h = √8M₀ = 78.91570479 MeV（scripts/18–20）
   ⟹ 下游零重算（scripts/07 只用該兩值作「未註冊 v」診斷）
② 殘留終態：RA 0｜RB 3（M4 指派／M4 構造／M29 E₈）｜RC 13
③ 審計 15/15 PASS（A1–A14）；handoff 待承接 0
④ {LEDGER}｜docs {n_d} 份｜data {n_j} json ＋ {n_l} log
```
"""),
    ("final_result.md", "## §終態（六）：第三輪八步收尾（2026-12-04 午后）", f"""
---

## §終態（六）：第三輪八步收尾（2026-12-04 午后）

```text
① 入向 13 條全回執（本輪新增 6：M31 S12/S13/S24、M4 附註三、M28 帳本 R2、M31 02:21 確認）
② M4 裁定：兩套指派皆非正典、問題 ill-posed ⟹ RC16；|dm| 構造可移植但無質量語義 ⟹ RC17
③ M31 三輪掃描逐行標記完成：docs/11:13 表列、scripts/07 輸出字串、scripts/28 範本
④ 殘留終態：RA 0｜RB 1（只剩 M29 E₈）｜RC 17｜RD 0；{LEDGER}｜docs {n_d} 份
```
"""),
    ("01_problem_record.md", "## 收尾輪 3（2026-12-04 午后）", f"""
## 收尾輪 3（2026-12-04 午后）

| 輪 | 腳本 | 文檔 | 要點 |
|:-:|:--|:--|:--|
| 40 | `scripts/40` | `docs/28 §十` | RD1 三體算子：D3 可算但零內容（9! p = 1.0；LEE p 0.271/0.834）⟹ RC14 |
| 41 | `scripts/41` | `docs/29` | 176 殼層：譜層精確重合、算子層不重合（中位 1.373）；Spearman +1.0 ⟹ RC15 |
| 39 | `scripts/39` | 四件套 | 第三輪四件套追加（本節由它寫入） |

```text
{LEDGER}｜docs {n_d} 份
```
"""),
    ("SESSION_START.md", "## 第三輪八步收尾（2026-12-04 午后）", f"""
---

## 第三輪八步收尾（2026-12-04 午后）

- 本輪新增計算：`scripts/40`（RD1 三體）、`scripts/41`（176 殼層）—— 兩者皆判死並落 `docs/28 §十`、`docs/29`
- 入向 13 條全回執；M4 裁指派問題 ill-posed（RC16）、|dm| 構造可移植（RC17）
- M31 三輪掃描（S12/S13/S24）逐行標記完成：`docs/11:13`、`scripts/07`、`scripts/28`
- 殘留終態：RA 0｜RB 1（M29 E₈）｜RC 17｜RD 0｜{LEDGER}｜docs {n_d} 份
"""),
    ("README.md", "## 進展 09（2026-12-04 第三輪收尾）", f"""
## 進展 09（2026-12-04 第三輪收尾）

- `docs/29` 新增：176 環殼層檢定（譜重合 0.0／算子差 1.373／Spearman +1.0 ⟹ 無新信息）
- `docs/28 §十`：RD1 三體算子判死（D3 可算、零內容）
- 入向全清：M4 指派 ill-posed（RC16）、M31 逐行標記（docs/11:13 已改）
- 殘留：RA 0｜RB 1｜RC 17；{LEDGER}｜docs {n_d} 份
"""),
]

applied = {}
for rel, marker, body in SECTIONS:
    p = os.path.join(ROOT, rel)
    t = open(p, encoding="utf-8").read()
    if marker in t:
        applied[rel] = "already"
        continue
    open(p, "w", encoding="utf-8").write(t.rstrip() + "\n\n" + body.strip() + "\n")
    applied[rel] = "appended"

with open(os.path.join(DA, "39_closeout2.json"), "w", encoding="utf-8") as f:
    json.dump({"applied": applied, "ledger": LEDGER, "docs": n_d, "json": n_j, "log": n_l},
              f, ensure_ascii=False, indent=2)
print(json.dumps(applied, ensure_ascii=False, indent=2))