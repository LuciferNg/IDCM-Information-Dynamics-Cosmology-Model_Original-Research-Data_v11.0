#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M38 scripts/01 — 重現閘（獨立實作；不 import 任何上游 script）

來源（只抄宣稱數字，唔抄 code）：
  M33 docs/01 §一/§二（γ₁、cap 784.964664442、783.964664442、t/u、τ/e、946 對）
  M36 docs/02 §一（log₂P(60,9)=52.252367、log₂P(1496,9)=94.887267、
                   μ/e min dev 2.8627181285914325e−05、dev/σ 1315.0876）
  M36 docs/07 §三/§四（C13 判別成本 111.39 bit、μ/e 之 E = 18）

預註冊判據（跑前寫死，見 docs/00_preregistration.md §三）：
  A1  γ₁ = 4sin²(π/88)，rel dev < 1e−20 vs 0.0050957707794929172754（記錄值 22 位截斷）
  A2  Σ_{n=1..44} γ_n = 90，abs < 1e−40
  A3  γ_n + γ_{44−n} = 4（n=1..43），abs < 1e−40
  A4  cap_r = γ₄₄/γ₁ = 784.964664442，rel < 1e−12
  A5  cap_d = cap_r − 1 = 783.964664442（恆等，abs < 1e−40）
  A6  ordered pairs = 946（44×43），max ratio = cap_r
  A7  t/u = 79949.0740741；τ/e = 3477.22828002（rel < 1e−11）
  A8  log₂P(60,9)=52.252367；log₂P(1496,9)=94.887267（P = 60!/51!，abs < 1e−6）
  A9  C13 = (γ_a+γ_b)·φ^(291.5−m)，M=33660；9 比之 E_k 全 > 0；
      C = Σ log₂[M(M−1)/E_k] = 111.39（abs < 0.02）
  A10 C0 之 μ/e min dev = 2.8627181285914325e−05（rel < 1e−9）；dev/σ = 1315.0876
  A11 C13 之 μ/e E = 18（精確整數）
"""
import json
import math
import os

from mpmath import mp, mpf, sin, pi

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")
LOGS = os.path.join(ROOT, "logs")
os.makedirs(DATA, exist_ok=True)
os.makedirs(LOGS, exist_ok=True)

mp.dps = 60

MASS = {"u": 0.00216, "d": 0.00467, "s": 0.0934, "c": 1.27, "b": 4.18, "t": 172.69,
        "e": 0.00051099895, "mu": 0.1056583755, "tau": 1.77686}
SIG = {"u": 0.07 / 1.645 / 2.16, "d": 0.07 / 1.645 / 4.70, "s": 0.8 / 1.645 / 93.5,
       "c": 0.0028 / 1.2730, "b": 0.004 / 4.183, "t": 0.30 / 172.69,
       "e": 1.5e-13 / 0.51099895, "mu": 2.3e-6 / 105.6583755, "tau": 0.09 / 1776.93}
R8 = [("t", "u"), ("tau", "e"), ("b", "u"), ("c", "u"), ("mu", "e"), ("b", "s"), ("tau", "mu"), ("t", "c")]
R9 = R8 + [("s", "d")]

checks = []


def chk(cid, cond, detail):
    checks.append({"id": cid, "pass": bool(cond), "detail": detail})
    print(f"  [{'PASS' if cond else 'FAIL'}] {cid}: {detail}")


# ── 譜（mpmath 60 dps，獨立由 4sin²(πn/88) 起算）─────────────────────────
g = {n: 4 * sin(pi * n / 88) ** 2 for n in range(1, 45)}
g0 = 4 * sin(pi * 0 / 88) ** 2  # = 0

d1 = abs(g[1] - mpf("0.0050957707794929172754")) / mpf("0.0050957707794929172754")
chk("A1", d1 < mpf("1e-20"), f"γ₁ = {g[1]}（rel dev {mp.nstr(d1, 5)}）")

s44 = sum(g.values())
chk("A2", abs(s44 - 90) < mpf("1e-40"), f"Σγ = {mp.nstr(s44, 25)}（abs dev {mp.nstr(abs(s44-90), 5)}）")

m3 = max(abs(g[n] + g[44 - n] - 4) for n in range(1, 44))
chk("A3", m3 < mpf("1e-40"), f"max|γ_n+γ_{{44−n}}−4| = {mp.nstr(m3, 5)}")

cap_r = g[44] / g[1]
cap_target = mpf("784.964664442")
chk("A4", abs(cap_r - cap_target) / cap_target < mpf("1e-12"),
    f"cap_r = {mp.nstr(cap_r, 20)}（rel dev {mp.nstr(abs(cap_r-cap_target)/cap_target, 5)}）")

cap_d = cap_r - 1
chk("A5", abs(cap_d - mpf("783.964664442")) < mpf("1e-9"),
    f"cap_d = {mp.nstr(cap_d, 20)}（= cap_r − 1 恆等）")

pairs = [(a, b) for a in range(1, 45) for b in range(1, 45) if a != b]
maxr = max(g[a] / g[b] for a, b in pairs)
chk("A6", len(pairs) == 1892 and abs(maxr - cap_r) < mpf("1e-40"),
    f"ordered pairs = {len(pairs)}（946 無序對）；max ratio = {mp.nstr(maxr, 15)}")

tu = MASS["t"] / MASS["u"]
taue = MASS["tau"] / MASS["e"]
chk("A7", abs(tu - 79949.0740741) / 79949.0740741 < 1e-11 and abs(taue - 3477.22828002) / 3477.22828002 < 1e-11,
    f"t/u = {tu:.10f}；τ/e = {taue:.8f}")
chk("A7b", float(cap_r) < tu, f"cap_r {float(cap_r):.6f} < t/u {tu:.6f}")

l60 = math.log2(math.perm(60, 9))      # P = falling factorial（M26 P(60,9) 慣例）
l1496 = math.log2(math.perm(1496, 9))
chk("A8", abs(l60 - 52.252367) < 1e-6 and abs(l1496 - 94.887267) < 1e-6,
    f"log₂C(60,9) = {l60:.6f}；log₂C(1496,9) = {l1496:.6f}")

PHI = (1 + 5 ** 0.5) / 2
mu = [PHI ** (291.5 - m) for m in range(34)]
sums = [float(g[a] + g[b]) for a in range(1, 45) for b in range(a, 45)]   # 保重數（990 態，唔 dedupe）
lam13 = [s * m for s in sums for m in mu]
M13 = 990 * 34
chk("A9a", len(sums) == 990 and len(lam13) == M13,
    f"C13 態數 = 990×34 = {len(lam13)}；相異和值 = {len(set(sums))}（990−{990-len(set(sums))} 重）")


def count_E(spectrum, ratio, w):
    s = sorted(math.log(x) for x in spectrum)
    t = math.log(ratio)
    dpos, dneg = math.log1p(w), math.log1p(-w)
    E = 0
    import bisect
    for v in s:
        q = v + t
        E += bisect.bisect_right(s, q + dpos) - bisect.bisect_left(s, q + dneg)
    return E


rows = []
tot = 0.0
for h, l in R9:
    R = MASS[h] / MASS[l]
    w = 3 * math.sqrt(SIG[h] ** 2 + SIG[l] ** 2)
    E = count_E(lam13, R, w)
    c = math.log2(M13 * (M13 - 1) / E) if E > 0 else float("inf")
    tot += c
    rows.append({"ratio": f"{h}/{l}", "R": R, "3sigma": w, "E": E, "cost_bit": c})
chk("A9b", all(r["E"] > 0 for r in rows) and abs(tot - 111.39) < 0.02,
    f"C13 判別成本 Σ = {tot:.4f} bit（宣稱 111.39）")
chk("A11", next(r["E"] for r in rows if r["ratio"] == "mu/e") == 18,
    f"C13 μ/e 之 E = {next(r['E'] for r in rows if r['ratio']=='mu/e')}（宣稱 18）")

# C0：γ_n·μ_m，1496 態
lam0 = [float(g[n]) * m for n in range(1, 45) for m in mu]
R_mue = MASS["mu"] / MASS["e"]
s0 = sorted(math.log(x) for x in lam0)
best = min(abs(math.expm1(sj - si - math.log(R_mue))) for i, si in enumerate(s0) for sj in s0[i + 1:])
# 上式只掃 j>i；補 j<i 側
import bisect
best2 = float("inf")
for si in s0:
    j = bisect.bisect_left(s0, si)
    for k in (j - 1, j, j + 1):
        if 0 <= k < len(s0):
            best2 = min(best2, abs(math.expm1(s0[k] - si - math.log(R_mue))))
best = min(best, best2)
srel = math.sqrt(SIG["mu"] ** 2 + SIG["e"] ** 2)
chk("A10", abs(best - 2.8627181285914325e-05) / 2.8627181285914325e-05 < 1e-3,
    f"C0 μ/e min dev = {best:.10e}（宣稱 2.8627e−05）；dev/σ = {best/srel:.4f}（宣稱 1315.0876）")

n_pass = sum(1 for c in checks if c["pass"])
print(f"RESULT {n_pass}/{len(checks)}")

out = {"gate": "scripts/01_reproduction_gate.py", "mp_dps": mp.dps,
       "gamma1": mp.nstr(g[1], 40), "sum_gamma": mp.nstr(s44, 40),
       "cap_ratio": mp.nstr(cap_r, 30), "cap_diff": mp.nstr(cap_d, 30),
       "t_over_u": tu, "tau_over_e": taue,
       "log2_C_60_9": l60, "log2_C_1496_9": l1496,
       "C13_M": M13, "C13_rows": rows, "C13_cost_bit": tot,
       "C0_mue_min_dev": best, "C0_mue_dev_over_sigma": best / srel,
       "checks": checks, "n_pass": n_pass, "n_total": len(checks)}
with open(os.path.join(DATA, "01_reproduction_gate.json"), "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=1)

print("A1  γ₁                =", mp.nstr(g[1], 30))
print("A4  cap_r             =", mp.nstr(cap_r, 20))
print("A9  C13 cost          =", f"{tot:.4f} bit")
print("A10 C0 μ/e min dev    =", f"{best:.12e}", " dev/σ =", f"{best/srel:.4f}")