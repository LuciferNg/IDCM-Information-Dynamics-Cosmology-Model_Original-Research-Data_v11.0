import os, sys
REC = os.path.expanduser('~/Projects/IDCM-Original/IDCM-v11.0--Reality-Architecture/main_problems/m52_a5_yukawa_operator_ring_identity')
src = open(os.path.join(REC, 'scripts', '01_r1_operator_set.py')).read()
head = src.split('# G12:')[0]
ns = {'__name__': '__probe__', '__file__': os.path.join(REC, 'scripts', '01_r1_operator_set.py')}
exec(compile(head, 'r1_head', 'exec'), ns)
g = ns
Q5 = g['Q5']; mzero = g['mzero']; mtr = g['mtr']; minvT = g['minvT']
mons = g['monomials'](5, 2)
nm = len(mons)
A = g['monomial_rep'](g['REPS']['5'], 5, 2, mons)
Mr = g['REPS']['3']
dr = ds = 3
dim = nm * dr * ds


def T_mat(gi):
    T = mzero(dim, dim)
    MrT = minvT(Mr[gi])
    MsT = minvT(Mr[gi])
    for s2 in range(nm):
        for i2 in range(dr):
            for j2 in range(ds):
                col = (s2 * dr + i2) * ds + j2
                for s in range(nm):
                    a1 = A[gi][s][s2]
                    if a1.is_zero():
                        continue
                    for i in range(dr):
                        a2 = a1 * MrT[i][i2]
                        if a2.is_zero():
                            continue
                        for j in range(ds):
                            if not MsT[j][j2].is_zero():
                                T[(s * dr + i) * ds + j][col] = T[(s * dr + i) * ds + j][col] + a2 * MsT[j][j2]
    return T


rows = []
for gi in (1, 15):
    T = T_mat(gi)
    for r in range(dim):
        row = list(T[r])
        row[r] = row[r] - g['O']
        rows.append(row)
bas = g['nullspace'](rows)
print('dim basis', len(bas), flush=True)
bad = []
for gi in range(60):
    T = T_mat(gi)
    for k, v in enumerate(bas):
        y = [sum((T[r][c] * v[c] for c in range(dim)), g['Z']) for r in range(dim)]
        if any(y[r] != v[r] for r in range(dim)):
            bad.append((gi, k))
print('violating (g, op) count =', len(bad), 'first 8 =', bad[:8], flush=True)
# is T a homomorphism / anti-homomorphism on a few pairs?
for t in range(4):
    gi, gj = (t * 7) % 60, (t * 13) % 60
    gh = g['A5'].index(g['comp'](g['A5'][gi], g['A5'][gj]))
    hom = g['meq'](g['mmul'](T_mat(gi), T_mat(gj)), T_mat(gh))
    anti = g['meq'](g['mmul'](T_mat(gi), T_mat(gj)), T_mat(g['A5'].index(g['comp'](g['A5'][gj], g['A5'][gi]))))
    print('pair', (gi, gj), 'hom', hom, 'anti', anti, flush=True)
