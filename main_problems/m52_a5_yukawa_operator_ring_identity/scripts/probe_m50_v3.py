import os, sys, importlib.util
REC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
M50 = os.path.join(os.path.dirname(REC), 'm50_field_theory_restart', 'scripts')
spec = importlib.util.spec_from_file_location('m50lib', os.path.join(M50, 'm50lib.py'))
L = importlib.util.module_from_spec(spec)
sys.modules['m50lib'] = L
spec.loader.exec_module(L)

g3 = next(iter(L.LAB2C['3A']))
g5 = next(iter(L.LAB2C['5A']))
print('3A element order =', L.order(g3), '| 5A element order =', L.order(g5), flush=True)
V3 = L.fixed_space(g3)
V5 = L.fixed_space(g5)
print('dim fix(3A) =', len(V3), ' dim fix(5A) =', len(V5), flush=True)
v3 = V3[0]
v5 = V5[0]
print('v3 =', [str(x) for x in v3], flush=True)
print('v5 =', [str(x) for x in v5], flush=True)
# is v3 actually fixed by R5[g3] ?
for name, g, v in (('3A', g3, v3), ('5A', g5, v5)):
    w = [sum((L.R5[g][i][j] * v[j] for j in range(5)), L.ZERO) for i in range(5)]
    print('%s: R5[g] v == v ?' % name, all(w[i] == v[i] for i in range(5)), flush=True)
# is R3 orthogonal in their basis?
import itertools
def mt(A):
    return [[A[j][i] for j in range(len(A))] for i in range(len(A[0]))]
def mm(A, B):
    return [[sum((A[i][k] * B[k][j] for k in range(len(B))), L.ZERO) for j in range(len(B[0]))] for i in range(len(A))]
orth = all(mm(mt(L.R3[g]), L.R3[g]) == [[L.ONE if i == j else L.ZERO for j in range(3)] for i in range(3)] for g in L.A5)
print('R3 orthogonal in their basis ?', orth, flush=True)
print('R3[g3] =', [[str(x) for x in row] for row in L.R3[g3]], flush=True)
# rank at v3 and v5 by their own routines
m3 = L.texture(v3)
m5 = L.texture(v5)
print('rank texture(v3) =', L.rank_q5([L.flat(m) for m in m3], 9), flush=True)
print('rank texture(v5) =', L.rank_q5([L.flat(m) for m in m5], 9), flush=True)
print('num basis operators =', len(m3), flush=True)
# exact check: are the v3 matrices invariant under  rho^T Y rho ?
def cong(M, Y):
    return mm(mm(mt(M), Y), M)
for k, m in enumerate(m3):
    ok = (cong(L.R3[g3], m) == m)
    print('texture(v3)[%d] invariant under rho^T . rho ?' % k, ok, flush=True)
for k, m in enumerate(m5):
    ok = (cong(L.R3[g5], m) == m)
    print('texture(v5)[%d] invariant under rho^T . rho ?' % k, ok, flush=True)
