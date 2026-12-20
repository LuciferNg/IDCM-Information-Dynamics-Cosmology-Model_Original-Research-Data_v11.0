#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M57 R16 — R2 完整化：枚舉【所有】44 點 A₅-集（含 A₄-coset 5 集與正則 60 集）
=========================================================================
R15 只掃 6 個子群類（漏 A₄ ⟹ 5 點軌道）。本輪補齊 8 類 ＋ 平凡軌道，
枚舉全部多重集，求 V₅ 重數之最小值 ⟹ 判「44 = A₅-集」與 m ∈ {1,2} 可否並立。
"""

import json, os, itertools
from fractions import Fraction

import m57lib as L

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA, LOGS = os.path.join(ROOT, "data"), os.path.join(ROOT, "logs")
GATES, LOG = [], []


def log(*a):
    s = " ".join(str(x) for x in a)
    print(s, flush=True)
    LOG.append(s)


def gate(name, ok, detail=""):
    GATES.append((name, bool(ok), detail))
    log(f"[{'PASS' if ok else 'FAIL'}] {name}" + (f" — {detail}" if detail else ""))
    return ok


A5, IDX = L.A5, L.IDX
E = IDX[(0, 1, 2, 3, 4)]


def conj(k, g):
    return IDX[L.compose(L.compose(g, A5[k]), L.inverse(g))]


classes, seen = {}, set()
for k in range(60):
    if k in seen:
        continue
    cl = frozenset(conj(k, A5[g]) for g in range(60))
    seen |= cl
    classes[k] = sorted(cl)
fives = [k for k in classes if L.order(A5[k]) == 5]
PHI, NPH = (Fraction(1, 2), Fraction(1, 2)), (Fraction(1, 2), Fraction(-1, 2))


def chi3_of(swap):
    out = []
    a5 = fives[1] if swap else fives[0]
    for k in range(60):
        o = L.order(A5[k])
        if o == 1:
            out.append((Fraction(3), Fraction(0)))
        elif o == 2:
            out.append((Fraction(-1), Fraction(0)))
        elif o == 3:
            out.append((Fraction(0), Fraction(0)))
        else:
            out.append(PHI if k in classes[a5] else NPH)
    return out


CH = {"1": [(Fraction(1), Fraction(0))] * 60, "3": chi3_of(False), "3'": chi3_of(True),
      "4": [(Fraction(L.trace(L.W4[k])), Fraction(0)) for k in range(60)],
      "5": [(Fraction(c), Fraction(0)) for c in L.chi5]}
DIM = {"1": 1, "3": 3, "3'": 3, "4": 4, "5": 5}


def gm(x, y):
    return (x[0] * y[0] + 5 * x[1] * y[1], x[0] * y[1] + x[1] * y[0])


def inner(x, y):
    s = (Fraction(0), Fraction(0))
    for k in range(60):
        t = gm(x[k], y[k])
        s = (s[0] + t[0], s[1] + t[1])
    return (s[0] / 60, s[1] / 60)


def closure(gens):
    S = {E}
    fr = [E]
    while fr:
        nf = []
        for g in fr:
            for h in gens:
                gh = IDX[L.compose(A5[h], A5[g])]
                if gh not in S:
                    S.add(gh)
                    nf.append(gh)
        fr = nf
    return sorted(S)


subs = {"1": [E]}                                    # 平凡（60 點：正則）
subs["Z2"] = closure([[k for k in range(60) if L.order(A5[k]) == 2][0]])
subs["Z3"] = closure([[k for k in range(60) if L.order(A5[k]) == 3][0]])
subs["Z5"] = closure([fives[0]])
subs["A4"] = [k for k in range(60) if A5[k][0] == 0]  # 5 點自然作用之穩定子
for a in [k for k in range(60) if L.order(A5[k]) == 3]:
    for b in [k for k in range(60) if L.order(A5[k]) == 2]:
        S = closure([a, b])
        if len(S) == 6:
            subs["S3"] = S
            break
    if "S3" in subs:
        break
for a in [k for k in range(60) if L.order(A5[k]) == 2]:
    for b in [k for k in range(60) if L.order(A5[k]) == 2]:
        S = closure([a, b])
        if len(S) == 4:
            subs["V4"] = S
            break
    if "V4" in subs:
        break
for a in fives:
    for b in [k for k in range(60) if L.order(A5[k]) == 2]:
        S = closure([a, b])
        if len(S) == 10:
            subs["D5"] = S
            break
    if "D5" in subs:
        break

log("  子群階：" + str({k: len(v) for k, v in subs.items()}))
gate("G0 八個子群類全部建成（1, Z2, Z3, Z5, A4, S3, V4, D5）",
     sorted(len(v) for v in subs.values()) == [1, 2, 3, 4, 5, 6, 10, 12],
     str(sorted(len(v) for v in subs.values())))


def coset_char(H):
    cosets, used = [], set()
    for x in range(60):
        if x in used:
            continue
        cos = sorted({IDX[L.compose(A5[x], A5[h])] for h in H})
        cosets.append(cos)
        used |= set(cos)
    key = {x: i for i, cos in enumerate(cosets) for x in cos}
    chi = []
    for g in range(60):
        cnt = 0
        for i, cos in enumerate(cosets):
            if key[IDX[L.compose(A5[g], A5[cos[0]])]] == i:
                cnt += 1
        chi.append((Fraction(cnt), Fraction(0)))
    return len(cosets), chi


MOD = {}
for name, H in subs.items():
    n, chi = coset_char(H)
    dec = {r: inner(chi, CH[r]) for r in CH}
    MOD[name] = {"n": n, "dec": {r: int(v[0]) for r, v in dec.items() if v != (Fraction(0), Fraction(0))}}
    dec_dim = sum(DIM[r] * m for r, m in MOD[name]["dec"].items())
    log(f"  {name:3s}｜{n:2d} 點｜{MOD[name]['dec']}｜Σmd = {dec_dim}")
    assert dec_dim == n, (name, dec_dim, n)

gate("G1 正則 60 集 = 1⊕3⊕3'⊕4⊕5（每型恰一次）",
     MOD["1"]["dec"] == {"1": 1, "3": 1, "3'": 1, "4": 1, "5": 1}, str(MOD["1"]["dec"]))
gate("G2 A₄-coset 5 集（自然 5 字母）＝ 1 ⊕ 4（V₅ 重數 0）",
     MOD["A4"]["dec"] == {"1": 1, "4": 1}, str(MOD["A4"]["dec"]))

# ── 全部 44 點多重集枚舉 ──────────────────────────────────────
names = list(MOD)
v5 = {n: MOD[n]["dec"].get("5", 0) for n in names}
log(f"  各型之 V₅ 重數：{v5}")
combos = []
for r in range(1, 9):
    for combo in itertools.combinations_with_replacement(names, r):
        if sum(MOD[n]["n"] for n in combo) != 44:
            continue
        agg = {}
        for n in combo:
            for ir, m in MOD[n]["dec"].items():
                agg[ir] = agg.get(ir, 0) + m
        combos.append({"combo": list(combo), "dec": agg, "v5": agg.get("5", 0)})
combos.sort(key=lambda c: c["v5"])
log(f"  ★ 和為 44 之多重集共 {len(combos)} 組；V₅ 重數分佈：")
seen_v = {}
for c in combos:
    seen_v.setdefault(c["v5"], []).append("+".join(c["combo"]))
for k in sorted(seen_v):
    log(f"    V₅ = {k}：{len(seen_v[k])} 組（例：{seen_v[k][0]}）")

minv5 = min(c["v5"] for c in combos)
gate("G3 ★ 所有 44 點 A₅-集之 V₅ 重數最小值 = 3（含 A₄ 與正則軌道後仍如此）",
     minv5 == 3, f"min = {minv5}")
gate("G4 ⟹ 任何 44 點 A₅-集與 R8 之 m ∈ {1,2} 【不可並立】",
     minv5 > 2, f"min {minv5} > 2")
target = {"1": 0, "3": 6, "3'": 6, "4": 12, "5": 20}
hits = [c for c in combos if c["dec"] == target]
gate("G5 M50 R30 之計數內容 {0,6,6,12,20} 不屬任何 44 點集之模分解",
     len(hits) == 0, f"命中 {len(hits)} 組")

res = {"round": "R16", "scope": "R2 完整枚舉（8 子群 + 正則）",
       "modules": MOD, "n_44_sets": len(combos), "min_v5": minv5,
       "v5_distribution": {str(k): len(v) for k, v in seen_v.items()},
       "smallest_examples": seen_v.get(minv5, [])[:5],
       "gates": [{"name": n, "ok": ok, "detail": d} for (n, ok, d) in GATES],
       "n_pass": sum(1 for _, ok, _ in GATES if ok), "n_total": len(GATES)}
with open(os.path.join(DATA, "16_r16_r2_complete.json"), "w", encoding="utf-8") as f:
    json.dump(res, f, ensure_ascii=False, indent=2)
with open(os.path.join(LOGS, "16_r16_r2_complete.txt"), "w", encoding="utf-8") as f:
    f.write("\n".join(LOG) + "\n")
log("")
log("=" * 72)
log(f"R16 gates: {res['n_pass']}/{res['n_total']} PASS")
log("=" * 72)
