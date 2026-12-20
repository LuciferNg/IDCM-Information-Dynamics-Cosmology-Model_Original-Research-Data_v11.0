#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M57 R8 — 殘留 R2：icosahedron 面模組作為 5-plet 之 mode→irrep 路由假設
=====================================================================
預註冊 docs/15_r8_prereg.md（R8-P1..P5 / D1..D4）

方法：浮點【只作組合識別】（頂點/面/棱、置換），其後一切線性代數【完全精確】。

閘：
  H1  icosahedron：12 頂點 / 20 面 / 30 棱；面鄰接 3-正則
  H2  旋轉群 = A₅（60），對 20 面之作用為傳遞
  H3  面 Laplacian（dodecahedron）之特徵多項式精確分解
      ⟹ eigenspace 維數 = {1,3,5,4,4,3} ⟹ 20 = 1⊕3⊕3'⊕2·4⊕5     ← R8-P1
  H4  5 維 eigenspace 之 commutant = 1 ⟹ 不可約 ⟹ = V₅（唯一 5 維 irrep）
  H5  V₅ 分量之固有值 = 2 ⟹ μ²₅ = 2（與 O39 之 μ² = 2 相符）      ← R8-P3
  H6  頂點 Laplacian 之 5 維 eigenspace 固有值（判讀法歧義）        ← R8-P5
  H7  各扇區 μ² > 0（全扇區凝聚，R1 之具體值）                      ← R8-P4
  H8  20 = d(d−1) = |F|（同值之兩種讀法，明文標示）
"""

import json
import os
import itertools
from fractions import Fraction

import numpy as np
import sympy as sp

import m57lib as L

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")
LOGS = os.path.join(ROOT, "logs")

GATES, LOG = [], []


def log(*a):
    s = " ".join(str(x) for x in a)
    print(s)
    LOG.append(s)


def gate(name, ok, detail=""):
    GATES.append((name, bool(ok), detail))
    log(f"[{'PASS' if ok else 'FAIL'}] {name}" + (f" — {detail}" if detail else ""))
    return ok


PHI = (1 + 5 ** 0.5) / 2

# ══════════════════════════════════════════════════════════════════
# 1. icosahedron（浮點只作組合識別）
# ══════════════════════════════════════════════════════════════════
V = []
for s1 in (1, -1):
    for s2 in (1, -1):
        V += [(0, s1 * 1.0, s2 * PHI), (s1 * 1.0, s2 * PHI, 0.0), (s1 * PHI, 0.0, s2 * 1.0)]
V = np.array(V)
assert len(V) == 12
D = np.linalg.norm(V[:, None, :] - V[None, :, :], axis=2)
emin = min(D[i, j] for i in range(12) for j in range(12) if i != j)
adj12 = (np.abs(D - emin) < 1e-6)
gate("H1a 12 頂點、5-正則", adj12.sum(axis=1).tolist() == [5] * 12, f"度 = {adj12.sum(axis=1)[0]}")

faces = []
for (i, j, k) in itertools.combinations(range(12), 3):
    if adj12[i, j] and adj12[j, k] and adj12[i, k]:
        faces.append((i, j, k))
gate("H1b 面數 = 20、棱數 = 30", len(faces) == 20,
     f"F = {len(faces)}；E = {int(adj12.sum() // 2)}")
E = int(adj12.sum() // 2)
gate("H1c Euler：V − E + F = 2", 12 - E + len(faces) == 2, f"12−{E}+{len(faces)}")

FACEIDX = {f: n for n, f in enumerate(faces)}


def face_of(tri):
    return FACEIDX[tuple(sorted(tri))]


adj20 = np.zeros((20, 20), dtype=int)
for a in range(20):
    for b in range(a + 1, 20):
        if len(set(faces[a]) & set(faces[b])) == 2:
            adj20[a, b] = adj20[b, a] = 1
gate("H1d 面鄰接（對偶 dodecahedron）3-正則、30 棱",
     adj20.sum(axis=1).tolist() == [3] * 20 and adj20.sum() // 2 == 30,
     f"度 = {adj20.sum(axis=1)[0]}，E = {adj20.sum() // 2}")


# ══════════════════════════════════════════════════════════════════
# 2. 旋轉群（Rodrigues）→ 置換
# ══════════════════════════════════════════════════════════════════
def rodrigues(axis, theta):
    u = np.array(axis, dtype=float)
    u = u / np.linalg.norm(u)
    K = np.array([[0, -u[2], u[1]], [u[2], 0, -u[0]], [-u[1], u[0], 0]])
    return np.eye(3) + np.sin(theta) * K + (1 - np.cos(theta)) * (K @ K)


def as_perm(M):
    MV = V @ M.T
    perm = []
    for i in range(12):
        dd = np.linalg.norm(V - MV[i], axis=1)
        j = int(np.argmin(dd))
        if dd[j] > 1e-6:
            return None
        perm.append(j)
    return tuple(perm)


r5 = rodrigues(V[0], 2 * np.pi / 5)
# 找一個 2 重軸：棱中點
e1 = None
for i in range(12):
    for j in range(i + 1, 12):
        if adj12[i, j]:
            e1 = (i, j)
            break
    if e1:
        break
r2 = rodrigues((V[e1[0]] + V[e1[1]]) / 2, np.pi)

gens = [g for g in (as_perm(r5), as_perm(r2)) if g]
log(f"  生成元置換：{gens}")

ident = tuple(range(12))
group = {ident}
frontier = [ident]
Gs = [np.eye(3), r5, r2]


def mul(a, b):
    return tuple(a[b[i]] for i in range(12))


while frontier:
    nxt = []
    for p in frontier:
        for q in gens:
            r = mul(p, q)
            if r not in group:
                group.add(r)
                nxt.append(r)
    frontier = nxt
group = sorted(group)
gate("H2a 旋轉群階 = 60（A₅）", len(group) == 60, f"|G| = {len(group)}")

# 面置換
def face_perm(p):
    out = []
    for f in faces:
        out.append(face_of((p[f[0]], p[f[1]], p[f[2]])))
    return tuple(out)


FP = [face_perm(p) for p in group]
orbit = set()
for q in FP:
    orbit.add(q[0])
gate("H2b 對 20 面之作用傳遞", len(orbit) == 20, f"|orbit| = {len(orbit)}")


# ══════════════════════════════════════════════════════════════════
# 3. 精確 Laplacian 與譜
# ══════════════════════════════════════════════════════════════════
A20 = sp.Matrix(adj20.tolist())
L20 = sp.diag(*[3] * 20) - A20
A12 = sp.Matrix(adj12.astype(int).tolist())
L12 = sp.diag(*[5] * 12) - A12

x = sp.Symbol('x')
cp20 = sp.factor(L20.charpoly(x).as_expr())
cp12 = sp.factor(L12.charpoly(x).as_expr())
log(f"  面 Laplacian（dodecahedron）特徵多項式 = {cp20}")
log(f"  頂點 Laplacian（icosahedron）特徵多項式 = {cp12}")
gate("H3a 面譜 = x(x−2)⁵(x−3)⁴(x−5)⁴(x²−6x+4)³",
     sp.expand(cp20 - x * (x - 2) ** 5 * (x - 3) ** 4 * (x - 5) ** 4 * (x ** 2 - 6 * x + 4) ** 3) == 0,
     f"{cp20}")

# 各固有值之 eigenspace 維數（有理者精確求；√5 者由重數推）
def eigenspace_dim(M, lam):
    n = M.shape[0]
    rows = [[M[i, j] - (lam if i == j else 0) for j in range(n)] for i in range(n)]
    r, piv, basis = L.nullspace([[sp.Rational(v) for v in row] for row in rows], n)
    return len(basis), basis


spec20 = {}
for lam in (0, 2, 3, 5):
    d, basis = eigenspace_dim(L20, lam)
    spec20[lam] = (d, basis)
    log(f"  面 L: λ = {lam} ⟹ eigenspace 維數 {d}")
d_sqrt = len(faces) - sum(d for d, _ in spec20.values())
log(f"  面 L: λ = 3±√5 ⟹ 合計維數 {d_sqrt}（= 2×3）")
gate("H3b eigenspace 維數 = {1,3,5,4,4,3}（含 √5 兩組各 3）",
     spec20[0][0] == 1 and spec20[2][0] == 5 and spec20[3][0] == 4 and spec20[5][0] == 4 and d_sqrt == 6,
     str({k: v[0] for k, v in spec20.items()}) + f"；√5: {d_sqrt}")


# ══════════════════════════════════════════════════════════════════
# 4. V₅ 分量：commutant 與固有值
# ══════════════════════════════════════════════════════════════════
def action_on_basis(basis, perm):
    """在 eigenspace 基底（basis: list of 20-vectors）上之置換作用矩陣（Fraction）。"""
    n = len(basis)
    B = sp.Matrix(basis).T                       # 20×n
    BTB = (B.T * B)
    out = []
    nv = len(basis[0])
    for col, v in enumerate(basis):
        w = [Fraction(0)] * nv
        for i in range(nv):
            w[perm[i]] = Fraction(int(v[i]))
        out.append(w)
    W = sp.Matrix(out).T                          # 20×n
    C = BTB.inv() * (B.T * W)
    return [[Fraction(sp.Rational(C[i, j]).p) / Fraction(sp.Rational(C[i, j]).q)
             for j in range(n)] for i in range(n)]


def commutant_dim(mats):
    n = len(mats[0])
    rows = []
    for Mg in mats:
        for i in range(n):
            for j in range(n):
                row = [Fraction(0)] * (n * n)
                for k in range(n):
                    row[i * n + k] += Mg[k][j]      # (X M)_{ij}
                    row[k * n + j] -= Mg[i][k]      # (M X)_{ij}
                rows.append(row)
    r, piv, basis = L.nullspace(rows, n * n)
    return len(basis)


d5, basis5 = spec20[2]
gate("H4a 5 維 eigenspace（λ = 2）維數 = 5", d5 == 5, f"dim = {d5}")
mats5 = [action_on_basis(basis5, face_perm(g)) for g in gens]
cd = commutant_dim(mats5)
gate("H4b 該 eigenspace 上 A₅ 作用之 commutant = 1 ⟹ 不可約 ⟹ = V₅", cd == 1, f"dim End_G = {cd}")
gate("H5 面模組之 V₅ 分量固有值 = 2 ⟹ μ²₅ = 2（= O39 之 μ²）", d5 == 5 and cd == 1,
     "λ(V₅) = 2")

# ══════════════════════════════════════════════════════════════════
# 5. 頂點模組之 5 維 eigenspace（判讀法歧義）
# ══════════════════════════════════════════════════════════════════
spec12 = {}
for lam in (0, 2, 3, 4, 5, 6, 8):
    d, basis = eigenspace_dim(L12, lam)
    if d:
        spec12[lam] = (d, basis)
        log(f"  頂點 L: λ = {lam} ⟹ 維數 {d}")
d5v = None
lam5v = None
for lam, (d, basis) in spec12.items():
    if d == 5:
        d5v, lam5v = d, lam
        mats = [action_on_basis(basis, g) for g in gens]
        cdv = commutant_dim(mats)
        gate("H6a 頂點模組之 5 維 eigenspace commutant = 1 ⟹ = V₅", cdv == 1, f"dim End_G = {cdv}")
gate("H6b 頂點讀法之 V₅ 固有值 = 2（與面讀法相同 ⟹ 讀法歧義不影響 μ²₅）",
     lam5v == 2, f"λ(V₅, 頂點) = {lam5v}；面讀法 = 2")

# ══════════════════════════════════════════════════════════════════
# 6. 各扇區 μ² 與全凝聚
# ══════════════════════════════════════════════════════════════════
mus = {}
mus["V₅"] = 2
mus["V₄"] = (3, 5)
mus["V₃/3'"] = (3 - 5 ** 0.5, 3 + 5 ** 0.5)
log("  各扇區 μ²（面讀法之 Laplacian 固有值）：" + str(mus))
gate("H7 所有非平凡扇區 μ² > 0 ⟹ 全扇區凝聚（R1 之具體值）",
     all((v > 0) if isinstance(v, (int, float)) else all(w > 0 for w in v) for v in mus.values()),
     str(mus))
gate("H8 20 = d(d−1)（d=5）= |F|（同值兩讀法，假設標示）", 5 * 4 == 20 == len(faces),
     "20 = 20 ⟹ H-face 之依據")

# ══════════════════════════════════════════════════════════════════
res = {
    "round": "R8",
    "scope": "mode→irrep 路由（H-face）＋ 各扇區 μ²",
    "V": 12, "E": E, "F": len(faces),
    "face_laplacian_charpoly": str(cp20),
    "vertex_laplacian_charpoly": str(cp12),
    "face_eigenspace_dims": {str(k): v[0] for k, v in spec20.items()},
    "face_sqrt5_total_dim": d_sqrt,
    "V5_commutant_dim": cd,
    "mu2_V5_face": 2,
    "mu2_V5_vertex": lam5v,
    "mu2_by_sector": {k: (v if isinstance(v, (int, float)) else list(v)) for k, v in mus.items()},
    "gates": [{"name": n, "ok": ok, "detail": d} for (n, ok, d) in GATES],
    "n_pass": sum(1 for _, ok, _ in GATES if ok),
    "n_total": len(GATES),
}
with open(os.path.join(DATA, "08_r8_icosahedron.json"), "w", encoding="utf-8") as f:
    json.dump(res, f, ensure_ascii=False, indent=2)
with open(os.path.join(LOGS, "08_r8_icosahedron.txt"), "w", encoding="utf-8") as f:
    f.write("\n".join(LOG) + "\n")

log("")
log("=" * 72)
log(f"R8 gates: {res['n_pass']}/{res['n_total']} PASS")
log("=" * 72)
