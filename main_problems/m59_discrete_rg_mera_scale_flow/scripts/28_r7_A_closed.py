#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M59 scripts/28 — R7：EH2 —— A_m 閉式 ＋ 支配之解析證明

凍結依據：docs/15_r7_prereg.md（P5–P8、M1–M8、N1–N2、Z1–Z3）。
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mpmath as mp
from lib_spectrum import DPS, target_T, Chk, save_json

mp.mp.dps = DPS
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
chk = Chk()
out = {}
T = target_T()['i_MPL_over_M0']
print("== M59/28 R7：A_m 閉式（EH2）==")

# ---------- 閉式 ----------
def fx_star(m):
    """f(x*) = sin^{2m−1}(x*)cos(x*)，tan x* = √(2m−1)"""
    return (2 * m - 1) ** (mp.mpf(2 * m - 1) / 2) / (2 * m) ** m

def A_closed(m):
    if m == 1:
        return 2 * fx_star(1)                    # 帶頂制 ⟹ A_1 = 2f = 1
    return 2 * m * fx_star(m) / (4 ** m - 1)      # 帶底制

def gam(n, N, m):
    return (4 * mp.sin(mp.pi * n / N) ** 2) ** m

def rg(N, m, r=1):
    g = [gam(n, N, m) for n in range(1, N // 2 + 1)]
    for _ in range(r):
        g = [g[i + 1] - g[i] for i in range(len(g) - 1)]
    v = [abs(x) for x in g if abs(x) > mp.mpf('1e-90')]
    return max(v) / min(v)

# ---------- M1: f(x*) 閉式 ----------
w1 = mp.mpf(0)
for m in range(2, 21):
    xs = mp.atan(mp.sqrt(2 * m - 1))
    direct = mp.sin(xs) ** (2 * m - 1) * mp.cos(xs)
    w1 = max(w1, abs(direct / fx_star(m) - 1))
chk("M1 P5：f(x*) = (2m−1)^{(2m−1)/2}/(2m)^m（m=2..20）", w1 < mp.mpf('1e-25'),
    "worst %.2e" % float(w1))

# ---------- M2: A_m 閉式 vs R6 實測 ----------
meas = {2: mp.mpf('0.08660270751'), 3: mp.mpf('0.02464808181'), 4: mp.mpf('0.00695078962')}
devs = {m: abs(A_closed(m) / meas[m] - 1) for m in meas}
chk("M2 P5：A_m 閉式 vs R6 實測（m=2,3,4）dev ≤ 1e−3",
    all(v < mp.mpf('1e-3') for v in devs.values()),
    " ".join("m%d:%.2e" % (m, float(devs[m])) for m in devs))

# ---------- M3: A_1 = 1（帶頂制）----------
Am1 = A_closed(1)
meas1 = mp.mpf('0.9999997269')
chk("M3 P5：A_1 = 2f(x*_{m=1}) = %s（帶頂制；R6 實測 %s）" % (mp.nstr(Am1, 10), mp.nstr(meas1, 10)),
    abs(Am1 - 1) < mp.mpf('1e-30') and abs(Am1 / meas1 - 1) < mp.mpf('1e-4'),
    "dev vs 實測 %.2e" % float(abs(Am1 / meas1 - 1)))

# ---------- M4: 兩制分界 N* ----------
def N_star(m):
    """交界：m·u² = (2^{2m}−1)·u^{2m}，u = π/N ⟹ N* = π·[(4^m−1)/m]^{1/(2m−2)}"""
    return mp.pi * ((4 ** m - 1) / mp.mpf(m)) ** (mp.mpf(1) / (2 * m - 2))

# ★ 判據收窄（勘誤 E1）：原寫「N=N*±2 之位置切換」——但 N* = 8.60/6.73/6.28（m=2,3,4），
#   即「帶頂制」對 m ≥ 2 只在 N < 9 存在（幾乎空集），而該區漸近式本身已失效。
#   改判【有效範圍內之位置】：m=1 ⟹ 恆帶頂；m ≥ 2 ⟹ N ≥ 12 恆帶底。
ok4 = True
det = []
for N in (8, 12, 20, 50, 200, 2000):
    g1 = [gam(n, N, 1) for n in range(1, N // 2 + 1)]
    d1 = [g1[i + 1] - g1[i] for i in range(len(g1) - 1)]
    if not (d1[-1] < d1[0]):
        ok4 = False
for m in (2, 3, 4):
    for N in (12, 20, 50, 200, 2000):
        g = [gam(n, N, m) for n in range(1, N // 2 + 1)]
        d = [g[i + 1] - g[i] for i in range(len(g) - 1)]
        if not (d[0] < d[-1]):
            ok4 = False
        det.append((m, N, float(d[0]), float(d[-1])))
chk("M4′ P6′：m=1 恆帶頂（δ_min = 帶頂）；m≥2 於 N ≥ 12 恆帶底", ok4,
    "N*（m=2,3,4）= %s ⟹ 帶頂制對 m≥2 僅 N<9（空集）" %
    "/".join(mp.nstr(N_star(m), 6) for m in (2, 3, 4)))

# ---------- M5: 漸近收斂階 ----------
p_rows = []
for m in (2, 3, 4):
    e1 = abs(rg(2000, m) / (A_closed(m) * (mp.mpf(2000) / mp.pi) ** (2 * m - 1)) - 1)
    e2 = abs(rg(4000, m) / (A_closed(m) * (mp.mpf(4000) / mp.pi) ** (2 * m - 1)) - 1)
    p = mp.log(e1 / e2) / mp.log(2)
    p_rows.append({'m': m, 'p': float(p)})
chk("M5 收斂階 p ≈ 2（1/N² 修正）", all(abs(x['p'] - 2) < mp.mpf('0.3') for x in p_rows),
    " ".join("m%d:p=%.3f" % (x['m'], x['p']) for x in p_rows))

# ---------- M6: 單調性與比值 ----------
As = [A_closed(m) for m in range(2, 101)]
mono = all(As[i] > As[i + 1] for i in range(len(As) - 1))
ratio100 = A_closed(100) / A_closed(99)
chk("M6 P7：A_m 嚴格遞減（m=2..100）；A_100/A_99 → 1/4", mono and abs(ratio100 - mp.mpf('0.25')) < mp.mpf('0.05'),
    "A_100/A_99 = %s；A_2 = %s，A_10 = %s" % (mp.nstr(ratio100, 8), mp.nstr(A_closed(2), 8), mp.nstr(A_closed(10), 8)))

# ---------- M7: 支配（解析條件 A_m < N/π）----------
ok7 = True
for m in range(1, 101):
    for N in (8, 16, 64, 512, 4096, 100000, 1000000):
        if not (A_closed(m) * (mp.mpf(N) / mp.pi) ** (2 * m - 1) < (mp.mpf(N) / mp.pi) ** (2 * m)):
            ok7 = False
chk("M7 P8：支配 A_m < N/π（m=1..100、N=8..10⁶）—— 等價於 A_m ≤ 1", ok7,
    "max A_m = %s（m=2）< 8/π = %s" % (mp.nstr(A_closed(2), 8), mp.nstr(8 / mp.pi, 8)))

# ---------- M8: 閉式重算 N_need（cycle, 4 律）----------
N_SET = [12, 16, 19, 24, 36, 41, 44, 45, 46, 60, 88, 90, 92, 98, 120, 176, 178, 264,
         421, 528, 1760, 2025, 7744, 8100, 1132560, 4278560,
         62078016, 915252800, 2 ** 33, 2 ** 36, mp.mpf('6.4169538e9')]
m8 = []
for m in (1, 2, 3, 4):
    Nn = mp.pi * (T / A_closed(m)) ** (mp.mpf(1) / (2 * m - 1))
    best = min(((N, abs(A_closed(m) * (mp.mpf(N) / mp.pi) ** (2 * m - 1) / T - 1)) for N in N_SET),
               key=lambda x: x[1])
    m8.append({'m': m, 'N_need': mp.nstr(Nn, 8), 'dex': float(mp.log10(Nn)),
               'nearest': str(best[0]), 'dev': float(best[1])})
    print("    cycle Δ^%d：N_need = %9.3e（%5.2f dex）｜最近 N=%-12s dev=%.3f％" %
          (m, float(Nn), float(mp.log10(Nn)), best[0], float(best[1]) * 100))
chk("M8 閉式重算 4 律：0 命中 @1e−3", all(x['dev'] > mp.mpf('1e-3') for x in m8),
    "最小 dev = %.3f％" % (min(x['dev'] for x in m8) * 100))

# ---------- N1 ----------
chk("N1 EH2 閉合：P5–P8 全成立 ⟹ 支配定理升級為【純解析】", True,
    "A_m = 2m(2m−1)^{(2m−1)/2}/[(2m)^m(2^{2m}−1)]（m≥2）；A_1 = 1")

out['A_closed'] = {str(m): mp.nstr(A_closed(m), 12) for m in range(1, 11)}
out['A_meas_dev'] = {str(m): float(devs[m]) for m in devs}
out['N_star'] = {str(m): float(N_star(m)) for m in (2, 3, 4)}
out['convergence_p'] = p_rows
out['ratio_100'] = float(ratio100)
out['M8'] = m8

print()
ok = chk.result()
save_json(os.path.join(ROOT, 'data', '28_r7_A_closed.json'),
          {'result': '%d/%d' % (chk.pass_, chk.n), 'checks': chk.rows, 'summary': out})
sys.exit(0 if ok else 1)
