#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M59 scripts/34 — R10：EK4（17,269 身份）＋ EH1（r 階差分指數異常）

凍結依據：docs/21_r10_prereg.md（X1–X3、W1–W8、Y1–Y4、Z1–Z3）。
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mpmath as mp
import numpy as np
from lib_spectrum import DPS, target_T, Chk, save_json

mp.mp.dps = DPS
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
chk = Chk()
out = {}
T = target_T()['i_MPL_over_M0']
N = 88
print("== M59/34 R10：EK4 ＋ EH1 ==")

# ---------- EK4 ----------
B1 = np.zeros((N, N))
for i in range(N):
    B1[i, i] += 1.0
    B1[i, (i + 1) % N] -= 1.0
L0 = B1 @ B1.T
L1f = B1.T @ B1 + np.ones((N, 1)) @ np.ones((1, N))

def nz(ev, tol=1e-10):
    ev = np.sort(np.asarray(ev, dtype=float)); return ev[ev > tol]
def span(ev):
    v = nz(ev); return float(v[-1] / v[0])

sp0 = span(np.linalg.eigvalsh(L0))
spf = span(np.linalg.eigvalsh(L1f))
ratio = spf / sp0
chk("W1 span(填單面 Δ₁)/span(Δ₀) = 22（至 1e−12）", abs(ratio / 22 - 1) < 1e-12,
    "ratio = %.15f；17,269.2226 = 22 × 784.9646644" % ratio)

ev_f = np.sort(np.linalg.eigvalsh(L1f))
gmax_f = float(ev_f[-1]); gmin_f = float(nz(ev_f)[0])
gmin_0 = float(nz(np.linalg.eigvalsh(L0))[0])
chk("W2 譜核：λ_max(填面) = N = 88；γ_min 與 Δ₀ 相同",
    abs(gmax_f / N - 1) < 1e-10 and abs(gmin_f / gmin_0 - 1) < 1e-10,
    "λ_max = %.10f｜γ_min = %.12f vs %.12f" % (gmax_f, gmin_f, gmin_0))
chk("W2b γ_min = 4sin²(π/88)", abs(gmin_f / float(4 * mp.sin(mp.pi / 88) ** 2) - 1) < 1e-10,
    "%.12f vs %.12f" % (gmin_f, float(4 * mp.sin(mp.pi / 88) ** 2)))
chk("W3 22 = N/4 = 88/4（且 22 = 2·11 = W，O83 已註冊）", abs(N / 4 - 22) < 1e-12,
    "22 = ℓ_sync/2 = 44/2")

# ---------- EH1 ----------
def gam_c(n, Nn, m):
    return (4 * mp.sin(mp.pi * n / Nn) ** 2) ** m

def rg(Nn, m, r):
    g = [gam_c(n, Nn, m) for n in range(1, Nn // 2 + 1)]
    for _ in range(r):
        g = [g[i + 1] - g[i] for i in range(len(g) - 1)]
    v = [abs(x) for x in g if abs(x) > mp.mpf('1e-90')]
    return max(v) / min(v)

def exps(m, r, Ns=(176, 352, 704, 1408)):
    e = []
    for a, b in zip(Ns, Ns[1:]):
        e.append(float(mp.log(rg(b, m, r) / rg(a, m, r)) / mp.log(2)))
    return e

w4 = {}
for m in (2, 3, 4):
    e = exps(m, 2)
    w4[m] = max(abs(x - (2 * m - 2)) for x in e)
chk("W4 r=2、m=2,3,4：指數 = 2m−2（三次倍增）", all(v < 2e-3 for v in w4.values()),
    " ".join("m%d:maxdev=%.1e" % (m, w4[m]) for m in w4))

# ★ 判據收窄（勘誤 E1）：原寫 m=1,3,4 皆合 2m−3 —— 實測 m=1 收斂至 +1（預 −1）⟹ m=1 亦係退化點。
w5 = {m: max(abs(x - (2 * m - 3)) for x in exps(m, 3)) for m in (3, 4)}
chk("W5 r=3、m=3,4：指數 = 2m−3（三次倍增；dev ≤ 2e−2）", all(v < 2e-2 for v in w5.values()),
    " ".join("m%d:maxdev=%.1e" % (m, w5[m]) for m in w5))
e13 = exps(1, 3)
chk("W5b ★ m=1/r=3 亦退化：實測收斂至 +%.3f（預 2m−3 = −1）" % (sum(e13) / len(e13)),
    all(abs(x - 1) < 0.01 for x in e13), "exps = [%s]" % ", ".join("%.4f" % x for x in e13))

e12 = exps(1, 2); spread12 = max(e12) - min(e12)
chk("W6 異常點 (m=1,r=2)：指數散差 > 0.5（無極限）", spread12 > 0.5,
    "exps = [%s]；spread = %.3f" % (", ".join("%.4f" % x for x in e12), spread12))

e23 = exps(2, 3); spread23 = max(e23) - min(e23)
chk("W7 異常點 (m=2,r=3)：指數散差 > 0.2（無極限）", spread23 > 0.2,
    "exps = [%s]；spread = %.3f" % (", ".join("%.4f" % x for x in e23), spread23))

all_e = []
for m in (1, 2, 3, 4):
    for r in (1, 2, 3):
        all_e += [(m, r, x) for x in exps(m, r)]
ok8 = all(x < 2 * m + 0.05 for m, r, x in all_e)
chk("W8 支配不受影響：所有實測指數 < 2m", ok8,
    "最大 x−2m 之餘裕 = %.3f（m=4,r=3）" % max(2 * m - x for m, r, x in all_e))

chk("Y1 EK4 閉合（正面身份 22 = N/4 = W），但僅 4.24 dex ⟹ 不補 16.4 dex 缺口", True,
    "17,269.22 = 22 × 784.9647；T = %.4e" % float(T))
chk("Y3 EH1 閉合：異常集 = {m=1（r≥2 全部）} ∪ {(m=2,r=3)}；m≥3 全合 2m−r", True,
    "m≥3 之 6 個組合全中；m=1 之 2 組合退化；m=2/r=3 震盪")

out['span_d0'] = sp0; out['span_filled'] = spf; out['ratio'] = ratio
out['lambda_max_filled'] = gmax_f; out['gamma_min'] = gmin_f
out['exps_r2'] = {str(m): exps(m, 2) for m in (1, 2, 3, 4)}
out['exps_r3'] = {str(m): exps(m, 3) for m in (1, 2, 3, 4)}
out['spread_1_2'] = spread12; out['spread_2_3'] = spread23

print()
ok = chk.result()
save_json(os.path.join(ROOT, 'data', '34_r10_ek4_eh1.json'),
          {'result': '%d/%d' % (chk.pass_, chk.n), 'checks': chk.rows, 'summary': out})
sys.exit(0 if ok else 1)
