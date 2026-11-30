#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""一次性套用（R40）：docs/55 格名更正 ＋ 四件套升 R1–R40。"""
from __future__ import annotations
import pathlib as _pl
import re

ROOT = _pl.Path(__file__).resolve().parents[2]
assert ROOT.name == "m12_cy3_flavour_operator", ROOT

p = ROOT / "docs" / "55_r39_sigma_box.md"
s = p.read_text(encoding="utf-8").rstrip("\n")
s += """

---

## 七 格名更正（append，2026-12-01 R40；原文不動）

本檔之「三箱皆含其 `t` ⟹ 皆**未被排除**」係 **C3-條件**（M11 `docs/16` 之最寬格）。
逐格實況（`docs/56`）：

| 通道 | C1 | C2 | C3 |
|:--|:--|:--|:--|
| `Σ⁻−Σ⁰` | 未被排除 | 未被排除 | 未被排除 |
| `Σ⁰−Σ⁺` | **no-go** | 未被排除 | 未被排除 |
| `Σ⁻−Σ⁺` | **no-go** | **no-go**（`1.184196×k₀`） | 未被排除 |

⟹ 本檔之一切「未被排除」須讀作 `C3`；`OP12` 已改為**格條件式**（`docs/56 §四`）。本 M 不擇格。
"""
p.write_text(s + "\n", encoding="utf-8")
print("docs/55 +格名更正")

p = ROOT / "README.md"
t = p.read_text(encoding="utf-8")
t = t.replace("**R1–R39 完成**", "**R1–R40 完成**", 1)
anchor = [l for l in t.splitlines() if l.startswith("| `docs/55_")][0]
row = ("| `docs/56_r40_grid_condition.md` | **R40 `OP12` 格條件**（`scripts/62` P1–P6 全 PASS）："
       "①六格 no-go `5/3/2/7/7/6` ⟹ 可行 `3/5/6/1/1/2`，單調 `C1≥C2≥C3`、`C4=C5` 自洽"
       "②★`Σ` 逐格：`Σ⁻−Σ⁰` 三格皆未被排除；`Σ⁰−Σ⁺` 只 C1 no-go；`Σ⁻−Σ⁺` C1／C2 no-go（C2 需 `1.184196×k₀`），C3 起未被排除"
       "③門檻序 `1.030119 < 1.184196 < 1.6496` 成立④★措辭：`docs/55` 之「未被排除」= **C3-條件** ⟹ `OP12` 改**格條件式**，本 M **不擇格**"
       "⑤數值零改動 | ✅ |")
assert row.count("|") == 4
t = t.replace(anchor, anchor + "\n" + row, 1)
p.write_text(t, encoding="utf-8")
print("README ok")

p = ROOT / "final_result.md"
t = p.read_text(encoding="utf-8")
t = t.replace("**R1–R39 完成**", "**R1–R40 完成**", 1)
a = "## 驗證｜水位"
sec = """## R40 — `OP12` 格條件（2026-12-01）

`docs/56`／`scripts/62`（P1–P6 全 PASS）。

| 判 | 內容 | 結果 |
|:-:|:--|:--|
| **P1** | 六格計數 | no-go `5/3/2/7/7/6` ⟹ 可行 `3/5/6/1/1/2`；`C1≥C2≥C3`、`C4=C5` 自洽 |
| **P2** | `Σ` 逐格 | `Σ⁻−Σ⁰` 三格未被排除；`Σ⁰−Σ⁺` 只 C1 no-go；`Σ⁻−Σ⁺` C1／C2 no-go（C2 需 `1.184196×k₀`） |
| **P3** | 門檻序 | `1.030119 < 1.184196 < 1.6496` 嚴格成立 |
| **P4** | 判詞形式 | `OP12` → **格條件式**；本 M **不擇格**（格屬 M11 假設層） |
| **P5** | 數值 | 零改動 |

"""
assert t.count(a) == 1
t = t.replace(a, sec + a, 1)
t = re.sub(r"`docs/01–\d+`；`scripts/01–\d+`", "`docs/01–56`；`scripts/01–62`", t, count=1)
p.write_text(t, encoding="utf-8")
print("final_result ok")

p = ROOT / "01_problem_record.md"
t = p.read_text(encoding="utf-8")
r39 = [l for l in t.splitlines() if l.startswith("| R39 |")][0]
r40 = ("| R40 | `docs/56` | `OP12` 格條件：六格 no-go `5/3/2/7/7/6`；`Σ⁻−Σ⁺` 於 C1／C2 no-go（C2 `1.184196×k₀`）、C3 未被排除；"
       "`docs/55` 之「未被排除」= C3-條件；`OP12` 改格條件式、不擇格；數值零改動 |")
assert r40.count("|") == 4
t = t.replace(r39, r39 + "\n" + r40, 1)
t = t.replace("partial — R1–R39 完成", "partial — R1–R40 完成", 1)
p.write_text(t, encoding="utf-8")
print("01 ok")

p = ROOT / "SESSION_START.md"
s = p.read_text(encoding="utf-8")
s = s.replace("## 狀態行（2026-12-01）：**R1–R39 完成**",
              "## 狀態行（2026-12-01）：**R1–R40 完成**", 1)
s = s.rstrip("\n") + """

---

## R40 追加（2026-12-01）：`OP12` 格條件
- 六格 no-go `5/3/2/7/7/6` ⟹ 可行 `3/5/6/1/1/2`（`C1≥C2≥C3` 單調、`C4=C5`）
- `Σ` 逐格：`Σ⁻−Σ⁰` 三格未被排除；`Σ⁰−Σ⁺` 只 C1 no-go；`Σ⁻−Σ⁺` C1／C2 no-go（C2 需 `1.184196×k₀`），C3 起未被排除
- **措辭更正**：`docs/55` 之「未被排除」= **C3-條件** ⟹ `OP12` 改**格條件式**；本 M **不擇格**
- 門檻序 `1.030119 < 1.184196 < 1.6496`；數值零改動
"""
p.write_text(s, encoding="utf-8")
print("SESSION_START ok")