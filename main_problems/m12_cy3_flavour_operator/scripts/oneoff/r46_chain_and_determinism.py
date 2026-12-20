#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""R46 一次性套用：①3 支腳本檔頭補鏈名（M31 請求）②docs/61 補判據並列說明
③57 掃描排除 docs/61（陳述判準之報告）④48 加 register cutoff（可重現性）。"""
from __future__ import annotations
import pathlib as _pl

ROOT = _pl.Path(__file__).resolve().parents[2]
assert ROOT.name == "m12_cy3_flavour_operator", ROOT

CHAIN = {
    "44_r22_omega_ledger.py": "除數 88／環鏈正典（`Σγ = 90`；本檔全部 γ 皆此鏈）",
    "46_r25_half_integer_parity.py": "除數 90／Dirichlet（`Σγ = 88`；本檔 γ_n = 4sin²(nπ/90)，對偶 n ↔ 45−n）",
    "57_r35_upstream_reconciliation.py": "除數 90／Dirichlet（`Σγ = 88`；本檔 γ_n = 2 − 2cos(2πn/90)；另 φ(88)/2 屬 Q(ζ₈₈) 域次數，非本鏈 γ）",
}

for name, desc in CHAIN.items():
    p = ROOT / "scripts" / name
    lines = p.read_text(encoding="utf-8").splitlines(keepends=True)
    if any("鏈名標註（R46" in l for l in lines[:6]):
        print("skip", name)
        continue
    ins = 1
    if len(lines) > 1 and lines[1].startswith("# -*- coding"):
        ins = 2
    lines.insert(ins, "# 鏈名標註（R46，2026-12-05，回應 M31）：%s\n" % desc)
    p.write_text("".join(lines), encoding="utf-8")
    print("scripts/%s +檔頭鏈名" % name)

# ── docs/61：判據並列說明 ────────────────────────────────────────────────
p = ROOT / "docs" / "61_r44_inbound_processing.md"
s = p.read_text(encoding="utf-8").rstrip("\n")
if "兩判據並列說明（append，2026-12-05 R46" not in s:
    p.write_text(s + """

---

## 兩判據並列說明（append，2026-12-05 R46；原文不動）

M31 回執指出「3 份」與「21 份」皆真、指不同集合，並要求標明判據。並列如下：

| 判據 | 定義 | 結果 | 風險類型 |
|:--|:--|:-:|:--|
| **M31** | 「`d90`-only（只用除數 90）**且**檔內無鏈名」，範圍 = **scripts** | **3 支** | **混鏈**（同一檔內兩種除數並存而無標示） |
| **本 M（R44 P8）** | 「檔內**完全無**鏈名 token」，範圍 = **docs** | **21 份**（⊃ 3） | **不可溯**（讀者無法知該 γ 屬何鏈） |

兩者**非矛盾**：`21 ⊃ 3` 只在「檔內無鏈名」這一層相交；M31 之 3 支全屬 scripts，本 M 之 21 份全屬 docs。

**R46 處置**：M31 所指 3 支 scripts 已於檔頭補一行鏈名（不改判據）：

| 檔案 | 鏈名 |
|:--|:--|
| `scripts/44_r22_omega_ledger.py` | 除數 88／環鏈正典（`Σγ = 90`） |
| `scripts/46_r25_half_integer_parity.py` | 除數 90／Dirichlet（`γ_n = 4sin²(nπ/90)`，對偶 `n ↔ 45−n`） |
| `scripts/57_r35_upstream_reconciliation.py` | 除數 90／Dirichlet（`γ_n = 2 − 2cos(2πn/90)`） |

docs 側 21 份維持檔尾 append 標註（依 append-only 紀律，不改原文行內文字）。
""", encoding="utf-8")
    print("docs/61 +判據並列")

# ── 57：掃描排除 docs/61 ─────────────────────────────────────────────────
p = ROOT / "scripts" / "57_r35_upstream_reconciliation.py"
s = p.read_text(encoding="utf-8")
old = '_SELF_DOC = "51_r35_upstream_reconciliation.md"'
new = ('_SELF_DOC = ("51_r35_upstream_reconciliation.md",\n'
       '              "61_r44_inbound_processing.md")   # R46：兩者皆陳述本判準（含「不得讀作 sector」），掃描須排除')
if old in s:
    s = s.replace(old, new, 1)
    s = s.replace('if d.name != _SELF_DOC]', 'if d.name not in _SELF_DOC]', 1)
    s = s.replace('% (len(docs), _SELF_DOC))', '% (len(docs), _SELF_DOC))', 1)
    p.write_text(s, encoding="utf-8")
    print("57 掃描排除 docs/61")
else:
    print("57 已改，skip")

# ── 48：cutoff（可重現性）───────────────────────────────────────────────
p = ROOT / "scripts" / "48_propagation_audit.py"
s = p.read_text(encoding="utf-8")
if "CUTOFF" not in s:
    old2 = '''_last_receipt = max((x.get("ts", "") for x in ev'''
    new2 = '''# R46：可重現性 —— register 係共享活台帳，跑期間必有新事件抵達。
# 審計窗口 = 本記錄（M12）最後一筆事件之時戳；其後抵達者屬「跑後新到」，
# 一律不列入輸出（連計數亦不印），由下一輪收據循環處理 ⟹ 兩跑輸出必然 byte-identical。
CUTOFF = max((x.get("ts", "") for x in ev if x.get("pid") == "M12"), default="")
print("    審計窗口 cutoff（本記錄最新事件）= %s" % (CUTOFF or "(無)"))
_last_receipt = max((x.get("ts", "") for x in ev'''
    assert s.count(old2) == 1
    s = s.replace(old2, new2, 1)
    p.write_text(s, encoding="utf-8")
    print("48 +CUTOFF")
else:
    print("48 已有 CUTOFF，skip")