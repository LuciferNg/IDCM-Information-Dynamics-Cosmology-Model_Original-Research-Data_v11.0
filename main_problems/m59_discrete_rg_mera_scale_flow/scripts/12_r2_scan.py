#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M59 scripts/12 — R2 六族掃描／容量判（C1–C5）

凍結依據：docs/05_r2_prereg.md §1（F1–F6）、§2（C1–C5）。
F1/F2/F6 走容量判（C1）；F3/F4/F5 走掃描＋null（C2/C3）。
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mpmath as mp
import sympy as sp
from lib_spectrum import DPS, gamma, span, span_gen, target_T, Chk, save_json

mp.mp.dps = DPS
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
chk = Chk()
out = {}
N = 88
T = target_T()['i_MPL_over_M0']
TOL = mp.mpf('1e-3')
BAND = float(mp.log(mp.mpf(1) + TOL) - mp.log(mp.mpf(1) - TOL)) / mp.log(10)   # dex
print("== M59/12 R2 六族 ==")
print("T = %s（%.6f dex）｜tol=%s（帶寬 %.3e dex）" %
      (mp.nstr(T, 20), float(mp.log10(T)), TOL, BAND))

g = {n: gamma(n, N) for n in range(N)}
S = {0: mp.mpf(0)}
for n in range(1, 45):
    S[n] = S[n - 1] + g[n]

# ---------- F1 前綴乘積 ----------
F1 = {}
P = mp.mpf(1)
for k in range(1, 45):
    P *= g[k]
    F1[k] = P
sup1 = max(F1.values())
chk("S1 F1 sup = P_44 = 2N = 176；容量判死（sup·10 < T）",
    abs(sup1 - 176) < mp.mpf('1e-40') and sup1 * 10 < T,
    "sup=%s（%.3f dex）" % (mp.nstr(sup1, 10), float(mp.log10(sup1))))

# ---------- F2 前綴和 ----------
F2 = {k: S[k] for k in range(1, 45)}
sup2 = max(F2.values())
chk("S2 F2 sup = S_44 = N+2 = 90；容量判死", abs(sup2 - 90) < mp.mpf('1e-40') and sup2 * 10 < T,
    "sup=%s（%.3f dex）" % (mp.nstr(sup2, 10), float(mp.log10(sup2))))

# ---------- F3 年輪複利 C_k = Π_{n≤k} S_n ----------
F3 = {}
C = mp.mpf(1)
for k in range(1, 45):
    C *= S[k]
    F3[k] = C
sp3 = (float(mp.log10(max(F3.values()))) - float(mp.log10(min(F3.values()))))
cross3 = min(F3.values()) < T < max(F3.values())
hit3 = [k for k, v in F3.items() if abs(v / T - 1) <= TOL]
near3 = min(F3.items(), key=lambda kv: abs(kv[1] / T - 1))
chk("S3 F3 值域跨越 T（需掃描）", cross3,
    "範圍 %.2f..%.2f dex" % (float(mp.log10(min(F3.values()))), float(mp.log10(max(F3.values())))))
chk("S4 F3 0 命中 @1e−3", len(hit3) == 0,
    "最近 k=%d dev=%.4f%%（%s dex）" % (near3[0], float(abs(near3[1] / T - 1)) * 100,
                                       mp.nstr(mp.log10(near3[1]), 8)))

# ---------- F4 冪和 p_k（整數；由 scripts/11 之 Newton 重建）----------
x, y = sp.symbols('x y')
PA = sp.Poly(sp.expand(2 * (sp.chebyshevt(88, x / 2) - 1)), x)
PL = sp.Poly(sp.expand(PA.as_expr().subs(x, 2 - y)), y)
coeffs = PL.all_coeffs()
e = {k: int((-1) ** k * coeffs[k]) for k in range(0, 89)}
e.update({k: 0 for k in range(89, 200)})
p = {}
for k in range(1, 121):
    sub = 0
    for i in range(1, k):
        sub += (-1) ** (i - 1) * e[k - i] * p[i]
    p[k] = (-1) ** (k - 1) * (k * e[k] - sub)
F4 = {k: mp.mpf(p[k]) for k in range(1, 121)}
chk("S5 F4 全正且嚴格遞增（單調 ⟹ 單次跨越）",
    all(p[k] > 0 for k in range(1, 121)) and all(p[k] < p[k + 1] for k in range(1, 120)),
    "p_1=%d … p_120 dex=%.3f" % (p[1], float(mp.log10(F4[120]))))
hit4 = [k for k, v in F4.items() if abs(v / T - 1) <= TOL]
near4 = min(F4.items(), key=lambda kv: abs(kv[1] / T - 1))
chk("S6 F4 0 命中 @1e−3", len(hit4) == 0,
    "最近 k=%d dev=%.4f%%" % (near4[0], float(abs(near4[1] / T - 1)) * 100))

# ---------- F5 基本對稱 e_k（整數）----------
F5 = {k: mp.mpf(abs(e[k])) for k in range(1, 89)}
nz5 = {k: v for k, v in F5.items() if v > 0}
chk("S7 F5 非零個數（e_88 = 0）", len(nz5) == 87, "非零=87，e_88=0（det L=0）")
hit5 = [k for k, v in nz5.items() if abs(v / T - 1) <= TOL]
near5 = min(nz5.items(), key=lambda kv: abs(kv[1] / T - 1))
chk("S8 F5 0 命中 @1e−3", len(hit5) == 0,
    "最近 k=%d dev=%.4f%%（|e_k| %s dex）" % (near5[0], float(abs(near5[1] / T - 1)) * 100,
                                             mp.nstr(mp.log10(near5[1]), 8)))

# ---------- F6 層複利 ----------
r_coarse = [span(88) / span(44), span(44) / span(22), span(22) / span_gen(11)]
r_fine = [span(2 * N) / span(N) for N in (88, 176, 352, 704, 1408, 2816, 5632, 11264)]
F6a, F6b = {}, {}
A = mp.mpf(1)
for D, r in enumerate(r_coarse, 1):
    A *= (1 + r)
    F6a[D] = A
Bv = mp.mpf(1)
for D, r in enumerate(r_fine, 1):
    Bv *= (1 + r)
    F6b[D] = Bv
chk("S9 F6a（粗粒化 D≤3）sup ≪ T/10；容量判死", max(F6a.values()) * 10 < T,
    "sup=%s（%.3f dex）" % (mp.nstr(max(F6a.values()), 8), float(mp.log10(max(F6a.values())))))
chk("S10 F6b（細化 D≤8）sup ≪ T/10；容量判死", max(F6b.values()) * 10 < T,
    "sup=%s（%.3f dex）" % (mp.nstr(max(F6b.values()), 8), float(mp.log10(max(F6b.values())))))

# ---------- C4：整數族之精確命中不可能 ----------
chk("S11 C4：T ∉ ℤ（故 p_k／e_k 之精確命中不可能）", T - mp.floor(T) > mp.mpf('0.2'),
    "T − ⌊T⌋ = %s" % mp.nstr(T - mp.floor(T), 10))

# ---------- C3：λ（用實測 dex 間距）----------
def lam(vals):
    v = [float(mp.log10(x)) for x in vals if x > 0]
    span_dex = max(v) - min(v)
    n = len(v)
    return n * BAND / span_dex if span_dex > 0 else float('inf'), span_dex, n

lams = {}
for name, vals in (('F3', list(F3.values())), ('F4', list(F4.values())), ('F5', list(nz5.values()))):
    L_, sd, n = lam(vals)
    lams[name] = {'lambda': L_, 'span_dex': sd, 'n': n}
    print("  λ(%s) = %.3e（n=%d，span=%.2f dex）" % (name, L_, n, sd))
lam_tot = sum(v['lambda'] for v in lams.values())
p_any = 1 - mp.e ** (-mp.mpf(lam_tot))
chk("S12 總 λ（三掃描族）≤ 0.3 ⟹ 0 命中可作證據", lam_tot <= 0.3,
    "λ_tot=%.4f、p(≥1)=%.4f" % (lam_tot, float(p_any)))

# ---------- C5：判詞輸入 ----------
all_hits = len(hit3) + len(hit4) + len(hit5)
chk("S13 六族合計命中 = 0", all_hits == 0, "F1/F2/F6 容量判死；F3/F4/F5 掃描 0 命中")
chk("S14 C5 判詞條件成立（0 命中 且 λ ≤ 0.3）⟹ R3 在 ℱ 內亦死", all_hits == 0 and lam_tot <= 0.3, "")

out['T'] = mp.nstr(T, 22)
out['band_dex'] = BAND
out['F1_sup'] = mp.nstr(sup1, 12)
out['F2_sup'] = mp.nstr(sup2, 12)
out['F3'] = {'min_dex': mp.nstr(mp.log10(min(F3.values())), 8),
             'max_dex': mp.nstr(mp.log10(max(F3.values())), 8),
             'nearest_k': near3[0], 'nearest_dev': mp.nstr(abs(near3[1] / T - 1), 8)}
out['F4'] = {'nearest_k': near4[0], 'nearest_dev': mp.nstr(abs(near4[1] / T - 1), 8),
             'p_44_dex': mp.nstr(mp.log10(F4[44]), 10), 'p_88_dex': mp.nstr(mp.log10(F4[88]), 10)}
out['F5'] = {'nearest_k': near5[0], 'nearest_dev': mp.nstr(abs(near5[1] / T - 1), 8)}
out['F6a_sup'] = mp.nstr(max(F6a.values()), 10)
out['F6b_sup'] = mp.nstr(max(F6b.values()), 10)
out['lambda'] = lams
out['lambda_total'] = lam_tot
out['p_any'] = float(p_any)

print()
ok = chk.result()
save_json(os.path.join(ROOT, 'data', '12_r2_scan.json'),
          {'result': '%d/%d' % (chk.pass_, chk.n), 'checks': chk.rows, 'summary': out})
sys.exit(0 if ok else 1)
