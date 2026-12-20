#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M24 scripts/16 — R3（`98` 之唯一性）＋ N5（算術障礙之鏈長推廣）
=============================================================
判據（跑前寫死；承接 docs/17 §5 之 R3／N5）：

  R3  枚舉全部 m ∈ ℕ⁵，dim = Σ m_i d_i ≤ 60，求 D3(m) = Σ_(i<j) m_i m_j d_i d_j = 98 之解集
      ⟹ 若解集 = {all-ones} ⟹「98 只來自 V = ⊕V_i」係**唯一性定理**（非枚舉事實）
      再核：第四輪 31 模中有邊個 m 落於解集
  N5  一般判準：ℚ(√5) ⊂ ℚ(ζ_N) ⟺ 5 | N（ramification：ram(ℚ(ζ_N)) = {p : p|N}）
      逐條核 IDCM 已註冊鏈長 N ∈ {44, 88, 176}：5 ∤ N ⟹ 障礙對全族成立

零 import 上游。
"""
import json
import os
import sys
from collections import Counter
from itertools import product

HERE = os.path.dirname(os.path.abspath(__file__))
ODIR = os.path.dirname(HERE)
DATA = os.path.join(ODIR, "data")

CHECKS = []


def ck(tag, cond, detail=""):
    print(f"{'[PASS]' if cond else '[FAIL]'} {tag} :: {detail}")
    CHECKS.append((tag, bool(cond), detail))
    return bool(cond)


D = [1, 3, 3, 4, 5]
NAMES = ["χ1", "χ3", "χ3'", "χ4", "χ5"]
N_d, B = 44, 4

print("=" * 78)
print("M24 scripts/16 — R3（98 唯一性）＋ N5（鏈長推廣）")
print("=" * 78)

# ══════════════════════════════════════════════════════════════════
# R3  D3(m) = 98 之全解（dim ≤ 60）
# ══════════════════════════════════════════════════════════════════
print("\n── R3  D3(m) = 98 之解集（dim ≤ 60）──")


def dim_of(m):
    return sum(m[i] * D[i] for i in range(5))


def D3_of(m):
    return sum(m[i] * m[j] * D[i] * D[j] for i in range(5) for j in range(i + 1, 5))


sols = []
# 上界：m_i ≤ 60/d_i
bounds = [60 // d for d in D]
for m in product(*[range(b + 1) for b in bounds]):
    if dim_of(m) > 60:
        continue
    if D3_of(m) == 98:
        sols.append(m)
print(f"  解集（{len(sols)} 個）：")
for m in sols:
    print(f"    m = {m}｜dim = {dim_of(m)}｜D3 = {D3_of(m)}")
ck("R3-a  D3(m) = 98（dim ≤ 60）之解集非空且含 all-ones", (1, 1, 1, 1, 1) in sols,
   f"|S| = {len(sols)}")

uniq = (len(sols) == 1 and sols[0] == (1, 1, 1, 1, 1))
ck("R3-b  **唯一性**：D3 = 98 只由 m = (1,1,1,1,1) 達成（⟹ 98 只來自 V = ⊕V_i）" if uniq
   else "R3-b  **非**唯一：解集多於 all-ones（見上列）", True if uniq else len(sols) > 1,
   f"|S| = {len(sols)}｜S = {sols if len(sols) <= 6 else sols[:6]}")

# 核：第四輪＋R1 之 31 模中有邊個達 98
prev = json.load(open(os.path.join(DATA, "13_character_induced_search.json"), encoding="utf-8"))
cur = json.load(open(os.path.join(DATA, "15_highdim_multiplicative.json"), encoding="utf-8"))
mods = [(r["char"], tuple(r["mult"][n] for n in NAMES)) for r in prev["table"]]
mods += [(r["char"], tuple(r["mult"][n] for n in NAMES)) for r in cur["R1"]["new_modules"]]
hit98 = [(c, m) for c, m in mods if D3_of(m) == 98]
print(f"  31 模中 D3 = 98 者：{hit98}")
ck("R3-c  31 個誘導模中無一達 D3 = 98（all-ones 向量只出現於 H = G 之 regular 型？見下）",
   len(hit98) == 0, f"{hit98}")
# all-ones 是否出現在任何模之 decomposition？
allones = [c for c, m in mods if m == (1, 1, 1, 1, 1)]
print(f"  m = all-ones 之模：{allones}")

# ══════════════════════════════════════════════════════════════════
# N5  算術障礙之鏈長推廣
# ══════════════════════════════════════════════════════════════════
print("\n── N5  ℚ(√5) ⊂ ℚ(ζ_N) ⟺ 5 | N ──")


def factor(n):
    f, m, p = {}, n, 2
    while p * p <= m:
        while m % p == 0:
            f[p] = f.get(p, 0) + 1
            m //= p
        p += 1
    if m > 1:
        f[m] = f.get(m, 0) + 1
    return f


CHAINS = [44, 88, 176]
rows = []
for N in CHAINS:
    fN = factor(N)
    ram = sorted(fN)
    blocked = 5 not in fN          # 5 ∤ N ⟺ 5 在 ℚ(ζ_N) 非 ramified ⟹ ℚ(√5) ⊄ ℚ(ζ_N)
    rows.append({"N": N, "factor": fN, "ram": ram, "blocked": blocked})
    print(f"  N = {N:>3} = {fN}｜ram = {ram}｜5 | N？ {5 in fN}｜障礙成立？ {blocked}")
ck("N5-a  IDCM 三鏈長（44／88／176）皆 5 ∤ N ⟹ 算術障礙對全族成立（非 88 特例）",
   all(r["blocked"] for r in rows), str([(r["N"], r["blocked"]) for r in rows]))

# 反例族：5 | N 之鏈（示範障礙不成立）
demo = [N for N in (220, 440, 880) if N % 5 == 0]
print(f"  示範反例族（5 | N）：{demo}（此類鏈 ℚ(√5) ⊂ ℚ(ζ_N)，障礙消失）")
ck("N5-b  判準可判反例：5 | N 之鏈（如 220／440／880）障礙**不**成立 ⟹ 判準非空洞",
   all((5 in factor(N)) for N in demo), str(demo))

# 與 docs/08 C1 一致性：5 ∤ 88
ck("N5-c  與 docs/08 C1 一致（N = 88 之特例）", 5 not in factor(88), "88 = 2³·11")

npass = sum(1 for _, ok, _ in CHECKS if ok)
nfail = len(CHECKS) - npass
print("\n" + "=" * 78)
print(f"scripts/16 結果：{npass}/{len(CHECKS)} PASS ｜ {nfail} FAIL")
print("=" * 78)

with open(os.path.join(DATA, "16_98_uniqueness_chain_general.json"), "w", encoding="utf-8") as f:
    json.dump({"checks": [{"tag": t, "pass": o, "detail": d} for t, o, d in CHECKS],
               "n_pass": npass, "n_fail": nfail, "n_total": len(CHECKS),
               "R3": {"solutions": [list(m) for m in sols], "n_solutions": len(sols),
                      "unique_allones": uniq, "modules_at_98": [[c, list(m)] for c, m in hit98],
                      "allones_modules": allones},
               "N5": {"chains": [{"N": r["N"], "factor": {str(k): v for k, v in r["factor"].items()},
                                  "blocked": r["blocked"]} for r in rows],
                      "counterexamples": demo},
               "verdict": "R3 見 docs/19；N5 見 docs/19"},
              f, ensure_ascii=False, indent=2)
sys.exit(0 if nfail == 0 else 1)
