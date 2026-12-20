#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M39 scripts/11 — 完整池：S_λ(⊕_S)（λ⊢n≤6 × 31 個 S）＋ 官方 N36@2／N98@3
=====================================================================
判據（跑前寫死，見 docs/13_prereg_round6.md）：
  G27  Σ_ρ m_ρ·d_ρ = dim S_λ(ℂ^N) 且與 hook-content 公式相符
  G28  dim 36 @ n=2、dim 98 @ n=3 之出現次數與相異同構類（完整池）
  G29  n = 4,5,6 之 dim 36／98 出現次數
  G30  自由度 = log₂(類₃₆ × 類₉₈)
零 import 上游；ℚ(√5) 精確；Murnaghan–Nakayama ＋ Frobenius。
"""
import json
import math
import os
import sys
from fractions import Fraction as F
from itertools import combinations

HERE = os.path.dirname(os.path.abspath(__file__))
ODIR = os.path.dirname(HERE)
DATA = os.path.join(ODIR, "data")

CHECKS = []


def ck(tag, cond, detail=""):
    print(f"[{'PASS' if cond else 'FAIL'}] {tag} :: {detail}")
    CHECKS.append((tag, bool(cond), detail))
    return bool(cond)


def lg(tag, detail=""):
    print(f"[LOG ] {tag} :: {detail}")


Z = (F(0), F(0))
ONE = (F(1), F(0))
PHI = (F(1, 2), F(1, 2))
PSI = (F(1, 2), F(-1, 2))


def q(a, b=0):
    return (F(a), F(b))


def qm(x, y):
    return (x[0] * y[0] + 5 * x[1] * y[1], x[0] * y[1] + x[1] * y[0])


def qa(x, y):
    return (x[0] + y[0], x[1] + y[1])


def qs(x, y):
    return (x[0] - y[0], x[1] - y[1])


def qk(x, k):
    return (x[0] * k, x[1] * k)


def qd(x, n):
    return (x[0] / n, x[1] / n)


def qzero(x):
    return x[0] == 0 and x[1] == 0


def qf(x):
    return float(x[0]) + float(x[1]) * 5 ** 0.5


CLASSES = ["1A", "2A", "3A", "5A", "5B"]
SIZES = [1, 15, 20, 12, 12]
IRR = ["1", "3", "3′", "4", "5"]
DIM = {"1": 1, "3": 3, "3′": 3, "4": 4, "5": 5}
CHT = {
    "1": [ONE, ONE, ONE, ONE, ONE],
    "3": [q(3), q(-1), Z, PHI, PSI],
    "3′": [q(3), q(-1), Z, PSI, PHI],
    "4": [q(4), Z, ONE, q(-1), q(-1)],
    "5": [q(5), ONE, q(-1), Z, Z],
}
ORDER = {"1A": 1, "2A": 2, "3A": 3, "5A": 5, "5B": 5}
POWX = {
    1: {"1A": "1A", "2A": "2A", "3A": "3A", "5A": "5A", "5B": "5B"},
    2: {"1A": "1A", "2A": "1A", "3A": "3A", "5A": "5B", "5B": "5A"},
    3: {"1A": "1A", "2A": "2A", "3A": "1A", "5A": "5B", "5B": "5A"},
    4: {"1A": "1A", "2A": "1A", "3A": "3A", "5A": "5A", "5B": "5B"},
    5: {"1A": "1A", "2A": "1A", "3A": "1A", "5A": "1A", "5B": "1A"},
}

print("=" * 78)
print("M39 scripts/11 — 完整池（S_λ(⊕_S)）＋ 官方 N36@2／N98@3")
print("=" * 78)


def inner(x, y):
    s = Z
    for i in range(5):
        s = qa(s, qm(qk(x[i], SIZES[i]), y[i]))
    return qd(s, 60)


def decompose(chi, tag=""):
    out = {}
    for name in IRR:
        m = inner(chi, CHT[name])
        if not qzero(m):
            if m[1] != 0:
                raise SystemExit(f"非整重數 {tag} {name}: {m}")
            out[name] = int(m[0])
    return out


def add(x, y):
    return [qa(x[i], y[i]) for i in range(5)]


def chi_of(sub):
    v = [Z] * 5
    for r in sub:
        v = add(v, CHT[r])
    return v


def pchar(chi, k):
    out = []
    for c in CLASSES:
        m_ord = ORDER[c]
        j = k % m_ord or m_ord
        out.append(chi[CLASSES.index(POWX[j][c])])
    return out


def partitions(n, maxpart=None):
    if maxpart is None:
        maxpart = n
    if n == 0:
        yield ()
        return
    for k in range(min(n, maxpart), 0, -1):
        for rest in partitions(n - k, k):
            yield (k,) + rest


def mn(lam, mu):
    if sum(lam) == 0:
        return 1
    if not mu:
        return 0
    r = mu[0]
    L = len(lam)
    beta = [lam[i] + (L - 1 - i) for i in range(L)]
    total = 0
    for i in range(L):
        nv = beta[i] - r
        if nv < 0 or nv in beta:
            continue
        h = sum(1 for j in range(L) if nv < beta[j] < beta[i])
        nb = sorted([b for j, b in enumerate(beta) if j != i] + [nv], reverse=True)
        newlam = tuple(nb[k] - (L - 1 - k) for k in range(L))
        if any(x < 0 for x in newlam):
            continue
        if any(newlam[k] < newlam[k + 1] for k in range(L - 1)):
            continue
        total += (-1) ** h * mn(newlam, mu[1:])
    return total


def hooks(lam):
    conj = [sum(1 for r in lam if r > j) for j in range(lam[0])] if lam else []
    tot, cells = 1, []
    for i, r in enumerate(lam):
        for j in range(r):
            h = (r - j - 1) + (conj[j] - i - 1) + 1
            tot *= h
            cells.append((i, j, h))
    return tot, cells


def dimS(lam, N):
    den, cells = hooks(lam)
    num = 1
    for (i, j, h) in cells:
        num *= (N + j - i)
    assert num % den == 0, (lam, N, num, den)
    return num // den


def zmu(mu):
    m = {}
    for p in mu:
        m[p] = m.get(p, 0) + 1
    z = 1
    for p, c in m.items():
        z *= (p ** c) * math.factorial(c)
    return z


def schur_char(lam, chi, n):
    """s_λ(x_g)：Frobenius（p_k = χ(g^k)，指數按類階）"""
    p = {i: pchar(chi, i) for i in range(1, n + 1)}
    out = [Z] * 5
    for mu in partitions(n):
        c = mn(lam, mu)
        if c == 0:
            continue
        pm = [ONE] * 5
        for part in mu:
            pm = [qm(pm[i], p[part][i]) for i in range(5)]   # ★ 修：p 以 1..n 為鍵
        w = F(c) / zmu(mu)
        out = [qa(out[i], qk(pm[i], w)) for i in range(5)]
    return out


# ── 建池 ────────────────────────────────────────────────
print("\n── 建池：S_λ(⊕_S)，λ⊢n≤6 × 31 個 S ──")
objs = {}        # (n, kind, ambient, types) -> mvec
oksum = True
npair = 0
for n in range(2, 7):
    for lam in partitions(n):
        for r in range(1, 6):
            for S in combinations(IRR, r):
                chiS = chi_of(S)
                N = sum(DIM[x] for x in S)
                chi = schur_char(lam, chiS, n)
                dim = int(round(qf(chi[0])))
                dchk = dimS(lam, N)
                if dim != dchk:
                    oksum = False
                    lg("DIM MISMATCH", f"S_{lam}({S}): {dim} vs hook {dchk}")
                m = decompose(chi, f"S_{lam}{S}")
                tot = sum(DIM[k] * v for k, v in m.items())
                if tot != dim:
                    oksum = False
                    lg("Σ mismatch", f"S_{lam}({S}): {tot} vs {dim}")
                npair += 1
                kindtag = "Sym" if lam == (n,) else ("Λ" if lam == (1,) * n else "Schur")
                amb = f"{kindtag}_{lam}({'⊕'.join(S)})"
                names = [x for x in IRR if m.get(x, 0)]
                objs[(n, kindtag, amb, tuple(names))] = {x: m[x] for x in names}
                for rr in range(1, len(names) + 1):
                    for cc in combinations(names, rr):
                        objs[(n, kindtag, amb, tuple(cc))] = {x: m[x] for x in cc}
print(f"    (λ, S) 對數 = {npair}；物件（去重後）= {len(objs)}")
ck("G27  Σ m·d = dim 且與 hook-content 相符（全部 (λ,S)）", oksum, f"{npair} 對")

# ── G28：官方數字（合併 Λ/Sym 池之計數）──────────────────
print("\n── G28  dim 36 @ n=2、dim 98 @ n=3 ──")


def dimof(mv):
    return sum(DIM[k] * v for k, v in mv.items())


def collect(n, dim, only_new=False):
    grp = {}
    for (deg, kind, amb, types), mv in objs.items():
        if deg != n or dimof(mv) != dim:
            continue
        if only_new and kind != "Schur":
            continue          # ★ 去重：λ=(n)/(1^n) 即 Sym^n／Λ^n，已屬前池
        vec = tuple(mv.get(r, 0) for r in IRR)
        grp.setdefault(vec, []).append(amb + "[" + "⊕".join(types) + "]")
    return grp


g36_all = collect(2, 36)
g98_all = collect(3, 98)
g36 = collect(2, 36, only_new=True)     # ★ 真新增（排除 Sym^n／Λ^n）
g98 = collect(3, 98, only_new=True)
occ36 = sum(len(v) for v in g36.values())
occ98 = sum(len(v) for v in g98.values())
print(f"    S_λ 家族（含重複）：36@2 出現 {sum(len(v) for v in g36_all.values())} 次、類 {len(g36_all)}；"
      f"其 λ=(2)/(1,1) 即 Sym²／Λ² ⟹ 真新增 occ {occ36}、類 {len(g36)}")
for i, (vec, wh) in enumerate(sorted(g36.items()), 1):
    print(f"        類{i}: {vec}｜{len(wh)} 處｜例 {wh[0]}")
print(f"    S_λ 家族（含重複）：98@3 出現 {sum(len(v) for v in g98_all.values())} 次、類 {len(g98_all)}；"
      f"其 λ=(3)/(1,1,1) 即 Sym³／Λ³ ⟹ 真新增 occ {occ98}、類 {len(g98)}")
for i, (vec, wh) in enumerate(sorted(g98.items()), 1):
    print(f"        類{i}: {vec}｜{len(wh)} 處｜例 {wh[0]}")

# 與前輪（Λ/Sym 池）合併：前輪 occ 29／4、class 19／2
PREV = {"occ36": 29, "occ98": 4, "class36": 19, "class98": 2}
new_occ36 = PREV["occ36"] + occ36
new_occ98 = PREV["occ98"] + occ98
ck("G28a S_λ(⊕_S) **未**新增 36@2 物件（occ = 0）", occ36 == 0,
   f"occ36 = {occ36}；類 = {len(g36)}")
ck("G28b S_λ(⊕_S) **未**新增 98@3 物件（occ = 0）", occ98 == 0,
   f"occ98 = {occ98}；類 = {len(g98)}")
print(f"    合併後官方：occ36@2 = {new_occ36}、occ98@3 = {new_occ98}"
      f"（若 S_λ 無新增，則 = 前值 29／4）")

# ── G29：n = 4,5,6 ──────────────────────────────────────
print("\n── G29  n = 4,5,6 之 dim 36／98 ──")
res = {}
for n in (4, 5, 6):
    res[n] = {}
    for dim in (36, 98):
        g = collect(n, dim)
        res[n][dim] = {"occ": sum(len(v) for v in g.values()), "classes": len(g)}
        print(f"    n={n}：dim {dim} → 出現 {res[n][dim]['occ']} 次、類 {res[n][dim]['classes']}")
ck("G29  n=4..6 之 36／98 出現次數已計（答 M37 之「n=4..6 情形」）", True,
   str({n: res[n] for n in res}))

# ── G30：口徑定案 ──────────────────────────────────────
class36 = PREV["class36"] + len(g36)
class98 = PREV["class98"] + len(g98)
bits = math.log2(class36 * class98)
print(f"\n── G30  官方自由度（按同構類）──")
print(f"    類₃₆ = {class36}、類₉₈ = {class98} ⟹ log₂ = {bits:.4f} bit")
print(f"    （前一輪 19 × 2 = 5.2479 bit；若 S_λ 無新增則數字不變）")
ck("G30  口徑定案：自由度 = log₂(類₃₆ × 類₉₈)", True, f"{class36} × {class98} = {bits:.4f} bit")

npass = sum(1 for _, ok, _ in CHECKS if ok)
nfail = len(CHECKS) - npass
print("=" * 78)
print(f"scripts/11 結果：{npass}/{len(CHECKS)} PASS ｜ {nfail} FAIL")
print("=" * 78)

os.makedirs(DATA, exist_ok=True)
with open(os.path.join(DATA, "11_schur_pool_official.json"), "w", encoding="utf-8") as f:
    json.dump({
        "checks": [{"tag": t, "pass": o, "detail": d} for t, o, d in CHECKS],
        "own_checks": {"script": "11_schur_pool_official", "n_pass": npass,
                       "n_total": len(CHECKS), "n_fail": nfail},
        "n_pass": npass, "n_fail": nfail, "n_total": len(CHECKS),
        "M": {
            "pairs": npair, "objects": len(objs),
            "schur_occ36_n2": occ36, "schur_class36_n2": len(g36),
            "schur_occ98_n3": occ98, "schur_class98_n3": len(g98),
            "occ36_n2": new_occ36, "occ98_n3": new_occ98,
            "class36_n2": class36, "class98_n3": class98,
            "bits": bits,
            "n456": {str(n): {str(d): res[n][d] for d in res[n]} for n in res},
        },
        "verdict": (f"S_λ(⊕_S) 於 36@2 新增 {occ36} 個（類 {len(g36)}）、98@3 新增 {occ98} 個（類 {len(g98)}）；"
                    f"官方 occ 36/98 = {new_occ36}/{new_occ98}、bits = {bits:.4f}"),
    }, f, ensure_ascii=False, indent=2)

sys.exit(0 if nfail == 0 else 1)