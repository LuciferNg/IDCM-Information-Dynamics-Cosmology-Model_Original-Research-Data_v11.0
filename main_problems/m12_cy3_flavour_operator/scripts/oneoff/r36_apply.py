#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""一次性套用（R36）：四件套同步（只改本記錄目錄）。"""
from __future__ import annotations
import pathlib as _pl
import re

ROOT = _pl.Path(__file__).resolve().parents[2]
assert ROOT.name == "m12_cy3_flavour_operator", ROOT

# README
p = ROOT / "README.md"
t = p.read_text(encoding="utf-8")
t = re.sub(r"(## 狀態: 🟡 partial — \*\*R1–R)\d+", r"\g<1>36", t, count=1)
anchor = [l for l in t.splitlines() if l.startswith("| `docs/51_")][0]
row = ("| `docs/52_r36_sigma_o_receipt.md` | **R36 M11 回執核實**（`scripts/58` P1–P6 全 PASS）："
       "①正典 `σ_O(Ξ) = 0.103777740` 三路一致（公式／本記錄 L2 C7／M11）②反解 `dO/dΔm = 0.390617`（其報 `0.3906`，差 `0.004%`）"
       "③★ CONV 待澄清：其「`σ_E = 0.2318` ⟹ `0.1363`」與本記錄重算 `0.137725` 差 `1.05%`"
       "④`a₀`／`k₀` v2 切換對本記錄**零重算**（依賴命中 0，僅 2 處獨立性聲明）⑤`σ_X` 地板四值收取 | ✅ |")
assert row.count("|") == 4, row.count("|")
t = t.replace(anchor, anchor + "\n" + row, 1)
p.write_text(t, encoding="utf-8")
print("README ok")

# final_result
p = ROOT / "final_result.md"
t = p.read_text(encoding="utf-8")
t = re.sub(r"(\*\*R1–R)\d+( 完成\*\*)", r"\g<1>36\g<2>", t, count=1)
a = "## 驗證｜水位"
sec = """## R36 — M11 回執核實（2026-11-30）

`docs/52`／`scripts/58`（P1–P6 全 PASS）。

| 判 | 內容 | 結果 |
|:-:|:--|:--|
| **P1** | 正典 `σ_O(Ξ)` | `√(0.066406² + 0.079750²) = 0.103777740`；本記錄 L2 C7 `0.1037768`；M11 報 `0.103777` ⟹ 三路一致 |
| **P2** | `dO/dΔm` | 由 `0.132744` 反解 `cX = 2.560055` ⟹ `0.390617`（其報 `0.3906`，差 `0.004%`） |
| **P3** | `σ_E = 0.2318` 之傳播 | 本記錄 `0.137725` vs 其報 `0.1363` ⟹ **CONV 待澄清**（差 `1.05%`） |
| **P4** | `a₀`／`k₀` v2 依賴 | 依賴命中 **0**（僅 2 處獨立性聲明）⟹ **零重算** |
| **P5/P6** | 受影響集合／`σ_X` 地板 | 空集；`σ_X` 地板 `0.0414／0.0889／0.0701／0.0798` 收取；`R27` 精度閘用 PDG 質量誤差 ⟹ 不受影響 |

"""
assert t.count(a) == 1
t = t.replace(a, sec + a, 1)
t = re.sub(r"`docs/01–\d+`；`scripts/01–\d+`", "`docs/01–52`；`scripts/01–58`", t, count=1)
p.write_text(t, encoding="utf-8")
print("final_result ok")

# 01_problem_record
p = ROOT / "01_problem_record.md"
t = p.read_text(encoding="utf-8")
r35 = [l for l in t.splitlines() if l.startswith("| R35 |")][0]
r36 = ("| R36 | `docs/52` | M11 回執核實：`σ_O(Ξ) = 0.103777740` 三路一致；`dO/dΔm = 0.390617`；"
       "CONV 待澄清（其 `0.1363` vs 本記 `0.137725`）；`a₀`／`k₀` v2 零重算；`σ_X` 地板收取 |")
assert r36.count("|") == 4
t = t.replace(r35, r35 + "\n" + r36, 1)
t = re.sub(r"(🟡 \*\*狀態：partial — R1–R)\d+", r"\g<1>36", t, count=1)
p.write_text(t, encoding="utf-8")
print("01 ok")

# SESSION_START
p = ROOT / "SESSION_START.md"
s = p.read_text(encoding="utf-8")
s = re.sub(r"(## 狀態行（[^）]*）：\*\*R1–R)\d+", r"\g<1>36", s, count=1)
if "R36" not in s:
    s = s.rstrip("\n") + """

---

## R36 追加（2026-11-30）：M11 回執
- 正典 `σ_O(Ξ) = 0.103777740`（三路一致：公式／L2 C7／M11）；`dO/dΔm = 0.390617`（其報 `0.3906`）
- **CONV 待澄清**：其「`σ_E = 0.2318` ⟹ `0.1363`」vs 本記錄 `0.137725`（差 `1.05%`）
- `a₀`／`k₀` v2 切換：本記錄**零重算**（依賴命中 0）
- `σ_X` 地板：`n−p 0.0414`／`K 0.0889`／`Σ 0.0701`／`Ξ 0.0798`（`R27` 精度閘不受影響）
"""
    p.write_text(s, encoding="utf-8")
print("SESSION_START ok")