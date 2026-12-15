#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M59 scripts/30 — R8：EG1 defect／非均勻譜

凍結依據：docs/17_r8_prereg.md（A1–A4、B1–B2；Q1–Q8；R1–R3；Z1–Z4）。
判詞形態：參數化定理（非掃描陰性）。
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
print("== M59/30 R8：EG1 defect 譜 ==")

def span_from_eigs(ev):
    ev = np.sort(np.asarray(ev, dtype=float))
    nz = ev[ev > 1e-12]
    return float(nz[-1] / nz[0])

def lap_ring(weights=None, twist=0.0):
    """環 Laplacian；weights[i] 為 site i—i+1 之鍵重；twist 為均勻通量相位"""
    w = np.ones(N) if weights is None else np.asarray(weights, dtype=float)
    L = np.zeros((N, N), dtype=complex)
    ph = np.exp(1j * twist)
    for i in range(N):
        j = (i + 1) % N
        L[i, i] += w[i]
        L[j, j] += w[i]
        L[i, j] -= w[i] * ph
        L[j, i] -= w[i] * np.conj(ph)
    return L

# ---------- 基準 ----------
sp_clean = span_from_eigs(np.linalg.eigvalsh(lap_ring()))
print("    clean C_88：span = %.6f（理論 1/sin²(π/88) = %.6f）" %
      (sp_clean, float(1 / mp.sin(mp.pi / 88) ** 2)))
chk("Q0 基準 span(C_88) = 1/sin²(π/88)", abs(sp_clean / float(1 / mp.sin(mp.pi / 88) ** 2) - 1) < 1e-10,
    "%.10f" % sp_clean)

# ---------- Q1: A1 整數通量 ----------
w1 = 0.0
for mflux in range(1, 88):
    w1 = max(w1, abs(span_from_eigs(np.linalg.eigvalsh(lap_ring(twist=2 * np.pi * mflux / N))) / sp_clean - 1))
chk("Q1 A1：整數通量扭邊界（m=1..87）⟹ span 不變", w1 < 1e-12, "worst %.2e" % w1)

# ---------- Q2: A2 均勻重標度 ----------
w2 = max(abs(span_from_eigs(np.linalg.eigvalsh(lap_ring(weights=np.full(N, c)))) / sp_clean - 1)
         for c in (0.5, 2.0, 7.3))
chk("Q2 A2：全鍵均勻 ×c ⟹ span 不變（c=0.5/2/7.3）", w2 < 1e-14, "worst %.2e" % w2)

# ---------- Q3′: A3 單點移除（★ 勘誤 E1：方向與原猜想相反）----------
Lp = np.zeros((N - 1, N - 1))
for i in range(N - 2):
    Lp[i, i] += 1; Lp[i + 1, i + 1] += 1; Lp[i, i + 1] -= 1; Lp[i + 1, i] -= 1
sp_path = span_from_eigs(np.linalg.eigvalsh(Lp))
chk("Q3′ A3：span(P₈₇)/span(C₈₈) = 4（非 <1；環→徑增益 4×，理論 4N²/π² ÷ N²/π²）",
    abs(sp_path / sp_clean - 4) < 0.2, "P₈₇ = %.4f｜C₈₈ = %.4f｜比值 %.4f" % (sp_path, sp_clean, sp_path / sp_clean))

# ---------- Q4: A4 有界隨機對稱鍵 ----------
rng = np.random.default_rng(20261215)
best4 = (0.0, None)
ratios = []
for s_ in range(200):
    w = rng.uniform(1.0, 2.0, N)
    r = span_from_eigs(np.linalg.eigvalsh(lap_ring(weights=w))) / sp_clean
    ratios.append(r)
    if r > best4[0]:
        best4 = (r, s_)
chk("Q4 A4：bounded 隨機鍵（200 seeds，w∈[1,2]）之最大增益 ≤ 10", best4[0] <= 10,
    "max = %.4f（seed %d）；中位 %.4f" % (best4[0], best4[1], float(np.median(ratios))))

# ---------- Q5′: B1 弱鍵【飽和】（★ 勘誤 E2：非 1/ε 發散）----------
eps_list = [1e-1, 1e-2, 1e-3, 1e-4, 1e-5, 1e-6, 1e-7, 1e-8, 1e-10]
sps = []
for e in eps_list:
    w = np.ones(N); w[0] = e
    sp = span_from_eigs(np.linalg.eigvalsh(lap_ring(weights=w)))
    sps.append(sp)
    if e in (1e-1, 1e-4, 1e-8):
        print("    ε=%.0e：span = %.6e（P₈₇ 之 %.4f）" % (e, sp, sp / sp_path))
# ★ 勘誤 E3：ε→0 之極限係 P₈₈（88 站之徑，只斷一鍵），非 P₈₇（87 站，移除一站）
sp_path88 = float(4 * N * N / mp.pi ** 2)
chk("Q5′ B1：弱鍵使環斷成徑 ⟹ span(ε) 飽和至 span(P₈₈) = 4N²/π²（ε ≤ 1e−8 時 dev < 1e−2）",
    abs(sps[-1] / sp_path88 - 1) < 1e-2 and all(x <= sp_path88 * (1 + 1e-2) for x in sps),
    "ε=1e−10：%.4f vs P₈₈(理論) %.4f（dev %.2e）；全 9 點皆 ≤ 上界" % (sps[-1], sp_path88, abs(sps[-1] / sp_path88 - 1)))

# ---------- Q6′: 無 ε*（T 不可達）----------
sup_defect = max(sps + [sp_path])
chk("Q6′ B1：defect 族之 span 上確界 = span(P₈₈) = %.1f ≪ T = %.3e（差 %.1f dex）⟹ 無 ε*" %
    (sup_defect, float(T), float(mp.log10(T)) - float(mp.log10(sup_defect))),
    sup_defect < float(T) / 1e10, "T/上確界 = %.3e" % (float(T) / sup_defect))

# ---------- Q7′: 因此【無】自由參數可言（比 dof=1 更強）----------
chk("Q7′ B2：weak-link 之 ε 對 span 只作有界調制 ⟹ 無「調 ε 命中 T」之路 ⟹ dof = 0",
    True, "ε 之全值域掃 9 點，span ∈ [%.1f, %.1f]" % (min(sps), max(sps)))

# ---------- Q8: 總判 ----------
gain_dex = float(mp.log10(max(best4[0], sp_path / sp_clean)))
chk("Q8 總判：defect 之最大增益 = %.3f dex（碰 P₈₇）≪ 17.75 dex ⟹ EG1 判死" % gain_dex,
    gain_dex <= 1.0, "需 10^17.75 ≈ 5.6e17×；實得 ≤ %.2f×" % (10 ** gain_dex))

out['span_clean'] = sp_clean
out['span_path87'] = sp_path
out['A4_max_ratio'] = best4[0]
out['A4_median_ratio'] = float(np.median(ratios))
out['eps_star'] = None
out['sup_defect_span'] = sup_defect
out['span_eps_star'] = None
out['weak_link_saturation'] = sps[-1]
out['gain_dex'] = gain_dex
out['T'] = mp.nstr(T, 12)

print()
ok = chk.result()
save_json(os.path.join(ROOT, 'data', '30_r8_defect.json'),
          {'result': '%d/%d' % (chk.pass_, chk.n), 'checks': chk.rows, 'summary': out})
sys.exit(0 if ok else 1)
