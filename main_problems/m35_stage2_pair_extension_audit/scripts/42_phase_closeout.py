#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M35 scripts/42 — 階段性 closeout（凍結四件套 ＋ 重開條件）；冪等
產物: data/42_phase_closeout.json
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

FREEZE = f"""```text
狀態：階段性 closeout（凍結）。M35 概念層與計算層已無「可動而未動」項。
水位：{LEDGER}｜docs {n_d} 份｜data {n_j} json ＋ {n_l} log｜audit 15/15 PASS
殘留：RA 0｜RB 1（M29 E₈ 枚舉，算力）｜RC 17｜RD 0
```

**重開條件（任何一項成立即解凍）**

```text
R1  上游改標度：M28 Layer D 以外之新裁定（m_h / σ）⟹ 重跑 scripts/18–20、27、41
R2  註冊「奇偶耦合」算子 ⟹ 重跑 176 奇模載體檢定（docs/29 §四 之未覆蓋項）
R3  註冊「位點三元組」耦合 ⟹ 重開 RD（但禁以容量為由重推，docs/28 §十）
R4  M4 改變 RC16 之指派裁定 ⟹ 重跑 scripts/34、40 之族枚舉
R5  出現新鏈譜（N ≠ 88）或新扇區 ⟹ 全鏈（01–41）重算
R6  味判詞被否證：找到 O ∈ 𝒯 以味為本徵值 ⟹ 同時推翻 docs/15（D3）與 M34（A₅ 破缺）
```

**禁區（凍結期間仍然生效）**：N58／N59（理由已改「正典未立、問題 ill-posed」）／N60／N61／N62。"""

SECTIONS = [
    ("01_problem_record.md", "## 階段性 closeout（2026-12-04）", f"""
## 階段性 closeout（2026-12-04）

{FREEZE}
"""),
    ("SESSION_START.md", "## 階段性 closeout（2026-12-04）", f"""
---

## 階段性 closeout（2026-12-04）

{FREEZE}
"""),
    ("README.md", "## 階段性 closeout（2026-12-04）", f"""
## 階段性 closeout（2026-12-04）

{FREEZE}
"""),
    ("final_result.md", "## §階段性 closeout（凍結，2026-12-04）", f"""
---

## §階段性 closeout（凍結，2026-12-04）

{FREEZE}

**本 M 之終態判詞（一句）**：味＝不可識別邊界條件（三閘 no-go ＋ 盲測 0/8 ＋ 六出口 ＋ M20／M33 外證）；
預言側 7 條零參數不受影響；三體與殼層兩條「最後入口」已分別判死（RC14／RC15）。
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

out = {"applied": applied, "ledger": LEDGER, "docs": n_d, "json": n_j, "log": n_l}
with open(os.path.join(DA, "42_phase_closeout.json"), "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=2)
print(json.dumps(applied, ensure_ascii=False, indent=2))