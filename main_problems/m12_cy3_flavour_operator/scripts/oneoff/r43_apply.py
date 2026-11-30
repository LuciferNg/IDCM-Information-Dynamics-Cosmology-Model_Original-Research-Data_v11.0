#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""一次性套用（R43）：docs/55／56 scoped no-go 句 ＋ 四件套升 R1–R43。"""
from __future__ import annotations
import pathlib as _pl
import re

ROOT = _pl.Path(__file__).resolve().parents[2]
assert ROOT.name == "m12_cy3_flavour_operator", ROOT

NOTE = """

---

## `Σ` 存貨內 scoped no-go（append，2026-12-01 R43；原文不動）

M11 判 `Σ` 三通道於其**存貨內**為 **scoped no-go（聯合）**（`docs/19`）：三條不能同時成立；
**不依賴**自項 `S`、**不依賴** `k₀`。

失效條件（兩者皆屬**新結構**，非本記錄可造）：
1. 味→幾何指派（O140 禁區④／M14 味站指派 ill-posed／M7 味盲）
2. 非單調（隨距遞增）核

⟹ 判詞層級累積至四層：①逐通道硬界 ②共享一致性 ③逃逸不等式 ④**存貨內不可能性**。
"""

for name in ("55_r39_sigma_box.md", "56_r40_grid_condition.md"):
    p = ROOT / "docs" / name
    s = p.read_text(encoding="utf-8").rstrip("\n")
    if "`Σ` 存貨內 scoped no-go（append，2026-12-01 R43" in s:
        print("skip", name)
        continue
    p.write_text(s + NOTE + "\n", encoding="utf-8")
    print("docs/%s +scoped no-go" % name)

p = ROOT / "README.md"
t = p.read_text(encoding="utf-8")
t = t.replace("**R1–R42 完成**", "**R1–R43 完成**", 1)
anchor = [l for l in t.splitlines() if l.startswith("| `docs/58_")][0]
row = ("| `docs/59_r43_escape_impossible.md` | **R43 M11 `Q5-e`：Σ 存貨內 scoped no-go**（`scripts/65` P1–P4 全 PASS）："
       "①逃逸 `2w(u,u) < w(u,s₁)+w(u,s₂)` 在**單調不增核**下 ⟺ 需 `(u,s)` 比 `(u,u)` 更近 ⟹ 須味→幾何指派（存貨內禁）"
       "②示範 `f(d)=exp(−λd)`、距 `(1,3,2)`：`λ=1,2` 皆 `(u,u)` 佔最短 ⟹ 逃逸否；非最短 ⟹ 可③六種指派 6/6 一致（`逃逸 ⟺ (u,u)` 非唯一最短）"
       "④★`OP12` → **存貨內 scoped no-go（聯合）**；不依賴 `S`、不依賴 `k₀`；失效 = 味→幾何指派／非單調核（皆新結構）"
       "⑤判詞層級累至**四層**⑥`K±K₀`、`Ξ−Ξ₀` 不變；數值零改動 | ✅ |")
assert row.count("|") == 4
t = t.replace(anchor, anchor + "\n" + row, 1)
p.write_text(t, encoding="utf-8")
print("README ok")

p = ROOT / "final_result.md"
t = p.read_text(encoding="utf-8")
t = t.replace("**R1–R42 完成**", "**R1–R43 完成**", 1)
a = "## 驗證｜水位"
sec = """## R43 — M11 `Q5-e`：`Σ` 存貨內 scoped no-go（2026-12-01）

`docs/59`／`scripts/65`（P1–P4 全 PASS）。

| 判 | 內容 | 結果 |
|:-:|:--|:--|
| **P1** | 等價形 | 單調不增核下，逃逸 ⟺ 存在 `(u,s)` 比 `(u,u)` 更近 ⟹ 須味→幾何指派（存貨內禁） |
| **P2** | 示範核 | `f(d)=exp(−λd)`、距 `(1,3,2)`；`λ=1,2` 皆：`(u,u)` 佔最短 ⟹ 逃逸**否**；非最短 ⟹ 逃逸**可** |
| **P3** | 指派一致性 | 6/6：`逃逸 ⟺ (u,u) 非（唯一）最短邊` |
| **P4** | `OP12` | → **存貨內 scoped no-go（聯合）**；不依賴 `S`、不依賴 `k₀`；失效 = 味→幾何指派／非單調核（皆新結構） |
| **P5** | 核心 | `K±K₀`（`8/9`）、`Ξ−Ξ₀`（`10/9`）不變；數值零改動 |

判詞層級累積至**四層**：①逐通道硬界 ②共享一致性 ③逃逸不等式 ④存貨內不可能性。

"""
assert t.count(a) == 1
t = t.replace(a, sec + a, 1)
t = re.sub(r"`docs/01–\d+`；`scripts/01–\d+`", "`docs/01–59`；`scripts/01–65`", t, count=1)
p.write_text(t, encoding="utf-8")
print("final_result ok")

p = ROOT / "01_problem_record.md"
t = p.read_text(encoding="utf-8")
r42 = [l for l in t.splitlines() if l.startswith("| R42 |")][0]
r43 = ("| R43 | `docs/59` | M11 `Q5-e`：`Σ` 三通道**存貨內 scoped no-go（聯合）**；逃逸在單調不增核下 ⟺ 味→幾何指派（禁）；"
       "6/6 指派一致；不依賴 `S`／`k₀`；失效 = 味→幾何指派／非單調核；判詞層級四層；數值零改動 |")
assert r43.count("|") == 4
t = t.replace(r42, r42 + "\n" + r43, 1)
t = t.replace("partial — R1–R42 完成", "partial — R1–R43 完成", 1)
p.write_text(t, encoding="utf-8")
print("01 ok")

p = ROOT / "SESSION_START.md"
s = p.read_text(encoding="utf-8")
s = s.replace("## 狀態行（2026-12-01）：**R1–R42 完成**",
              "## 狀態行（2026-12-01）：**R1–R43 完成**", 1)
s = s.rstrip("\n") + """

---

## R43 追加（2026-12-01）：`Σ` 存貨內 scoped no-go
- 逃逸 `2w(u,u) < w(u,s₁)+w(u,s₂)` 在**單調不增核**下 ⟺ 需 `(u,s)` 比 `(u,u)` 更近 ⟹ 須**味→幾何指派**（存貨內禁）
- 示範 `f(d)=exp(−λd)`、距 `(1,3,2)`；`λ=1,2` 皆：`(u,u)` 最短 ⟹ 逃逸否；非最短 ⟹ 可；6/6 指派一致
- ★`OP12` → **存貨內 scoped no-go（聯合）**，不依賴 `S`、不依賴 `k₀`；失效條件 = 味→幾何指派／非單調核（皆新結構）
- 判詞層級累至**四層**（硬界／共享／逃逸／存貨內不可能性）；`K±K₀`、`Ξ−Ξ₀` 不變
"""
p.write_text(s, encoding="utf-8")
print("SESSION_START ok")