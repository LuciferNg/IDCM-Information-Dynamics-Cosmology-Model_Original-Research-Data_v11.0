#!/usr/bin/python3
# ⚠️ 本腳本之【證據】有缺陷、【判詞】成立 —— 見 docs/09_r4_correction.md（§一–§三）
# 原因：本腳本用 sp.cancel(f/det) 判「det 是否整除」，但係數含 √5 時 sympy【必須】
#       加 extension=True 才會約掉公因子；未加 ⟹ 得出【假分母】⟹ 證據不可用（見下面二次更正）。
# 本檔保留作記錄（logs/04 為當時輸出），結果【不得】再引用。
#
# ★ 二次更正（R4 最終，2026-12-20）：本檔【判詞成立】，僅【證據】不可用。
#   多種子 sweep（scripts/08 §A ＋ probe6）：(m=2,k=2) 之整除只在 ([1,0,2],[1,0,2]) 一組係數成立
#   （測度零巧合）；另兩組獨立有理種子皆【不整除】⟹ 泛型 = 真有理函數 ⟹ 樹級 see-saw 非算子。
#   ⟹ 本檔結論對；「denoms {1, deg=6}」錯（cancel 未加 extension=True 之假分母）。
#   正確證據 = 泛型多種子測試（docs/09_r4_correction.md §三）。
# M60 R2 -- 殘留：複合態 M_nu = -Y_D M_N^{-1} Y_D^T 本身係多項式抑或真有理函數？
# Decisive question: does det(M_N) divide the numerator Y_D adj(M_N) Y_D^T ?
# Exact: sympy over Q(sqrt5)[x0..x4]; no floats.
import os
import json
import importlib.util

import sympy as sp

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(HERE, 'data')
_spec = importlib.util.spec_from_file_location('a5lib', os.path.join(HERE, 'scripts', '00_a5lib.py'))
L = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(L)

NP = 0
NF = 0
ROWS = []


def ck(tag, ok, detail=''):
    global NP, NF
    ok = bool(ok)
    NP += 1 if ok else 0
    NF += 0 if ok else 1
    print(('[PASS] ' if ok else '[FAIL] ') + tag + ((' | ' + str(detail)) if detail != '' else ''))
    ROWS.append({'gate': tag, 'ok': ok, 'detail': str(detail)})


def to_sp(x):
    a, b = x.a, x.b
    return sp.Rational(a.numerator, a.denominator) + sp.Rational(b.numerator, b.denominator) * sp.sqrt(5)


XS = sp.symbols('x0:5')


def build(space_key, rl, rn, m, sym, coefs):
    basis, entries, mons, ok = L.yukawa_space(rl, rn, '5', m, sym=sym)
    assert ok, 'space not invariant'
    di = dj = 3
    M = [[sp.Integer(0)] * dj for _ in range(di)]
    for n, (i, j) in enumerate(entries):
        val = sp.Integer(0)
        for s in range(len(mons)):
            cf = sum((to_sp(basis[k][n * len(mons) + s]) * sp.Integer(coefs[k]) for k in range(len(basis))),
                     sp.Integer(0))
            mono = sp.Integer(1)
            for kk in range(5):
                mono *= XS[kk] ** mons[s][kk]
            val += cf * mono
        M[i][j] += sp.expand(val)
        if sym and i != j:
            M[j][i] += sp.expand(val)
    return M, len(basis)


def deg(p):
    p = sp.expand(p)
    if p == 0:
        return -1
    return max(sp.Poly(t, *XS).total_degree() for t in sp.Add.make_args(p))


def composite(YD, MN):
    """returns (M_nu, numerator, det, is_polynomial, denominators)"""
    Yd = sp.Matrix(YD)
    Mn = sp.Matrix(MN)
    d = sp.expand(Mn.det())
    adj = Mn.adjugate()
    num = sp.expand(-(Yd * adj * Yd.T))
    dens = set()
    poly = True
    MVl = [[sp.Integer(0)] * 3 for _ in range(3)]
    for i in range(3):
        for j in range(3):
            q = sp.cancel(sp.together(num[i, j] / d))
            numr, denr = sp.fraction(q)
            denr = sp.simplify(denr)
            if denr == 1:
                dens.add('1')
            else:
                poly = False
                dens.add('deg=%d' % max(sp.Poly(t, *XS).total_degree() for t in sp.Add.make_args(denr)))
            MVl[i][j] = numr
    return MVl, num, d, poly, dens


CASES = [
    ('S', 1, 0, '3', '3', 1, '3', '3', 0, [1], [1]),
    ('S', 2, 0, '3', '3', 2, '3', '3', 0, [1, 0, 2], [1]),
    ('S', 1, 2, '3', '3', 1, '3', '3', 2, [1], [1, 0, 2]),
    ('S', 2, 2, '3', '3', 2, '3', '3', 2, [1, 0, 2], [1, 0, 2]),
    ('C', 2, 2, '3', '3p', 2, '3p', '3p', 2, [1, 0, 2], [1, 0, 2]),
]
BLOB = {}
for (fork, m, k, rl, rn, mm, nl, nn, kk, cD, cM) in CASES:
    YD, dD = build(None, rl, rn, mm, False, cD)
    MN, dN = build(None, nl, nn, kk, True, cM)
    dY = max(deg(x) for row in YD for x in row)
    dM = max(deg(x) for row in MN for x in row)
    MV, num, det, ispoly, dens = composite(YD, MN)
    dnum = max(deg(x) for x in num)
    ddet = deg(det)
    key = '%s_m%d_k%d' % (fork, m, k)
    BLOB[key] = {'m': m, 'k': k, 'p': 2 * m - k, 'deg_Y_D': dY, 'deg_M_N': dM, 'deg_numerator': dnum,
                 'deg_det': ddet, 'is_polynomial': ispoly, 'denominators': sorted(dens),
                 'dim_D': dD, 'dim_N': dN}
    print('[INFO] %s : p=2m-k=%d | deg Y_D=%s deg M_N=%s deg num=%s deg det=%s | polynomial=%s | denoms=%s'
          % (key, 2 * m - k, dY, dM, dnum, ddet, ispoly, sorted(dens)))

_h = [v['deg_Y_D'] == v['m'] and v['deg_M_N'] == v['k'] for v in BLOB.values()]
ck('R2-1 deg Y_D = m and deg M_N = k exactly for every branch (homogeneity, symbolic phi)', all(_h),
   {k: (v['deg_Y_D'], v['m'], v['deg_M_N'], v['k']) for k, v in BLOB.items()})
ck('R2-2 deg(det M_N) = 3k (k=0 -> 0, k=2 -> 6)', all(
    (v['deg_det'] == 3 * int(k.split('_k')[1])) for k, v in BLOB.items()),
   {k: v['deg_det'] for k, v in BLOB.items()})
ck('R2-3 deg(numerator) = 2m + 2k for every branch', all(
    v['deg_numerator'] == 2 * v['m'] + 2 * v['k'] for k, v in BLOB.items()),
   {k: (v['deg_numerator'], 2 * v['m'] + 2 * v['k']) for k, v in BLOB.items()})

polycases = [k for k, v in BLOB.items() if v['is_polynomial']]
nonpoly = [k for k, v in BLOB.items() if not v['is_polynomial']]
print('')
print('[INFO] polynomial branches:', polycases)
print('[INFO] rational (non-polynomial) branches:', nonpoly)

ck('R2-4 the composite object is NOT generically a polynomial in phi for k >= 1 (det(M_N) does not divide '
   'the numerator) -- i.e. the see-saw M_nu is a genuine RATIONAL object, outside the polynomial '
   'operator algebra of degree p', all(not BLOB[k]['is_polynomial'] for k in BLOB if k.endswith('_k2')),
   {k: BLOB[k]['is_polynomial'] for k in BLOB})
ck('R2-5 the k=0 branches (M_N = c*B, degree 0, det constant) ARE polynomial of degree 2m -- there the '
   'see-saw literally lands inside the direct channel space at degree 2m',
   all(BLOB[k]['is_polynomial'] for k in BLOB if k.endswith('_k0')),
   {k: (BLOB[k]['deg_numerator'], BLOB[k]['deg_det']) for k in BLOB if k.endswith('_k0')})

print('')
print('SUMMARY: PASS=%d FAIL=%d' % (NP, NF))
os.makedirs(DATA, exist_ok=True)
with open(os.path.join(DATA, '04_r2_composite.json'), 'w') as f:
    json.dump({'rows': ROWS, 'summary': {'pass': NP, 'fail': NF}, 'cases': BLOB}, f, indent=1,
              ensure_ascii=False, default=str)
if NF:
    raise SystemExit(1)