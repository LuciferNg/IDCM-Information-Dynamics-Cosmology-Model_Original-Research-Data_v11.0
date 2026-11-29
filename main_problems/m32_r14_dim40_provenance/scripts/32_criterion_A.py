#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""32 — MX14：跡阻礙之一般判準 A（極值界）＋ 例外掃描（預言凍結 docs/30）

判準 A：5·max_{k≤|S|} c_m(k) < 4φ(m) + min_{n≤|S|} c_m(n)  ⟹ δ_n > 0 ∀n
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
print("M32/32 — 判準 A：5·max c < 4φ + min c（跡阻礙之極值界）")
print("=" * 78)
res = {"A_pass": [], "A_fail": [], "detail": {}}
for m in range(4, 301):
    n = F.vsize(m)
    ph = phi(m)
    cs = [ramanujan(m, k) for k in range(1, n + 1)]
    lhs = 5 * max(cs)
    rhs = 4 * ph + min(cs)
    ok = lhs < rhs
    rec = {"S": n, "phi": ph, "max_c": max(cs), "min_c": min(cs), "lhs": lhs, "rhs": rhs,
           "c_distinct": sorted(set(cs))[:8]}
    res["detail"][str(m)] = rec
    (res["A_pass"] if ok else res["A_fail"]).append(m)

print(f"  判準 A 通過：{len(res['A_pass'])}/{len(res['detail'])}"
      f"（覆蓋 {len(res['A_pass'])/len(res['detail']):.1%}）")
print(f"  例外 m（A 不成立）：{res['A_fail']}")
for m in res["A_fail"][:12]:
    r = res["detail"][str(m)]
    print(f"    m={m:<4} |S|={r['S']:<4} φ={r['phi']:<4} max c={r['max_c']:<5}"
          f" min c={r['min_c']:<5} ⟹ {r['lhs']} vs {r['rhs']}")

even = [m for m in range(4, 301) if m % 2 == 0]
even_pass = [m for m in even if m in res["A_pass"]]
print(f"  偶鏈覆蓋：{len(even_pass)}/{len(even)} = {len(even_pass)/len(even):.1%}")

print("-" * 78)
fail = 0


def gate(name, cond, detail="", kind="machine"):
    global fail
    if not cond and kind == "machine":
        fail += 1
    res.setdefault("gates", [])
    res["gates"].append({"name": name, "kind": kind, "pass": bool(cond), "detail": detail})
    tag = ("  [PASS] " if kind == "machine" else ("  [預言中] " if cond else "  [預言否] "))
    print(tag + name + (f"  {detail}" if detail else ""))


gate("M1 φ 自檢（88→40、90→24、240→64）",
     phi(88) == 40 and phi(90) == 24 and phi(240) == 64,
     f"{phi(88)}/{phi(90)}/{phi(240)}")
gate("P1 判準 A 覆蓋偶鏈 ≥ 80%", len(even_pass) / len(even) >= 0.80,
     f"{len(even_pass)}/{len(even)}", kind="prediction")
gate("P2 例外 m 全部 ≤ 30", all(m <= 30 for m in res["A_fail"]), str(res["A_fail"]),
     kind="prediction")
gate("P3 已 DP 判定之 7 鏈全屬 A 通過",
     all(m in res["A_pass"] for m in (88, 90, 120, 176, 180, 210, 240)),
     str({m: (m in res["A_pass"]) for m in (88, 90, 120, 176, 180, 210, 240)}),
     kind="prediction")

print("-" * 78)
print("  註：A 成立 ⟹ 該 m 之 δ_n > 0 ∀n（極值界證，不需窮舉）；A 不成立 ⟹ 須 DP（MX14 之例外）")
res["gate_fail"] = fail
with open(os.path.join(HERE, "data", "32_criterion_A.json"), "w", encoding="utf-8") as fh:
    json.dump(res, fh, ensure_ascii=False, indent=1)
print(f"  data/32_criterion_A.json ｜ FAIL = {fail}")
sys.exit(0 if fail == 0 else 1)
