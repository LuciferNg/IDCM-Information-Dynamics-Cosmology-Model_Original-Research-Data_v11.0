#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M59 scripts/03 — 整數深度數值判 ＋ look-elsewhere null（C4／C5）

凍結依據：docs/01_r1_prereg.md §2 C4（族＝𝒮 × D∈1..120；tol=1e−3）、C5（null 設計）。
族於 prereg 凍結，本腳本不得增刪候選。
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import mpmath as mp
from lib_spectrum import DPS, target_T, structural_bases, Chk, save_json

mp.mp.dps = DPS
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
chk = Chk()
out = {}

TOL = mp.mpf('1e-3')
DMAX = 120
T = target_T()['i_MPL_over_M0']
print("== M59/03 整數深度數值判 ==")
print("T = %s" % mp.nstr(T, 20))

bases = structural_bases()
cand = []
for name, b, prov in bases:
    for D in range(1, DMAX + 1):
        v = b ** D
        dev = abs(v / T - 1)
        cand.append({'base': name, 'b': b, 'D': D, 'value': v, 'dev': dev})

uniq_vals = len({mp.nstr(c['value'], 12) for c in cand})
chk("C4a 候選數 = |𝒮|×120（唯一值另計）", len(cand) == len(bases) * DMAX,
    "N_cand=%d（唯一值 %d）" % (len(cand), uniq_vals))
out['N_cand'] = len(cand)
out['N_unique'] = uniq_vals

hits = [c for c in cand if c['dev'] <= TOL]
srt = sorted(cand, key=lambda c: c['dev'])
print("  最近 6 個候選：")
for c in srt[:6]:
    print("    %-8s D=%3d  dev=%.4e  (%.6g×T)" % (c['base'], c['D'], float(c['dev']), float(c['value'] / T)))
out['nearest'] = [{'base': c['base'], 'D': c['D'], 'dev': mp.nstr(c['dev'], 8),
                   'ratio': mp.nstr(c['value'] / T, 10)} for c in srt[:8]]

chk("C4b 0 命中 @tol=1e−3", len(hits) == 0, "hits=%d" % len(hits))
out['hits'] = [{'base': c['base'], 'D': c['D'], 'dev': mp.nstr(c['dev'], 8)} for c in hits]

# 特別點名（M26 之 34 深度、7744 底）
named = {}
for nm, b, _ in bases:
    if nm in ('4', 'R', 'phi', '7744', '88', '176', '2'):
        best = min((c for c in cand if c['base'] == nm), key=lambda c: c['dev'])
        named[nm] = {'best_D': best['D'], 'dev': mp.nstr(best['dev'], 8),
                     'frac_log': mp.nstr(mp.log(T) / mp.log(b) % 1, 10)}
        print("    [%s] 最近 D=%d dev=%.4e  log_b T frac=%.6f" %
              (nm, best['D'], float(best['dev']), float(mp.log(T) / mp.log(b) % 1)))
chk("C4c 點名底（4／R／φ／7744／88／176／2）皆無命中",
    all(float(v['dev']) > 1e-3 for v in named.values()), "")
out['named'] = named

# ---------- C5 look-elsewhere null ----------
# 對每個底 b，命中條件 ⟺ D 落於 log 軸區間 ⟹ 可解析計整數個數
logs = [float(mp.log(b)) for _, b, _ in bases]
lo_band = float(mp.log(1 - TOL))
hi_band = float(mp.log(1 + TOL))
band = hi_band - lo_band
lo_t, hi_t = float(mp.log(mp.mpf('1e10'))), float(mp.log(mp.mpf('1e40')))

rng = np.random.default_rng(20261215)
NT = 200000
tg = np.exp(rng.uniform(lo_t, hi_t, NT))
lam_num = np.zeros(1)
for lb in logs:
    # 命中 D 個數 = #{D∈[1,120]: lo_band ≤ D·lnb − lnT ≤ hi_band}
    Dlo = np.ceil((np.log(tg) + lo_band) / lb)
    Dhi = np.floor((np.log(tg) + hi_band) / lb)
    Dlo = np.maximum(Dlo, 1)
    Dhi = np.minimum(Dhi, DMAX)
    cnt = np.clip(Dhi - Dlo + 1, 0, None)
    lam_num += cnt.sum()
lam = lam_num[0] / NT
p_any = 1 - np.exp(-lam)
chk("C5a null λ(tol) 已量出", lam >= 0, "λ = %.4f（每目標期望命中數；MC %d）" % (lam, NT))
chk("C5b 判別力閘：λ ≤ 0.1 ⟺ 0 命中可作證據", lam <= 0.1,
    "λ=%.4f ⟹ %s" % (lam, "有判別力" if lam <= 0.1 else "判別力弱（0 命中只作輔證，判死靠 C2/C3）"))
out['null'] = {'lambda': float(lam), 'p_any': float(p_any), 'tol': float(TOL),
               'N_MC': NT, 'band_dex': band / np.log(10)}
print("  λ = %.4f；p(≥1 hit) = %.4f；帶寬 = %.3e dex" % (lam, p_any, band / np.log(10)))

print()
ok = chk.result()
save_json(os.path.join(ROOT, 'data', '03_depth_scan.json'),
          {'result': '%d/%d' % (chk.pass_, chk.n), 'checks': chk.rows, 'summary': out})
sys.exit(0 if ok else 1)
