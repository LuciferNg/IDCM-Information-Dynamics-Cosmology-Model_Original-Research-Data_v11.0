#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M54 scripts/01_force_invariants.py —— 重現閘（SESSION_START §二）

本檔【唔 import】v10 O222 任何腳本（該目錄非本 session 寫入範圍，亦禁止寄生）。
全部由 O222 `docs/02_evaluation_semantics.md` §1.1–§1.2 記載之規格**獨立重建**：

  Thunk      T = (gen, σ, ctx)     不可變三元組
  force(T)   ：純函數 → 單值；值寫入 memo[key(T)]；memo 命中唔重算
  值集       44 = N_d（mode 標籤 1..44）
  A1  1000× 同一三元組 ⟹ 同值；memo 寫入 = 1
  A4  10 000 次交錯前後向 ⟹ 值集 = 44；memo 條目 = 44
  A8  人為多值 force ⟹ 單一三元組 5 值 ⟹ A1/A4 必拒

預註冊（跑前寫死，見 SESSION_START §二）：
  任何一項唔對 = 停手，唔准開始 RA 路線。

σ（環境相位）用**本 session 自己嘅種子**，唔用 O222 之 "O222/R1/2026-09-29" ——
σ 係唯一允許攜帶不確定性之位置，只要係固定確定性展開即滿足 D1-a。
"""

import hashlib
import json
import os
import sys
from fractions import Fraction

from mpmath import mp, mpf, sin, cos, pi, sqrt, nstr

mp.dps = 50

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")
os.makedirs(DATA, exist_ok=True)

L = 88
N_D = 44
SEED = "M54/R1/2026-12-15"          # 本 session 自有種子（非 O222 之物）

RESULTS = []


def chk(tag, name, ok, detail=""):
    RESULTS.append({"tag": tag, "name": name, "ok": bool(ok), "detail": detail})
    print("[%s] %-14s %-74s %s" % ("PASS" if ok else "FAIL", tag, name, detail))
    return ok


def claim(tag, name, text):
    RESULTS.append({"tag": tag, "name": name, "ok": None, "detail": text})
    print("[CLAIM] %-14s %-74s %s" % (tag, name, text))


# ------------------------------------------------------------------ spectrum
gamma = [4 * sin(pi * n / L) ** 2 for n in range(1, N_D + 1)]
GAM_SUM = sum(gamma)

print("=" * 118)
print("M54 R1 — 重現閘：O222 三條不變式之獨立重建（mp.dps=%d，零 import O222）" % mp.dps)
print("=" * 118)

# ------------------------------------------------------------------ sigma (only randomness site)
def make_sigma(seed):
    out = []
    for n in range(1, N_D + 1):
        h = hashlib.sha256(("%s|%d" % (seed, n)).encode()).hexdigest()
        out.append(mpf(int(h[:16], 16)) / mpf(2) ** 64)
    return tuple(out)


SIGMA = make_sigma(SEED)

# ------------------------------------------------------------------ generators (pure)
def gen_eig(sigma, ctx):
    _, k = ctx
    return {"mode": k, "gamma": gamma[k - 1]}


def gen_marg(sigma, ctx):
    tot = mpf(0)
    for n in range(N_D):
        tot += gamma[n] / GAM_SUM * gamma[n]
    return {"support": tuple(range(N_D)), "mean_gamma": tot}


def gen_phase(sigma, ctx):
    _, k = ctx
    return {"phase": sigma[k - 1], "support": tuple(range(N_D))}


GENS = {"eig": gen_eig, "marg": gen_marg, "phase": gen_phase}


class Memo(object):
    def __init__(self):
        self.tab = {}
        self.writes = 0


def key_of(gen, sigma, ctx):
    return "%s|%s|%s" % (gen, hashlib.sha256(repr(sigma).encode()).hexdigest()[:8], repr(ctx))


def force(memo, gen, sigma, ctx):
    k = key_of(gen, sigma, ctx)
    if k not in memo.tab:
        memo.tab[k] = GENS[gen](sigma, ctx)
        memo.writes += 1
    return memo.tab[k]


def a1_predicate(runner, n_rep=1000):
    """A1 predicate: same triple forced n_rep times ⟹ identical value, memo writes == 1."""
    m = Memo()
    v0 = runner(m, "eig", SIGMA, ("eig", 7))
    same = all(repr(runner(m, "eig", SIGMA, ("eig", 7))) == repr(v0) for _ in range(n_rep))
    return (same and m.writes == 1), v0, m.writes


def a4_predicate(runner, n_iter=10000):
    """A4 predicate: interleaved forward/reverse enumeration ⟹ identical 44-value set, memo == 44."""
    m = Memo()
    fwd, rev = set(), set()
    for n in range(n_iter):
        k = (n * 7919) % N_D + 1
        fwd.add(repr(runner(m, "eig", SIGMA, ("eig", k))["gamma"]))
    for n in reversed(range(n_iter)):
        k = (n * 7919) % N_D + 1
        rev.add(repr(runner(m, "eig", SIGMA, ("eig", k))["gamma"]))
    return (fwd == rev and len(fwd) == N_D and len(m.tab) == N_D), len(fwd), len(m.tab)


# ------------------------------------------------------------------ [G1] A1
ok1, v1, w1 = a1_predicate(force)
chk("[A1]", "同一三元組 force 1000 次 → 同值；memo 寫入 = 1",
    ok1, "value mode = %s ; memo writes = %d" % (v1["mode"], w1))

# ------------------------------------------------------------------ [G2] A2
m_cold, m_warm = Memo(), Memo()
cold = force(m_cold, "eig", SIGMA, ("eig", 7))
warm = force(m_warm, "eig", SIGMA, ("eig", 7))
chk("[A2]", "冷算 == memo 命中（兩張獨立 memo 表逐位相同）",
    repr(cold) == repr(warm), "mode = %s" % cold["mode"])

# ------------------------------------------------------------------ [G3] A3
m3 = Memo()
va = force(m3, "eig", SIGMA, ("eig", 7))
ka = key_of("eig", SIGMA, ("eig", 7))
vb = force(m3, "eig", SIGMA, ("eig", 8))
kb = key_of("eig", SIGMA, ("eig", 8))
chk("[A3]", "換 ctx = 另一 thunk（key 相異）；舊 memo 條目不動",
    ka != kb and m3.tab[ka] == va and m3.tab[kb] == vb and len(m3.tab) == 2,
    "|memo| = %d" % len(m3.tab))

# ------------------------------------------------------------------ [G4] A4
ok4, nf, ntab = a4_predicate(force)
chk("[A4]", "10 000 次交錯前後向 → 值集 = 44；memo 條目 = 44",
    ok4, "|forward set| = %d ; |memo| = %d (expect 44)" % (nf, ntab))

# ------------------------------------------------------------------ [G5] A8
def force_multivalued(memo, gen, sigma, ctx, counter):
    """故意破損：值依賴隱藏計數器（後門）。"""
    k = key_of(gen, sigma, ctx) + "|%d" % counter
    if k not in memo.tab:
        v = dict(GENS[gen](sigma, ctx))
        v["hidden"] = counter
        memo.tab[k] = v
    return memo.tab[k]


def broken_runner(memo, gen, sigma, ctx):
    return force_multivalued(memo, gen, sigma, ctx, len(memo.tab))


m5 = Memo()
vals = {repr(force_multivalued(m5, "eig", SIGMA, ("eig", 7), t)) for t in range(5)}
a1_broken = all(repr(force_multivalued(m5, "eig", SIGMA, ("eig", 7), t)) ==
                repr(force_multivalued(m5, "eig", SIGMA, ("eig", 7), 0)) for t in range(5))
a4_broken = a4_predicate(broken_runner)[0]
chk("[A8]", "人為多值 force → 單一三元組 5 值 ⟹ A1/A4 必拒",
    len(vals) == 5 and (a1_broken is False) and (a4_broken is False),
    "|values| = %d ; A1(broken) = %s ; A4(broken) = %s" % (len(vals), a1_broken, a4_broken))

# ------------------------------------------------------------------ [G6] Σγ = 90（精確 ＋ 50dps）
# 精確：γ_n = 2 − 2cos(πn/44)；Σ_{n=1}^{44} cos(πn/44) = −1（Σ_{n=0}^{N−1} cos(πn/N) = 1 ⟹ Σ_{n=1}^{N} = 1 − 1 + cos π = −1）
#      ⟹ Σγ = 2·44 − 2·(−1) = 90 EXACT（有理數，零浮點）
sigma_cos_exact = Fraction(-1, 1)
GAM_SUM_EXACT = 2 * N_D - 2 * sigma_cos_exact
chk("[Σγ]", "Σγ = 90 精確（2·44 − 2·Σcos(πn/44) = 2·44 + 2）",
    GAM_SUM_EXACT == Fraction(90, 1),
    "exact = %s ; 50dps = %s" % (GAM_SUM_EXACT, nstr(GAM_SUM, 20)))
chk("[Σγ]", "50 dps 數值與精確值一致（independent numeric check）",
    abs(GAM_SUM - mpf(90)) < mpf("1e-45"), "|Σγ − 90| = %s" % nstr(abs(GAM_SUM - mpf(90)), 5))

# ------------------------------------------------------------------ [G7] γ 相異數 = 44
dist = len({nstr(g, 40) for g in gamma})
chk("[44]", "γ_n = 4sin²(πn/88) 於 n = 1..44 兩兩相異（A4 之「值集 = 44」必要條件）",
    dist == N_D, "distinct = %d" % dist)

# ------------------------------------------------------------------ [G8] 恒等：4sin²(πn/88) ≡ 2 − 2cos(πn/44)
max_dev = max(abs(4 * sin(pi * n / L) ** 2 - (2 - 2 * cos(pi * n / 44)))
              for n in range(1, N_D + 1))
chk("[恆等]", "4sin²(πn/88) ≡ 2 − 2cos(πn/44)（M2 譜形與 O222 譜形同一）",
    max_dev < mpf("1e-45"), "max dev = %s" % nstr(max_dev, 5))

# ------------------------------------------------------------------ summary
n_pass = sum(1 for r in RESULTS if r["ok"] is True)
n_fail = sum(1 for r in RESULTS if r["ok"] is False)
n_claim = sum(1 for r in RESULTS if r["ok"] is None)
print("\n" + "=" * 118)
print("RESULT: %d/%d PASS  (%d FAIL, %d claims excluded)" % (n_pass, n_pass + n_fail, n_fail, n_claim))
print("=" * 118)

with open(os.path.join(DATA, "01_force_invariants.json"), "w", encoding="utf-8") as fh:
    json.dump({"pass": n_pass, "fail": n_fail, "claims": n_claim, "checks": RESULTS,
               "seed": SEED, "sigma_sha256": hashlib.sha256(repr(SIGMA).encode()).hexdigest()},
              fh, ensure_ascii=False, indent=1)
print("saved: data/01_force_invariants.json")
sys.exit(0 if n_fail == 0 else 1)
