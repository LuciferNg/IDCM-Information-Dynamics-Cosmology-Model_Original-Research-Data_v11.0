#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M59 scripts/02 — 粗粒化階梯窮舉 ＋ 容量定理（C2／C6）

凍結依據：docs/01_r1_prereg.md §1 D3–D5、§2 C2／C6。
D3 chain: N₀=88 → N_{j+1}=N_j/b_j，b_j ∈ ℤ≥2、b_j|N_j、N_D ≥ 2（N_D=1 退化 γ_min=0，禁）
D4 reach(chain) ≡ Π span(N_j)/span(N_{j+1}) ≡ span(88)/span(N_D)（望遠鏡）
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mpmath as mp
from lib_spectrum import DPS, span, span_gen, target_T, Chk, save_json

mp.mp.dps = DPS
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
chk = Chk()
out = {}

# span 用直接法（奇數終點亦正確）
def sp(N):
    return span_gen(N)

# ---------- 窮舉全部 admissible chain（D3）----------
def divisors_ge2(n):
    return [b for b in range(2, n + 1) if n % b == 0]

chains = []
def walk(path, steps):
    N = path[-1]
    if len(path) > 1:
        chains.append((tuple(path), tuple(steps)))
    if N == 2:
        return
    for b in divisors_ge2(N):
        M = N // b
        if M >= 2:
            steps.append(b)
            path.append(M)
            walk(path, steps)
            path.pop()
            steps.pop()

walk([88], [])
chk("C2a chain 窮舉非空", len(chains) > 0, "chains=%d" % len(chains))

# ---------- 每條 chain 之 reach（望遠鏡）＋ d_eff ----------
rows = []
worst_tel = mp.mpf(0)
for path, steps in chains:
    prod = mp.mpf(1)
    for a, b in zip(path[:-1], path[1:]):
        prod *= sp(a) / sp(b)
    tele = sp(88) / sp(path[-1])
    worst_tel = max(worst_tel, abs(prod / tele - 1))
    bprod = mp.mpf(1)
    for b in steps:
        bprod *= b
    rows.append({'path': list(path), 'steps': list(steps),
                 'reach': mp.nstr(tele, 12), 'reach_f': tele,
                 'd_eff': mp.nstr(mp.log(tele) / mp.log(bprod), 10),
                 'base_prod': int(bprod) if bprod == int(bprod) else mp.nstr(bprod, 8)})
chk("C2b 望遠鏡恆等（逐 chain）", worst_tel < mp.mpf('1e-40'),
    "worst rel=%s；chains=%d" % (mp.nstr(worst_tel, 4), len(rows)))

# ---------- reach 只由終點決定（與 b 之選法無關）----------
by_term = {}
for r in rows:
    by_term.setdefault(r['path'][-1], set()).add(mp.nstr(r['reach_f'], 10))
chk("C2c reach 只由終點 N_D 決定（同終點同值）",
    all(len(v) == 1 for v in by_term.values()),
    "終點集=%s" % sorted(by_term))

# ---------- 容量界：sup reach = span(88)/span(2) ----------
reach_max = max(r['reach_f'] for r in rows)
bound = sp(88) / sp(2)
argmax = [r['path'] for r in rows if abs(r['reach_f'] - reach_max) < mp.mpf('1e-30')][0]
chk("C2d sup reach = span(88)/span(2)", abs(reach_max - bound) < mp.mpf('1e-30'),
    "sup=%s（終點=%s）" % (mp.nstr(reach_max, 16), argmax[-1]))
chk("C2e span(2)=1（終點 2 之 span）", abs(sp(2) - 1) < mp.mpf('1e-50'), "")
out['sup_reach'] = mp.nstr(reach_max, 20)
out['sup_reach_dex'] = mp.nstr(mp.log10(reach_max), 10)
print("  [量] sup reach = %s  = %s dex" % (mp.nstr(reach_max, 16), mp.nstr(mp.log10(reach_max), 10)))

# ---------- 單調性：span 隨 N_D 遞減 ⟹ 最大在最小終點 ----------
mono = all(sp(a) < sp(b) for a, b in zip(range(3, 88), range(4, 89)))
chk("C2f span(N) 對 N 嚴格單調 N=3..88", mono, "")

# ---------- 終點 ≥ 3（即唔准用退化終點）時之容量 ----------
reach_max3 = max(r['reach_f'] for r in rows if r['path'][-1] >= 3)
chk("C2g 終點≥3 之容量 < 785", reach_max3 < reach_max,
    "sup(N_D≥3)=%s = %s dex" % (mp.nstr(reach_max3, 10), mp.nstr(mp.log10(reach_max3), 8)))

# ---------- 對目標 T ----------
T = target_T()['i_MPL_over_M0']
ratio = T / reach_max
dex_gap = mp.log10(T) - mp.log10(reach_max)
chk("C2h 容量 < T（差 > 1 dex ⟹ C6 成立）", dex_gap > 1,
    "T/sup=%s ⟹ 差 %s dex" % (mp.nstr(ratio, 8), mp.nstr(dex_gap, 10)))
out['deficit_dex_chain'] = mp.nstr(dex_gap, 10)
out['T_over_sup'] = mp.nstr(ratio, 12)

# ---------- 純 b=2 階梯（倍半細分之粗粒化）：88→44→22→11 即終 ----------
nd = [88]
while nd[-1] % 2 == 0 and nd[-1] // 2 >= 2:
    nd.append(nd[-1] // 2)
reach_dbl = sp(88) / sp(nd[-1])
chk("C2i b=2 階梯終止於奇環 11（唔可再半）", nd[-1] == 11 and nd[-1] % 2 == 1,
    "path=%s ⟹ reach=%s = %s dex" % (nd, mp.nstr(reach_dbl, 10), mp.nstr(mp.log10(reach_dbl), 8)))
out['doubling_ladder'] = {'path': nd, 'reach': mp.nstr(reach_dbl, 12),
                          'dex': mp.nstr(mp.log10(reach_dbl), 10)}
chk("C2j b=2 階梯只有 3 層（深度上限）", len(nd) - 1 == 3, "D_max=%d" % (len(nd) - 1))

# ---------- d_eff 之基依賴（誠實標註）----------
d_eff_b4 = mp.log(sp(176) / sp(88)) / mp.log(4)
d_eff_b2 = mp.log(sp(176) / sp(88)) / mp.log(2)
chk("C2k d_eff 依基不同（B=4→0.99977；b=2→1.99954）",
    abs(d_eff_b4 - mp.mpf('0.999770151318')) < mp.mpf('1e-11') and abs(d_eff_b2 - 2 * d_eff_b4) < mp.mpf('1e-30'),
    "d_eff(ln4)=%s｜d_eff(ln2)=%s" % (mp.nstr(d_eff_b4, 12), mp.nstr(d_eff_b2, 12)))
out['d_eff_b4'] = mp.nstr(d_eff_b4, 14)
out['d_eff_b2'] = mp.nstr(d_eff_b2, 14)

# 逐層比 → 4（N→∞）之收斂（自相似）
conv = [(N, mp.nstr(sp(N) / sp(N // 2), 10)) for N in (176, 352, 704, 1408, 2816)]
chk("C2l 逐層比 span(N)/span(N/2) → 4（自相似）",
    sp(2816) / sp(1408) > mp.mpf('3.99999'), "  ".join("%d:%s" % (a, b) for a, b in conv))
out['level_ratio_conv'] = conv

print()
ok = chk.result()
out['results'] = rows
save_json(os.path.join(ROOT, 'data', '02_ladder_capacity.json'),
          {'result': '%d/%d' % (chk.pass_, chk.n), 'checks': chk.rows,
           'n_chains': len(rows), 'summary': out})
sys.exit(0 if ok else 1)
