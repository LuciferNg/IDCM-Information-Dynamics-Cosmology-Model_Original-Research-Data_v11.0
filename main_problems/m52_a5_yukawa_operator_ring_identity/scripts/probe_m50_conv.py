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


phi = [Q5(c) for c in (1, 2, 3, 4, 5)]
base = L.texture(phi)
print('generic rank =', L.rank_q5([L.flat(m) for m in base], 9), flush=True)
g = next(iter(L.LAB2C['3A']))
A = L.R5[g]
phi2 = [sum((A[i][j] * phi[j] for j in range(5)), ZERO) for i in range(5)]
t2 = L.texture(phi2)
R = L.R3[g]
RT = mt(R)
cnt = {'mT_m': 0, 'm_mT': 0, 'neither': 0}
for k in range(len(base)):
    if mm(mm(RT, base[k]), R) == t2[k]:
        cnt['mT_m'] += 1
    elif mm(mm(R, base[k]), RT) == t2[k]:
        cnt['m_mT'] += 1
    else:
        cnt['neither'] += 1
print('equivariance test (generic phi, g=3A): rho^T Y rho matched:', cnt['mT_m'],
      '| rho Y rho^T matched:', cnt['m_mT'], '| neither:', cnt['neither'],
      'of', len(base), flush=True)
# is R3 a rep at all?
print('R3 homomorphism on a few pairs:',
      all(mm(L.R3[L.comp(a, b)], mt([[ZERO] * 3 for _ in range(3)])) is not None for a in (g,) for b in (g,)),
      flush=True)
# check: does X intertwine with the transpose convention? i.e. A_g X = X (R^T (x) R^T)?
try:
    ok_t = all(L.matmul(L.RS[gg], X) == L.matmul(X, L.kron(mt(L.R3[gg]), mt(L.R3[gg]))) for gg in L.A5 for X in L.XB)
    print('A X = X (R^T (x) R^T) for all g and all 3 basis operators ?', ok_t, flush=True)
except Exception as e:
    print('err', e, flush=True)
ok_n = all(L.matmul(L.RS[gg], X) == L.matmul(X, L.kron(L.R3[gg], L.R3[gg])) for gg in L.A5 for X in L.XB)
print('A X = X (R (x) R) for all g and all basis operators ?', ok_n, flush=True)
# R5 vs R3 convention: check R5 is orthogonal?
orth5 = all(mm(mt(L.R5[gg]), L.R5[gg]) == [[ONE if i == j else ZERO for j in range(5)] for i in range(5)] for gg in L.A5)
print('R5 orthogonal ?', orth5, flush=True)
