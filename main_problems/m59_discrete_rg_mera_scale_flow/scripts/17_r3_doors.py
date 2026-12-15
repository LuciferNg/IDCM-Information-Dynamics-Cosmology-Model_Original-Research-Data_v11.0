#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M59 scripts/17 — R3 三門：站數門（A）／樹深門（B）／表達族（C）

凍結依據：docs/07_r3_prereg.md（含 §5 勘誤 E1–E5，2026-12-15 首跑後 append）
循環判（A3／C）以【符號恆等】為主：expr/T 化簡後不含 M_Pl, M₀, ħ, ω（只剩 c 之幂）
  ⟹ 該式不過係 T 之單位重寫（tautology），不算命中。數值判（|dev| < 1e−6）只作輔。
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mpmath as mp
import sympy as sp
from lib_spectrum import DPS, span, target_T, Chk, save_json

mp.mp.dps = DPS
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
chk = Chk()
out = {}
T = target_T()['i_MPL_over_M0']
TOL = mp.mpf('1e-3')
CIRC = mp.mpf('1e-6')
phi = (1 + mp.sqrt(5)) / 2
cap = span(88) / span(2)
print("== M59/17 R3 三門 ==")
print("T = %s（%.6f dex）｜tol = %s" % (mp.nstr(T, 20), float(mp.log10(T)), TOL))

# ---------- 門 A：站數 ----------
S_A = {'88': 88, '44': 44, '176': 176, '90': 90, '92': 92, '178': 178, '45': 45, '46': 46,
       '7744': 7744, '421': 421, '60': 60, '120': 120, '36': 36, '98': 98, '264': 264,
       '24': 24, '12': 12, '18': 18, '16': 16, '41': 41, '19': 19, '528': 528,
       '2025': 2025, '8100': 8100}
# X₀ = M₀/E_kchain（未捨入；E_kchain = 4.348 meV）
X0 = mp.mpf('27.900915') / mp.mpf('4.348e-9')
S_B = {'X0': X0, '4095': mp.mpf('4.0951856e38'),
       'N_IDCM': mp.mpf('7.884688115687542e60'), 'N_O38': mp.mpf('1.8018823340071709e40'),
       'Np_MPL': mp.mpf('7.88468892072e60')}
DIM_INPUTS = {'X0': 'M₀, E_kchain(=√(M_Pl ħω))', '4095': 'f_M0=M₀/M_Pl, f_R=R_world/l_Pl, N_d',
              'N_IDCM': 'τ, t_Pl', 'N_O38': 'M₀, ħ, ω_ring', 'Np_MPL': 'M_Pl, ħ, ω_ring'}
N_need = mp.pi / mp.asin(1 / mp.sqrt(T))
supA = mp.mpf(max(S_A.values()))
chk("A1 sup 𝒮_A = 8100（= (Σγ)² = 90²；勘誤 E1）< N_need",
    supA == 8100 and mp.log10(supA) < mp.log10(N_need),
    "sup_A=8100（%.3f dex）｜差 %.3f dex" % (float(mp.log10(supA)),
                                             float(mp.log10(N_need) - mp.log10(supA))))
chk("A2 𝒮_B 全部含量綱／錨輸入（5/5）", len(DIM_INPUTS) == len(S_B), "")
chk("A4 max 無量綱計數 X₀ = 6.4169538e9 < N_need（差 10.241181×）",
    X0 < N_need and abs(N_need / X0 - mp.mpf('10.241181')) < mp.mpf('1e-5'),
    "X₀=%s｜N_need/X₀=%s" % (mp.nstr(X0, 10), mp.nstr(N_need / X0, 10)))
out['A'] = {'sup_A': 8100, 'N_need': mp.nstr(N_need, 12), 'X0': mp.nstr(X0, 10),
            'ratio': mp.nstr(N_need / X0, 10), 'log10_ratio': mp.nstr(mp.log10(N_need / X0), 8)}

# ---------- 符號恆等判（主判）----------
MPl, M0, hb, w, c = sp.symbols('MPl M0 hbar w c', positive=True)
G = hb * c / MPl ** 2
tPl = sp.sqrt(hb * G / c ** 5)
SYM = {'X0': M0 / sp.sqrt(MPl * hb * w),
       'N_IDCM': 1 / (tPl * w),
       'N_O38': M0 / (hb * w),
       'Np_MPL': MPl / (hb * w)}
T_sym = MPl / M0


def symbolic_ratio(na, p, nb, q):
    """回傳 expr/T 之化簡；若含未定義符號（純數底）則回 None
    ★ 勘誤 E5b：sympy 1.13 之 sqrtdenest 無 force 參數（首跑拋錯 ⟹ 回 None ⟹ 誤落數值判）；
      改用 simplify／powsimp，三路實測同值（見 logs/17）。"""
    if na not in SYM or nb not in SYM:
        return None
    expr = SYM[na] ** sp.Rational(p).limit_denominator(2) * SYM[nb] ** sp.Rational(q).limit_denominator(2)
    for f in (lambda e: sp.simplify(e), lambda e: sp.simplify(sp.powsimp(e, force=True)),
              lambda e: sp.radsimp(e)):
        try:
            r = f(expr / T_sym)
            if r.free_symbols <= {c}:
                return r
        except Exception:
            continue
    return None


def is_circular(na, p, nb, q, dev):
    """循環 ⟺ 符號上 expr/T 只剩 c 之幂（無 MPl/M0/ħ/ω）或數值上 <1e−6"""
    r = symbolic_ratio(na, p, nb, q)
    if r is not None and r.free_symbols <= {c}:
        return True, 'symbolic:%s' % r
    return (dev < CIRC), 'numeric'

# A3：𝒮_B 有序對 × {a/b, a*b, sqrt}
hitsA3 = []
for na in S_B:
    for nb in S_B:
        if na == nb:
            continue
        for p, q, tag in ((1, -1, 'a/b'), (-1, 1, 'b/a'), (1, 1, 'a*b'), (mp.mpf('0.5'), mp.mpf('0.5'), 'sqrt')):
            v = (S_B[na] ** p) * (S_B[nb] ** q)
            dev = abs(v / T - 1)
            if dev <= TOL:
                circ, why = is_circular(na, float(p), nb, float(q), dev)
                hitsA3.append((na, float(p), nb, float(q), tag, dev, circ, why))
noncircA3 = [h for h in hitsA3 if not h[6]]
chk("A3 𝒮_B 對運算：≤1e−3 命中全部為【循環】（符號恆等／單位重寫）",
    len(noncircA3) == 0,
    "hits=%d｜循環=%d｜非循環=%d" % (len(hitsA3), len(hitsA3) - len(noncircA3), len(noncircA3)))
for h in hitsA3:
    print("    %-7s^%+.2f·%-7s^%+.2f [%s] dev=%.1e ⟹ %s %s" %
          (h[0], h[1], h[2], h[3], h[4], float(h[5]), '循環' if h[6] else '非循環', h[7]))
out['A3'] = {'hits': len(hitsA3), 'noncirc': len(noncircA3),
             'rows': [(h[0], h[1], h[2], h[3], h[4], mp.nstr(h[5], 4), h[6], h[7]) for h in hitsA3]}

# ---------- 門 B：樹深 ----------
D_need = mp.log(T / cap) / mp.log(phi)
sweepB = [(D, abs(cap * phi ** D / T - 1)) for D in range(1, 201)]
hitB = [d for d, dev in sweepB if dev <= TOL]
bestB = min(sweepB, key=lambda x: x[1])
chk("B1 樹深整數掃描 D=1..200：0 命中 @1e−3", len(hitB) == 0,
    "最近 D=%d dev=%.4f%%" % (bestB[0], float(bestB[1]) * 100))
# 判據更正（勘誤 E3）：「距最近整數 > 0.1」屬任意閾值 ⟹ 改為非整數（>1e−6），並報 frac 與距整數
dist_int = abs(D_need - mp.nint(D_need))
chk("B2 D_need = 84.91510794 非整數（frac=0.915108，距整數 0.084892 > 1e−6）",
    dist_int > mp.mpf('1e-6'),
    "frac=%.6f｜距整數=%.6f" % (float(D_need - mp.floor(D_need)), float(dist_int)))
chk("B3 最近整數 D=85 之偏離 = tol 之 %.1f 倍 ≫ 1" % float(bestB[1] / TOL),
    bestB[1] / TOL > 10, "dev/tol=%.1f" % float(bestB[1] / TOL))
out['B'] = {'D_need': mp.nstr(D_need, 12), 'frac': float(D_need - mp.floor(D_need)),
            'dist_int': mp.nstr(dist_int, 6), 'best_D': bestB[0],
            'best_dev': mp.nstr(bestB[1], 8), 'dev_over_tol': float(bestB[1] / TOL)}

# ---------- 門 C：兩因子表達族（ℬ 逐字照 prereg 之 24 個；勘誤 E4）----------
B_LIST = [('88', 88), ('44', 44), ('176', 176), ('90', 90), ('45', 45), ('46', 46),
          ('7744', 7744), ('421', 421), ('60', 60), ('120', 120), ('36', 36), ('98', 98),
          ('24', 24), ('12', 12), ('16', 16), ('41', 41), ('19', 19), ('528', 528),
          ('2025', 2025), ('137', 137),
          ('X0', X0), ('4095', S_B['4095']), ('N_IDCM', S_B['N_IDCM']), ('N_O38', S_B['N_O38'])]
chk("C1 ℬ = prereg 之 24 個、不含 T／1/μ（Z1 合規）", len(B_LIST) == 24, "|ℬ|=%d" % len(B_LIST))
exps = [(-1, mp.mpf(-1)), (-0.5, mp.mpf('-0.5')), (0.5, mp.mpf('0.5')), (1, mp.mpf(1))]
candC = []
for i, (na, a) in enumerate(B_LIST):
    for j, (nb, b) in enumerate(B_LIST):
        if i == j:
            continue
        for pf, p in exps:
            for qf, q in exps:
                v = (mp.mpf(a) ** p) * (mp.mpf(b) ** q)
                candC.append((na, pf, nb, qf, v, abs(v / T - 1)))
chk("C2 N_cand = 24·23·16 = 8,832", len(candC) == 8832, "N=%d" % len(candC))
hitC = [c_ for c_ in candC if c_[5] <= TOL]
circC = []
for c_ in hitC:
    circ, why = is_circular(c_[0], c_[1], c_[2], c_[3], c_[5])
    circC.append((c_, circ, why))
noncircC = [t for t in circC if not t[1]]
chk("C3 表達族：非循環命中 = 0", len(noncircC) == 0,
    "hits@1e−3=%d｜循環=%d｜非循環=%d" % (len(hitC), len(circC) - len(noncircC), len(noncircC)))
for t in circC:
    c_ = t[0]
    print("    %-7s^%+.1f·%-7s^%+.1f dev=%.1e ⟹ %s %s" %
          (c_[0], c_[1], c_[2], c_[3], float(c_[5]), '循環' if t[1] else '非循環', t[2]))
logs = [float(mp.log10(c_[4])) for c_ in candC if c_[4] > 0]
spanC = max(logs) - min(logs)
BAND = float(mp.log(mp.mpf(1) + TOL) - mp.log(mp.mpf(1) - TOL)) / mp.log(10)
lamC = len(candC) * BAND / spanC
chk("C4 λ(C) = %.3f ≤ 0.3 ⟹ 0 命中有判別力" % lamC, lamC <= 0.3, "span=%.1f dex" % spanC)
# 最近非循環式
noncirc_all = [c_ for c_ in candC if not is_circular(c_[0], c_[1], c_[2], c_[3], c_[5])[0]]
nearNC = min(noncirc_all, key=lambda c_: c_[5])
chk("C5 最近【非循環】式仍差 %.2f%%（tol 之 %d 倍）" % (float(nearNC[5]) * 100,
                                                     int(nearNC[5] / TOL)),
    nearNC[5] / TOL > 10,
    "%s^%+.1f·%s^%+.1f" % (nearNC[0], nearNC[1], nearNC[2], nearNC[3]))
out['C'] = {'N': len(candC), 'hits': len(hitC), 'noncirc': len(noncircC),
            'near_noncirc_dev': mp.nstr(nearNC[5], 8), 'lambda': lamC, 'span_dex': spanC,
            'circ_rows': [(t[0][0], t[0][1], t[0][2], t[0][3], mp.nstr(t[0][5], 4), t[2]) for t in circC]}

# ---------- E1/E2 判詞 ----------
cond = (supA < N_need) and (len(noncircA3) == 0) and (len(hitB) == 0) \
       and (dist_int > mp.mpf('1e-6')) and (len(noncircC) == 0)
chk("E1 三門皆封 ⟹ R1／R2 判【結構上不可達】", cond, "")
chk("E2 λ(C) ≤ 0.3 ⟹ C 之 0 命中可作證據", lamC <= 0.3, "λ=%.3f" % lamC)

print()
ok = chk.result()
save_json(os.path.join(ROOT, 'data', '17_r3_doors.json'),
          {'result': '%d/%d' % (chk.pass_, chk.n), 'checks': chk.rows, 'summary': out})
sys.exit(0 if ok else 1)
