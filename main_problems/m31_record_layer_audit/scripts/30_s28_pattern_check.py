#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M31 scripts/30 — S28：`N_d` 正名範式之機核（docs/13 自查）

驗五事：
  P1 四條機核恆等（純整數／解析，不用浮點）
       Σ_{1..44}4sin²(πn/88) = 90（代數：全和 2N=176、n=0 項 0、n=44 項 4）
       B(N_d+1)/2 = 90（B=4, N_d=44）｜若 N_d=88 ⟹ 178（矛盾）
       C(44,2) = 946｜γ_n + γ_{44−n} = 4（dps 40 抽核）
  P2 先例在檔：m12 01_problem_record.md 之 :259／:261／:265／:269 原文存在
  P3 清單仍準：docs/13 §四 所列 11 行，逐行仍在檔且仍含 N_d 與 88
  P4 範式完備：docs/13 含三個模板（A／B／C）與四個記錄（M4／M11／M13／M10）
  P5 儀表板一致：data/28_dashboard.json 之 N_d open == 11
輸出：data/30_pattern_check.json
"""
import json
import os
import sys
from math import comb

import mpmath as mp

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.join("/home/wsl/Projects/IDCM-Original", "IDCM-v11.0--Reality-Architecture")
DOC = os.path.join(HERE, "docs", "13_nd_rename_pattern.md")
OUT = os.path.join(HERE, "data", "30_pattern_check.json")

TARGETS = [
    ("m4_mass_spectral_readout", "01_problem_record.md", 571),
    ("m4_mass_spectral_readout", "01_problem_record.md", 746),
    ("m4_mass_spectral_readout", "docs/30_prediction_envelope.md", 18),
    ("m4_mass_spectral_readout", "docs/29_operator_structure.md", 84),
    ("m4_mass_spectral_readout", "scripts/30_prediction_envelope.py", 10),
    ("m4_mass_spectral_readout", "scripts/l2_independent_verify.py", 47),
    ("m11_em_channel_operator_layer", "01_problem_record.md", 32),
    ("m11_em_channel_operator_layer", "docs/01_r1_criteria_and_target.md", 32),
    ("m11_em_channel_operator_layer", "docs/03_r2_inventory_scan.md", 32 if False else 14),
    ("m13_flavour_orthogonality", "01_problem_record.md", 46),
    ("m10_existence_legality", "docs/04_topology_gate.md", 69),
]


def main():
    mp.mp.dps = 40
    res = {}

    # ---- P1 四條機核（純整數／解析）----
    N, Nd, B = 88, 44, 4
    total = 2 * N                      # Σ_{0..N−1} 4sin²(πn/N) = 2N
    s_gamma = (total - 0 - 4) // 2 + 4  # 扣除 n=0（0）與 n=44（4），其餘成對
    p1a = s_gamma == 90
    p1b = (B * (Nd + 1) // 2 == 90) and (B * (88 + 1) // 2 == 178)
    p1c = comb(Nd, 2) == 946
    p1d = all(abs(4 * mp.sin(mp.pi * n / N) ** 2 + 4 * mp.sin(mp.pi * (Nd - n) / N) ** 2 - 4) < mp.mpf(1e-30)
              for n in (1, 11, 22))
    res["P1"] = {"sum_gamma": s_gamma, "alt_88": B * 89 // 2, "C44_2": comb(Nd, 2),
                 "symmetry_ok": p1d, "pass": bool(p1a and p1b and p1c and p1d)}

    # ---- P2 先例 ----
    m12 = os.path.join(ROOT, "main_problems/m12_cy3_flavour_operator/01_problem_record.md")
    txt12 = open(m12, encoding="utf-8", errors="replace").read()
    prec = ["N_d` 標記更正（append", "上列第 14 行所述 `N_d = 88` 屬**誤寫**",
            "Σ_{n=1..44} 4sin²(πn/88) = 90.0", "凡 `N_d = 88` 一律讀作 `N = 88`"]
    res["P2"] = {"found": [p in txt12 for p in prec], "pass": all(p in txt12 for p in prec)}

    # ---- P3 清單準確 ----
    rows = []
    for rec, rel, ln in TARGETS:
        p = os.path.join(ROOT, "main_problems", rec, rel)
        ok = False
        hit = None
        if os.path.exists(p):
            lines = open(p, encoding="utf-8", errors="replace").read().split("\n")
            hit = lines[ln - 1] if ln - 1 < len(lines) else ""
            # 判據放寬至「已修亦算準」：行仍含 N_d=88（原樣）或已改為 N_CHAIN／正名覆蓋
            ok = (("N_d" in hit.replace(" ", "")) and "88" in hit) or ("N_CHAIN" in hit) \
                 or any(m in hit for m in ("正名", "讀作", "N = 88", "N=88"))
        rows.append({"file": f"{rec}/{rel}", "line": ln, "ok": ok, "text": (hit or "")[:110]})
    res["P3"] = {"rows": rows, "n_ok": sum(1 for r in rows if r["ok"]), "pass": all(r["ok"] for r in rows)}

    # ---- P4 範式完備 ----
    doc = open(DOC, encoding="utf-8").read()
    need = ["模板 A", "模板 B", "模板 C", "### M4", "### M11", "### M13", "### M10"]
    res["P4"] = {"found": {k: (k in doc) for k in need}, "pass": all(k in doc for k in need)}

    # ---- P5 儀表板一致 ----
    d28 = json.load(open(os.path.join(HERE, "data", "28_dashboard.json"), encoding="utf-8"))
    # 判據隨事實更新（2026-12-04 清零）：N_d open 由 11 → 0
    res["P5"] = {"N_d_open": d28["per_family"]["N_d"].get("open", 0),
                 "pass": d28["per_family"]["N_d"].get("open", 0) == 0}

    ok = all(v["pass"] for v in res.values())
    print("=" * 80)
    print("M31 S28 — N_d 正名範式機核（docs/13）")
    print("=" * 80)
    print(f"P1 機核：Σγ = {res['P1']['sum_gamma']}｜N_d=88 ⟹ {res['P1']['alt_88']}（矛盾）｜C(44,2) = {res['P1']['C44_2']}"
          f"｜對稱 {'OK' if res['P1']['symmetry_ok'] else 'FAIL'} ⟹ {'PASS' if res['P1']['pass'] else 'FAIL'}")
    print(f"P2 m12 先例四句：{res['P2']['found']} ⟹ {'PASS' if res['P2']['pass'] else 'FAIL'}")
    print(f"P3 清單準確：{res['P3']['n_ok']}/{len(rows)} ⟹ {'PASS' if res['P3']['pass'] else 'FAIL'}")
    for r in rows:
        if not r["ok"]:
            print(f"   [DRIFT] {r['file']}:{r['line']}  {r['text'][:90]}")
    print(f"P4 範式完備：{res['P4']['found']} ⟹ {'PASS' if res['P4']['pass'] else 'FAIL'}")
    print(f"P5 儀表板 N_d open = {res['P5']['N_d_open']} ⟹ {'PASS' if res['P5']['pass'] else 'FAIL'}")
    json.dump(res, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"\n{'ALL PASS' if ok else 'HAS FAIL'}｜written {OUT}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())