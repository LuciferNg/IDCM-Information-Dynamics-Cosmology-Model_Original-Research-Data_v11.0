#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""R45/R46 記錄化：01 加兩列、四件套升 R1–R46、SESSION_START 追加。"""
from __future__ import annotations
import pathlib as _pl

ROOT = _pl.Path(__file__).resolve().parents[2]
assert ROOT.name == "m12_cy3_flavour_operator", ROOT

# 01_problem_record
p = ROOT / "01_problem_record.md"
t = p.read_text(encoding="utf-8")
if "| R45 |" not in t:
    r44 = [l for l in t.splitlines() if l.startswith("| R44 |")][0]
    r45 = ("| R45 | `register` | 回執派發：14 來源（M13·M21·M19·M20·M23·M27·M11·M1·M7·M3·M26·M31·M15·M17）"
           "各一條 `handed_off`；待承接 31 → 0 |")
    r46 = ("| R46 | `docs/61` §七′ | M31 回執之三支 scripts 檔頭補鏈名（44 除數88／46 與 57 除數90）；"
           "兩判據並列（21 份 vs 3 份）＋ 57 掃描排除 docs/61 ＋ 48 加 register `CUTOFF`（保兩跑 byte-identical） |")
    assert r45.count("|") == 4 and r46.count("|") == 4
    t = t.replace(r44, r44 + "\n" + r45 + "\n" + r46, 1)
t = t.replace("partial — R1–R44 完成", "partial — R1–R46 完成", 1)
p.write_text(t, encoding="utf-8")
print("01 ok")

for name in ("README.md", "final_result.md", "SESSION_START.md"):
    p = ROOT / name
    s = p.read_text(encoding="utf-8")
    s = s.replace("R1–R44 完成", "R1–R46 完成")
    p.write_text(s, encoding="utf-8")
    print("%s -> R1–R46" % name)

p = ROOT / "SESSION_START.md"
s = p.read_text(encoding="utf-8").rstrip("\n")
if "## R45／R46 追加" not in s:
    p.write_text(s + """

---

## R45／R46 追加（2026-12-05）

- **R45**：14 來源回執全數派出（`handed_off`×14），`register` 待承接 **31 → 0**
- **R46**：M31 回執所指 3 支 scripts 檔頭補鏈名（`44` 除數 88／`46`·`57` 除數 90）；
  `docs/61 §七′` 並列兩判據（本 M 21 份 vs M31 3 份，`21 ⊃ 3`）；
  `57` 掃描排除 `docs/61`（陳述判準之報告）；`48` 加 register `CUTOFF`（審計窗口 = 本記錄最新事件 ⟹ 兩跑 byte-identical）
""", encoding="utf-8")
    print("SESSION_START +R45/R46")