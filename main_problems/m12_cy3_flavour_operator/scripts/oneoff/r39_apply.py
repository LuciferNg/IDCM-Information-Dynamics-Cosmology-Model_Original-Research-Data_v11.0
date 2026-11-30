#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""一次性套用（R39）：docs/54 措辭更正 ＋ 四件套升 R1–R39。"""
from __future__ import annotations
import pathlib as _pl
import re

ROOT = _pl.Path(__file__).resolve().parents[2]
assert ROOT.name == "m12_cy3_flavour_operator", ROOT

# docs/54 措辭更正（append）
p = ROOT / "docs" / "54_r38_c9_rescope.md"
s = p.read_text(encoding="utf-8").rstrip("\n")
s += """

---

## 九 措辭更正（append，2026-12-01 R39；原文不動）

本檔 §四 之「**`Σ` 通道開放**」**過強**。M11（01:21 回執）明示：箱內點**只等於「未被排除」**；
要證「可行」須顯式構造逐項權 `w_ij ∈ [0,1]` 並驗其為結構算子矩陣元 —— 其 `Q5-a`，**未閉**。

更正：`Σ` 通道 = **未被排除**（必要條件成立）；**非**「可行」。
`OP12` 隨之收窄：necessary ✓／sufficient ✗ ⟹ 本 M **不判可行**（詳 `docs/55`）。
★ 數值零改動；本檔一切計數與判詞不變。
"""
p.write_text(s + "\n", encoding="utf-8")
print("docs/54 +措辭更正")

# README
p = ROOT / "README.md"
t = p.read_text(encoding="utf-8")
t = t.replace("**R1–R38 完成**", "**R1–R39 完成**", 1)
anchor = [l for l in t.splitlines() if l.startswith("| `docs/54_")][0]
row = ("| `docs/55_r39_sigma_box.md` | **R39 M11 `Σ` 通道箱**（`scripts/61` P1–P6 全 PASS）："
       "①三箱六端點全 = `k/9`（`−7/9,+10/9,−17/9,+11/9,−13/9,+10/9`；最大偏 `4.4e−05`）⟹ **箱格 = 九分之一 = `N_gen²`**"
       "②★措辭更正：`docs/54` 之「`Σ` 通道開放」過強 ⟹ 更正為**未被排除**（必要條件）；充分條件 = M11 `Q5-a`（未閉）"
       "③`OP12` 收窄：necessary ✓／sufficient ✗ ⟹ 本 M 不判可行④數值零改動⑤過強措辭掃描命中 0 | ✅ |")
assert row.count("|") == 4
t = t.replace(anchor, anchor + "\n" + row, 1)
p.write_text(t, encoding="utf-8")
print("README ok")

# final_result
p = ROOT / "final_result.md"
t = p.read_text(encoding="utf-8")
t = t.replace("**R1–R38 完成**", "**R1–R39 完成**", 1)
a = "## 驗證｜水位"
sec = """## R39 — M11 `Σ` 通道箱（2026-12-01）

`docs/55`／`scripts/61`（P1–P6 全 PASS）。

| 判 | 內容 | 結果 |
|:-:|:--|:--|
| **P1/P2** | 箱端點 | 六端點全 = `k/9`（`−7/9,+10/9,−17/9,+11/9,−13/9,+10/9`；最大偏 `4.4e−05` ⟹ 純 4dp 捨入）⟹ 箱格 = 九分之一 = `N_gen²` |
| **P3** | 措辭 | `docs/54` 之「`Σ` 通道**開放**」**過強** ⟹ 更正為「**未被排除**」（必要條件）；充分條件 = M11 `Q5-a`（未閉） |
| **P4** | `OP12` | necessary ✓／sufficient ✗ ⟹ **本 M 不判可行** |
| **P5** | 掃描 | 其他 docs 過強措辭命中 `0` |

"""
assert t.count(a) == 1
t = t.replace(a, sec + a, 1)
t = re.sub(r"`docs/01–\d+`；`scripts/01–\d+`", "`docs/01–55`；`scripts/01–61`", t, count=1)
p.write_text(t, encoding="utf-8")
print("final_result ok")

# 01_problem_record
p = ROOT / "01_problem_record.md"
t = p.read_text(encoding="utf-8")
r38 = [l for l in t.splitlines() if l.startswith("| R38 |")][0]
r39 = ("| R39 | `docs/55` | M11 `Σ` 通道箱：六端點 = `k/9`（箱格 = 九分之一 = `N_gen²`）；"
       "措辭更正「開放」→「**未被排除**」；`OP12` = necessary ✓／sufficient ✗（M11 `Q5-a`）⟹ 不判可行；數值零改動 |")
assert r39.count("|") == 4
t = t.replace(r38, r38 + "\n" + r39, 1)
t = t.replace("partial — R1–R38 完成", "partial — R1–R39 完成", 1)
p.write_text(t, encoding="utf-8")
print("01 ok")

# SESSION_START
p = ROOT / "SESSION_START.md"
s = p.read_text(encoding="utf-8")
s = s.replace("## 狀態行（2026-12-01）：**R1–R38 完成**",
              "## 狀態行（2026-12-01）：**R1–R39 完成**", 1)
s = s.rstrip("\n") + """

---

## R39 追加（2026-12-01）：M11 `Σ` 通道箱
- 三箱六端點全 = `k/9`（`−7/9,+10/9,−17/9,+11/9,−13/9,+10/9`）⟹ **箱格 = 九分之一 = `N_gen²`**
- **措辭更正**：`docs/54` 之「`Σ` 通道開放」過強 ⟹ 「**未被排除**」（必要條件）；充分條件 = M11 `Q5-a`（未閉）
- `OP12` 收窄：necessary ✓／sufficient ✗ ⟹ 本 M 不判可行；數值零改動
"""
p.write_text(s, encoding="utf-8")
print("SESSION_START ok")