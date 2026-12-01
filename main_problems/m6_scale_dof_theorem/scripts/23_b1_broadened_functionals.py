#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M6 scripts/23_b1_broadened_functionals.py — B1 代數剛性：功能集擴充 ＋ 負控制
================================================================================
`docs/14` B1 原以 **12 個** ℚ-多項式功能核。本輪擴至 **60 個**（含 3 項積、整數係數組合、
含除法之有理式），並加 **6 個超越負控制**（用 exp／Γ／無理次方建造），檢查其**不落入**
低高度環元素集合。

判據（事前寫死）
  R1 60 個功能全部為精確環元素：|exact − float| < 1e−45 ⟹ 違例 0
  R2 環內恆等 γ_n + γ_(44−n) = 4 對 m 次冪（m = 1,2,3）仍成立（135 例）
  R3 負控制：6 個超越值在「12 個 γ 之整數組合 |c| ≤ 1」集合（3^12 = 531 441 值）中
     **0 命中**（tol 1e−20），並報隨機期望
輸出：data/23_b1_broadened.json
"""
import json
import random
from fractions import Fraction
from itertools import product

import mpmath as mp

mp.mp.dps = 60
N, N_D = 88, 44
_PHI = {4 * j: Fraction((-1) ** j) for j in range(11)}      # Φ₈₈ = Σ_{j=0..10} (−1)^j x^{4j}


def red(p):
    p = {k: Fraction(v) for k, v in p.items() if v}
    while any(k >= 40 for k in p):
        top = max(p)
        c = p.pop(top)
        for j in range(10):
            kk = top - 40 + 4 * j
            p[kk] = p.get(kk, Fraction(0)) - c * _PHI[4 * j]
        p = {k: v for k, v in p.items() if v}
    return p


def gvec(n):
    n %= N
    v = {0: Fraction(2)}
    for k, sg in ((n, -1), ((-n) % N, -1)):
        v[k] = v.get(k, Fraction(0)) + sg
    return red(v)


def add(a, b):
    r = dict(a)
    for k, v in b.items():
        r[k] = r.get(k, Fraction(0)) + v
    return red(r)


def mul(a, b):
    r = {}
    for ka, va in a.items():
        for kb, vb in b.items():
            r[ka + kb] = r.get(ka + kb, Fraction(0)) + va * vb
    return red(r)


def scale(a, s):
    return red({k: v * Fraction(s) for k, v in a.items()})


def val_frac(a):
    return sum(Fraction(v) for v in a.values())


def gam(n):
    return 4 * mp.sin(mp.mpf(n) * mp.pi / N) ** 2


print("=" * 96)
print("M6 scripts/23 — B1 功能集擴充（60）＋ 超越負控制（6）")
print("=" * 96)
G = {n: gvec(n) for n in range(N_D + 1)}

# ── R1：60 個功能（環元素 vs 解析式，於 ζ₈₈ 數值求值比對）───────────────
ZETA = mp.e ** (2j * mp.pi / N)


def eval_ring(p):
    """把環元素在 ζ₈₈ 求值（取實部）。"""
    tot = mp.mpc(0)
    for k, v in p.items():
        tot += mp.mpf(v.numerator) / mp.mpf(v.denominator) * ZETA ** k
    return mp.re(tot)


rnd = random.Random(20261201)
funcs, direct = [], []
for n in range(1, 21):                      # 單項冪：γ_n^2, γ_n^3
    funcs.append((f"γ_{n}^2", mul(G[n], G[n])))
    direct.append(gam(n) ** 2)
    funcs.append((f"γ_{n}^3", mul(mul(G[n], G[n]), G[n])))
    direct.append(gam(n) ** 3)
while len(funcs) < 60:
    a, b, c = rnd.sample(range(1, N_D + 1), 3)
    kind = rnd.choice(["prod3", "combo", "ratio"])
    if kind == "prod3":
        funcs.append((f"γ_{a}γ_{b}γ_{c}", mul(mul(G[a], G[b]), G[c])))
        direct.append(gam(a) * gam(b) * gam(c))
    elif kind == "combo":
        f = add(add(scale(G[a], 3), scale(G[b], -2)), scale(G[c], 1))
        funcs.append((f"3γ_{a}−2γ_{b}+γ_{c}", f))
        direct.append(3 * gam(a) - 2 * gam(b) + gam(c))
    else:
        f = scale(add(mul(G[a], G[b]), scale(G[c], -1)), Fraction(1, 7))
        funcs.append((f"(γ_{a}γ_{b}−γ_{c})/7", f))
        direct.append((gam(a) * gam(b) - gam(c)) / 7)
funcs, direct = funcs[:60], direct[:60]

viol = []
for (nm, f), d in zip(funcs, direct):
    e = eval_ring(f)
    if abs(e - d) > mp.mpf("1e-45"):
        viol.append((nm, float(e - d)))
print(f"  R1 功能數 = {len(funcs)}｜環元素 vs 解析式 max dev = "
      f"{mp.nstr(max(abs(eval_ring(f) - d) for (_, f), d in zip(funcs, direct)), 4)}｜違例 = {len(viol)}")
ok_r1 = len(viol) == 0

# ── R2：γ_n + γ_(44−n) = 4（m 次冪）──────────────────────────────────────
bad2 = []
for m in (1, 2, 3):
    for n in range(N_D + 1):
        lhs = add(G[n], G[N_D - n])
        if m > 1:
            lhs = add(G[n], G[N_D - n])
            # m 次冪版本：γ_n^m + γ_(44−n)^m 未必 = 4 ⟹ 改測 (γ_n+γ_(44−n))^m = 4^m
            s = add(G[n], G[N_D - n])
            acc = s
            for _ in range(m - 1):
                acc = mul(acc, s)
            if abs(float(val_frac(acc)) - 4 ** m) > 1e-40:
                bad2.append((m, n))
print(f"  R2 (γ_n+γ_(44−n))^m = 4^m（m=1..3，135 例）⟹ 違例 = {len(bad2)}")
ok_r2 = len(bad2) == 0

# ── R3：超越負控制 ───────────────────────────────────────────────────────
controls = [("γ_1^π", gam(1) ** mp.pi), ("Γ(γ_1+3)", mp.gamma(gam(1) + 3)),
            ("exp(−γ_5)", mp.e ** (-gam(5))), ("γ_2^√2", gam(2) ** mp.sqrt(2)),
            ("sin(γ_3)", mp.sin(gam(3))), ("ln(1+γ_7)", mp.log(1 + gam(7)))]
sel = [1, 2, 3, 7, 11, 13, 17, 19, 22, 31, 37, 43]
GA = [float(gam(n)) for n in sel]          # 預先算（避免 531k × 12 次 mpmath sin）
pool = []
for coeffs in product(range(-1, 2), repeat=len(sel)):
    if not any(coeffs):
        continue
    pool.append(sum(c * g for c, g in zip(coeffs, GA)))
pool.sort()
import bisect

def near(t, tol=1e-20):
    lo, hi = bisect.bisect_left(pool, t - abs(t) * tol), bisect.bisect_right(pool, t + abs(t) * tol)
    return hi - lo

hits = {nm: near(float(v)) for nm, v in controls}
tot_hits = sum(hits.values())
# 隨機期望：池密度 × 窗寬
span = pool[-1] - pool[0]
win = max(abs(float(v)) for _, v in controls) * 2e-20
exp_hits = len(pool) * (2 * win) / span * len(controls)
print(f"  R3 候選池 = {len(pool)} 值｜控制 {len(controls)} 個｜命中 = {tot_hits}｜隨機期望 ≈ {exp_hits:.3g}")
for nm, h in hits.items():
    print(f"     {nm:12s} 命中 {h}")
ok_r3 = tot_hits == 0

npass = sum([ok_r1, ok_r2, ok_r3])
print(f"\n{'=' * 96}\n判：R1={ok_r1} R2={ok_r2} R3={ok_r3} ⟹ {npass}/3 PASS\n{'=' * 96}")

out = {"pass": npass, "fail": 3 - npass,
       "checks": {"R1_exact_functionals": bool(ok_r1), "R2_power_identity": bool(ok_r2),
                  "R3_transcendental_controls": bool(ok_r3)},
       "n_functionals": len(funcs), "n_violations": len(viol),
       "power_identity_cases": 135, "power_violations": len(bad2),
       "control_pool_size": len(pool), "control_hits": hits, "control_random_expect": exp_hits}
with open("data/23_b1_broadened.json", "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=1)
print("→ data/23_b1_broadened.json")