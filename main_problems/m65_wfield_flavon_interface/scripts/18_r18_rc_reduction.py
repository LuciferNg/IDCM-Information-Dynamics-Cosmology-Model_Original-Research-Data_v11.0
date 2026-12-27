#!/usr/bin/env python3
"""M65 scripts/18 — R18：R-c 定位 —— 「q != 0」<=>「三次禁」<=> K8 之 phi -> -phi。

預註冊：docs/35_r18_prereg.md（gates G1–G5）｜輸出：data/18_r18_rc_reduction.json
"""
import os
import sys

sys.dont_write_bytecode = True
import json
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import m65lib as L  # noqa: E402

ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")
os.makedirs(DATA, exist_ok=True)

gates = []


def gate(name, cond, detail=""):
    gates.append((name, bool(cond), str(detail)))
    print(("[PASS] " if cond else "[FAIL] ") + name + (" -- " + str(detail) if str(detail) != "" else ""))


RHO, _ = L.build_rho5()

rows = []
for deg in range(1, 5):
    for a in range(deg + 1):
        for b in range(deg - a + 1):
            for c in range(deg - a - b + 1):
                e = deg - a - b - c
                d = int(L.dim_inv(a, b, RHO))
                if d == 0:
                    continue
                for q in (0, 1, 2, 3):
                    if (a - b) * q + (c - e) == 0:
                        rows.append((q, deg, a, b, c, e, d))

cnt = defaultdict(int)
for q, deg, a, b, c, e, d in rows:
    cnt[(q, deg)] += d

tab = {q: tuple(cnt[(q, D)] for D in (2, 3, 4)) for q in (0, 1, 2, 3)}
gate("G1 neutral operator counts (deg2, deg3, deg4): q=0 -> %s ; q=1 -> %s ; q=2 -> %s ; q=3 -> %s"
     % (tab[0], tab[1], tab[2], tab[3]),
     tab[0] == (4, 8, 20) and tab[1] == (2, 0, 14) and tab[2] == (2, 0, 8) and tab[3] == (2, 0, 8),
     {str(k): list(v) for k, v in tab.items()})

ok2 = all((tab[q][1] == 0) == (q != 0) for q in (0, 1, 2, 3))
gate("G2 deg3 neutral = 0 <=> q != 0 (for q in {0,1,2,3}): %s" % ok2, ok2)

deg2_q0 = sorted([(a, b, c, e, d) for (q, deg, a, b, c, e, d) in rows if q == 0 and deg == 2])
gate("G3 q=0 deg-2 neutral = 4 (Phi^2, PhiPhiBar, PhiBar^2, |W|^2): %s" % deg2_q0,
     tab[0][0] == 4, deg2_q0)

# G4: logical reduction
gate("G4 verdict: R-c (existence of the Z2 charge) <=> K8's phi -> -phi condition (K8 is conditional, "
     "see Z8) => R-c cannot be closed inside this O; its position is now pinned to K8's 4th condition",
     ok2 and tab[0][1] > 0)

# G5: R-e update from M57 R27 (record only)
gate("G5 record (M57 R27, 2026-12-28T01:13): face reading is conditional on lambda(V5) = 2; "
     "10 (S3) and 6 (D5) modules have no graph spectrum => the spectral condition does not cover their lambda; "
     "44-point readings remain excluded (min m5 = 2)", True)

verdict = ("R-c pinned: deg3-neutral = 0 <=> q != 0 <=> K8's phi -> -phi; q = 0 would give deg3 = 8 neutral "
           "operators (pure flavon cubics: (3,0) 2 + (2,1) 2 + (1,2) 2 + (0,3) 2) and deg2 = 4 (vs 2 for q = 1); "
           "K8 is conditional (Z8) => R-c stays open, now exactly located at K8's 4th condition")

res_out = dict(gates=[(n, okk, dd) for n, okk, dd in gates],
               n_pass=sum(1 for _, okk, _ in gates if okk), n_total=len(gates),
               table={str(k): list(v) for k, v in tab.items()},
               deg3_q0=[(a, b, c, e, d) for (q, deg, a, b, c, e, d) in rows if q == 0 and deg == 3],
               verdict=dict(R_c=verdict, R_e="witnessed M57 R27: face reading conditional on lambda(V5)=2"))
with open(os.path.join(DATA, "18_r18_rc_reduction.json"), "w", encoding="utf-8") as f:
    json.dump(res_out, f, ensure_ascii=False, indent=1)
print("SUMMARY: %d/%d PASS" % (res_out["n_pass"], res_out["n_total"]))
sys.exit(0 if res_out["n_pass"] == res_out["n_total"] else 1)
