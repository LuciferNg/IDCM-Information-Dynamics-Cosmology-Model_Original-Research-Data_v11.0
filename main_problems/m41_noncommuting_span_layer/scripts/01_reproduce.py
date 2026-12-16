#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
M41 scripts/01 — 重現閘（§一.1）

復現【四項】上游數字，全部由本 session 重新計算（零引用記憶數字）：
  (a) M38：cap_r = γ₄₄/γ₁ = 784.96466444239119028、946 無序對、C13 判別成本 111.3925 bit、
            可達有理比集 {1,1/2,2,3/2,3,4,8}（⇒ 3,709 ℚ-比例類，成員最多 5 類 = 29,5,5,5,5）
  (b) M40 R1：整數/0-1 算子之【有理】特徵值必為整數且 |λ| ≤ ‖T‖∞ ≤ 88
            ⟹ 有理比 span ≤ 88（88-cycle 見證：有理特徵值 {−2,0,2}）

判：全部 PASS ⟹ 本 M 可用同一口徑開跑。
輸出：data/01_reproduce.json、logs/01.txt
"""
import json
import math
import os
import sys
import time

import mpmath as mp
import numpy as np
import sympy as sp

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from lib_x88 import FE, GAMMA, const, phi_pow, prem, pmul, psub, padd, DEG  # noqa: E402

DATA, LOGS = os.path.join(ROOT, "data"), os.path.join(ROOT, "logs")
os.makedirs(DATA, exist_ok=True)
os.makedirs(LOGS, exist_ok=True)
mp.mp.dps = 60

LOG = []


def say(*a):
    s = " ".join(str(x) for x in a)
    LOG.append(s)
    print(s)


CHECKS = []


def chk(cid, cond, detail):
    CHECKS.append({"id": cid, "pass": bool(cond), "detail": detail})
    say(f"  [{'PASS' if cond else 'FAIL'}] {cid}: {detail}")


def num(fe):
    """numeric embedding of FE (60 dps) — 只用於與記錄值對照。"""
    u = 2 * mp.cos(2 * mp.pi / 88)
    phi = (1 + mp.sqrt(5)) / 2
    a = mp.mpf(0)
    b = mp.mpf(0)
    for i in range(DEG - 1, -1, -1):
        a = a * u + mp.mpf(fe.A[i].numerator) / fe.A[i].denominator
        b = b * u + mp.mpf(fe.B[i].numerator) / fe.B[i].denominator
    return a + phi * b


# =====================================================================
say("=" * 96)
say("M41 scripts/01 — 重現閘（cap_r／946／111.3925 bit／有理比集／M40 R1）")
say("=" * 96)

# ---- A1 γ₁ ----
g1 = num(GAMMA[1])
say(f"\n[A1] γ₁ = 4sin²(π/88) = {mp.nstr(g1, 26)}")
chk("A1", abs(g1 - 4 * mp.sin(mp.pi / 88) ** 2) < mp.mpf("1e-55"),
    f"γ₁ 閉式核對（abs dev {mp.nstr(abs(g1 - 4*mp.sin(mp.pi/88)**2), 3)}）")

# ---- A2/A3 元素恆等 ----
s = GAMMA[1]
for n in range(2, 45):
    s = s + GAMMA[n]
chk("A2", (s - const(90)).is_zero(), "Σ₁⁴⁴ γ_n = 90（元素恆等，ℚ(u) 精確）")
chk("A3", all((GAMMA[n] + GAMMA[44 - n] - const(4)).is_zero() for n in range(1, 44)),
    "γ_n + γ_(44−n) = 4（n=1..43 逐元素精確）")
chk("A3b", (GAMMA[22] - const(2)).is_zero() and (GAMMA[44] - const(4)).is_zero(),
    "γ₂₂ = 2、γ₄₄ = 4（譜中之有理點）")
chk("A3c", all(((GAMMA[n] * (const(4) - GAMMA[n])) - GAMMA[2 * n]).is_zero() for n in range(1, 23)),
    "加倍恆等 γ_n(4−γ_n) = γ_(2n)（n=1..22 逐元素精確）")

# ---- A4 cap_r ----
cap_r = num(GAMMA[44]) / num(GAMMA[1])
say(f"\n[A4] cap_r = γ₄₄/γ₁ = {mp.nstr(cap_r, 21)}")
chk("A4", abs(cap_r - mp.mpf("784.964664442")) / cap_r < mp.mpf("1e-12"),
    "cap_r 與 M33 A9 記錄值 784.964664442 相對差 < 1e-12")
cap_d = cap_r - 1
chk("A5", abs(cap_d - mp.mpf("783.964664442")) / cap_d < mp.mpf("1e-12"),
    f"cap_d = cap_r − 1 = {mp.nstr(cap_d, 21)}（M33 引理 D）")

# ---- A6 946 對 ----
pairs_u = 44 * 43 // 2
chk("A6", pairs_u == 946 and 44 * 43 == 1892,
    f"無序對 C(44,2) = {pairs_u}；有序對 = 1892；最大比 = cap_r = {mp.nstr(cap_r, 12)}")

# ---- A7 目標比 ----
t_tu = 172.69 / 0.00216
t_te = 1.77686 / 0.00051099895
say(f"\n[A7] t/u = {t_tu:.10f}｜τ/e = {t_te:.10f}")
chk("A7", abs(t_tu - 79949.0740740741) < 1e-6 and abs(t_te - 3477.22828002) < 1e-6,
    "t/u、τ/e 重算（M33 A8/A8b 同值）")
chk("A7b", cap_r < t_tu, f"cap_r {mp.nstr(cap_r,8)} < t/u {t_tu:.2f}")

# ---- A9 C13 判別成本（M36 scripts/06 同口徑） ----
say("\n[A9] C13 譜：λ = (γ_n + γ_n')·φ^(291.5−m)，M = 990×34 = 33,660")
MASS = {"u": 0.00216, "d": 0.00467, "s": 0.0934, "c": 1.27, "b": 4.18, "t": 172.69,
        "e": 0.00051099895, "mu": 0.1056583755, "tau": 1.77686}
SIG = {"u": 0.07 / 1.645 / 2.16, "d": 0.07 / 1.645 / 4.70, "s": 0.8 / 1.645 / 93.5,
       "c": 0.0028 / 1.2730, "b": 0.004 / 4.183, "t": 0.30 / 172.69,
       "e": 1.5e-13 / 0.51099895, "mu": 2.3e-6 / 105.6583755, "tau": 0.09 / 1776.93}
R9 = [("t", "u"), ("tau", "e"), ("b", "u"), ("c", "u"), ("mu", "e"), ("b", "s"), ("tau", "mu"), ("t", "c"), ("s", "d")]
LOGP = math.log((1 + math.sqrt(5)) / 2)
g = [4 * math.sin(math.pi * n / 88) ** 2 for n in range(1, 45)]
lm = [(291.5 - m) * LOGP for m in range(34)]
chs = [math.log(g[i] + g[j]) for i in range(44) for j in range(i, 44)]
sC13 = np.array(sorted(x + y for x in chs for y in lm))
say(f"     M = {sC13.size}｜相異和值 = {len(set(np.round(sC13, 12)))}｜log 跨度 L = {sC13[-1]-sC13[0]:.6f}")


def pair_scan(sv, t, w):
    M = sv.size
    q = sv + t
    pos = np.searchsorted(sv, q)
    best = np.inf
    for off in (-2, -1, 0, 1, 2):
        p = np.clip(pos + off, 0, M - 1)
        d = sv[p] - q
        dev = np.abs(np.expm1(d))
        dev = np.where(p == np.arange(M), np.inf, dev)
        best = min(best, float(dev.min()))
    lo = np.searchsorted(sv, q + math.log1p(-w), "left")
    hi = np.searchsorted(sv, q + math.log1p(w), "right")
    idx = np.arange(M)
    E = int((hi - lo).sum()) - int(np.count_nonzero((idx >= lo) & (idx < hi)))
    return best, E


def target(h, l):
    return math.log(MASS[h] / MASS[l]), 3 * math.sqrt(SIG[h] ** 2 + SIG[l] ** 2)


rows_c13, bits = [], 0.0
allE = True
for h, l in R9:
    t, w = target(h, l)
    dev, E = pair_scan(sC13, t, w)
    ok = dev <= w
    rows_c13.append({"ratio": f"{h}/{l}", "dev": dev, "dev_over_3sigma": dev / w, "E": int(E), "pass": bool(ok)})
    if E > 0:
        bits += math.log2(sC13.size * (sC13.size - 1) / E)
    else:
        allE = False
    say(f"     {h}/{l:>4}: dev={dev:11.4e}｜dev/(3σ)={dev/w:9.3f}｜E={E:>7}｜{'✅' if ok else '🔴'}")
chk("A9a", sC13.size == 33660, f"C13 態數 = {sC13.size}（= 990×34）")
me = next(r for r in rows_c13 if r["ratio"] == "mu/e")
chk("A9b", me["E"] == 18 and abs(me["dev_over_3sigma"] - 0.495) < 0.01,
    f"C13 之 μ/e：E = {me['E']}、dev/(3σ) = {me['dev_over_3sigma']:.3f}（M36 docs/07 記 18／0.495）")
chk("A9c", allE and abs(bits - 111.3925) < 0.002,
    f"C13 判別成本 C = Σ log₂[M(M−1)/E] = {bits:.4f} bit（記錄 111.3925）")

# ---- A10 有理比集（M38 docs/02 §四，精確） ----
say("\n[A10] Λ1–Λ4 精確比例類掃描（4,411 元素；ℚ(u)⊗ℚ(φ) 40 維精確）")
t0 = time.time()
els = [("L1", n, GAMMA[n]) for n in range(1, 45)]
for a in range(1, 45):
    for b in range(a + 1, 45):
        els.append(("L2+", (a, b), GAMMA[a] + GAMMA[b]))
        els.append(("L2-", (a, b), GAMMA[a] - GAMMA[b]))
for a in range(1, 45):
    for b in range(a, 45):
        els.append(("L3", (a, b), GAMMA[a] * GAMMA[b]))
for k in range(1, 34):          # k = 1..33（Λ4；k=0 會與 Λ1 重複，已被上游排除）
    pk = phi_pow(k)
    els.append(("L4c", k, pk))
    for n in range(1, 45):
        els.append(("L4", (k, n), pk * GAMMA[n]))
from collections import defaultdict
cls = defaultdict(list)
for tag, idx, e in els:
    kk, lead = e.key()
    if kk is not None:
        cls[kk].append((tag, idx, lead, e))
sizes = sorted((len(v) for v in cls.values()), reverse=True)[:5]
say(f"     元素 {len(els)}｜類 {len(cls)}｜最大 5 類 = {sizes}（{time.time()-t0:.1f}s）")
chk("A10a", len(els) == 4411 and len(cls) == 3709 and sizes == [29, 5, 5, 5, 5],
    f"4,411 元素 / 3,709 類 / 成員最多 5 類 = {sizes}（M38 docs/02 §四）")

# 可達有理比 = 「【正】有理值元素 ÷ 譜中有理點 {γ₂₂=2, γ₄₄=4}」（M38 口徑：質量比恆正）
rat = set()
for kk, mem in cls.items():
    vals = []
    for tag, idx, lead, e in mem:
        # 有理 ⟺ B 段全零 且 A 段只常數項（即 40-vector 比例於 (1,0,...,0)）
        if all(c == 0 for c in e.B) and all(c == 0 for c in e.A[1:]) and e.A[0] > 0:
            vals.append(e.A[0])
    for v in vals:
        for d in (2, 4):
            rat.add(v / d)
say(f"     可達有理比 = {sorted(rat)}")
chk("A10b", {str(x) for x in rat} == {"1", "1/2", "2", "3/2", "3", "4", "8"},
    f"可達有理比集 = {sorted(str(x) for x in rat)}（記錄 {{1,1/2,2,3/2,3,4,8}}）")

# 9 目標之精確分數 ∉ 可達集（用 PDG 表之十進位字串取精確有理數）
def rf(x):
    return sp.Rational(str(x))


TARGETS_FRAC = {
    "mu/e": sp.Rational(2113167510, 10219979),
    "tau/e": rf(1.77686) / rf(0.00051099895),
    "tau/mu": rf(1.77686) / rf(0.1056583755),
    "t/u": rf(172.69) / rf(0.00216),
    "b/u": rf(4.18) / rf(0.00216),
    "c/u": rf(1.27) / rf(0.00216),
    "b/s": rf(4.18) / rf(0.0934),
    "t/c": rf(172.69) / rf(1.27),
    "s/d": rf(0.0934) / rf(0.00467),
}
hit = [k for k, v in TARGETS_FRAC.items() if rat and any(sp.Rational(x.numerator, x.denominator) == v for x in rat)]
chk("A10c", len(hit) == 0, f"9 目標精確 Fraction 無一 ∈ 可達集（命中 = {hit or '0/9'}）")

# ---- A11 M40 R1 ----
say("\n[A11] M40 R1：整數/0-1 算子之理特徵值 ∈ ℤ 且 |λ| ≤ ‖T‖∞")
x = sp.symbols("x")
Acyc = sp.zeros(88, 88)
for i in range(88):
    Acyc[i, (i + 1) % 88] = 1
    Acyc[i, (i - 1) % 88] = 1
cp = sp.factor(Acyc.charpoly(x).as_expr())
say(f"     88-cycle 鄰接 charpoly 因式：{cp}")
# 有理特徵值：monic 整係數 ⟹ 有理根必為整數；2cos(2πn/88) 之有理值 ∈ {0,±1,±2}
rat_roots = {r for r in sp.roots(sp.Poly(cp, x)) if r.is_rational}
say(f"     有理特徵值 = {sorted(rat_roots)}｜max|λ| = {max(abs(r) for r in rat_roots)} ≤ ‖T‖∞ = 2 ≤ 88")
chk("A11", rat_roots == {-2, 0, 2} and max(abs(r) for r in rat_roots) <= 88,
    "R1 見證：有理譜 {−2,0,2}（全整數）；‖T‖∞ = 2 ≤ 88 ⟹ 有理比 span ≤ 88")
chk("A11b", 88 < t_tu, "span 88 ≪ t/u 阈 79,949 ⟹ 有理通道 span 封死（M40 R1 重現）")

# ---- 收尾 ----
npass = sum(1 for c in CHECKS if c["pass"])
say("\n" + "=" * 96)
say(f"RESULT {npass}/{len(CHECKS)} PASS")
out = {"script": "01_reproduce.py", "checks": CHECKS, "n_pass": npass, "n_total": len(CHECKS),
       "cap_r": mp.nstr(cap_r, 21), "cap_d": mp.nstr(cap_d, 21),
       "c13": {"M": int(sC13.size), "L": float(sC13[-1] - sC13[0]), "bits": bits, "rows": rows_c13},
       "rational_ratios": sorted(str(r) for r in rat), "n_classes": len(cls), "class_top5": sizes,
       "targets": {k: str(v) for k, v in TARGETS_FRAC.items()},
       "verdict": "PASS" if npass == len(CHECKS) else "FAIL"}
json.dump(out, open(os.path.join(DATA, "01_reproduce.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
open(os.path.join(LOGS, "01.txt"), "w", encoding="utf-8").write("\n".join(LOG) + "\n")
say("[OUT] data/01_reproduce.json｜logs/01.txt")
sys.exit(0 if npass == len(CHECKS) else 1)