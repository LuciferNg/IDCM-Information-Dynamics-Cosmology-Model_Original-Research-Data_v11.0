#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""31 — 跡條件（Ramanujan 和）必要條件：精確解不存在之證明路線

恆等：δ_n = 0 ⟺ Σ_{k∈E} cos(2πk/m) = 4 + cos(2πn/m)
取 Tr_{ℚ(ζ_m)/ℚ}：Tr(ζ^k) = c_m(k)（Ramanujan 和）⟹ 必要條件
    Σ_{k∈E} c_m(k) = 4φ(m) + c_m(n)                                (N)
又（可證）精確解必 ⊆ [1,n]^5（γ_k > 0 且 Σγ = γ_n ⟹ γ_k ≤ γ_n ⟹ k ≤ n）
⟹ 若對某 n，(N) 在 [1,n]^5 內【無解】⟹ γ_n 無 5 項精確表示（該 n 之 δ ≠ 0，定理級）

判準：
  M1 φ(m) 與 c_m(k) 之基本性質（c_m(0)=φ(m)；Σ_{k=1}^{m} c_m(k)=0）
  N1 逐鏈報告：T_n = 4φ(m) + c_m(n) 在 [1,n]^5 內可達之 n 數
     若為 0 ⟹ 全鏈精確解不存在（定理）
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
    """c_m(k) = Σ_{(a,m)=1} cos(2πak/m) = μ(m/g)·φ(m)/φ(m/g)，g = gcd(k,m)"""
    g = gcd(k, m)
    mg = m // g
    return mu(mg) * phi(m) // phi(mg)


def achievable(nmax, cvals, size=5):
    """回傳：以 [1..nmax] 內索引（可重複至 size 次）可達之跡和集合"""
    dp = {0}
    for k in range(1, nmax + 1):
        c = cvals[k]
        add = {0}
        cur = set()
        for t in range(1, size + 1):
            add = {s + c for s in add}
            cur |= add
        dp = {s + a for s in dp for a in cur} if cur else dp
    # 需要「恰好 size 個」；改用逐 count 追蹤
    return dp


def achievable_exact(nmax, cvals, size=5):
    """恰好 size 個、索引 ⊆ [1..nmax]、可重複之跡和集合（DP 逐 count）"""
    dp = [set() for _ in range(size + 1)]
    dp[0].add(0)
    for k in range(1, nmax + 1):
        c = cvals[k]
        for cnt in range(size - 1, -1, -1):
            if not dp[cnt]:
                continue
            base = set(dp[cnt])
            for t in range(1, size - cnt + 1):
                base = {s + c for s in base}
                dp[cnt + t] |= base
    return dp[size]


print("=" * 78)
print("M32/31 — 跡條件（Ramanujan 和）必要條件檢定")
print("=" * 78)
res = {"table": {}}
for m in [88, 90, 120, 176, 180, 210, 240]:
    n = F.vsize(m)
    ph = phi(m)
    cvals = {k: ramanujan(m, k) for k in range(0, n + 2)}
    # M1 性質核
    prop0 = (cvals[0] == ph)
    total = sum(ramanujan(m, k) for k in range(1, m + 1))
    ok_reach = []
    for k in range(1, n + 1):
        T = 4 * ph + cvals[k]
        S = achievable_exact(k, cvals, 5)
        if T in S:
            ok_reach.append(k)
    res["table"][str(m)] = {"S": n, "phi": ph, "c0_ok": prop0, "sum_c_1_m": total,
                            "trace_reachable_n": len(ok_reach), "examples": ok_reach[:8]}
    print(f"  m = {m:<4} ｜S｜ {n:<3} φ {ph:<3} ｜c_m(0)=φ {prop0}｜Σ_{{k=1..m}} c_m(k) = {total}"
          f"⟹ 跡條件可達之 n：{len(ok_reach)}/{n}（例 {ok_reach[:8]}）")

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


t = res["table"]
gate("M1 Ramanujan 和性質（c_m(0)=φ(m)；Σ_{k=1..m} c_m(k)=0）",
     all(t[str(m)]["c0_ok"] and t[str(m)]["sum_c_1_m"] == 0 for m in t),
     str({m: t[m]["sum_c_1_m"] for m in t}))
print("  註：跡條件為【必要非充分】；可達之 n 仍需精確覆核（見 docs/29）")
res["gate_fail"] = fail
with open(os.path.join(HERE, "data", "31_trace_condition.json"), "w", encoding="utf-8") as fh:
    json.dump(res, fh, ensure_ascii=False, indent=1, default=str)
print(f"  data/31_trace_condition.json ｜ FAIL = {fail}")
sys.exit(0 if fail == 0 else 1)
