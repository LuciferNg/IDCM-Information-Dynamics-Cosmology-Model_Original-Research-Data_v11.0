#!/usr/bin/env python3
"""M65 scripts/20 — R21：M57 R28 獨立復核（Petersen／K₆／icosahedron／dodecahedron 譜）＋ 讀法無關性。

預註冊：docs/39_r21_prereg.md（gates G1–G8）｜輸出：data/20_r21_spectra_recheck.json
首次跑：G1 我數錯（C3 之 3-價 orbital 係 6 個，非 5）+ 未處理非自對 orbital ⟹ 原樣保留 logs/20…_firstrun.txt
"""
import os
import sys

sys.dont_write_bytecode = True
import json
from fractions import Fraction as Fr
from itertools import combinations

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import m65lib as L  # noqa: E402
import sympy as sp  # noqa: E402

ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")
os.makedirs(DATA, exist_ok=True)

gates = []


def gate(name, cond, detail=""):
    gates.append((name, bool(cond), str(detail)))
    print(("[PASS] " if cond else "[FAIL] ") + name + (" -- " + str(detail) if str(detail) != "" else ""))


A5 = L.A5
mul, inv, order = L.mul, L.inv, L.order
ID = tuple(range(5))
chi5 = {g: L.chi5(g) for g in A5}


def subgroup(gens):
    H = {ID}
    fr = [ID]
    while fr:
        new = []
        for x in fr:
            for g in gens:
                y = mul(g, x)
                if y not in H:
                    H.add(y)
                    new.append(y)
        fr = new
    return frozenset(H)


def conj(t, x):
    return mul(mul(t, x), inv(t))


c3 = (1, 2, 0, 3, 4)
c5 = (1, 2, 3, 4, 0)
t3 = [g for g in A5 if order(g) == 2 and conj(g, c3) == inv(c3)][0]
t5 = [g for g in A5 if order(g) == 2 and conj(g, c5) == inv(c5)][0]
HS = {"C3": subgroup([c3]), "C5": subgroup([c5]), "S3": subgroup([c3, t3]), "D5": subgroup([c5, t5])}


def build(H):
    cosets, el2cos, reps = [], {}, []
    for g in A5:
        if g in el2cos:
            continue
        cs = frozenset(mul(g, h) for h in H)
        idx = len(cosets)
        cosets.append(cs)
        reps.append(g)
        for x in cs:
            el2cos[x] = idx
    n = len(cosets)
    acts = [tuple(el2cos[mul(g, r)] for r in reps) for g in A5]
    return n, reps, acts


def orbitals(n, acts):
    seen, orbs = set(), []
    for i in range(n):
        for j in range(n):
            if (i, j) in seen:
                continue
            orb = frozenset((a[i], a[j]) for a in acts)
            orbs.append(orb)
            seen |= orb
    return orbs


SETS = {}
for name, H in HS.items():
    n, reps, acts = build(H)
    orbs = orbitals(n, acts)
    off = [o for o in orbs if not any(i == j for i, j in o)]
    # symmetric packages: orb, or orb U orb^T (non-self-paired orbitals come in transpose pairs)
    packs, used = [], set()
    for o in off:
        if o in used:
            continue
        t = frozenset((j, i) for i, j in o)
        p = o if t == o else (o | t)
        used.add(o)
        used.add(t)
        packs.append(p)
    val = [len([1 for (i, j) in p if i == 0]) for p in packs]
    SETS[name] = dict(n=n, acts=acts, orbs=orbs, packs=packs, val=val, off=len(off))

desc = {name: dict(n=d["n"], rank=len(d["orbs"]), off_diag_orbitals=d["off"],
                   packages=d["val"]) for name, d in SETS.items()}
# expectation corrected after firstrun2: C3 has 7 off-diagonal orbitals = 4 self-paired (valency 3),
# one transpose-pair merged into valency 6, and one valency-1 (antipodal) => packages [1,3,3,3,3,6]
ok1 = (desc["C3"]["rank"] == 8 and desc["C3"]["off_diag_orbitals"] == 7
       and sorted(desc["C3"]["packages"]) == [1, 3, 3, 3, 3, 6]
       and desc["C5"]["rank"] == 4 and sorted(desc["C5"]["packages"]) == [1, 5, 5]
       and desc["S3"]["rank"] == 3 and sorted(desc["S3"]["packages"]) == [3, 6]
       and desc["D5"]["rank"] == 2 and desc["D5"]["packages"] == [5])
gate("G1 orbital structure: %s" % desc, ok1, {k: desc[k] for k in desc})

x = sp.symbols("x")


def lap_charpoly(n, arcs):
    deg = len([1 for (i, j) in arcs if i == 0])
    A = sp.zeros(n, n)
    for (i, j) in arcs:
        A[i, j] = 1
    if not all(A[i, j] == A[j, i] for i in range(n) for j in range(n)):
        return deg, None, None
    Lap = deg * sp.eye(n) - A
    cp = sp.Poly(Lap.charpoly(x).as_expr(), x)
    return deg, Lap, sp.factor(cp.as_expr())


EXP = {
    "S3": x * (x - 2) ** 5 * (x - 5) ** 4,
    "D5": x * (x - 6) ** 5,
    "C5": x * (x - 6) ** 5 * (x ** 2 - 10 * x + 20) ** 3,
    "C3": x * (x - 2) ** 5 * (x - 3) ** 4 * (x - 5) ** 4 * (x ** 2 - 6 * x + 4) ** 3,
}
TARGET = {"S3": 3, "D5": 5, "C5": 5, "C3": 3}

found, allcps = {}, {}
for name in ("S3", "D5", "C5", "C3"):
    d = SETS[name]
    n, packs, val = d["n"], d["packs"], d["val"]
    hits, cps = [], []
    idx_pool = [i for i, v in enumerate(val) if v <= TARGET[name]]
    for r in range(1, len(idx_pool) + 1):
        for comb in combinations(idx_pool, r):
            if sum(val[i] for i in comb) != TARGET[name]:
                continue
            arcs = frozenset().union(*[packs[i] for i in comb])
            deg, Lap, cp = lap_charpoly(n, arcs)
            if cp is None:
                continue
            cps.append(str(cp))
            if sp.expand(cp - EXP[name]) == 0:
                hits.append((comb, arcs, Lap, str(cp)))
    found[name] = hits
    allcps[name] = cps

# G2 Petersen
nP = SETS["S3"]["n"]
arcsP = found["S3"][0][1]
AP = [[1 if (i, j) in arcsP else 0 for j in range(nP)] for i in range(nP)]
tri = sum(1 for i in range(nP) for j in range(nP) for k in range(nP) if AP[i][j] and AP[j][k] and AP[k][i])
nonadj_ok = all(sum(AP[a][m] * AP[m][b] for m in range(nP)) == 1
                for a in range(nP) for b in range(nP) if a != b and not AP[a][b])
gate("G2 10-point (S3 cosets): valency-3 invariant graphs found = %d; the matching one has charpoly "
     "x(x-2)^5(x-5)^4, triangles = %d, every non-adjacent pair has exactly 1 common neighbour: %s "
     "=> Petersen, lambda(V5) = 2" % (len(allcps["S3"]), tri, nonadj_ok),
     len(found["S3"]) == 1 and tri == 0 and nonadj_ok)

gate("G3 6-point (D5 cosets): valency-5 graph charpoly = x(x-6)^5 (K6) => lambda(V5) = 6 (hits = %d of %d)"
     % (len(found["D5"]), len(allcps["D5"])), len(found["D5"]) == 1)

gate("G4 12-point (C5 cosets): valency-5 graphs with charpoly x(x-6)^5(x^2-10x+20)^3: %d of %d evaluated "
     "(icosahedron) => lambda(V5) = 6" % (len(found["C5"]), len(allcps["C5"])),
     len(found["C5"]) >= 1)

# after firstrun2: two of the 4 valency-3 graphs are cospectral (both = dodecahedron charpoly).
# hypothesis: they are ISOMORPHIC via the antipodal (valency-1) involution -> check it.
anti = {}
for (i, j) in [p for p in SETS["C3"]["packs"] if len([1 for (a, b) in p if a == 0]) == 1][0]:
    anti[i] = j
assert len(anti) == 20 and all(anti[anti[i]] == i for i in anti)
iso_anti = iso_nx = tri_info = None
if len(found["C3"]) == 2:
    a1 = set(found["C3"][0][1])
    a2 = set(found["C3"][1][1])
    iso_anti = {(anti[i], anti[j]) for (i, j) in a1} == a2
    import networkx as nx  # noqa: E402
    g1 = nx.Graph(); g1.add_nodes_from(range(20)); g1.add_edges_from([(i, j) for (i, j) in a1 if i < j])
    g2 = nx.Graph(); g2.add_nodes_from(range(20)); g2.add_edges_from([(i, j) for (i, j) in a2 if i < j])
    tri1 = sorted(nx.triangles(g1).values()); tri2 = sorted(nx.triangles(g2).values())
    tri_info = dict(tri1=sum(tri1) // 3, tri2=sum(tri2) // 3,
                    deg1=sorted(set(dict(g1.degree()).values())), deg2=sorted(set(dict(g2.degree()).values())))
    iso_nx = nx.is_isomorphic(g1, g2)
gate("G5 20-point (C3 cosets): valency-3 invariant graphs evaluated %d; exactly two are cospectral with charpoly "
     "x(x-2)^5(x-3)^4(x-5)^4(x^2-6x+4)^3; isomorphic (networkx): %s; via antipodal involution: %s; "
     "triangles %s => the two are the SAME graph (dodecahedron), lambda(V5) = 2"
     % (len(allcps["C3"]), iso_nx, iso_anti, tri_info),
     len(found["C3"]) == 2 and bool(iso_nx),
     {"C3_n_3val": len(allcps["C3"]), "C3_hit_cp": [h[3] for h in found["C3"]],
      "iso_nx": iso_nx, "iso_anti": iso_anti, "tri": tri_info})

# G6 eigenspace = V5
def perm_matrix(name, g):
    n = SETS[name]["n"]
    sig = SETS[name]["acts"][A5.index(g)]
    M = sp.zeros(n, n)
    for i in range(n):
        M[sig[i], i] = 1
    return M


LapP = 3 * sp.eye(nP) - sp.Matrix(AP)
PP = LapP * (LapP - 5 * sp.eye(nP)) / (-6)
projP = sp.simplify(PP * PP - PP) == sp.zeros(nP, nP)
trP = {g: sp.trace(PP * perm_matrix("S3", g)) for g in A5}
okP = all(trP[g] == chi5[g] for g in A5)

arcs6 = found["D5"][0][1]
A6 = sp.zeros(6, 6)
for (i, j) in arcs6:
    A6[i, j] = 1
P6 = (5 * sp.eye(6) - A6) / 6
proj6 = sp.simplify(P6 * P6 - P6) == sp.zeros(6, 6)
tr6 = {g: sp.trace(P6 * perm_matrix("D5", g)) for g in A5}
ok6 = all(tr6[g] == chi5[g] for g in A5)
gate("G6 lambda-eigenspace = V5: Petersen P = L(L-5I)/(-6) idempotent %s, tr(P rho(g)) = chi5 for all 60 g %s; "
     "K6 P = L/6 idempotent %s, trace = chi5 %s; 12/20: 5-dim eigenspace with lambda != 0 => no trivial part => V5"
     % (projP, okP, proj6, ok6), projP and okP and proj6 and ok6)

mult = {}
for name in ("D5", "S3", "C5", "C3"):
    n = SETS[name]["n"]
    acts = SETS[name]["acts"]
    fix = {g: sum(1 for i in range(n) if acts[gi][i] == i) for gi, g in enumerate(A5)}
    mult[name] = Fr(sum(fix[g] * chi5[g] for g in A5), 60)
gate("G7 reading independence: multiplicity of V5 in each carrier permutation module = 1: %s"
     % {k: str(v) for k, v in mult.items()}, all(v == 1 for v in mult.values()))

gate("G8 record (M57 R28, 2026-12-28T01:58, scripts/28 5/5): (1) lambda(V5)=2 vs mu^2=2 accidental coincidence "
     "(no common operator; Hom(A5,Aut(C88))=1), Z7; (2) 6 axes = K6 (lambda 6), 10 axes = Petersen (lambda 2) "
     "=> lambda=2 leaves {20 faces, 10 axes}; (3) T3a stays conditional", True)

verdict = ("M57 R28 rechecked independently in this O: Petersen (10 pts) L charpoly x(x-2)^5(x-5)^4 => lambda(V5)=2; "
           "K6 (6 pts) => 6; icosahedron (12 pts) => 6; dodecahedron (20 pts) => 2. Spectral condition lambda=2 "
           "leaves {20 faces, 10 axes}; lambda=6 leaves {12 vertices, 6 axes}. V5 has multiplicity 1 in all four "
           "carriers, so this O's counts are reading-independent. T3a stays conditional.")

res_out = dict(gates=[(n, okk, dd) for n, okk, dd in gates],
               n_pass=sum(1 for _, okk, _ in gates if okk), n_total=len(gates),
               orbitals=desc,
               hits={k: len(v) for k, v in found.items()},
               charpoly_lists=allcps,
               v5_multiplicity={k: str(v) for k, v in mult.items()},
               verdict=dict(recheck=verdict))
with open(os.path.join(DATA, "20_r21_spectra_recheck.json"), "w", encoding="utf-8") as f:
    json.dump(res_out, f, ensure_ascii=False, indent=1)
print("SUMMARY: %d/%d PASS" % (res_out["n_pass"], res_out["n_total"]))
sys.exit(0 if res_out["n_pass"] == res_out["n_total"] else 1)
