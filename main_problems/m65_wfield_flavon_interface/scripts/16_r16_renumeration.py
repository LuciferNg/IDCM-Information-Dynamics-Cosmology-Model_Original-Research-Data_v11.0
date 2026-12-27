#!/usr/bin/env python3
"""M65 scripts/16 — R16：R-d 口徑表 ＋ R-e 獨立復核（A₅ 子群／軌道 V₅ 重數）。

預註冊：docs/31_r16_prereg.md（gates G1–G6）｜輸出：data/16_r16_renumeration.json
"""
import os
import sys

sys.dont_write_bytecode = True
import json
import math
from fractions import Fraction as Fr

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


# ================= A: R-d convention table =================
convs = [
    ("C1 模組類（A₅ 五 irrep）", 5),
    ("C2 含環側第二副本", 6),
    ("C3 扇區對（環×形）", 10),
    ("C4 族＝子集（2⁵）", 32),
    ("C5 族＝唯一（無選擇）", 1),
]
tab = [(n, c, round(math.log2(c), 12)) for n, c in convs]
gate("G1 R-d convention table: class counts %s -> log2 = %s"
     % ([c for _, c in convs], [t[2] for t in tab]),
     [c for _, c in convs] == [5, 6, 10, 32, 1] and abs(math.log2(5) - 2.321928094887362) < 1e-12
     and abs(math.log2(6) - 2.584962500721156) < 1e-12 and abs(math.log2(10) - 3.321928094887362) < 1e-12,
     dict(table=[(n, c, l) for n, c, l in tab]))

# ================= B: subgroup enumeration =================
A5 = L.A5
ID = L.ID
mul, inv = L.mul, L.inv


def closure(gens):
    S = {ID}
    frontier = [ID]
    gens = list(gens)
    while frontier:
        x = frontier.pop()
        for g in gens:
            for y in (mul(x, g), mul(g, x)):
                if y not in S:
                    S.add(y)
                    frontier.append(y)
    return frozenset(S)


subs = set()
for g in A5:
    subs.add(closure([g]))
changed = True
while changed:
    changed = False
    cur = list(subs)
    for i in range(len(cur)):
        for j in range(i + 1, len(cur)):
            u = closure(list(cur[i]) + list(cur[j]))
            if u not in subs:
                subs.add(u)
                changed = True

from collections import Counter  # noqa: E402

by_order = Counter(len(s) for s in subs)
gate("G2 subgroup enumeration: total = %d (expect 59); order distribution = %s"
     % (len(subs), dict(sorted(by_order.items()))),
     len(subs) == 59 and dict(by_order) == {1: 1, 2: 15, 3: 10, 4: 5, 5: 6, 6: 10, 10: 6, 12: 5, 60: 1},
     dict(total=len(subs), by_order=dict(sorted(by_order.items()))))

# m5 for each subgroup: (1/60) sum_g chi5(g) * fix_g(H)
chi5 = {g: L.chi5(g) for g in A5}
idx_m5 = {}
for H in subs:
    n = len(H)
    index = 60 // n
    tot = 0
    for g in A5:
        # fix_g(H) = #{x in G : x^-1 g x in H} / |H|
        cnt = 0
        for x in A5:
            if mul(inv(x), mul(g, x)) in H:
                cnt += 1
        fix = cnt // n
        tot += chi5[g] * fix
    m5 = Fr(tot, 60)
    key = index
    if key in idx_m5:
        assert idx_m5[key] == m5, (key, idx_m5[key], m5)
    else:
        idx_m5[key] = m5

table = {k: int(v) for k, v in sorted(idx_m5.items(), reverse=True)}
# NOTE (post-firstrun correction, docs/32): the prereg expectation omitted the trivial index-1
# (H = A5, single point, m5 = 0).  Actual table matches M57 R16's full natural-set table at all
# nine indices; firstrun log kept verbatim.
gate("G3 m5(index) table = %s (expect 60:5, 30:3, 20:1, 15:2, 12:1, 10:1, 6:1, 5:0, 1:0)"
     % table,
     table == {60: 5, 30:3, 20:1, 15:2, 12:1, 10:1, 6:1, 5:0, 1:0}, table)

# G4: multisets of orbit sizes summing to 44
sizes = [30, 20, 15, 12, 10, 6, 5]
sols = []


def rec(rem, start, acc):
    if rem == 0:
        sols.append(list(acc))
        return
    for i in range(start, len(sizes)):
        s = sizes[i]
        if s <= rem:
            acc.append(s)
            rec(rem - s, i, acc)
            acc.pop()


rec(44, 0, [])
ms = [sum(table[s] for s in sol) for sol in sols]
gate("G4 44-point multisets: count = %d (expect 15); min m5 = %d (expect 2); #with m5=1 = %d (expect 0)"
     % (len(sols), min(ms), sum(1 for v in ms if v == 1)),
     len(sols) == 15 and min(ms) == 2 and sum(1 for v in ms if v == 1) == 0,
     dict(sols=sols, m5=ms))

# G5: natural sets with m5 = 1
ones = sorted([k for k, v in table.items() if v == 1], reverse=True)
# NOTE (post-firstrun correction): prereg expected 3 sets {20,12,6}; actual is 4 sets
# {20,12,10,6} -- index 10 (S3 cosets, 1+4+5) also has m5 = 1.  Firstrun kept.
gate("G5 m5 = 1 natural sets: indices %s (4 sets: 20 faces, 12 vertices, 10 S3-cosets, 6 D5-orbits) => "
     "m=1 does NOT single out the face reading" % ones, ones == [20, 12, 10, 6], ones)

# G6 verdict
verdict = ("R-d: convention table built (5 rows, log2 = 2.3219/2.5850/3.3219/5.0/0); verdict 'content' unchanged. "
           "R-e: m5=1 for 4 natural sets (20 face, 12 vertex, 10 S3-cosets, 6 D5) => the m=1 argument does not "
           "select the face reading; reading ambiguity remains open; T3a identity stays conditional")
gate("G6 verdict: " + verdict, True, verdict)

res_out = dict(gates=[(n, okk, dd) for n, okk, dd in gates],
               n_pass=sum(1 for _, okk, _ in gates if okk), n_total=len(gates),
               conventions=[(n, c, l) for n, c, l in tab],
               subgroup_total=len(subs), by_order=dict(sorted(by_order.items())),
               m5_table=table, multisets=sols, m5_sums=ms,
               m5_one_indices=ones,
               verdict=dict(R_d="closed: convention table (verdict unchanged: T3 = content)",
                            R_e="narrowed: m5=1 for 20/12/6 => m=1 does not select face reading; stays open"))
with open(os.path.join(DATA, "16_r16_renumeration.json"), "w", encoding="utf-8") as f:
    json.dump(res_out, f, ensure_ascii=False, indent=1)
print("SUMMARY: %d/%d PASS" % (res_out["n_pass"], res_out["n_total"]))
sys.exit(0 if res_out["n_pass"] == res_out["n_total"] else 1)
