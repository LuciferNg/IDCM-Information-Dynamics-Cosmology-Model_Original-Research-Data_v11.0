#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""R47 記錄化：docs/61 append、01 加列、final_result 加節、四件套升 R1–R47。"""
from __future__ import annotations
import pathlib as _pl

ROOT = _pl.Path(__file__).resolve().parents[2]
assert ROOT.name == "m12_cy3_flavour_operator", ROOT

# docs/61 append
p = ROOT / "docs" / "61_r44_inbound_processing.md"
s = p.read_text(encoding="utf-8").rstrip("\n")
if "## ℤ₃ 三分載體（append，2026-12-04 R47" not in s:
    p.write_text(s + """

---

## ℤ₃ 三分載體（append，2026-12-04 R47；原文不動）

M27 `docs/11` 之 **T-A10**（其自證，本 M 獨立重算，`scripts/67` P1–P4b 全 PASS）：

| 判 | 內容 | 結果 |
|:-:|:--|:--|
| **P1** | 44-環：`44 mod 3 = 2`、`C(44,2) = 946 ≡ 1` | 兩者皆非 0 ⟹ **無 `ℤ₃` 等分** |
| **P2** | `ℤ/90` 之 3-撓元（非零） | 恰 `{30, 60}` |
| **P3** | `t = 30` 作用於價對 | 無固定點 ⟹ **自由** |
| **P4** | `C(90,2) = 4005 = 3 × 1335` | 三軌等分**存在** |
| **P4b** | 逐對枚舉 | **1335 軌、覆蓋 4005 對**（每軌 3 對，實測一致） |

⟹ **存在 ≠ 唯一**：`Z₃` 等分協變三分在 90-鏈上確實存在，但**無選出機制**（M27 報指派數達 634 位數字）。
登錄為 `OP9` **設計約束**（非判據）：若日後要落三階味標籤，**90-鏈為唯一同時具 `ℤ₃` 與等分可能之載體**；44-環兩項（`3 ∤ 44`、`3 ∤ 946`）皆封。
本 M **不因此改任何判詞**。
""", encoding="utf-8")
    print("docs/61 +R47")

# 01
p = ROOT / "01_problem_record.md"
t = p.read_text(encoding="utf-8")
if "| R47 |" not in t:
    r46 = [l for l in t.splitlines() if l.startswith("| R46 |")][0]
    r47 = ("| R47 | `docs/61` §ℤ₃ | M27 T-A10 獨立核：`3 ∤ 44`／`3 ∤ 946`（44-環封）；`ℤ/90` 3-撓元 `{30,60}` 自由作用；"
           "`C(90,2) = 4005 = 3×1335` 逐對枚舉 1335 軌；**存在 ≠ 唯一** ⟹ `OP9` 設計約束（90-鏈為唯一 `ℤ₃`×等分載體） |")
    assert r47.count("|") == 4
    t = t.replace(r46, r46 + "\n" + r47, 1)
t = t.replace("partial — R1–R46 完成", "partial — R1–R47 完成", 1)
p.write_text(t, encoding="utf-8")
print("01 +R47")

# final_result
p = ROOT / "final_result.md"
t = p.read_text(encoding="utf-8")
if "## R47 —" not in t:
    a = "## 驗證｜水位"
    sec = """## R47 — M27 T-A10：`ℤ₃` 三分載體之獨立核（2026-12-04）

`scripts/67`（P1–P4b 全 PASS）：`3 ∤ 44`、`3 ∤ C(44,2) = 946` ⟹ 44-環無 `ℤ₃` 等分；
`ℤ/90` 3-撓元 = `{30, 60}`，於 `C(90,2) = 4005` 個價對上**自由**，逐對枚舉得 **1335 軌**（覆蓋 4005 對）。

⟹ **存在 ≠ 唯一**：90-鏈為唯一同時具 `ℤ₃` 與等分可能之載體，但**無選出機制** ⟹ 登錄 `OP9` 設計約束，不改任何判詞。

"""
    assert t.count(a) == 1
    t = t.replace(a, sec + a, 1)
t = t.replace("R1–R46 完成", "R1–R47 完成")
p.write_text(t, encoding="utf-8")
print("final_result +R47")

for name in ("README.md", "SESSION_START.md"):
    p = ROOT / name
    s = p.read_text(encoding="utf-8").replace("R1–R46 完成", "R1–R47 完成")
    p.write_text(s, encoding="utf-8")
    print("%s -> R1–R47" % name)

p = ROOT / "SESSION_START.md"
s = p.read_text(encoding="utf-8").rstrip("\n")
if "## R47 追加" not in s:
    p.write_text(s + """

---

## R47 追加（2026-12-04）：M27 T-A10 獨立核
- `3 ∤ 44`、`3 ∤ 946` ⟹ 44-環無 `ℤ₃` 等分；`ℤ/90` 3-撓元 `{30,60}` 自由作用；`4005 = 3×1335`，逐對枚舉 **1335 軌**
- **存在 ≠ 唯一** ⟹ `OP9` 設計約束：90-鏈為唯一 `ℤ₃`×等分載體，選出機制仍缺；**不改任何判詞**
""", encoding="utf-8")
    print("SESSION_START +R47")