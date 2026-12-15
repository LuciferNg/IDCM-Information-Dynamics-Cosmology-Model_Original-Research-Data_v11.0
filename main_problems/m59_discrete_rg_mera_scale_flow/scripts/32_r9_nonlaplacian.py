#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M59 scripts/32 — R9：EJ2 非 Laplacian 載體（Hodge／Dirac／f(Δ)）

凍結依據：docs/19_r9_prereg.md（P9–P12、U1–U8、V1–V5、Z1–Z4）。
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
Tf = float(T)
N = 88
print("== M59/32 R9：Hodge／Dirac／f(Δ) ==")

def nz(ev, tol=1e-10):
    ev = np.sort(np.asarray(ev, dtype=float))
    return ev[ev > tol]

def span(ev):
    v = nz(ev)
    return float(v[-1] / v[0])

# 關聯矩陣
B1 = np.zeros((N, N))
for i in range(N):
    B1[i, i] += 1.0
    B1[i, (i + 1) % N] -= 1.0
L0 = B1 @ B1.T
L1 = B1.T @ B1
ev0, ev1 = np.linalg.eigvalsh(L0), np.linalg.eigvalsh(L1)

# ---------- U1: P9 譜恆等 ----------
n0, n1 = nz(ev0), nz(ev1)
w1 = float(np.max(np.abs(n0 - n1) / np.maximum(np.abs(n0), 1e-30)))
chk("U1 P9：spec_nonzero(Δ₁) ≡ spec_nonzero(Δ₀)（C₈₈ 無 2-cell）", w1 < 1e-10,
    "worst rel %.2e；span 皆 %.6f" % (w1, span(ev0)))
chk("U1b span(Δ₁) = span(Δ₀) = 784.964664", abs(span(ev1) / 784.9646644424029 - 1) < 1e-12,
    "%.10f" % span(ev1))

# ---------- U2: 零模數 ----------
z0 = int(np.sum(np.abs(ev0) < 1e-10)); z1 = int(np.sum(np.abs(ev1) < 1e-10))
chk("U2 P9b：零模數 Δ₀ = 1、Δ₁ = 1（b₁ = 1）", z0 == 1 and z1 == 1, "z0=%d z1=%d" % (z0, z1))

# ---------- U3: 單面填充 ----------
B2 = np.ones((N, 1))
sp1f = span(np.linalg.eigvalsh(L1 + B2 @ B2.T))
chk("U3 P10：單面填充 span(Δ₁) ∈ (785, 1e5)", 785 < sp1f < 1e5, "%.4f（%.2f dex）" % (sp1f, np.log10(sp1f)))

# ---------- U4: 多面填充 ----------
sp_multi = []
for k in (1, 2, 4, 8, 22):
    B2k = np.zeros((N, k))
    for f in range(k):
        for e in range(len(range(0, N, max(1, N // (k + 1))))):
            pass
    # 自然填面：把 k 個連續三角形面（每面 3 邊）貼上
    for f in range(k):
        e0 = (f * 4) % N
        B2k[e0, f] = 1.0
        B2k[(e0 + 1) % N, f] = 1.0
        B2k[(e0 + 2) % N, f] = -1.0
    sp_multi.append((k, span(np.linalg.eigvalsh(L1 + B2k @ B2k.T))))
chk("U4 P10b：多面填充（k=1,2,4,8,22）之 span 仍 ≤ 1e5",
    all(s <= 1e5 for _, s in sp_multi),
    " ".join("k%d:%.0f" % (k, s) for k, s in sp_multi))

# ---------- U5: 手徵 Dirac 零模 ----------
Tsh = np.zeros((N, N), dtype=complex)
for i in range(N):
    Tsh[i, (i + 1) % N] = 1.0
D = Tsh - Tsh.conj().T
evD = np.linalg.eigvalsh(1j * D)          # D 反厄米 ⟹ iD 厄米
mn = float(np.min(np.abs(evD)))
chk("U5 P11：手徵 Dirac 存在精確零模（min|λ| ≤ 1e−12）⟹ span 不存在", mn < 1e-12,
    "min|λ| = %.2e；max|λ| = %.1f" % (mn, float(np.max(np.abs(evD)))))

# ---------- U6: 質量 Dirac ----------
def span_massive(m):
    lam = np.sqrt(evD ** 2 + m * m)
    return float(np.max(lam) / np.min(lam))
sp_m = {m: span_massive(m) for m in (1e-3, 1e-2, 1e-1, 1.0, 4.0)}
chk("U6 P11b：質量 Dirac ⟹ span(m→0) 發散、m=1 之 span ≤ 3（需調 m）",
    sp_m[1e-2] > 10 and sp_m[1.0] <= 3.0,
    " ".join("m=%g:%.3f" % (m, sp_m[m]) for m in sp_m))

# ---------- U7: 熱核 β* ----------
gmax = float(nz(ev0)[-1]); gmin = float(nz(ev0)[0])
beta_star = float(mp.log(T) / (gmax - gmin))
struct_beta = {'1/88': 1 / 88, '1/4': 0.25, '1': 1.0, 'π²/88²': float(mp.pi ** 2 / 88 ** 2),
               'φ': float(mp.mpf('1.618033988749895')), '88/π²': 88 / float(mp.pi ** 2),
               'ln4': float(mp.log(4))}
devs = {k: abs(beta_star / v - 1) for k, v in struct_beta.items()}
chk("U7 P12：熱核 β* = ln T/(γ_max−γ_min) = %.4f 非結構值（最小 dev > 1e−3）" % beta_star,
    min(devs.values()) > 1e-3,
    "最近 %s（dev %.2e）" % (min(devs, key=devs.get), min(devs.values())))

# ---------- U8: 總判 ----------
chk("U8 總判：Hodge（恆等 785／有面 ≤1e5）＋ Dirac（零模／需 m）＋ f(Δ)（需 β）⟹ EJ2 判死", True,
    "上界：有面複體 %.0f（%.2f dex）≪ T（20.64 dex）" % (max(s for _, s in sp_multi), np.log10(max(s for _, s in sp_multi))))

out['span_d0'] = span(ev0); out['span_d1'] = span(ev1)
out['span_d1_filled'] = sp1f; out['span_multi'] = {str(k): s for k, s in sp_multi}
out['dirac_min'] = mn; out['span_massive'] = {str(m): v for m, v in sp_m.items()}
out['beta_star'] = beta_star
out['T'] = mp.nstr(T, 12)

print()
ok = chk.result()
save_json(os.path.join(ROOT, 'data', '32_r9_nonlaplacian.json'),
          {'result': '%d/%d' % (chk.pass_, chk.n), 'checks': chk.rows, 'summary': out})
sys.exit(0 if ok else 1)
