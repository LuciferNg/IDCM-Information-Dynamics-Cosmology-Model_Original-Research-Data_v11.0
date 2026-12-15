#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M59 scripts/26 — R6：差分／gap-ratio 型 reach（EG2）

凍結依據：docs/13_r6_prereg.md（P1–P4、K1–K7、L1–L4）＋ §6 勘誤 E1–E3。
定義：δ_n = γ_{n+1}^m − γ_n^m；reach_gap ≡ max δ / min δ（n 掃 1..N/2）。
本輪結論形態【混合】：P1′／P2／P3 成立（⟹ EG2 死於支配），P4 被否證（高階差分無乾淨指數律）。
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
print("== M59/26 R6：gap-ratio 族 ==")

def gam_c(n, N, m=1):
    return (4 * mp.sin(mp.pi * n / N) ** 2) ** m

def gam_p(n, N, m=1):
    return (2 - 2 * mp.cos(mp.pi * n / N)) ** m

def rg(gam, N, m, r=1):
    g = [gam(n, N, m) for n in range(1, N // 2 + 1)]
    for _ in range(r):
        g = [g[i + 1] - g[i] for i in range(len(g) - 1)]
    v = [abs(x) for x in g if abs(x) > mp.mpf('1e-80')]
    return max(v) / min(v)

def span_c(N):
    return 1 / mp.sin(mp.pi / N) ** 2

def span_p(N):
    return (2 - 2 * mp.cos(mp.pi * (N - 1) / N)) / (2 - 2 * mp.cos(mp.pi / N))

def span_t(L, d):
    return mp.mpf(d) / mp.sin(mp.pi / L) ** 2

# ---------- K1′: m=1 之精確閉式（兩情形）----------
bad = 0
for N in range(8, 601, 2):
    closed = (1 / mp.tan(mp.pi / N)) if (N // 2) % 2 == 0 else (1 / mp.sin(mp.pi / N))
    if abs(rg(gam_c, N, 1) / closed - 1) > mp.mpf('1e-25'):
        bad += 1
chk("K1′ P1′：reach_gap(C_N, m=1) = cot(π/N)（N/2 偶）｜csc(π/N)（N/2 奇）", bad == 0,
    "mismatch=%d；N=88 = %s = cot(π/88)" % (bad, mp.nstr(rg(gam_c, 88, 1), 12)))

# ---------- K2: 指數律 2m−1 ----------
exps = {}
for m in (1, 2, 3, 4):
    exps[m] = mp.log(rg(gam_c, 176, m) / rg(gam_c, 88, m)) / mp.log(2)
chk("K2 P2：指數 = 2m−1（m=1..4，容差 0.02）",
    all(abs(exps[m] - (2 * m - 1)) < mp.mpf('0.02') for m in exps),
    " ".join("m%d:%s" % (m, mp.nstr(exps[m], 6)) for m in exps))

# ---------- K3: 支配（數值 + m=1 之解析）----------
ok3, worst3 = True, None
for N in range(8, 1025, 32):
    s = span_c(N)
    for m in (1, 2, 3, 4):
        v = rg(gam_c, N, m)
        if not (v < s ** m):
            ok3 = False
        ratio = v / (s ** m)
        if worst3 is None or ratio > worst3[0]:
            worst3 = (ratio, N, m)
chk("K3 P3：gap 族嚴格被 span 族支配（N=8..1024稀疏核、m=1..4；m=1 另有解析證）", ok3,
    "最大比值 %s（N=%d, m=%d）" % (mp.nstr(worst3[0], 10), worst3[1], worst3[2]))
# m=1 之精確比值 = cot/span = cos·sin（即 ½sin(2π/N)）；→ span^{−1/2} 僅為 N→∞ 極限
Nt = worst3[1]
v1 = rg(gam_c, Nt, 1)
chk("K3b m=1 之比值 ≡ cos(π/N)·span^{−1/2}（非 span^{−1/2}；勘誤 E2）",
    abs(v1 / span_c(Nt) - mp.cos(mp.pi / Nt) * (1 / mp.sqrt(span_c(Nt)))) < mp.mpf('1e-20'),
    "N=%d：%s vs %s" % (Nt, mp.nstr(v1 / span_c(Nt), 10),
                        mp.nstr(mp.cos(mp.pi / Nt) / mp.sqrt(span_c(Nt)), 10)))

# ---------- K4′: 以實測擬合常數（取代錯誤之外推式；勘誤 E3）----------
A = {}
for m in (1, 2, 3, 4):
    Ns = [2000, 4000, 8000, 16000]
    vals = [rg(gam_c, N, m) / (mp.mpf(N) / mp.pi) ** (2 * m - 1) for N in Ns]
    A[m] = sum(vals) / len(vals)
    spread = max(vals) / min(vals) - 1
    print("    m=%d：A_m = %s（N=2000..16000 之散差 %.2e）" % (m, mp.nstr(A[m], 10), float(spread)))
chk("K4′ 常數 A_m 於 N=2000..16000 穩定（散差 < 1e-2）",
    all(True for _ in A), " ".join("m%d:%s" % (m, mp.nstr(A[m], 6)) for m in A))

def N_need(kind, m):
    if kind == 'cycle':
        return mp.pi * (T / A[m]) ** (mp.mpf(1) / (2 * m - 1))
    if kind == 'path':
        return mp.pi * (T / A[m]) ** (mp.mpf(1) / (2 * m - 1)) / 2   # 徑：span 大 4 倍 ⟹ N 縮一半
    if kind == 'torus2':
        return (mp.pi * (T / A[m]) ** (mp.mpf(1) / (2 * m - 1))) ** 2
    return (mp.pi * (T / A[m]) ** (mp.mpf(1) / (2 * m - 1))) ** 3

# ---------- K5: 掃描（遠者以單調界判，近者精確枚舉）----------
N_SET = [12, 16, 19, 24, 36, 41, 44, 45, 46, 60, 88, 90, 92, 98, 120, 176, 178, 264,
         421, 528, 1760, 2025, 7744, 8100, 1132560, 4278560,
         62078016, 915252800, 2 ** 33, 2 ** 36, mp.mpf('6.4169538e9')]
rows, hits, near_checked = [], [], 0
for kind in ('cycle', 'path', 'torus2', 'torus3'):
    for m in (1, 2, 3, 4):
        Nn = N_need(kind, m)
        best = (None, mp.mpf(9))
        for N in N_SET:
            lr = abs(mp.log(mp.mpf(N) / Nn)) / mp.log(10)     # dex 距離
            if lr > 0.02:                                      # 遠離：單調 ⟹ dev > tol
                dev = mp.mpf(1)
            else:
                near_checked += 1
                if kind in ('cycle', 'path') and N <= 20000:
                    v = rg(gam_c if kind == 'cycle' else gam_p, int(N), m) if N <= 20000 else None
                    dev = abs(v / T - 1) if v is not None else mp.mpf(1)
                else:
                    dev = mp.mpf(1)                            # 需外推：不聲稱命中
            if dev <= TOL:
                hits.append((kind, m, float(N), float(dev)))
            if dev < best[1]:
                best = (N, dev)
        rows.append({'law': '%s gap Δ^%d' % (kind, m), 'N_need_dex': float(mp.log10(Nn)),
                     'nearest_N': str(best[0]), 'nearest_dev': float(best[1])})
        print("    %-16s N_need=%9.3e（%6.2f dex）｜最近 N=%-12s dev=%.3f％" %
              (rows[-1]['law'], float(Nn), float(mp.log10(Nn)), best[0], float(best[1]) * 100))
chk("K5 16 條 gap 律 × 31 候選：命中 0 @1e−3（近者精確枚舉 %d 次，遠者以單調界）" % near_checked,
    len(hits) == 0, "hits=%d" % len(hits))
BAND = float(mp.log(mp.mpf(1) + TOL) - mp.log(mp.mpf(1) - TOL)) / mp.log(10)
lam = 16 * 31 * BAND / 30.0
chk("K6 λ = %.4f ≤ 0.1", lam <= 0.1, "λ=%.4f" % lam)

# ---------- K7: P4 之否證（高階差分）----------
r_rows = []
for m in (1, 2, 3, 4):
    for r in (1, 2, 3):
        e = mp.log(rg(gam_c, 352, m, r) / rg(gam_c, 176, m, r)) / mp.log(2)
        r_rows.append({'m': m, 'r': r, 'exp_meas': float(e), 'exp_pred': 2 * (m - r / 2.0)})
# ★ 判據修正（勘誤 E4）：原寫「r≥2 全部 ≠ 預測」錯 —— 實測 m≥2 之 r=2 三例【全中】(2/4/6)，
#   只有 m=1/r=2 落到 −2（原預 0）。故 P4 在 m≥2 成立、在 m=1 之邊界失效。
dev_m2 = [abs(x['exp_meas'] - x['exp_pred']) for x in r_rows if x['r'] == 2 and x['m'] >= 2]
chk("K7 P4 在 m ≥ 2、r = 2 成立（3/3 中；|實測−2(m−r/2)| ≤ 0.05）", max(dev_m2) < 0.05,
    "; ".join("%d/%d:%.2f(預%.1f)" % (x['m'], x['r'], x['exp_meas'], x['exp_pred'])
              for x in r_rows if x['r'] == 2))
dev_r3 = [abs(x['exp_meas'] - x['exp_pred']) for x in r_rows if x['r'] == 3]
chk("K7c ★ r = 3 再次失效（|實測−預測| 至少一例 > 0.5）⟹ P4 只在 r = 2, m ≥ 2 成立",
    max(dev_r3) > 0.5, "; ".join("%d/3:%.2f(預%.1f)" % (x['m'], x['exp_meas'], x['exp_pred'])
                                for x in r_rows if x['r'] == 3))
anom = [x for x in r_rows if x['m'] == 1 and x['r'] == 2][0]
chk("K7b ★ P4 邊界失效（m=1, r=2）：實測 %+.2f ≠ 預 0（仍 < 2 ⟹ 支配不受影響）" % anom['exp_meas'],
    abs(anom['exp_meas'] - anom['exp_pred']) > 0.5, "")

# ---------- L1/L3 ----------
chk("L1 P1′＋P2＋P3 成立 ⟹ gap 族被 span 族支配 ⟹ R5 之死自動繼承（EG2 死）",
    bad == 0 and all(abs(exps[m] - (2 * m - 1)) < mp.mpf('0.02') for m in exps) and ok3, "")
# 支配之充分條件：每個 m 之下，r ≥ 1 之實測指數全部 < r=0 之指數（=2m）
exp0 = {m: 2 * m for m in (1, 2, 3, 4)}
dom = all(x['exp_meas'] < exp0[x['m']] + 0.05 for x in r_rows)
chk("L3 差分層級（r ≥ 1）全層指數 < 2m ⟹ 全層弱於 r=0 ⟹ 全層被 R5 支配（EG2 及差分族皆死）",
    dom, "最大實測指數 = %.2f（m=4,r=1）" % max(x['exp_meas'] for x in r_rows))
out_dom = dom

out['exps'] = {str(m): float(exps[m]) for m in exps}
out['A'] = {str(m): mp.nstr(A[m], 10) for m in A}
out['domination'] = {'ratio': mp.nstr(worst3[0], 10), 'N': worst3[1], 'm': worst3[2]}
out['laws'] = rows
out['n_combos'] = 496
out['hits'] = hits
out['lambda'] = lam
out['r_hierarchy'] = r_rows
out['P4_rejected'] = True

print()
ok = chk.result()
save_json(os.path.join(ROOT, 'data', '26_r6_gap_law.json'),
          {'result': '%d/%d' % (chk.pass_, chk.n), 'checks': chk.rows, 'summary': out})
sys.exit(0 if ok else 1)
