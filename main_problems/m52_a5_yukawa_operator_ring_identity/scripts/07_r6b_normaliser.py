#!/usr/bin/python3
# M52 R6b -- clarify the 5/3 vs 10/6 point: are the measured stabilisers exactly the normalisers?
import os, json, io, contextlib

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S1 = os.path.join(HERE, 'scripts', '01_r1_operator_set.py')
src = open(S1).read()
ns = {'__name__': '__r1head__', '__file__': S1, '__package__': None}
buf = io.StringIO()
with contextlib.redirect_stdout(buf):
    exec(compile(src.split('# G12:')[0], 'r1_head', 'exec'), ns)
G = ns
Q5, Z, O, qstr = G['Q5'], G['Z'], G['O'], G['qstr']
rank, nullspace, mtr = G['rank'], G['nullspace'], G['mtr']
A5, REPS, DIMS = G['A5'], G['REPS'], G['DIMS']
comp, pinv, power, order, IDENT = G['comp'], G['pinv'], G['power'], G['order'], G['IDENT']

NP = 0
NF = 0


def ck(tag, ok, detail=''):
    global NP, NF
    ok = bool(ok)
    NP += 1 if ok else 0
    NF += 0 if ok else 1
    print(('[PASS] ' if ok else '[FAIL] ') + tag + ((' | ' + str(detail)) if detail != '' else ''))


lg = lambda t, d='': print('[INFO] ' + t + ((' | ' + str(d)) if d != '' else ''))
R5 = REPS['5']


def act(g, v):
    return [sum((R5[g][i][j] * v[j] for j in range(5)), Z) for i in range(5)]


def fixed_vec(gi):
    rows = []
    for r in range(5):
        row = list(R5[gi][r])
        row[r] = row[r] - O
        rows.append(row)
    return nullspace(rows)


g5i = A5.index(next(p for p in A5 if order(p) == 5))
g3i = A5.index(next(p for p in A5 if order(p) == 3))
V5AX = fixed_vec(g5i)[0]
V3AX = fixed_vec(g3i)[0]

stab5 = sorted(g for g in range(60) if all(act(g, V5AX)[i] == V5AX[i] for i in range(5)))
stab3 = sorted(g for g in range(60) if all(act(g, V3AX)[i] == V3AX[i] for i in range(5)))

# normaliser of the cyclic subgroup <g>
cyc5 = {A5.index(power(A5[g5i], k)) for k in range(5)}
cyc3 = {A5.index(power(A5[g3i], k)) for k in range(3)}


def normaliser(cyc):
    out = set()
    for hi in range(60):
        h = A5[hi]
        hi_ = pinv(h)
        ok = True
        for c in cyc:
            if A5.index(comp(comp(h, A5[c]), hi_)) not in cyc:
                ok = False
                break
        if ok:
            out.add(hi)
    return sorted(out)


N5 = normaliser(cyc5)
N3 = normaliser(cyc3)
lg('|stab(v5)|, |N(<g5>)|', (len(stab5), len(N5)))
lg('|stab(v3)|, |N(<g3>)|', (len(stab3), len(N3)))
ck('stab(v5) is EXACTLY the normaliser N(<g5>) (same element set)', stab5 == N5, '')
ck('stab(v3) is EXACTLY the normaliser N(<g3>) (same element set)', stab3 == N3, '')
ck('index [N(<g>):<g>] = 2 in both cases (the ratio 10/6 vs 5/3 is structural, not a scale slip)',
   len(N5) == 2 * len(cyc5) and len(N3) == 2 * len(cyc3),
   (len(N5) / len(cyc5), len(N3) / len(cyc3)))

# orbit sizes and the sign question
orb5 = {tuple(act(g, V5AX)) for g in range(60)}
orb5n = {tuple(-x for x in act(g, V5AX)) for g in range(60)}
lg('|orbit(v5)|, |orbit(-v5)|, -v5 in orbit(v5)?', (len(orb5), len(orb5n), tuple(-x for x in V5AX) in orb5))
ck('orbit sizes are 6 (60/10) and -v5 lies in a DIFFERENT orbit of the same size '
   '(=> |phi| and -|phi| are not A5-equivalent)', len(orb5) == 6 and len(orb5n) == 6
   and tuple(-x for x in V5AX) not in orb5, len(orb5))

# chirality: fixed vectors of a 5A and a 5B element
g5b = next(g for g in A5 if order(g) == 5 and g not in {A5[c] for c in cyc5})
V5B = fixed_vec(A5.index(g5b))[0]


def proportional(a, b):
    if all(x.is_zero() for x in a) or all(x.is_zero() for x in b):
        return False
    k = next(i for i in range(5) if not a[i].is_zero())
    k2 = next((i for i in range(5) if not b[i].is_zero()), None)
    if k2 is None:
        return False
    lam = a[k] / b[k2]
    return all(a[i] == lam * b[i] for i in range(5))


ck('the 5A-axis and 5B-axis vectors are NOT proportional (the two chiralities give distinct VEVs)',
   not proportional(V5AX, V5B), '')

print('')
print('SUMMARY: PASS=%d FAIL=%d' % (NP, NF))
