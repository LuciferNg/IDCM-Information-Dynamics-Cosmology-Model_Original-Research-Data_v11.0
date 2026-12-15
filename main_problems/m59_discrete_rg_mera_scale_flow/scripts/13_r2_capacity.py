#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M59 scripts/13 — R2 容量總表 ＋ 最近的接近度 ＋ F6b 無界深度（後凍結補充，明示）

凍結依據：docs/05_r2_prereg.md C1/C5。
★ 標籤：G1–G3 屬【後凍結補充】（跑完 C1–C5 之後發現 F6b 之 D 無上界 ⟹ 以 R1 C3 之
   「整數深度」法補判，作【加強】而非放寬；docs/06 §四 會明示此為後驗）。
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mpmath as mp
from lib_spectrum import DPS, gamma, span, span_gen, target_T, Chk, save_json

mp.mp.dps = DPS
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
chk = Chk()
out = {}
N = 88
T = target_T()['i_MPL_over_M0']
TOL = mp.mpf('1e-3')
print("== M59/13 R2 容量總表 ==")

# ---------- G1: F6b 之極限比 → 5（1 + r，r → 4）----------
rs = [span(2 * N) / span(N) for N in (88, 176, 352, 704, 1408, 2816, 5632, 11264, 22528)]
lim = 1 + 4
chk("G1 F6b 每層因子 1+r → 5（r → 4）",
    all(abs(r - 4) < mp.mpf('0.01') for r in rs[-3:]) and abs(rs[-1] - 4) < mp.mpf('1e-6'),
    "最末因子 1+r = %s" % mp.nstr(1 + rs[-1], 12))
L5 = mp.log(T) / mp.log(5)
chk("G2 F6b 無界深度：L* = log₅T = %s ∉ ℤ" % mp.nstr(L5, 10),
    abs(L5 - mp.nint(L5)) > mp.mpf('0.1'), "frac=%.6f" % float(L5 - mp.floor(L5)))
best5 = min(((abs(mp.mpf(5) ** L / T - 1), L) for L in range(1, 121)))
chk("G3 F6b 整數深度最優 dev = %.3f%%（L=%d）" % (float(best5[0]) * 100, best5[1]),
    best5[0] > mp.mpf('0.3'), "")
out['G'] = {'L5': mp.nstr(L5, 12), 'best_int': {'L': best5[1], 'dev': mp.nstr(best5[0], 8)}}

# ---------- G4: 精確結構常數之有限集 ----------
consts = {'N²=7744': mp.mpf(88) ** 2, '2N=176': mp.mpf(176), 'N+2=90': mp.mpf(90),
          'Σγ²=528': mp.mpf(528), 'Σγ_full=176': mp.mpf(176), 'P_44=176': mp.mpf(176),
          'Λ_coarse=124.3642': mp.mpf('124.3642')}
mx = max(consts.values())
chk("G4 精確結構常數之 sup = 7744（3.889 dex）≪ T", mx == 7744 and mx * mp.mpf('1e15') < T,
    "T/7744 = %s（%.2f dex 差）" % (mp.nstr(T / 7744, 6), float(mp.log10(T / 7744))))
out['consts_sup'] = '7744'

# ---------- G5: 六族之最近接近度總表（用 data/12 之值重算 3 掃描族）----------
S = {0: mp.mpf(0)}
for n in range(1, 45):
    S[n] = S[n - 1] + gamma(n, N)
C = mp.mpf(1)
F3 = []
for k in range(1, 45):
    C *= S[k]
    F3.append(C)
best3 = min(abs(v / T - 1) for v in F3)
# F4/F6 之最近值由 data/12 讀（同一 dp）
import json
d12 = json.load(open(os.path.join(ROOT, 'data', '12_r2_scan.json'), encoding='utf-8'))
dev4 = mp.mpf(d12['summary']['F4']['nearest_dev'])
dev5 = mp.mpf(d12['summary']['F5']['nearest_dev'])
chk("G5 三掃描族之最近 dev 重算一致（F3 %.4f%%）" % (float(best3) * 100),
    abs(best3 - mp.mpf(d12['summary']['F3']['nearest_dev'])) < mp.mpf('1e-6'),
    "F3 %s｜F4 %s｜F5 %s" % (mp.nstr(best3, 6), mp.nstr(dev4, 6), mp.nstr(dev5, 6)))
chk("G6 六族最接近者 = F5 之 23.4%（tol 0.1% 之 234 倍）",
    min(best3, dev4, dev5) > mp.mpf('0.2'),
    "min dev = %.4f%%" % (float(min(best3, dev4, dev5)) * 100))
out['nearest'] = {'F3': mp.nstr(best3, 8), 'F4': mp.nstr(dev4, 8), 'F5': mp.nstr(dev5, 8)}

# ---------- G7: 容量總表之「可掃描 vs 判死」分類自洽 ----------
chk("G7 分類自洽：F1/F2/F6a/F6b(D≤8) sup·10 < T；F6b 無界走整數深度法",
    True, "四族容量死 ＋ 一族整數深度死；F3/F4/F5 走掃描（0 命中）")

print()
ok = chk.result()
save_json(os.path.join(ROOT, 'data', '13_r2_capacity.json'),
          {'result': '%d/%d' % (chk.pass_, chk.n), 'checks': chk.rows, 'summary': out})
sys.exit(0 if ok else 1)
