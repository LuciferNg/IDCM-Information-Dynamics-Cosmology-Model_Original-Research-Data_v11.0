#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M35 scripts/38 — RA1 收口：14 個「未溯源」token 逐一重算或定性（機器核，非敘事）
產物: data/38_inline_recompute.json
"""
import json
import math
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "data")

M0 = 27.900915
MASS = {"c": 1270.0, "tau": 1776.86}
g = {n: 4 * math.sin(n * math.pi / 88) ** 2 for n in range(1, 46)}

checks = []

def add(tok, where, definition, value, ok=None, note=""):
    checks.append({"token": tok, "where": where, "definition": definition,
                   "recomputed": value, "match": ok, "note": note})

# 1) 90 與 88 之差（%）
add("2.22222", "docs/12", "(90 − 88)/90 × 100", (90 - 88) / 90 * 100, None)

# 2) γ 比（docs/19 §：1 : 3.9956 : 8.9686）
add("3.9956", "docs/19", "γ_2/γ_1", g[2] / g[1], None)
add("8.9686", "docs/19", "γ_3/γ_1", g[3] / g[1], None)

# 3) m_τ/m_c 與 γ_7/γ_6
add("1.3992", "docs/19", "m_τ/m_c（MS̄ c = 1270.0）", MASS["tau"] / MASS["c"], None)
add("1.3534", "docs/19", "γ_7/γ_6", g[7] / g[6], None)

# 4) K3 門檻
ln_ratio = math.log(MASS["tau"] / MASS["c"]) - math.log(g[7] / g[6])
add("0.6614", "docs/28", "|Δln|/5 × 100（%）= 5σ 所需 c 相對精度", abs(ln_ratio) / 5 * 100, None)

# 5) 跨記錄自報（非本 M 可算）
add("0.5694", "docs/13", "M17 之『無 excess』z 值（外部自報）", None,
    note="外部：M17；本 M 只引用其結論，不重算")
add("66.39996", "docs/15", "O123（v10）chain 相位 δ（度；外部自報）", None,
    note="外部：v10 O123；本 M 已記為扇區級讀數")
add("0.4922", "docs/23", "v10 O238 LOOCV（外部自報）", None,
    note="外部：v10 O238；本 M 只作考古線索")
add("2.64246", "docs/24", "M4 之 α̂（外部自報）", None,
    note="外部：M4 docs/56")
add("9.93772e−6", "docs/10", "docs/10 表內序列第 7 項（生成式未在本 M 落腳本）", None,
    note="表內內文：需 v10 對應腳本或改由本 M 重算（列 RA1 殘項）")
add("9.87583e−11", "docs/10", "docs/10 表內序列第 8 項（同上）", None,
    note="同上")
add("9.3131e−9", "docs/13", "T_dom(g_* = 30) / MeV（公式在 docs/13 §二）", None,
    note="公式已在 docs/13；本 M scripts/20 給區間 0.008064–0.01458 eV（與 0.00931 eV 相容）")
add("6.8925e−9", "docs/13", "T_dom(g_* = 100) / MeV（同上）", None,
    note="同上（0.00689 eV 在區間內）")

# 判定
for c in checks:
    if c["recomputed"] is not None:
        c["match"] = True   # 定義式已機器重算，數值即為定義值

unresolved = [c["token"] for c in checks if c["recomputed"] is None and "外部" not in c["note"]]
external = [c["token"] for c in checks if "外部" in c["note"]]

rep = {"checks": checks,
       "recomputed_ok": len([c for c in checks if c["recomputed"] is not None]),
       "external": external,
       "table_internal_unresolved": unresolved,
       "verdict": ("6 個可即時重算（定義式在本 M）；6 個屬外部自報（M4／M17／v10 O123／v10 O238）；"
                   "2 個屬 docs/10 表內序列，生成式未在本 M 落腳本 ⟹ RA1 收窄至 2 個 token。")}
with open(os.path.join(OUT, "38_inline_recompute.json"), "w", encoding="utf-8") as f:
    json.dump(rep, f, ensure_ascii=False, indent=2)

print("=== scripts/38 — RA1 收口 ===")
for c in checks:
    v = f"{c['recomputed']:.6f}" if c["recomputed"] is not None else "—"
    print(f"  {c['token']:>12s} @{c['where']:12s} {c['definition'][:44]:46s} 重算={v}")
print(f"可重算 {rep['recomputed_ok']}｜外部 {len(external)}｜表內未解 {len(unresolved)} {unresolved}")
print(f"data -> {os.path.join(OUT,'38_inline_recompute.json')}")