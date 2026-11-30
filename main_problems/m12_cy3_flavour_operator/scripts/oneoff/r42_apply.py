#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""一次性套用（R42）：docs/55／56 共享約束句 ＋ 四件套升 R1–R42。"""
from __future__ import annotations
import pathlib as _pl
import re

ROOT = _pl.Path(__file__).resolve().parents[2]
assert ROOT.name == "m12_cy3_flavour_operator", ROOT

NOTE = """

---

## 共享約束補充（append，2026-12-01 R42；原文不動）

`Σ` 三通道之可行性受**共享約束**；逐通道「未被排除」**不等於聯合可行**（見 M11 `docs/18`）。

- 三通道僅**兩條獨立**（`E` 相加精確：`2.2470 + 0.7120 = 2.9590`）
- 零權引理：`4/9 + 2·(2/3)·(−1/3) = 0` ⟹ `(u,u,X)` 型貢獻恆 0 ⟹ 均勻重疊下 `c(Σ⁺) = S ∈ [0,1]` 只可非負
- **均勻重疊下三通道聯合不可行**（交集空）；唯一逃逸 = 逐對權 ＋ 自項自由 ⟺ `2·w(u,u) < w(u,s₁) + w(u,s₂)`
- 核心 no-go（`K±K₀`、`Ξ−Ξ₀`）不受影響
"""

for name in ("55_r39_sigma_box.md", "56_r40_grid_condition.md"):
    p = ROOT / "docs" / name
    s = p.read_text(encoding="utf-8").rstrip("\n")
    if "共享約束補充（append，2026-12-01 R42" in s:
        print("skip", name)
        continue
    p.write_text(s + NOTE + "\n", encoding="utf-8")
    print("docs/%s +共享約束" % name)

# README
p = ROOT / "README.md"
t = p.read_text(encoding="utf-8")
t = t.replace("**R1–R41 完成**", "**R1–R42 完成**", 1)
anchor = [l for l in t.splitlines() if l.startswith("| `docs/57_")][0]
row = ("| `docs/58_r42_shared_constraint.md` | **R42 M11 `Q5-d` 共享約束**（`scripts/64` P1–P6 全 PASS）："
       "①★三通道僅兩條獨立（`2.2470 + 0.7120 = 2.9590` 精確）②零權引理 `4/9 + 2·(2/3)·(−1/3) = 0` ⟹ `(u,u,X)` 貢獻恆 0"
       "③★**均勻重疊下 Σ 三通道聯合不可行**（交集空）；唯一逃逸 = 逐對權＋自項自由 ⟺ `2·w(u,u) < w(u,s₁)+w(u,s₂)`"
       "④`OP12` 由兩層擴為**三層**（硬界／格／共享）⑤`K±K₀`、`Ξ−Ξ₀` 硬 no-go 不變⑥數值零改動 | ✅ |")
assert row.count("|") == 4
t = t.replace(anchor, anchor + "\n" + row, 1)
p.write_text(t, encoding="utf-8")
print("README ok")

# final_result
p = ROOT / "final_result.md"
t = p.read_text(encoding="utf-8")
t = t.replace("**R1–R41 完成**", "**R1–R42 完成**", 1)
a = "## 驗證｜水位"
sec = """## R42 — M11 `Q5-d` 共享約束（2026-12-01）

`docs/58`／`scripts/64`（P1–P6 全 PASS）。

| 判 | 內容 | 結果 |
|:-:|:--|:--|
| **P1** | 獨立條數 | `E(Σ⁻−Σ⁰) + E(Σ⁰−Σ⁺) = 2.2470 + 0.7120 = 2.9590` 精確 ⟹ 三通道僅**兩條**獨立 |
| **P2** | 零權引理 | `4/9 + 2·(2/3)·(−1/3) = 0`（`Fraction` 精確）⟹ `(u,u,X)` 貢獻恆 0 ⟹ 均勻重疊下 `c(Σ⁺) = S ∈ [0,1]` |
| **P3** | 逃逸條件 | `2·w(u,u) < w(u,s₁) + w(u,s₂)`（唯一逃逸，逐對權＋自項自由） |
| **P4** | `OP12` | 由兩層擴為**三層**：硬界（無條件）／格／**共享**；均勻重疊下**聯合不可行** |
| **P6** | 核心 no-go | `K±K₀`（`8/9`）、`Ξ−Ξ₀`（`10/9`）不變 |

"""
assert t.count(a) == 1
t = t.replace(a, sec + a, 1)
t = re.sub(r"`docs/01–\d+`；`scripts/01–\d+`", "`docs/01–58`；`scripts/01–64`", t, count=1)
p.write_text(t, encoding="utf-8")
print("final_result ok")

# 01_problem_record
p = ROOT / "01_problem_record.md"
t = p.read_text(encoding="utf-8")
r41 = [l for l in t.splitlines() if l.startswith("| R41 |")][0]
r42 = ("| R42 | `docs/58` | M11 `Q5-d` 共享約束：三通道僅兩條獨立（`2.9590` 精確）；零權引理 `(u,u,X)` 貢獻恆 0；"
       "均勻重疊下 Σ **聯合不可行**；逃逸 `2·w(u,u) < w(u,s₁)+w(u,s₂)`；`OP12` 三層判詞；數值零改動 |")
assert r42.count("|") == 4
t = t.replace(r41, r41 + "\n" + r42, 1)
t = t.replace("partial — R1–R41 完成", "partial — R1–R42 完成", 1)
p.write_text(t, encoding="utf-8")
print("01 ok")

# SESSION_START
p = ROOT / "SESSION_START.md"
s = p.read_text(encoding="utf-8")
s = s.replace("## 狀態行（2026-12-01）：**R1–R41 完成**",
              "## 狀態行（2026-12-01）：**R1–R42 完成**", 1)
s = s.rstrip("\n") + """

---

## R42 追加（2026-12-01）：M11 `Q5-d` 共享約束
- 三通道僅**兩條**獨立（`2.2470 + 0.7120 = 2.9590` 精確）
- 零權引理：`4/9 + 2·(2/3)·(−1/3) = 0` ⟹ `(u,u,X)` 型貢獻恆 0 ⟹ 均勻重疊下 `c(Σ⁺) = S ∈ [0,1]`
- ★**均勻重疊下 `Σ` 三通道聯合不可行**（交集空）；唯一逃逸 = 逐對權＋自項自由 ⟺ `2·w(u,u) < w(u,s₁)+w(u,s₂)`
- `OP12` 判詞由兩層擴為**三層**（硬界／格／共享）；`K±K₀`、`Ξ−Ξ₀` 硬 no-go 不變
"""
p.write_text(s, encoding="utf-8")
print("SESSION_START ok")