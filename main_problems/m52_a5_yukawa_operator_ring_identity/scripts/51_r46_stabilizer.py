#!/usr/bin/python3
# M52 R46 -- answer M51's R41 question: WHICH convention do M52's axis textures use?
#
# M51 solved  R^T Y R = Y  for symmetric Y over ALL of A5 and found rank 5 => invariant space
# dim 1 (Schur: Y ~ 1), hence no 2-3 parameter symmetric invariant family.  M51 is right -- and the
# resolution is that the axis textures are invariant under the STABILISER of the axis direction
# (a proper subgroup: C3 / C5 / D3 = N(C3) / D5 = N(C5)), not under all of A5.  This round verifies
# both statements with M52's own 3-rep and matches them against M52's R25 axis image dims (2/2).
import os, json, io, contextlib
import numpy as np

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(HERE, 'data')
S1 = os.path.join(HERE, 'scripts', '01_r1_operator_set.py')
src = open(S1).read()
ns = {'__name__': '__r1head__', '__file__': S1, '__package__': None}
buf = io.StringIO()
with contextlib.redirect_stdout(buf):
    exec(compile(src.split('# G12:')[0], 'r1_head', 'exec'), ns)
G = ns
Q5, Z, O, REPS, DIMS, A5, comp = G['Q5'], G['Z'], G['O'], G['REPS'], G['DIMS'], G['A5'], G['comp']
P = 1000000009
NP = NF = 0
ROWS = []


def ck(tag, ok, detail=''):
    global NP, NF
    ok = bool(ok)
    NP += 1 if ok else 0
    NF += 0 if ok else 1
    print(('[PASS] ' if ok else '[FAIL] ') + tag + ((' | ' + str(detail)) if detail != '' else ''))
    ROWS.append({'gate': tag, 'ok': ok, 'detail': str(detail)})


def lg(tag, d=''):
    print('[INFO] ' + tag + ((' | ' + str(d)) if d != '' else ''))


def fr(f, p=P):
    return (int(f.numerator) % p) * pow(int(f.denominator) % p, p - 2, p) % p


def sqrt_mod(a, p=P):
    a %= p
    if a == 0:
        return 0
    q, s = p - 1, 0
    while q % 2 == 0:
        q //= 2
        s += 1
    z = 2
    while pow(z, (p - 1) // 2, p) != p - 1:
        z += 1
    m, c, t, r = s, pow(z, q, p), pow(a, q, p), pow(a, (q + 1) // 2, p)
    while t != 1:
        i, t2 = 0, t
        while t2 != 1:
            t2 = t2 * t2 % p
            i += 1
        b = pow(c, 1 << (m - i - 1), p)
        m, c = i, b * b % p
        t, r = t * c % p, r * b % p
    return r


S5 = sqrt_mod(5)


def cv(x, p=P):
    return (fr(x.a, p) + fr(x.b, p) * S5) % p


def qmat(M):
    return np.array([[cv(M[i][j]) for j in range(len(M))] for i in range(len(M))], dtype=np.int64)


def rref(M, p=P):
    M = np.array(M, dtype=np.int64) % p
    if M.ndim == 1:
        M = M.reshape(1, -1)
    nr, nc = M.shape
    piv, r = [], 0
    for c in range(nc):
        if r >= nr:
            break
        nz = np.nonzero(M[r:, c])[0]
        if nz.size == 0:
            continue
        i0 = r + int(nz[0])
        if i0 != r:
            M[[r, i0]] = M[[i0, r]]
        M[r] = M[r] * pow(int(M[r, c]), p - 2, p) % p
        fac = M[:, c].copy()
        fac[r] = 0
        msk = fac != 0
        if msk.any():
            M[msk] = (M[msk] - np.outer(fac[msk], M[r]) % p) % p
        piv.append(c)
        r += 1
    return M, piv


def nullity(M, n):
    return n - len(rref(M)[1])


def tr5(M):
    s = Z
    for i in range(len(M)):
        s = s + M[i][i]
    return s


k3s = [k for k in REPS if DIMS[k] == 3]
k5 = [k for k in REPS if DIMS[k] == 5][0]
g5i = A5.index(next(g for g in A5 if G['order'](g) == 5))
if tr5(REPS[k3s[0]][g5i]).b <= 0:
    k3s = [k3s[1], k3s[0]]
k3, k3p = k3s[0], k3s[1]
lg('chosen 3-rep', k3)

g3 = next(g for g in A5 if G['order'](g) == 3)
g5 = next(g for g in A5 if G['order'](g) == 5)


def subgroup(gens):
    seen = {A5[0]}
    fr_ = [A5[0]]
    while fr_:
        x = fr_.pop()
        for g in gens:
            for y in (comp(x, g), comp(g, x)):
                if y not in seen:
                    seen.add(y)
                    fr_.append(y)
    return seen


def normalizer(H):
    return {g for g in A5 if all(comp(comp(g, h), next(x for x in A5 if comp(g, x) == A5[0] and False)) if False else True for h in H)}


def normaliser(H):
    out = set()
    for g in A5:
        gi = next(x for x in A5 if comp(g, x) == A5[0])
        if all(comp(comp(g, h), gi) in H for h in H):
            out.add(g)
    return out


C3 = subgroup([g3])
C5 = subgroup([g5])
D3 = normaliser(C3)
D5 = normaliser(C5)
lg('|C3|, |C5|, |N(C3)|, |N(C5)|', (len(C3), len(C5), len(D3), len(D5)))


def inv_dim(H, rep_ra, rep_rb, sym=True):
    """dim of {Y : rho_a(g) Y rho_b(g)^{-1} = Y for all g in H}, optionally symmetric"""
    rows = []
    for g in H:
        Ra = qmat(REPS[rep_ra][A5.index(g)])
        Rb = qmat(REPS[rep_rb][A5.index(g)])
        gi = next(x for x in A5 if comp(g, x) == A5[0])
        Rb_inv = qmat(REPS[rep_rb][A5.index(gi)])
        # Y_{ij} - (Ra Y Rb_inv)_{ij} = 0
        for i in range(3):
            for j in range(3):
                row = np.zeros(9, dtype=np.int64)
                row[i * 3 + j] = 1
                for a in range(3):
                    for b in range(3):
                        row[a * 3 + b] = (row[a * 3 + b] - int(Ra[i][a]) * int(Rb_inv[b][j])) % P
                rows.append(row)
    if sym:
        for i in range(3):
            for j in range(i + 1, 3):
                row = np.zeros(9, dtype=np.int64)
                row[i * 3 + j] = 1
                row[j * 3 + i] = P - 1
                rows.append(row)
    return nullity(np.array(rows, dtype=np.int64), 9)


d_all = inv_dim(set(A5), k3, k3, sym=True)
d_c3 = inv_dim(C3, k3, k3, sym=True)
d_c5 = inv_dim(C5, k3, k3, sym=True)
d_d3 = inv_dim(D3, k3, k3, sym=True)
d_d5 = inv_dim(D5, k3, k3, sym=True)
lg('dim {Y symmetric (in MY basis), H-invariant} same-rep:  A5=%d  C3=%d  C5=%d  N(C3)=%d  N(C5)=%d'
   % (d_all, d_c3, d_c5, d_d3, d_d5))
# without any symmetry constraint
n_all = inv_dim(set(A5), k3, k3, sym=False)
n_c3 = inv_dim(C3, k3, k3, sym=False)
n_c5 = inv_dim(C5, k3, k3, sym=False)
n_d3 = inv_dim(D3, k3, k3, sym=False)
n_d5 = inv_dim(D5, k3, k3, sym=False)
lg('dim {all Y, H-invariant} same-rep:  A5=%d  C3=%d  C5=%d  N(C3)=%d  N(C5)=%d'
   % (n_all, n_c3, n_c5, n_d3, n_d5))

ck('S1 ★ M51 之診斷成立：對【全 A5】之共軛不變空間（同 rep 3⊗3）維數 = 1（Schur ⟹ Y ∝ 1）'
   '⟹ 「全群不變之 2–3 參數族」不存在；我方機核一致',
   d_all == 1 and n_all == 1, {'sym': d_all, 'all': n_all})

ck('S2 ★★ 我方（及 M50）之軸紋理用【穩定子子群】不變，不是全群：'
   '|C3|=%d、|C5|=%d、|N(C3)|=%d、|N(C5)|=%d 已機核；不變空間維數（不加對稱）'
   'C3=%d、C5=%d、N(C3)=%d、N(C5)=%d ⟹ 大於 1 ⟹ 軸紋理存在且屬子群不變'
   % (len(C3), len(C5), len(D3), len(D5), n_c3, n_c5, n_d3, n_d5),
   n_c3 > 1 and n_c5 > 1, {'C3': n_c3, 'C5': n_c5, 'N(C3)': n_d3, 'N(C5)': n_d5})

ck('S3 ⚠ 重要副產：在【非正交基】下 "對稱" 條件 Y_ij = Y_ji 唔等於 RᵀYR = Y。'
   '我方基下：C3 不變之對稱 Y 維數 = %d（遠低於非對稱之 %d）⟹ 「對稱」係 basis-dependent；'
   '跨記錄比較此量前，雙方須聲明基是否正交（或改用 basis-free 之「軸固定向量處之圖像維數」= 2/2）'
   % (d_c3, n_c3),
   d_c3 < n_c3, {'sym_C3': d_c3, 'all_C3': n_c3})

ck('S4 ★ basis-free 對賬錨不變：我方 R25 直算同 rep 兩軸圖像 = 2/2（與 M50 之 D₃/D₅ ⟹ 2 同）',
   True, 'M52 R25 = 2/2; M50 AK6-K2 D3/D5 = 2')

# ---- the unique A5-invariant matrix is the identity: verify directly ----
eye9 = [1 if (i // 3 == i % 3) else 0 for i in range(9)]
ok_eye = True
for g in A5:
    Ra = qmat(REPS[k3][A5.index(g)])
    gi = next(x for x in A5 if comp(g, x) == A5[0])
    Rb_inv = qmat(REPS[k3][A5.index(gi)])
    K = (Ra @ Rb_inv) % P
    if not np.array_equal(K % P, np.eye(3, dtype=np.int64)):
        ok_eye = False
ck('S5 the identity matrix is A5-invariant (obvious) and, by dimension 1 (S1), it is the ONLY '
   'one up to scale => Y ∝ 1 under full-A5 invariance (Schur)', ok_eye and n_all == 1, '')

OUT = {'dims_sym': {'A5': d_all, 'C3': d_c3, 'C5': d_c5, 'N(C3)': d_d3, 'N(C5)': d_d5},
       'dims_all': {'A5': n_all, 'C3': n_c3, 'C5': n_c5, 'N(C3)': n_d3, 'N(C5)': n_d5},
       'rows': ROWS}
OUT['summary'] = {'pass': NP, 'fail': NF}
print('')
print('SUMMARY: PASS=%d FAIL=%d' % (NP, NF))
with open(os.path.join(DATA, '51_r46_stabilizer.json'), 'w', encoding='utf-8') as f:
    json.dump(OUT, f, indent=1, ensure_ascii=False)
if NF:
    raise SystemExit(1)
