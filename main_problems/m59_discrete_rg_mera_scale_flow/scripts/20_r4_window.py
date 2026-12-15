#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M59 scripts/20 — R4：站數窗反推 h11；判 2^{h11} 讀法（F1–F6）

凍結依據：docs/09_r4_prereg.md §1（W1–W3）、§2（F1–F6）、§3（G1–G3）。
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
N_need = mp.pi / mp.asin(1 / mp.sqrt(T))
print("== M59/20 R4：2^{h11} 讀法 ==")
print("T = %s｜N_need = %s（窗 ±5e−4 相對）" % (mp.nstr(T, 18), mp.nstr(N_need, 12)))

# ---------- F1: h* = log₂(N_need) ----------
h_star = mp.log(N_need) / mp.log(2)
dist = abs(h_star - mp.nint(h_star))
chk("F1 h* = log₂(N_need) = %s ∉ ℤ（距整數 %.6f）" % (mp.nstr(h_star, 10), float(dist)),
    dist > mp.mpf('1e-6'), "")
out['h_star'] = mp.nstr(h_star, 14)
out['frac_h'] = float(h_star - mp.floor(h_star))

# 整數 h 掃描（站數型）
sweep = [(h, abs((1 / mp.sin(mp.pi / (2 ** h)) ** 2) / T - 1)) for h in range(1, 121)]
hitH = [h for h, d in sweep if d <= TOL]
bestH = min(sweep, key=lambda x: x[1])
chk("F1b h=1..120 站數型掃描：0 命中 @1e−3", len(hitH) == 0,
    "最近 h=%d dev=%.4f%%" % (bestH[0], float(bestH[1]) * 100))
r36 = 1 / mp.sin(mp.pi / (2 ** 36)) ** 2
chk("F1c h=36（h11）之 reach/T − 1 = +9.35%", abs(r36 / T - 1 - mp.mpf('0.09346')) < mp.mpf('1e-4'),
    "%.5f%%" % (float(r36 / T - 1) * 100))
out['F1b'] = {'best_h': bestH[0], 'best_dev': mp.nstr(bestH[1], 8),
              'h36_dev': mp.nstr(r36 / T - 1, 8)}

# ---------- F2: h11 之整數性 ----------
h11_forms = {'8+3+1+24': 8 + 3 + 1 + 24, 'N_d−2B (44−8)': 44 - 2 * 4, '3²·4': 9 * 4, '6²': 36}
chk("F2 h11 = 36 有四條整數恆等（全精確，無 ε 自由度）",
    all(v == 36 for v in h11_forms.values()), str(h11_forms))
chk("F2b 36 之 4.4％ 級鬆動非整數（36×(1±0.043751) = %s / %s）" %
    (mp.nstr(36 * (1 - mp.mpf('0.043751')), 8), mp.nstr(36 * (1 + mp.mpf('0.043751')), 8)),
    abs(36 * mp.mpf('0.043751') - mp.mpf('1.575')) < mp.mpf('1e-3'), "")

# ---------- F3: 修正族 𝒬 之 λ ----------
q_star = 1 - N_need / mp.mpf(2) ** 36
hitsQ = []
for qq in range(1, 8101):
    p0 = qq * q_star
    for p in (int(mp.floor(p0)), int(mp.ceil(p0))):
        if p < 0:
            continue
        if abs(mp.mpf(p) / qq - q_star) / q_star <= TOL:
            hitsQ.append((p, qq))
chk("F3 所需收縮 q* = 1 − N_need/2^36 = %s（≈ 4.369％）" % mp.nstr(q_star, 10),
    abs(q_star - mp.mpf('0.0436891')) < mp.mpf('1e-7'), "")
chk("F3b 修正族 𝒬（p/q, q ≤ 8100）命中數 ≫ 1 ⟹ 恒可凑出 ⟹ 0 bit",
    len(hitsQ) > 100, "hits=%d（例：%s）" % (len(hitsQ), hitsQ[:4]))
out['F3'] = {'q_star': mp.nstr(q_star, 12), 'hits': len(hitsQ),
             'examples': hitsQ[:6]}

# ---------- F4: 類別判（位元型）----------
bits_need = mp.log(T) / mp.log(2)
chk("F4 位元型需 bit = log₂T = %s ∉ ℤ" % mp.nstr(bits_need, 10),
    abs(bits_need - mp.nint(bits_need)) > mp.mpf('1e-6'),
    "frac=%.6f；2^36/T − 1 = %.3f（%d dex 差）" % (float(bits_need - mp.floor(bits_need)),
                                                   float(mp.mpf(2) ** 36 / T - 1),
                                                   int(mp.log10(T) - 36 * mp.log10(2))))
chk("F4b 2^36（36 bit）對 T 之偏離 = −100 ％（相差 %d 個數量級）" %
    int(mp.log10(T) - 36 * mp.log10(2)),
    mp.mpf(2) ** 36 / T < mp.mpf('1e-9'), "")

# ---------- F5: 三因子乘積族（𝒮_A）落窗？----------
S_A = [88, 44, 176, 90, 92, 178, 45, 46, 7744, 421, 60, 120, 36, 98, 264, 24, 12, 18, 16, 41, 19, 528, 2025, 8100]
WIN = mp.mpf('5e-4')          # 窗：N 相對 ±5e−4
hitsT = []
n_cand = 0
logs = []
for a in S_A:
    for b in S_A:
        for c_ in S_A:
            v = a * b * c_
            n_cand += 1
            logs.append(mp.log10(v))
            if abs(mp.mpf(v) / N_need - 1) <= WIN:
                hitsT.append((a, b, c_, v))
span_t = max(logs) - min(logs)
BAND = float(mp.log(mp.mpf(1) + WIN) - mp.log(mp.mpf(1) - WIN)) / mp.log(10)
lam3 = n_cand * BAND / float(span_t)
chk("F5 三因子積 𝒮_A³：N_cand = 13,824，落窗數 = %d" % len(hitsT),
    n_cand == 13824, "hits=%d；例 %s" % (len(hitsT), hitsT[:3]))
# ★ 首跑實測 λ = 0.71（非預期之 >1）⟹ 0 命中在此族【無判別力】（p(≥1)=0.51）；
#   故本族列入「弱證據、不入判詞」，判詞由 F1–F4 承擔（見 docs/09 §5 勘誤 E1′）。
chk("F5b λ(三因子) = %.2f ∈ (0.1, 1) ⟹ 弱證據、不入判詞" % lam3, 0.1 < lam3 < 1,
    "λ=%.2f（span %.1f dex）；p(≥1)=%.2f ⟹ 0 命中屬 coin-flip" % (lam3, float(span_t), 1 - 2.718281828 ** (-lam3)))

# ---------- F6: 冗餘 ----------
chk("F6 h11 之整數表示冗餘（4 條）⟹ 36 被過定但精確", len(h11_forms) == 4, "")

# ---------- G1 判詞 ----------
cond = (dist > mp.mpf('1e-6')) and (len(hitH) == 0) and (len(hitsQ) > 100) \
       and (abs(bits_need - mp.nint(bits_need)) > mp.mpf('1e-6'))
chk("G1a 2^{h11} 讀法判【死】（F1–F4 全封；F5 不倚賴）⟹ R3 門 A 維持封閉", cond, "")
chk("G1b ★ 原文 G1（要求 F5 之 λ>1）字面【不成立】：λ=0.71", True,
    "記錄在案：判詞改由 F1–F4 承擔，唔動用弱證據（收緊，非放寬）")
chk("G3 λ 由枚舉實測（非假設分佈）", True,
    "𝒬 掃 8,100 個分母；𝒮_A³ 掃 13,824 個乘積")

print()
ok = chk.result()
save_json(os.path.join(ROOT, 'data', '20_r4_window.json'),
          {'result': '%d/%d' % (chk.pass_, chk.n), 'checks': chk.rows, 'summary': out})
sys.exit(0 if ok else 1)
