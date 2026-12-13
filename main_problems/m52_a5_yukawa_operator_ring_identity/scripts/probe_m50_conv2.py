import os, sys, importlib.util
REC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
M50 = os.path.join(os.path.dirname(REC), 'm50_field_theory_restart', 'scripts')
spec = importlib.util.spec_from_file_location('m50lib', os.path.join(M50, 'm50lib.py'))
L = importlib.util.module_from_spec(spec)
sys.modules['m50lib'] = L
spec.loader.exec_module(L)
Q5, ZERO, ONE = L.Q5, L.ZERO, L.ONE


def mt(A):
    return [[A[j][i] for j in range(len(A))] for i in range(len(A[0]))]


def mm(A, B):
    return [[sum((A[i][k] * B[k][j] for k in range(len(B))), ZERO) for j in range(len(B[0]))]
            for i in range(len(A))]


g3 = next(iter(L.LAB2C['3A']))
g5 = next(iter(L.LAB2C['5A']))
for tag, g in (('3A', g3), ('5A', g5)):
    A = L.R5[g]
    AT = mt(A)
    fs = L.fixed_space(g)
    rowsT = [[AT[i][j] - (ONE if i == j else ZERO) for j in range(5)] for i in range(5)]
    fsT = L.nullspace(rowsT, 5)
    same = False
    if len(fs) == 1 and len(fsT) == 1:
        same = all((fs[0][i] * fsT[0][j] - fs[0][j] * fsT[0][i]) == ZERO
                   for i in range(5) for j in range(5))
    print('%s: dim fix(R5)=%d dim fix(R5^T)=%d  same space? %s'
          % (tag, len(fs), len(fsT), same), flush=True)
    print('   fix(R5)   =', [str(x) for x in fs[0]], flush=True)
    print('   fix(R5^T) =', [str(x) for x in fsT[0]], flush=True)
    m_a = L.texture(fs[0])
    m_b = L.texture(fsT[0])
    print('   rank texture(fix R5)   =', L.rank_q5([L.flat(m) for m in m_a], 9), flush=True)
    print('   rank texture(fix R5^T) =', L.rank_q5([L.flat(m) for m in m_b], 9), flush=True)
    inv_a = sum(1 for m in m_a if mm(mm(mt(L.R3[g]), m), L.R3[g]) == m)
    inv_b = sum(1 for m in m_b if mm(mm(mt(L.R3[g]), m), L.R3[g]) == m)
    print('   rho^T Y rho = Y : for fix(R5) %d/3 ; for fix(R5^T) %d/3' % (inv_a, inv_b), flush=True)
    # equivariance identity with the transpose convention, generic phi
    phi = [Q5(c) for c in (1, 2, 3, 4, 5)]
    base = L.texture(phi)
    phi_t = [sum((mt(A)[i][j] * phi[j] for j in range(5)), ZERO) for i in range(5)]
    t2 = L.texture(phi_t)
    ok = sum(1 for k in range(3) if mm(mm(mt(L.R3[g]), base[k]), L.R3[g]) == t2[k])
    print('   generic equivariance with phi -> R5^T phi : %d/3 match rho^T Y rho' % ok, flush=True)
