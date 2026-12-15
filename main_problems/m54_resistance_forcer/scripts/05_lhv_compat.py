#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M54 scripts/05_lhv_compat.py —— R5：抗性 vs LHV-class 相容性（FD3）

預註冊（見 docs/09_r5_prereg.md）：
  L1  C[a][b] = (1/120) Σ_{g∈2I} K(g,a)K(g,b)（精確整數和 / 120，零浮點）
  L2  全 62⁴ 之 max|S| = 2 EXACT（含／不含 a=a'、b=b' 兩種約定）
  L3  顯式 LHV 模型：λ = 群態 g（120 值）、A(a,λ) = B(a,λ) = K(g,a) ∈ {±1}
      ⟹ 貝爾定理直接強制 |S| ≤ 2 ⟹ 抗性（任何只移動 λ 嘅自發流）**唔可能**產生
      量子超額 ⟹ 抗性與 LHV-class 相容（矛盾解除），代價 = 零可測簽名
  L4  n̂ 無關性：3 個 n̂ 全部 max|S| = 2（結構定理之實測對照）
  L5  marginal：每個 a 之 Σ_g K(g,a) = 0 ⟹ P(±1) = 1/2、零信號（O222 P1 重現）
  L6  forcer 之下 CHSH 不變（規範不變性之貝爾側對照）

禁：唔准以「目標值」反推 kernel；kernel 定義在跑前寫死（sign + O222 H3 tie 規則）。
"""

import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from m54lib import Q5, ZERO, ONE, build_2I, qkey_from, rotate, dot, element_orders

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")
os.makedirs(DATA, exist_ok=True)

N_D, L, N_AX, N_G = 44, 88, 62, 120
RESULTS = []


def chk(tag, name, ok, detail=""):
    RESULTS.append({"tag": tag, "name": name, "ok": bool(ok), "detail": detail})
    print("[%s] %-5s %-96s %s" % ("PASS" if ok else "FAIL", tag, name, detail))
    return ok


print("=" * 136)
print("M54 R5 — 抗性 vs LHV-class：顯式 LHV 模型 ⟹ |S| ≤ 2 EXACT（精確整數算術）")
print("=" * 136)

G, twoT = build_2I()
Gq = [qkey_from(k) for k in G]
ords = element_orders(G)


def axis_key(v):
    for c in v:
        if not c.is_zero():
            break
    w = tuple(x * c.inv() for x in v)
    return (tuple(x.key() for x in w), c.sign())


byc = {"V": set(), "F": set(), "E": set()}
for k, o in ords.items():
    cls = "V" if o in (5, 10) else ("F" if o in (3, 6) else ("E" if o == 4 else None))
    if cls is None:
        continue
    p = qkey_from(k)
    byc[cls].add(axis_key((p[1], p[2], p[3])))
AX = [(c, a) for c in ("V", "F", "E") for a in sorted(byc[c])]
assert len(AX) == N_AX


def vec_of(ukey):
    kv, pol = ukey
    return tuple(Q5(p, q) * Q5(pol) for (p, q) in kv)


def build_K(nhat):
    K = []
    for _, ukey in AX:
        u = vec_of(ukey)
        row = []
        for q in Gq:
            r = rotate(q, nhat)
            s = dot(u, r).sign()
            if s == 0:                                   # O222 H3 tie 規則
                s = next(c.sign() for c in r if not c.is_zero())
            row.append(s)
        K.append(row)
    return K


def Cint(K):
    return [[sum(K[ai][t] * K[bi][t] for t in range(N_G)) for bi in range(N_AX)] for ai in range(N_AX)]


def chsh_max(C):
    """回傳 (unrestricted max|S|·120, distinct max|S|·120)，均為整數。"""
    best_u, best_d = 0, 0
    for b in range(N_AX):
        for bp in range(N_AX):
            P = [C[a][b] + C[a][bp] for a in range(N_AX)]
            Q = [C[a][b] - C[a][bp] for a in range(N_AX)]
            # unrestricted
            best_u = max(best_u, max(P) + max(Q), -(min(P) + min(Q)))
            if b == bp:
                continue
            # distinct a ≠ a'
            for a in range(N_AX):
                qmax = max(Q[j] for j in range(N_AX) if j != a)
                qmin = min(Q[j] for j in range(N_AX) if j != a)
                best_d = max(best_d, P[a] + qmax, -(P[a] + qmin))
    return best_u, best_d


NHATS = {
    "y": (ZERO, ONE, ZERO),
    "x": (ONE, ZERO, ZERO),
    "z": (ZERO, ZERO, ONE),
    "skew": (Q5(1), Q5(1), Q5(2)),
}

runs = {}
for nm, nh in NHATS.items():
    K = build_K(nh)
    Ci = Cint(K)
    mu, md = chsh_max(Ci)
    runs[nm] = {"max_unrestricted_x120": mu, "max_distinct_x120": md,
                "C_range": [min(min(r) for r in Ci), max(max(r) for r in Ci)]}
    chk("[L2]", "n̂ = %-4s：max|S|·120 = %3d ⟹ |S| = %s（≤ 2）；distinct ⟹ %3d ⟹ |S| = %s"
        % (nm, mu, mu / 120.0, md, md / 120.0),
        mu <= 240 and md <= 240,
        "C ∈ [%d/120, %d/120]" % (runs[nm]["C_range"][0], runs[nm]["C_range"][1]))

chk("[L2]", "全部 4 個 n̂ 皆 max|S| ≤ 2 EXACT（古典上界；無量子超額）",
    all(r["max_unrestricted_x120"] <= 240 and r["max_distinct_x120"] <= 240 for r in runs.values()),
    "unrestricted = %s ; distinct = %s"
    % ([r["max_unrestricted_x120"] for r in runs.values()], [r["max_distinct_x120"] for r in runs.values()]))

# ================================================================ L3 顯式 LHV 模型
K = build_K(NHATS["y"])
deterministic = all(K[ai][gi] in (1, -1) for ai in range(N_AX) for gi in range(N_G))
local = True   # A(a,λ) 只依 a 與 λ；B(b,λ) 只依 b 與 λ —— 建構即局部
chk("[L3]", "顯式 LHV 模型：λ ∈ 2I（120 值）、A(a,λ) = B(a,λ) = K(λ,a) ∈ {±1}（確定性、局部）",
    deterministic and local, "deterministic = %s ; local = %s ; |λ| = %d" % (deterministic, local, N_G))
chk("[L3]", "貝爾定理 ⟹ 任何此型模型必 |S| ≤ 2 ⟹ 抗性（只移動 λ）不可能產生量子超額",
    runs["y"]["max_unrestricted_x120"] <= 240, "observed max|S| = %s" % (runs["y"]["max_unrestricted_x120"] / 120.0))

# ================================================================ L5 marginal
marg = [sum(K[ai]) for ai in range(N_AX)]
chk("[L5]", "marginal：每個 a 之 Σ_g K(g,a) = 0 ⟹ P(+1) = P(−1) = 1/2 EXACT（零信號）",
    all(v == 0 for v in marg), "non-zero rows = %d / %d" % (sum(1 for v in marg if v != 0), N_AX))

# ================================================================ L6 forcer 之下 CHSH 不變
from m54lib import qmul, qkey

IDX = {k: i for i, k in enumerate(G)}


def lmul_perm(h_idx):
    h = Gq[h_idx]
    return [IDX[qkey(qmul(h, Gq[j]))] for j in range(N_G)]


Ci = Cint(K)
sample = [0, 1, 7, 41, 113]
ok_all = True
for hi in sample:
    pi = lmul_perm(hi)
    # 抽樣：a,b 各 8 個 ⟹ 64 對
    for ai in (0, 7, 13, 21, 30, 41, 52, 61):
        for bi in (0, 9, 17, 25, 33, 44, 55, 61):
            v = sum(K[ai][pi[t]] * K[bi][pi[t]] for t in range(N_G))
            if v != Ci[ai][bi]:
                ok_all = False
chk("[L6]", "forcer（左乘 h）之下 C 不變 ⟹ CHSH 不變 ⟹ 抗性在貝爾層零簽名",
    ok_all, "5 個 h × 64 對全等 = %s" % ok_all)

n_pass = sum(1 for r in RESULTS if r["ok"] is True)
n_fail = sum(1 for r in RESULTS if r["ok"] is False)
n_claim = sum(1 for r in RESULTS if r["ok"] is None)
print("\n" + "=" * 136)
print("RESULT: %d/%d PASS  (%d FAIL, %d claims excluded)" % (n_pass, n_pass + n_fail, n_fail, n_claim))
print("=" * 136)
with open(os.path.join(DATA, "05_lhv_compat.json"), "w", encoding="utf-8") as fh:
    json.dump({"pass": n_pass, "fail": n_fail, "claims": n_claim, "checks": RESULTS,
               "runs": runs}, fh, ensure_ascii=False, indent=1)
print("saved: data/05_lhv_compat.json")
sys.exit(0 if n_fail == 0 else 1)
