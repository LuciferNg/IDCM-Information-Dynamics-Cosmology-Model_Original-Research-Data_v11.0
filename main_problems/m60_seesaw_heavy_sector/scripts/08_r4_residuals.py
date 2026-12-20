#!/usr/bin/python3
# M60 R4 canonical (v7) -- 一次過裁齊六個 (m,k) 之「M_ν 是否多項式」，並附 NQ1 疇壁界階梯。
#
# [A] 逐 case 判 det(M_N) | 分子：
#       k ≤ 3：exact sp.rem（多變數單除式餘式，ℚ(√5)），一元素不整除即短路（矩陣級已足證）。
#       k = 4：exact 多變數除法成本過高（deg 12）⟹ 改用【切片否證】：
#              若五元上整除，則任意有理切片 x1..x4=常數 後一元仍整除；
#              反之見非零一元餘式 ⟹ 五元上【不】整除（單向嚴格）。切片矩陣【直接建構】，不做五元展開。
# [B] 可整除者：以 sp.div 取商 Q，驗 deg Q = p = 2m−k，並【點態】驗 Q(pt) = −Y_D M_N⁻¹ Y_Dᵀ(pt)
#      （★ 不用 M_N·Q = −Y_D Y_Dᵀ —— 該式需 M_N 與 Y_D 交換，一般不成）。
# [S] 泛型性：對 (2,2) 用【兩組獨立有理係數種子】重測 ⟹ 判「整除」係恆等式抑或測度零巧合。
# [C] R2 之工具 bug 重現（cancel 缺 extension=True 留假分母）。
# [D] NQ1：疇壁界可否由 IDCM 自身能量預算給出。
import os
import time
import json
import random
import importlib.util

import mpmath as mp
import sympy as sp

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(HERE, 'data')
_spec = importlib.util.spec_from_file_location('a5lib', os.path.join(HERE, 'scripts', '00_a5lib.py'))
L = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(L)

NP = 0
NF = 0
ROWS = []
XS = sp.symbols('x0:5')
X0 = XS[0]


def ck(tag, ok, detail=''):
    global NP, NF
    ok = bool(ok)
    NP += 1 if ok else 0
    NF += 0 if ok else 1
    print(('[PASS] ' if ok else '[FAIL] ') + tag + ((' | ' + str(detail)) if detail != '' else ''), flush=True)
    ROWS.append({'gate': tag, 'ok': ok, 'detail': str(detail)})


def to_sp(x):
    a, b = x.a, x.b
    return sp.Rational(a.numerator, a.denominator) + sp.Rational(b.numerator, b.denominator) * sp.sqrt(5)


def build(rl, rn, m, sym, seed, slice_pt=None):
    """slice_pt = {index 1..4: Rational} ⟹ 直接建構一元切片（避免五元展開）"""
    basis, entries, mons_, ok = L.yukawa_space(rl, rn, '5', m, sym=sym)
    assert ok
    nb = len(basis)
    coefs = (list(seed) + [0] * nb)[:nb]
    M = [[sp.Integer(0)] * 3 for _ in range(3)]
    for n, (i, j) in enumerate(entries):
        val = sp.Integer(0)
        for s in range(len(mons_)):
            cf = sum((to_sp(basis[k][n * len(mons_) + s]) * sp.Integer(coefs[k]) for k in range(nb)),
                     sp.Integer(0))
            if cf == 0:
                continue
            ex = mons_[s]
            if slice_pt is None:
                mono = sp.Integer(1)
                for kk in range(5):
                    mono *= XS[kk] ** ex[kk]
            else:
                mono = X0 ** ex[0]
                for kk in range(1, 5):
                    if ex[kk]:
                        mono *= slice_pt[kk] ** ex[kk]
            val += cf * mono
        M[i][j] += sp.expand(val)
        if sym and i != j:
            M[j][i] += sp.expand(val)
    return M


def big_poly_expand(num, det):
    return sp.expand(num), sp.expand(det)


# ================================================================ [D] NQ1
print('=' * 92, flush=True)
print('[D] NQ1 -- 疇壁界：IDCM 自身能量預算 vs 外部 CMB 界', flush=True)
print('=' * 92, flush=True)
mp.mp.dps = 30
H0, MPl = mp.mpf('1.4376e-42'), mp.mpf('1.220910e19')
OmL = mp.mpf(41) / 60
sig = mp.mpf('35.15211') / 1000
rho_c = 3 * H0 ** 2 * MPl ** 2 / (8 * mp.pi)
t0 = 1 / H0
print('[INFO] H0=%s GeV | Ω_Λ=41/60 | ρ_crit=%s GeV⁴ | t0=%s GeV⁻¹'
      % (mp.nstr(H0, 6), mp.nstr(rho_c, 6), mp.nstr(t0, 6)), flush=True)


def s13(frac, A=1):
    return mp.root(frac * rho_c * t0 / A, 3) * 1000


LAD = [('① 壁≤ρ_crit（Ω_wall<1，最弱）', mp.mpf(1)),
       ('② 壁≤ρ_Λ（Ω_wall<41/60）', OmL),
       ('③ Ω_wall<0.01', mp.mpf('0.01')),
       ('④ CMB/BK18（外部 0.81 MeV）', None)]
ratios = {}
for name, frac in LAD:
    b = mp.mpf('0.81') if frac is None else s13(frac)
    r_ = sig * 1000 / b
    ratios[name] = (b, r_, r_ ** -6)
    print('[INFO] %-30s 上限 %8s MeV | 超界 %7s 倍 | 逃逸需 c< %s'
          % (name, mp.nstr(b, 6), mp.nstr(r_, 5), mp.nstr(r_ ** -6, 4)), flush=True)
A08 = {}
for name, frac in LAD[:3]:
    A08[name] = sig * 1000 / s13(frac, A=mp.mpf('0.8'))
    print('[INFO]   (A_DW=0.8) %-18s 超界 %7s 倍' % (name, mp.nstr(A08[name], 5)), flush=True)
rr = [ratios[n][1] for n, _ in LAD]
ck('D-1 四界單調', rr[0] < rr[1] < rr[2] < rr[3], [mp.nstr(x, 4) for x in rr])
ck('D-2 ★ 最弱界已判死（超 %.2f 倍）⟹ 判死不依賴 CMB 界' % float(rr[0]), rr[0] > 1, mp.nstr(rr[0], 4))
ck('D-3 A_DW=0.8 仍 >1（超 %.2f 倍）' % float(A08[LAD[0][0]]), A08[LAD[0][0]] > 1, mp.nstr(A08[LAD[0][0]], 4))
ck('D-4 IDCM 自身真空能界亦可判死（超 %.2f 倍）' % float(rr[1]), rr[1] > 1, mp.nstr(rr[1], 4))
ck('D-5 43.4× 屬外部界；結構自足界 1.19–1.35 倍', rr[3] > 40, (mp.nstr(rr[0], 4), mp.nstr(rr[1], 4)))
print('[INFO] σ=35.152 MeV、A=1 ⟹ 今日 Ω_wall = %s（超臨界）' % mp.nstr(rr[0] ** 3, 4), flush=True)

# ================================================================ [A]+[B]
print('', flush=True)
print('=' * 92, flush=True)
print('[A] det(M_N) 是否整除分子？（k≤3 exact sp.rem；k=4 切片否證）', flush=True)
print('=' * 92, flush=True)
CASES = [(1, 0), (1, 2), (2, 0), (2, 2), (2, 3), (2, 4)]
ENT = [(0, 0), (0, 1), (1, 1), (0, 2), (1, 2), (2, 2)]
TAB = {}
rnd = random.Random(777)
for (m, k) in CASES:
    t0_ = time.time()
    p = 2 * m - k
    key = 'm%d_k%d' % (m, k)
    if 3 * k >= 12:                              # k = 4：切片否證
        hit = None
        for (i, j) in ENT:
            for _t in range(4):
                pt = {t: sp.Rational(rnd.randint(1, 7), rnd.randint(1, 5)) for t in range(1, 5)}
                YD = sp.Matrix(build('3', '3', m, False, [1, 0, 2], slice_pt=pt))
                MN = sp.Matrix(build('3', '3', k, True, [1, 0, 2, 1, 3, 0, 1, 2, 0, 1], slice_pt=pt))
                d1 = sp.Poly(sp.expand(MN.det()), X0)
                if d1.is_zero:
                    continue
                n1 = sp.Poly(sp.expand(-(YD * MN.adjugate() * YD.T)[i, j]), X0)
                _q, r1 = n1.div(d1)
                if not r1.is_zero:
                    hit = ('%d%d' % (i, j), 1 + r1.degree(), _t)
                    break
            if hit:
                break
        TAB[key] = {'p': p, 'polynomial': hit is None, 'method': 'slice',
                    'witness': hit, 'secs': round(time.time() - t0_, 1)}
        print('[INFO] m=%d k=%d p=%d ⟹ %s%s [%.0fs]'
              % (m, k, p, '非多項式（切片否證：元素 %s 餘式次數 %d）' % (hit[0], hit[1]) if hit
                 else '未能否證（與整除相容）', '', time.time() - t0_), flush=True)
        continue
    YD = sp.Matrix(build('3', '3', m, False, [1, 0, 2]))
    MN = sp.Matrix(build('3', '3', k, True, [1, 0, 2, 1, 3, 0, 1, 2, 0, 1]))
    det = sp.expand(MN.det())
    if det == 0:
        TAB[key] = {'p': p, 'det_zero': True}
        print('[INFO] m=%d k=%d det=0 退化' % (m, k), flush=True)
        continue
    num = sp.expand(-(YD * MN.adjugate() * YD.T))
    per = {}
    for (i, j) in ENT:
        r = sp.rem(sp.expand(num[i, j]), det, *XS)
        per['%d%d' % (i, j)] = bool(sp.simplify(r) == 0)
        print('    m=%d k=%d (%d,%d) rem==0: %-5s' % (m, k, i, j, per['%d%d' % (i, j)]), flush=True)
        if not per['%d%d' % (i, j)]:
            print('      ⟹ 一元素不整除即足證矩陣級不整除 ⟹ 短路', flush=True)
            break
    allz = all(per.values())
    entry = {'p': p, 'deg_det': sp.Poly(det, *XS).total_degree(), 'per_entry': per,
             'polynomial': allz, 'method': 'exact_rem', 'secs': round(time.time() - t0_, 1)}
    if allz:
        Q = [[sp.Integer(0)] * 3 for _ in range(3)]
        degs = []
        for (i, j) in ENT:
            q, _r = sp.div(sp.expand(num[i, j]), det, *XS)
            degs.append(sp.Poly(q, *XS).total_degree() if q != 0 else -1)
            Q[i][j] = q
            Q[j][i] = q
        Qm = sp.Matrix(Q)
        ident = True
        for trial in range(2):
            ptv = [sp.Rational(2 + (trial * 3 + t) % 7) / sp.Rational(1 + (trial + t) % 3) for t in range(5)]
            sub = {XS[t]: ptv[t] for t in range(5)}
            Mv = MN.subs(sub)
            if sp.simplify(Mv.det()) == 0:
                continue
            Yv = YD.subs(sub)
            ref = -(Yv * Mv.inv() * Yv.T)
            got = Qm.subs(sub)
            if any(sp.simplify(got[i, j] - ref[i, j]) != 0 for i in range(3) for j in range(3)):
                ident = False
        entry.update({'deg_q': max(degs), 'identity': ident})
        print('[INFO] m=%d k=%d p=%d ⟹ 多項式；deg q=%d；點態 Q==−Y_D M_N⁻¹ Y_Dᵀ: %s [%.0fs]'
              % (m, k, p, max(degs), ident, time.time() - t0_), flush=True)
    else:
        print('[INFO] m=%d k=%d p=%d ⟹ 【非多項式】真有理 [%.0fs]' % (m, k, p, time.time() - t0_), flush=True)
    TAB[key] = entry

ck('A-1 (1,0) 多項式 deg q=2', TAB['m1_k0'].get('deg_q') == 2, TAB['m1_k0'].get('identity'))
ck('A-2 (2,0) 多項式 deg q=4', TAB['m2_k0'].get('deg_q') == 4, TAB['m2_k0'].get('identity'))
ck('A-3 (2,2) 多項式 deg q=2（canonical 種子；見 [S] 泛型性）',
   TAB['m2_k2'].get('deg_q') == 2, TAB['m2_k2'].get('identity'))
ck('A-4 (1,2) 非多項式', TAB['m1_k2'].get('polynomial') is False, TAB['m1_k2'].get('per_entry'))
ck('A-5 (2,3) 非多項式', TAB['m2_k3'].get('polynomial') is False, TAB['m2_k3'].get('per_entry'))
ck('A-6 (2,4) 非多項式（切片否證：%s）' % (TAB['m2_k4'].get('witness'),),
   TAB['m2_k4'].get('polynomial') is False, TAB['m2_k4'].get('witness'))
ck('A-7 判詞分 case：k=0 兩支必多項式（det 為常數）；k≥1 三支皆非多項式',
   TAB['m1_k0'].get('polynomial') and TAB['m2_k0'].get('polynomial')
   and not TAB['m1_k2'].get('polynomial') and not TAB['m2_k3'].get('polynomial')
   and not TAB['m2_k4'].get('polynomial'),
   {k: v.get('polynomial') for k, v in TAB.items()})

# ================================================================ [S] 泛型性
print('', flush=True)
print('=' * 92, flush=True)
print('[S] (2,2) 之整除係恆等式抑或測度零巧合？（多種子）', flush=True)
print('=' * 92, flush=True)
SEEDS = [('canonical', [1, 0, 2], [1, 0, 2]), ('s2', [1, 1, 1], [2, 1, 3])]
SW = {}
for (tag, sy, sm) in SEEDS:
    t0_ = time.time()
    Yd = sp.Matrix(build('3', '3', 2, False, sy))
    Mn = sp.Matrix(build('3', '3', 2, True, sm))
    det = sp.expand(Mn.det())
    assert det != 0
    num = sp.expand(-(Yd * Mn.adjugate() * Yd.T))
    per = {}
    for (i, j) in [(0, 0), (0, 1)]:
        r = sp.rem(sp.expand(num[i, j]), det, *XS)
        per['%d%d' % (i, j)] = bool(sp.simplify(r) == 0)
    div = all(per.values())
    SW[tag] = {'Y': sy, 'M': sm, 'per': per, 'divisible': div, 'secs': round(time.time() - t0_, 1)}
    print('[INFO] %-9s Y=%-12s M=%-12s 整除=%s [%.0fs]'
          % (tag, sy, sm, div, time.time() - t0_), flush=True)
ck('S-1 canonical 種子整除（重現 R2 當時那一點之真相）', SW['canonical']['divisible'] is True, SW['canonical'])
ck('S-2 ★ 第二組獨立種子【不整除】⟹ 整除係測度零巧合，非恆等式',
   SW['s2']['divisible'] is False, SW['s2'])
ck('S-3 ⟹ 泛型判詞 = 真有理 ⟹ R2 原判詞成立；「一律多項式」之說撤回',
   SW['canonical']['divisible'] and not SW['s2']['divisible'], '')

# ================================================================ [C]
print('', flush=True)
print('=' * 92, flush=True)
print('[C] R2 之工具 bug 重現（僅 (2,2)、canonical 種子）', flush=True)
print('=' * 92, flush=True)
Yd = sp.Matrix(build('3', '3', 2, False, [1, 0, 2]))
Mn = sp.Matrix(build('3', '3', 2, True, [1, 0, 2, 1, 3, 0, 1, 2, 0, 1]))
det = sp.expand(Mn.det())
num = sp.expand(-(Yd * Mn.adjugate() * Yd.T))
n1 = e1 = 0
for (i, j) in ENT:
    f = sp.expand(num[i, j])
    if sp.simplify(sp.fraction(sp.cancel(f / det))[1]) != 1:
        n1 += 1
    if sp.simplify(sp.fraction(sp.cancel(f / det, extension=True))[1]) != 1:
        e1 += 1
print('[INFO] cancel（無 extension）留假分母 = %d/6；extension=True 留分母 = %d/6' % (n1, e1), flush=True)
ck('C-1 R2 之 bug 可重現（無 extension 出假分母）', n1 > 0, n1)
ck('C-2 加 extension=True 後全消', e1 == 0, e1)

print('', flush=True)
print('SUMMARY: PASS=%d FAIL=%d' % (NP, NF), flush=True)
os.makedirs(DATA, exist_ok=True)
with open(os.path.join(DATA, '08_r4_residuals.json'), 'w') as f:
    json.dump({'rows': ROWS, 'summary': {'pass': NP, 'fail': NF}, 'table': TAB, 'seeds': SW,
               'NQ1': {'ratios': {k: [mp.nstr(v[0], 8), mp.nstr(v[1], 8), mp.nstr(v[2], 6)]
                                  for k, v in ratios.items()},
                       'ADW08': {k: mp.nstr(v, 8) for k, v in A08.items()},
                       'rho_crit': mp.nstr(rho_c, 8), 't0': mp.nstr(t0, 8),
                       'Omega_wall_today': mp.nstr(rr[0] ** 3, 8)}},
              f, indent=1, ensure_ascii=False, default=str)
if NF:
    raise SystemExit(1)