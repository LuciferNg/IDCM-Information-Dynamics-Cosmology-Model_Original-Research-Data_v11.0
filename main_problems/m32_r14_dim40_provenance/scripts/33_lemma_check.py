#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""33 — 一般定理之兩條引理核（解析證明之數值核對）

引理 1：max_{1≤k≤|S|} c_m(k) ≤ φ(m)/2     （m ≥ 3；正 c 需 φ(m/g) ≥ 2）
引理 2：min_{1≤k≤|S|} c_m(k) ≥ −φ(m)      （|c| ≤ φ(m)/φ(m/g) ≤ φ(m)）
推論：Σ5 c ≤ 5φ/2 < 3φ ≤ 4φ + c(n) = T_n  ⟹ 跡條件 (N) 對全部 m、全部 n 不可達
判準：
  M1 φ/μ 自檢
  L1 引理 1 零反例（m ∈ [3, 400]）
  L2 引理 2 零反例（同上）
  L3 推論之不等式 5φ/2 < 3φ（全 m，代數）
"""
import json
import os
import sys
from math import gcd

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, "scripts"))
import lib_full as F             # noqa: E402


def phi(x):
    r, y, p = x, x, 2
    while p * p <= y:
        if y % p == 0:
            while y % p == 0:
                y //= p
            r -= r // p
        p += 1
    if y > 1:
        r -= r // y
    return r


def mu(x):
    if x == 1:
        return 1
    y, p, cnt = x, 2, 0
    while p * p <= y:
        if y % p == 0:
            y //= p
            cnt += 1
            if y % p == 0:
                return 0
        p += 1
    if y > 1:
        cnt += 1
    return -1 if cnt % 2 else 1


def ramanujan(m, k):
    g = gcd(k, m)
    mg = m // g
    return mu(mg) * phi(m) // phi(mg)


print("=" * 78)
print("M32/33 — 一般定理之引理核（m ∈ [3, 400]）")
print("=" * 78)
viol1 = []
viol2 = []
for m in range(3, 401):
    n = F.vsize(m)
    ph = phi(m)
    cs = [ramanujan(m, k) for k in range(1, n + 1)]
    if max(cs) * 2 > ph:
        viol1.append((m, max(cs), ph))
    if min(cs) < -ph:
        viol2.append((m, min(cs), ph))
print(f"  引理 1（max c ≤ φ/2）反例：{len(viol1)}  {viol1[:6]}")
print(f"  引理 2（min c ≥ −φ）反例：{len(viol2)}  {viol2[:6]}")
print(f"  推論 5φ/2 < 3φ：代數恆真（5 < 6，φ > 0）")

print("-" * 78)
fail = 0


def gate(name, cond, detail=""):
    global fail
    if not cond:
        fail += 1
    print(("  [PASS] " if cond else "  [FAIL] ") + name + (f"  {detail}" if detail else ""))


gate("M1 φ 自檢（88→40、90→24、240→64）",
     phi(88) == 40 and phi(90) == 24 and phi(240) == 64)
gate("L1 引理 1 零反例（m ∈ [3,400]）", not viol1, f"違例 {len(viol1)}")
gate("L2 引理 2 零反例（m ∈ [3,400]）", not viol2, f"違例 {len(viol2)}")
res = {"viol1": viol1[:20], "viol2": viol2[:20], "range": [3, 400], "gate_fail": fail}
with open(os.path.join(HERE, "data", "33_lemma_check.json"), "w", encoding="utf-8") as fh:
    json.dump(res, fh, ensure_ascii=False, indent=1)
print(f"  data/33_lemma_check.json ｜ FAIL = {fail}")
sys.exit(0 if fail == 0 else 1)
