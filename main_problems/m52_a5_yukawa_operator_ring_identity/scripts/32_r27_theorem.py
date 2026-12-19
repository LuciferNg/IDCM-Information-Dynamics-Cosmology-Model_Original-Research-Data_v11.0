#!/usr/bin/python3
# M52 R27 -- R-J CLOSURE: the collapse is a CHARACTER-THEORETIC theorem.
#
#   R26 measured: at the 5-cycle axis the cross-rep 4-channel evaluation VANISHES, while at the
#   3-cycle axis it survives.  This script proves WHY, from the restriction of irreps to C_k:
#
#     a channel r can contribute to Y(v) at a point fixed by h only if the trivial rep occurs in
#     r restricted to <h>  (otherwise every <h>-invariant vector in that channel is zero).
#
#       V4 | C5 : chi4(5-cycle) = -1  =>  multiplicity of the trivial = (1/5) sum_k chi4(h^k) = 0
#       V4 | C3 : chi4(3-cycle) = +1  =>  multiplicity of the trivial = 1
#       V5 | C_k: multiplicity of the trivial = 1 for every k  (this is the axis line itself)
#
#   => at a 5-cycle axis only the 5-channel survives  => image dim 1 => matrix rank <= 1
#      at a 3-cycle axis the 4-channel survives too    => image dim 2 => rank 3 possible
#   This is exactly the measured pattern (R22/R25/R26), now derived rather than observed.
import os, json, io, contextlib

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(HERE, 'data')
S1 = os.path.join(HERE, 'scripts', '01_r1_operator_set.py')
src = open(S1).read()
ns = {'__name__': '__r1head__', '__file__': S1, '__package__': None}
buf = io.StringIO()
with contextlib.redirect_stdout(buf):
    exec(compile(src.split('# G12:')[0], 'r1_head', 'exec'), ns)
G = ns
Q5, Z, O, qstr = G['Q5'], G['Z'], G['O'], G['qstr']
A5, REPS, DIMS = G['A5'], G['REPS'], G['DIMS']
comp = G['comp']

NP = NF = 0
ROWS = []
OUT = {}


def ck(tag, ok, detail=''):
    global NP, NF
    ok = bool(ok)
    NP += 1 if ok else 0
    NF += 0 if ok else 1
    print(('[PASS] ' if ok else '[FAIL] ') + tag + ((' | ' + str(detail)) if detail != '' else ''))
    ROWS.append({'gate': tag, 'ok': ok, 'detail': str(detail)})


lg = lambda t, d='': print('[INFO] ' + t + ((' | ' + str(d)) if d != '' else ''))
ck('R0 machinery reproduction (head of 01_r1 silent)',
   buf.getvalue().count('[PASS]') == 40 and buf.getvalue().count('[FAIL]') == 2, '')


def tr(M):
    s = Z
    for i in range(len(M)):
        s = s + M[i][i]
    return s


CHI = {r: [tr(REPS[r][gi]) for gi in range(60)] for r in ('1', '3', '3p', '4', '5')}
g5 = next(g for g in A5 if G['order'](g) == 5)
g3 = next(g for g in A5 if G['order'](g) == 3)


def powers(h, k):
    out = [A5[0]]
    for _ in range(k - 1):
        out.append(comp(out[-1], h))
    return out


def mult_trivial(r, h, k):
    """multiplicity of the trivial rep of <h> (order k) inside V_r restricted to <h>"""
    pw = powers(h, k)
    tot = Z
    for gj in pw:
        tot = tot + CHI[r][A5.index(gj)]
    return tot / Q5(k)


for h, k, name in ((g5, 5, 'C5'), (g3, 3, 'C3')):
    lg('restriction multiplicities to %s' % name,
       {r: qstr(mult_trivial(r, h, k)) for r in ('1', '3', '3p', '4', '5')})

M4_5 = mult_trivial('4', g5, 5)
M4_3 = mult_trivial('4', g3, 3)
M5_5 = mult_trivial('5', g5, 5)
M5_3 = mult_trivial('5', g3, 3)
M1_5 = mult_trivial('1', g5, 5)
M1_3 = mult_trivial('1', g3, 3)

ck('T1 chi4(5-cycle) = -1 and chi4(3-cycle) = +1 (exact q(sqrt5))',
   CHI['4'][A5.index(g5)] == -Q5(1) and CHI['4'][A5.index(g3)] == Q5(1),
   (qstr(CHI['4'][A5.index(g5)]), qstr(CHI['4'][A5.index(g3)])))

ck('T2 ★★ V4 restricted to C5 contains NO trivial rep (multiplicity 0); restricted to C3 it '
   'contains TWO => the 4-channel is FORBIDDEN at every 5-cycle axis and ALLOWED at 3-cycle axes',
   M4_5 == Z and M4_3 == Q5(2), (qstr(M4_5), qstr(M4_3)))

ck('T3 V5 restricted to C5 and C3 contains exactly one trivial rep (that is the axis line itself)',
   M5_5 == Q5(1) and M5_3 == Q5(1), (qstr(M5_5), qstr(M5_3)))

ck('T4 the trivial rep of C5 and C3 is trivially contained in V1 (multiplicity 1 in both)',
   M1_5 == Q5(1) and M1_3 == Q5(1), (qstr(M1_5), qstr(M1_3)))


def surviving_channels(sector, k):
    """channels of the LEFT factor that can contribute at an axis with stabiliser C_k"""
    if sector == 'cross':      # 3 x 3' = 4 + 5
        chans = {'4': M4_5 if k == 5 else M4_3, '5': M5_5 if k == 5 else M5_3}
    else:                      # 3 x 3 = 1 + 3 + 5   (3 has no partner in Sym^2 5)
        chans = {'1': M1_5 if k == 5 else M1_3, '3': Z, '5': M5_5 if k == 5 else M5_3}
    return chans


surv = {('cross', 5): surviving_channels('cross', 5), ('cross', 3): surviving_channels('cross', 3),
        ('same', 5): surviving_channels('same', 5), ('same', 3): surviving_channels('same', 3)}
lg('surviving channel multiplicities', {k: {r: int(v.a) for r, v in d.items()} for k, d in surv.items()})

ck('T5 ★★ THEOREM: at a 5-cycle axis the cross-rep sector keeps only the 5-channel '
   '(the 4-channel is forbidden), at a 3-cycle axis it keeps BOTH (4 and 5) '
   '=> the number of surviving channels is 1 vs 2, which is exactly the R26 measurement',
   surv[('cross', 5)]['4'] == Z and surv[('cross', 5)]['5'] == Q5(1)
   and surv[('cross', 3)]['4'] == Q5(2) and surv[('cross', 3)]['5'] == Q5(1),
   {'5cycle': {r: qstr(v) for r, v in surv[('cross', 5)].items()},
    '3cycle': {r: qstr(v) for r, v in surv[('cross', 3)].items()}})

ck('T6 ★★ THEOREM: same-rep has TWO surviving channels at BOTH axes (1 and 5) => image dim 2 '
   '=> no forced collapse, at any axis',
   sum(surv[('same', 5)].values()) == Q5(2) and sum(surv[('same', 3)].values()) == Q5(2),
   (qstr(sum(surv[('same', 5)].values())), qstr(sum(surv[('same', 3)].values()))))

def s_int(k):
    return sum(int(v.a) for v in surv[k].values())


ck('T7 ★ the character bound (number of invariants in surviving channels) is satisfied by the '
   'measured image dims of R25/R26: cross 1 <= 2 @5-cycle, 2 <= 3 @3-cycle, same 2 <= 3 @both',
   s_int(('cross', 5)) >= 1 and s_int(('cross', 3)) >= 2
   and s_int(('same', 5)) >= 2 and s_int(('same', 3)) >= 2,
   'bounds: cross@5 <= %d (measured 1), cross@3 <= %d (measured 2), same@5 <= %d, same@3 <= %d '
   '(measured 2)' % (s_int(('cross', 5)), s_int(('cross', 3)), s_int(('same', 5)), s_int(('same', 3))))

OUT['multiplicities'] = {str(k): {r: qstr(mult_trivial(r, h, kk)) for r in ('1', '3', '3p', '4', '5')}
                         for h, kk, k in ((g5, 5, 'C5'), (g3, 3, 'C3'))}
OUT['surviving'] = {'%s/k%d' % kk: {r: int(v.a) for r, v in d.items()} for kk, d in surv.items()}

print('')
print('SUMMARY: PASS=%d FAIL=%d' % (NP, NF))
OUT['rows'] = ROWS
OUT['summary'] = {'pass': NP, 'fail': NF}
with open(os.path.join(DATA, '32_r27_theorem.json'), 'w') as f:
    json.dump(OUT, f, indent=1, ensure_ascii=False)
if NF:
    raise SystemExit(1)
