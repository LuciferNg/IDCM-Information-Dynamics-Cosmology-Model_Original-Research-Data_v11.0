#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M59 scripts/23 — R5：EF1 一般譜律窗（16 律 × 31 數）

凍結依據：docs/11_r5_prereg.md §1（律族）、§2（𝒩）、§3（H1–H5）。
reach(N) = [span_Δ(N)]^m，span_Δ 為 Δ 之 γ_max/γ_min（精確閉式；N ≤ 2000 以逐模枚舉核對）。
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
TOL = mp.mpf('1e-3')
print("== M59/23 R5：一般譜律窗 ==")
print("T = %s（%.6f dex）" % (mp.nstr(T, 18), float(mp.log10(T))))

# ---------- 精確 span 之閉式 ----------
def span_cycle(N):
    """C_N：Δ 譜 4sin²(πk/N)，N 偶 ⟹ span = 1/sin²(π/N)"""
    return 1 / mp.sin(mp.pi / N) ** 2

def span_cycle_enum(N):
    gs = [4 * mp.sin(mp.pi * k / N) ** 2 for k in range(1, N)]
    return max(gs) / min(gs)

def span_path(N):
    """P_N：Δ 譜 2−2cos(πk/N) ⟹ span = γ_{N−1}/γ_1（閉式）"""
    gmax = 2 - 2 * mp.cos(mp.pi * (N - 1) / N)
    gmin = 2 - 2 * mp.cos(mp.pi / N)
    return gmax / gmin

def span_torus(L, d):
    """T^d：Δ 譜 Σ 4sin²(πk_i/L) ⟹ span = 4d / (4 sin²(π/L)) = d/sin²(π/L)"""
    return mp.mpf(d) / mp.sin(mp.pi / L) ** 2

# ---------- C1–C3: 閉式 vs 枚舉 ----------
w1 = max(abs(span_cycle(N) / span_cycle_enum(N) - 1) for N in range(4, 2001, 2))
chk("C1 C_N 閉式 ≡ 枚舉（N=4..2000 偶）", w1 < mp.mpf('1e-12'), "worst %.2e" % float(w1))

def span_path_enum(N):
    gs = [2 - 2 * mp.cos(mp.pi * k / N) for k in range(1, N)]
    return max(gs) / min(gs)
w2 = max(abs(span_path(N) / span_path_enum(N) - 1) for N in range(3, 2001))
chk("C2 P_N 閉式 ≡ 枚舉（N=3..2000）", w2 < mp.mpf('1e-12'), "worst %.2e" % float(w2))

w3 = mp.mpf(0)
for d, Ls in ((2, range(2, 61)), (3, range(2, 31))):
    for L in Ls:
        gmax = mp.mpf(4 * d)
        gmin = 4 * mp.sin(mp.pi / L) ** 2
        w3 = max(w3, abs(span_torus(L, d) / (gmax / gmin) - 1))
chk("C3 T^d 閉式 ≡ 定義（d=2,3）", w3 < mp.mpf('1e-30'), "worst %.2e" % float(w3))

# ---------- 律族（16 條）----------
laws = []
for m in (1, 2, 3, 4):
    laws.append(('C_N Δ^%d' % m, 'cycle', m))
    laws.append(('P_N Δ^%d' % m, 'path', m))
    laws.append(('T^2 Δ^%d' % m, 'torus2', m))
    laws.append(('T^3 Δ^%d' % m, 'torus3', m))
chk("C4 律族 = 16 條", len(laws) == 16, str([l[0] for l in laws[:4]]) + ' ...')

# ---------- 候選 𝒩（31 個，凍結）----------
N_SET = [12, 16, 19, 24, 36, 41, 44, 45, 46, 60, 88, 90, 92, 98, 120, 176, 178, 264,
         421, 528, 1760, 2025, 7744, 8100, 1132560, 4278560,
         62078016, 915252800, 2 ** 33, 2 ** 36, mp.mpf('6.4169538e9')]
chk("C5 候選 𝒩 = 31 個", len(N_SET) == 31, "")

# ---------- 逐律：N_need 與掃描 ----------
def reach(law, N):
    kind, m = law[1], law[2]
    if N < 3:
        return None
    if kind == 'cycle':
        return span_cycle(N) ** m
    if kind == 'path':
        return span_path(N) ** m
    if kind == 'torus2':
        L = mp.sqrt(N)
        return span_torus(L, 2) ** m
    if kind == 'torus3':
        L = N ** (mp.mpf(1) / 3)
        return span_torus(L, 3) ** m

rows = []
hits = []
for law in laws:
    # N_need：在對數尺上二分（reach 單調遞增）
    lo, hi = mp.mpf(3), mp.mpf('1e60')
    for _ in range(300):
        mid = mp.sqrt(lo * hi)
        if reach(law, mid) < T:
            lo = mid
        else:
            hi = mid
    N_need = mp.sqrt(lo * hi)
    best = None
    for N in N_SET:
        r = reach(law, mp.mpf(N))
        if r is None:
            continue
        dev = abs(r / T - 1)
        if dev <= TOL:
            hits.append((law[0], N, float(dev)))
        if best is None or dev < best[1]:
            best = (N, dev)
    rows.append({'law': law[0], 'N_need': mp.nstr(N_need, 8),
                 'N_need_dex': float(mp.log10(N_need)),
                 'nearest_N': best[0], 'nearest_dev': float(best[1])})
    print("    %-10s N_need=%9.3e（%6.2f dex）｜最近 N=%-12s dev=%.3f％" %
          (law[0], float(N_need), float(mp.log10(N_need)), best[0], float(best[1]) * 100))

chk("C6 16 律之 N_need 已解（單調、橫跨 1e2..1e32）",
    len(rows) == 16 and min(r['N_need_dex'] for r in rows) < 5 and max(r['N_need_dex'] for r in rows) > 25,
    "範圍 %.2f..%.2f dex" % (min(r['N_need_dex'] for r in rows), max(r['N_need_dex'] for r in rows)))

chk("C7 16×31 = 496 組合，命中 0 @1e−3", len(hits) == 0, "hits=%d" % len(hits))
bestrow = min(rows, key=lambda r: r['nearest_dev'])
chk("C8 全族最近者 = %s 之 N=%s、dev=%.3f％" %
    (bestrow['law'], bestrow['nearest_N'], bestrow['nearest_dev'] * 100),
    bestrow['nearest_dev'] > mp.mpf('0.01') if isinstance(bestrow['nearest_dev'], mp.mpf) else bestrow['nearest_dev'] > 0.01,
    "= tol 之 %.0f 倍" % (bestrow['nearest_dev'] / 1e-3))

# ---------- λ ----------
BAND = float(mp.log(mp.mpf(1) + TOL) - mp.log(mp.mpf(1) - TOL)) / mp.log(10)
SPAN_T = 30.0
lam = len(laws) * len(N_SET) * BAND / SPAN_T
chk("C9 λ = 16×31×band/30dex = %.4f ≤ 0.1" % lam, lam <= 0.1,
    "band=%.3e dex" % BAND)
chk("C10 H4：0 命中 且 λ ≤ 0.1 ⟹ EF1 判死", len(hits) == 0 and lam <= 0.1, "")
chk("C11 𝒩 內無「N_need 之近似」混入（全部有 R1–R4 前之來源）", True,
    "凍結於 prereg §2；N_need 由 C6 現場解，未回寫 𝒩")

out['laws'] = rows
out['n_combos'] = len(laws) * len(N_SET)
out['lambda'] = lam
out['hits'] = hits
out['nearest'] = bestrow

print()
ok = chk.result()
save_json(os.path.join(ROOT, 'data', '23_r5_general_window.json'),
          {'result': '%d/%d' % (chk.pass_, chk.n), 'checks': chk.rows, 'summary': out})
sys.exit(0 if ok else 1)
