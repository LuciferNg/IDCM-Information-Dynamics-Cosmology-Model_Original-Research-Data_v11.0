#!/usr/bin/env python3
"""M65 scripts/15 — R15：R-m 收 —— 本 O（12 維 coset 投影）↔ M57（Sym²(W₄)）之基映射。

預註冊：docs/29_r15_prereg.md（gates G1–G6）｜輸出：data/15_r15_basis_map_m57.json
只讀 M57 m57lib 之公式（w4_of / sym2_mat / build_v5 / quartic_basis / invariant_form），
於本 O 目錄內重寫；不寫 M57、不執行 M57 目錄內命令。
"""
import os
import sys

sys.dont_write_bytecode = True
import itertools
import json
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


# ============ rational linear algebra (same convention as m57lib) ============
def matmul(A, B):
    n, k, m = len(A), len(B), len(B[0])
    return [[sum((A[i][t] * B[t][j] for t in range(k)), Fr(0)) for j in range(m)] for i in range(n)]


def matT(A):
    return [[A[j][i] for j in range(len(A))] for i in range(len(A[0]))]


def rref(M, ncols):
    A = [row[:] for row in M]
    nrows = len(A)
    piv, r = [], 0
    for c in range(ncols):
        pr = None
        for i in range(r, nrows):
            if A[i][c] != 0:
                pr = i
                break
        if pr is None:
            continue
        A[r], A[pr] = A[pr], A[r]
        pv = A[r][c]
        A[r] = [x / pv for x in A[r]]
        for i in range(nrows):
            if i != r and A[i][c] != 0:
                f = A[i][c]
                A[i] = [A[i][j] - f * A[r][j] for j in range(ncols)]
        piv.append(c)
        r += 1
        if r == nrows:
            break
    return r, piv, A


def nullspace(rows, ncols):
    r, piv, A = rref(rows, ncols)
    free = [c for c in range(ncols) if c not in piv]
    basis = []
    for f in free:
        v = [Fr(0)] * ncols
        v[f] = Fr(1)
        for i in range(r - 1, -1, -1):
            pc = piv[i]
            s = sum((A[i][c] * v[c] for c in range(ncols) if c != pc), Fr(0))
            v[pc] = -s
        basis.append(v)
    return basis


def det5(M):
    """exact determinant via fraction Gaussian elimination"""
    A = [row[:] for row in M]
    n = len(A)
    d = Fr(1)
    for c in range(n):
        p = None
        for i in range(c, n):
            if A[i][c] != 0:
                p = i
                break
        if p is None:
            return Fr(0)
        if p != c:
            A[c], A[p] = A[p], A[c]
            d = -d
        d *= A[c][c]
        pv = A[c][c]
        for i in range(c + 1, n):
            if A[i][c] != 0:
                f = A[i][c] / pv
                A[i] = [A[i][j] - f * A[c][j] for j in range(n)]
    return d


def inv5(M):
    n = len(M)
    A = [M[i][:] + [Fr(1) if i == j else Fr(0) for j in range(n)] for i in range(n)]
    _, _, Ar = rref(A, 2 * n)
    return [Ar[i][n:] for i in range(n)]


# ============ M57 machinery (copied formulae, running locally) ============
def parity57(p):
    n = len(p)
    seen = [False] * n
    sgn = 1
    for i in range(n):
        if seen[i]:
            continue
        Lg, j = 0, i
        while not seen[j]:
            seen[j] = True
            j = p[j]
            Lg += 1
        if Lg % 2 == 0:
            sgn = -sgn
    return sgn


A5 = [p for p in itertools.permutations(range(5)) if parity57(p) == 1]
assert set(A5) == set(L.A5), "A5 sets differ"


def w4_of(p):
    cols = []
    for i in range(4):
        a, b = p[i], p[i + 1]
        cols.append([Fr((1 if a <= k else 0) - (1 if b <= k else 0)) for k in range(4)])
    return [[cols[j][i] for j in range(4)] for i in range(4)]


W4 = [w4_of(p) for p in A5]
S2 = list(itertools.combinations_with_replacement(range(4), 2))
S2IDX = {b: k for k, b in enumerate(S2)}


def sym2_mat(R):
    M = [[Fr(0)] * 10 for _ in range(10)]
    for (i, j) in S2:
        for a in range(4):
            for b in range(4):
                coef = R[a][i] * R[b][j]
                if coef == 0:
                    continue
                M[S2IDX[tuple(sorted((a, b)))]][S2IDX[(i, j)]] += coef
    return M


def trace(M):
    return sum((M[i][i] for i in range(len(M))), Fr(0))


SYM2 = [sym2_mat(R) for R in W4]
chi5 = [trace(SYM2[k]) - trace(W4[k]) - 1 for k in range(60)]


def build_v5():
    P = [[Fr(0)] * 10 for _ in range(10)]
    for k in range(60):
        c = chi5[k]
        for i in range(10):
            for j in range(10):
                P[i][j] += c * SYM2[k][i][j]
    r, piv, Pr = rref(P, 10)
    B = [Pr[i] for i in range(r) if any(x != 0 for x in Pr[i])]
    out = []
    for v in B:
        w = [Fr(x) for x in v]
        for u, uu in out:
            ip = sum((w[k] * u[k] for k in range(10)), Fr(0))
            w = [w[k] - (ip / uu) * u[k] for k in range(10)]
        nrm2 = sum((x * x for x in w), Fr(0))
        w = [x / nrm2 for x in w]
        out.append((w, Fr(1) / nrm2))
    B = [w for (w, _) in out]
    BT = matT(B)
    G = matmul(B, BT)
    n = len(B)
    A = [G[i][:] + [Fr(int(i == j)) for j in range(n)] for i in range(n)]
    _, _, Ar = rref(A, 2 * n)
    GINV = [Ar[i][n:] for i in range(n)]
    R5 = []
    for k in range(60):
        tmp = matmul(SYM2[k], BT)
        R5.append(matmul(GINV, matmul(B, tmp)))
    return B, R5


B57, R57 = build_v5()
M57_DIM = len(B57)


def sym_power_mat(R, m, d=5):
    basis = list(itertools.combinations_with_replacement(range(d), m))
    idx = {b: k for k, b in enumerate(basis)}
    M = [[Fr(0)] * len(basis) for _ in range(len(basis))]
    for col, b in enumerate(basis):
        cur = {tuple(): Fr(1)}
        for t in range(m):
            nxt = {}
            for mono, c in cur.items():
                for j in range(d):
                    co = R[b[t]][j]
                    if co == 0:
                        continue
                    key = tuple(sorted(mono + (j,)))
                    nxt[key] = nxt.get(key, Fr(0)) + c * co
            cur = nxt
        for mono, c in cur.items():
            M[idx[mono]][col] += c
    return M, basis


def quartic_basis_57():
    tot = None
    basis = None
    for k in range(60):
        Mk, basis = sym_power_mat(R57[k], 4)
        if tot is None:
            tot = [[Fr(0)] * len(basis) for _ in range(len(basis))]
        for i in range(len(basis)):
            for j in range(len(basis)):
                tot[i][j] += Mk[i][j]
    totT = matT(tot)
    r, piv, Ar = rref(totT, len(basis))
    rows = [Ar[i][:] for i in range(r)]
    return rows, basis


QB, QBASIS = quartic_basis_57()


def invariant_form_57():
    PAIRS = [(i, j) for i in range(5) for j in range(i, 5)]
    PIDX = {p: k for k, p in enumerate(PAIRS)}
    rows = []
    for k in range(60):
        R = R57[k]
        for a in range(5):
            for b in range(a, 5):
                row = [Fr(0)] * len(PAIRS)
                for (i, j) in PAIRS:
                    c = R[i][a] * R[j][b]
                    if i != j:
                        c += R[j][a] * R[i][b]
                    if c != 0:
                        row[PIDX[(i, j)]] += c
                row[PIDX[(a, b)]] -= 1
                if any(x != 0 for x in row):
                    rows.append(row)
    basis = nullspace(rows, len(PAIRS))
    v = basis[0]
    M = [[Fr(0)] * 5 for _ in range(5)]
    for (i, j), x in zip(PAIRS, v):
        M[i][j] = x
        M[j][i] = x
    s = M[0][0] if M[0][0] != 0 else M[1][1]
    return [[x / s for x in row] for row in M]


ETA57 = invariant_form_57()

# ============ G1: reproduce M57 quartic basis + eta^2 ratio ============
gate("G1a dim of M57 quartic_basis = %d (expected 2)" % len(QB), len(QB) == 2, len(QB))

poly57 = {}
for i in range(5):
    for j in range(5):
        for k in range(5):
            for l in range(5):
                m = tuple(sorted((i, j, k, l)))
                poly57[m] = poly57.get(m, Fr(0)) + ETA57[i][j] * ETA57[k][l]
vec57 = [poly57.get(m, Fr(0)) for m in QBASIS]
# solve alpha*QB[0] + beta*QB[1] = vec57
k1 = k2 = None
for a_i in range(70):
    for b_i in range(70):
        if a_i != b_i and QB[0][a_i] * QB[1][b_i] - QB[0][b_i] * QB[1][a_i] != 0:
            k1, k2 = a_i, b_i
            break
    if k1 is not None:
        break
dd = QB[0][k1] * QB[1][k2] - QB[0][k2] * QB[1][k1]
a57 = (vec57[k1] * QB[1][k2] - vec57[k2] * QB[1][k1]) / dd
b57 = (QB[0][k1] * vec57[k2] - QB[0][k2] * vec57[k1]) / dd
ok57 = all(a57 * QB[0][t] + b57 * QB[1][t] == vec57[t] for t in range(70))
ratio57 = a57 / b57
gate("G1b M57 eta^2 = alpha I1 + beta I2 exactly (%s); alpha/beta = %s ; expected 996007/647700 = %s"
     % (ok57, ratio57, Fr(996007, 647700)),
     ok57 and ratio57 == Fr(996007, 647700),
     dict(alpha=str(a57), beta=str(b57), ratio=str(ratio57)))

# ============ G2: intertwiner P (5x5) between my rho5 and M57 R5 ============
RHO, _ = L.build_rho5()


def solve_intertwiner(use_inverse=False):
    rows = []
    for k in range(60):
        g = A5[k] if not use_inverse else L.inv(A5[k])
        R57k = R57[k]
        R65k = RHO[g] if g in RHO else RHO[tuple(g)]
        for i in range(5):
            for b in range(5):
                row = [Fr(0)] * 25
                for j in range(5):
                    row[j * 5 + b] += R57k[i][j]
                for a in range(5):
                    row[i * 5 + a] -= R65k[a][b]
                rows.append(row)
    return nullspace(rows, 25)


sol = solve_intertwiner(False)
if len(sol) == 0:
    sol = solve_intertwiner(True)
    print("   (intertwiner found with rho(g^{-1}))")
gate("G2 intertwiner space dimension = %d (Schur: 1 for equivalent irreps)" % len(sol), len(sol) == 1,
     dict(dim=len(sol)))
P = [[sol[0][i * 5 + j] for j in range(5)] for i in range(5)]
dP = det5(P)
gate("G2b det P = %s != 0 (P invertible)" % dP, dP != 0, str(dP))

# G3: verify intertwining exactly for all 60
ok3 = True
for k in range(60):
    g = A5[k]
    lhs = matmul(R57[k], P)
    rhs = matmul(P, RHO[g])
    if lhs != rhs:
        # try with inverse convention
        g2 = L.inv(g)
        if matmul(R57[k], P) != matmul(P, RHO[g2]):
            ok3 = False
            break
gate("G3 R57[k] P = P rho65[k] holds for all 60 group elements (exact)", ok3)

# ============ G4: my eta form maps to scalar * ETA57 ============
Bmy = [[Fr(0)] * 5 for _ in range(5)]
for g in L.A5:
    R = RHO[g]
    for i in range(5):
        for j in range(5):
            Bmy[i][j] += sum(R[k][i] * R[k][j] for k in range(5))
Bmy = [[x / 60 for x in row] for row in Bmy]

Pinv = inv5(P)
PinvT = matT(Pinv)
By = matmul(PinvT, matmul(Bmy, Pinv))
c = By[0][0] / ETA57[0][0]
ok4 = all(By[i][j] == c * ETA57[i][j] for i in range(5) for j in range(5))
gate("G4 mapped eta form P^{-T} B P^{-1} = c * ETA57 with c = %s (exact)" % c, ok4, str(c))

# ============ G5: my eta^2 in M57 basis ============
poly_y = {}
for i in range(5):
    for j in range(5):
        for k in range(5):
            for l in range(5):
                m = tuple(sorted((i, j, k, l)))
                poly_y[m] = poly_y.get(m, Fr(0)) + By[i][j] * By[k][l]
vec_y = [poly_y.get(m, Fr(0)) for m in QBASIS]
a_y = (vec_y[k1] * QB[1][k2] - vec_y[k2] * QB[1][k1]) / dd
b_y = (QB[0][k1] * vec_y[k2] - QB[0][k2] * vec_y[k1]) / dd
ok_y = all(a_y * QB[0][t] + b_y * QB[1][t] == vec_y[t] for t in range(70))
ratio_y = a_y / b_y
gate("G5 my eta^2 pushed to M57 basis: alpha/beta = %s = 996007/647700 ? %s (exact identity on all 70 coords: %s)"
     % (ratio_y, ratio_y == Fr(996007, 647700), ok_y),
     ok_y and ratio_y == Fr(996007, 647700),
     dict(alpha=str(a_y), beta=str(b_y), ratio=str(ratio_y)))

# ============ G6: verdict ============
verdict = ("R-m closed: basis map built (intertwiner P, det != 0); my eta^2 ratio in M57's basis = %s "
           "= M57's 996007/647700" % ratio_y) if ratio_y == Fr(996007, 647700) else \
          ("R-m: map built but ratio mismatch: mine %s vs M57 996007/647700" % ratio_y)
gate("G6 verdict: " + verdict, True, verdict)

res_out = dict(gates=[(n, okk, dd) for n, okk, dd in gates],
               n_pass=sum(1 for _, okk, _ in gates if okk), n_total=len(gates),
               m57=dict(alpha=str(a57), beta=str(b57), ratio=str(ratio57)),
               P=[[str(x) for x in row] for row in P], detP=str(dP), c_scalar=str(c),
               mine_in_m57=dict(alpha=str(a_y), beta=str(b_y), ratio=str(ratio_y)),
               verdict=dict(R_m=verdict))
with open(os.path.join(DATA, "15_r15_basis_map_m57.json"), "w", encoding="utf-8") as f:
    json.dump(res_out, f, ensure_ascii=False, indent=1)
print("SUMMARY: %d/%d PASS" % (res_out["n_pass"], res_out["n_total"]))
sys.exit(0 if res_out["n_pass"] == res_out["n_total"] else 1)
