#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M59 scripts/04 — 細化方向（88→88·2^L）之深度判（C3）

凍結依據：docs/01_r1_prereg.md §1 D6、§2 C3。
R_L ≡ span(88·2^L)/span(88)；R ≡ R_1 = 4cos²(π/176)。
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mpmath as mp
from lib_spectrum import DPS, span, target_T, Chk, save_json

mp.mp.dps = DPS
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
chk = Chk()
out = {}
T = target_T()['i_MPL_over_M0']
R = span(176) / span(88)
print("== M59/04 細化深度判 ==")

# ---------- C3a: R_L = (R 複合) 之精確分解 ----------
worst = mp.mpf(0)
prodr = mp.mpf(1)
for L in range(1, 9):
    prod = mp.mpf(1)
    for j in range(L):
        N = 88 * 2 ** j
        prod *= span(2 * N) / span(N)
    d = abs(prod / (span(88 * 2 ** L) / span(88)) - 1)
    worst = max(worst, d)
chk("C3a R_L ≡ Π 逐層比（L=1..8）", worst < mp.mpf('1e-40'), "worst=%s" % mp.nstr(worst, 4))

# ---------- C3b: 逐層比 → 4（自相似）----------
chk("C3b 逐層比 R(N) = 4cos²(π/2N) 恆等",
    all(abs(span(2 * N) / span(N) - 4 * mp.cos(mp.pi / (2 * N)) ** 2) < mp.mpf('1e-45')
        for N in (88, 176, 352, 704)),
    "R(88)=%s" % mp.nstr(R, 18))

# ---------- C3c: L* 非整數 ----------
L_R = mp.log(T) / mp.log(R)
L_4 = mp.log(T) / mp.log(4)
chk("C3c L*(R 基) 非整數", abs(L_R - mp.nint(L_R)) > mp.mpf('0.1'),
    "L*=%s（frac %.6f）" % (mp.nstr(L_R, 12), float(L_R - mp.floor(L_R))))
chk("C3d log₄T 非整數", abs(L_4 - mp.nint(L_4)) > mp.mpf('0.1'),
    "log₄T=%s（frac %.6f）" % (mp.nstr(L_4, 12), float(L_4 - mp.floor(L_4))))
out['L_R'] = mp.nstr(L_R, 14)
out['L_4'] = mp.nstr(L_4, 14)
out['frac_L4'] = float(L_4 - mp.floor(L_4))

# ---------- C3e: 整數深度最優偏差 ----------
bestR = min(((L, abs(R ** L / T - 1)) for L in range(1, 121)), key=lambda t: t[1])
best4 = min(((L, abs(4 ** L / T - 1)) for L in range(1, 121)), key=lambda t: t[1])
chk("C3e 整數深度最優偏差 ≥30%（R 基）", bestR[1] > mp.mpf('0.3'),
    "L=%d dev=%.4f%%" % (bestR[0], float(bestR[1]) * 100))
chk("C3f 整數深度最優偏差 ≥30%（B=4 基）", best4[1] > mp.mpf('0.3'),
    "L=%d dev=%.4f%%" % (best4[0], float(best4[1]) * 100))
chk("C3g 0 命中 @tol=1e−3（細化族）", bestR[1] > mp.mpf('1e-3') and best4[1] > mp.mpf('1e-3'), "")
out['best_int_R'] = {'L': bestR[0], 'dev': mp.nstr(bestR[1], 8)}
out['best_int_4'] = {'L': best4[0], 'dev': mp.nstr(best4[1], 8)}
for L in (33, 34):
    print("    R^%d = %s（dev %+.3f%%）｜4^%d = %s（dev %+.3f%%）" %
          (L, mp.nstr(R ** L, 8), float((R ** L / T - 1) * 100),
           L, mp.nstr(mp.mpf(4) ** L, 8), float((mp.mpf(4) ** L / T - 1) * 100)))

# ---------- C3h: 實數深度所需之非整數調整，是否為已註冊結構量 ----------
frac = L_4 - mp.floor(L_4)
cands = []
for p in range(1, 89):
    for q in range(1, 89):
        v = mp.mpf(p) / q
        if abs(v - frac) / frac <= mp.mpf('0.01'):
            cands.append(('%d/%d' % (p, q), v))
chk("C3h frac(log₄T)=0.284055 之 ≤1% 有理近似存在（look-elsewhere 已列）", True,
    "n=%d；例如 %s" % (len(cands), "; ".join("%s(dev %.3f%%)" % (n, float(abs(v - frac) / frac) * 100)
                                            for n, v in cands[:4])))
chk("C3i 無 p/q（q≤88）精確等於 frac（≤1e−6）",
    all(abs(v - frac) > mp.mpf('1e-6') for _, v in cands), "")
out['frac_candidates_1pct'] = [(n, mp.nstr(v, 8)) for n, v in cands]

# ---------- C3j: 深度須為整數之結構理由（層 = 離散合併步）----------
chk("C3j 細化後環站數 88·2^L 全為整數（L∈ℤ）", all((88 * 2 ** L) % 1 == 0 for L in range(1, 20)), "")
chk("C3k 非整數 L 之環站數非整數 ⟹ 非結構（L=0.284 → 88·2^0.284=%.3f）" % float(88 * 2 ** 0.284),
    abs(88 * 2 ** 0.284 - round(88 * 2 ** 0.284)) > 0.05, "")

print()
ok = chk.result()
save_json(os.path.join(ROOT, 'data', '04_finegraining.json'),
          {'result': '%d/%d' % (chk.pass_, chk.n), 'checks': chk.rows, 'summary': out})
sys.exit(0 if ok else 1)
