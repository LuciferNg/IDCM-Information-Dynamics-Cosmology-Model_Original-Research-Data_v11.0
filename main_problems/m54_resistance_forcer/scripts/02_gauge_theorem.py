#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M54 scripts/02_gauge_theorem.py —— R2：forcer 之「規範」定理（FD1 第一刀）

預註冊（跑前寫死；見 docs/03_r2_prereg.md）：
  H1  狀態空間有限：|2I| = 120、晶格原生軸 = 62（12 V + 20 F + 30 E）、模 = 44、站 = 88
  H2  固定 ctx 之自治流（g ↦ h·g）週期 = ord(h) ≤ 10 < 44
      ⟹ 單一 ctx 之自治流**不能**覆蓋 44 值集（要 44 個相異 ctx）
  H3  G-等變自映射（φ(gx) = gφ(x)）之週期 ≤ 2
      ⟹ 「等變排程」退化成 trivial 週期 ⟹ 零新內容
  H4  memo append-only ＋ 飽和於 44 ⟹ 全宇宙可求值內容 = 44 值（一勞永逸）
  H5  Σ_{q∈2I} R(q) = 0 矩陣 ⟹ 唯一 G-不變 ctx = rank-0 標量
      （值 = 90/44 = 45/22 常數；解析度 res = 1 ⟹ 零判別力）
  H6  forcer 之狀態作用 = 左乘 ⟹ (a) 120 個雙射；(b) 微觀態真係移動（K(hg,a) ≠ K(g,a)）
      ；(c) 全部狀態平均觀測量（C 矩陣）逐點不變 ⟹ 巨觀零簽名

失敗處理：任何一項 FAIL ⟹ 該子定理撤回，改判；不放寬判據。
"""

import hashlib
import json
import os
import sys
from collections import Counter

from mpmath import mp, mpf, nstr, sin, pi

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from m54lib import (Q5, ZERO, ONE, QID, build_2I, qkey, qkey_from, qmul, qnorm2,
                    element_orders, rotate, dot)

mp.dps = 50

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")
os.makedirs(DATA, exist_ok=True)

N_D, L, N_AX, N_G = 44, 88, 62, 120
RESULTS = []


def chk(tag, name, ok, detail=""):
    RESULTS.append({"tag": tag, "name": name, "ok": bool(ok), "detail": detail})
    print("[%s] %-7s %-88s %s" % ("PASS" if ok else "FAIL", tag, name, detail))
    return ok


def claim(tag, name, text):
    RESULTS.append({"tag": tag, "name": name, "ok": None, "detail": text})
    print("[CLAIM] %-7s %-88s %s" % (tag, name, text))


print("=" * 128)
print("M54 R2 — forcer 之規範定理（精確 ℚ(√5)；群／kernel／CHSH 層零浮點）")
print("=" * 128)

# ================================================================ 群
G, twoT = build_2I()
Gq = [qkey_from(k) for k in G]
ords = element_orders(G)
census = dict(sorted(Counter(ords.values()).items()))
MAX_ORD = max(ords.values())

chk("[H1]", "|2T| = 24、|2I| = 120、全部 unit",
    len(twoT) == 24 and len(G) == 120 and all(qnorm2(q) == ONE for q in Gq),
    "|2T| = %d ; |2I| = %d" % (len(twoT), len(G)))
chk("[H1]", "元素階普查；max ord = 10",
    census == {1: 1, 2: 1, 3: 20, 4: 30, 5: 24, 6: 20, 10: 24},
    "census = %s ; max ord = %d" % (census, MAX_ORD))

# ================================================================ 62 定向軸
def axis_key(v):
    """定向軸鍵 = (歸一線鍵, 極性)。以『首個非零分量』歸一（首非零 → 1），
    極性 = 該分量之符號 ⟹ c(−v) 得同一線鍵、相反極性 ⟹ 62 定向軸。"""
    for c in v:
        if not c.is_zero():
            break
    w = tuple(x * c.inv() for x in v)
    return (tuple(x.key() for x in w), c.sign())


axes_by_class = {"V": set(), "F": set(), "E": set()}
for k, o in ords.items():
    cls = "V" if o in (5, 10) else ("F" if o in (3, 6) else ("E" if o == 4 else None))
    if cls is None:
        continue
    p = qkey_from(k)
    axes_by_class[cls].add(axis_key((p[1], p[2], p[3])))

AX = []          # list of (cls, axis_key)
for cls in ("V", "F", "E"):
    for a in sorted(axes_by_class[cls]):
        AX.append((cls, a))
nV, nF, nE = len(axes_by_class["V"]), len(axes_by_class["F"]), len(axes_by_class["E"])
KEY2IDX = {a: i for i, (_, a) in enumerate(AX)}
assert len(KEY2IDX) == N_AX

chk("[H1]", "晶格原生定向軸 = 12 V + 20 F + 30 E = 62（獨立重建 O222 L-SET）",
    (nV, nF, nE, nV + nF + nE) == (12, 20, 30, N_AX),
    "V = %d ; F = %d ; E = %d ; total = %d" % (nV, nF, nE, nV + nF + nE))


def vec_of(ukey):
    kv, pol = ukey
    return tuple(Q5(p, q) * Q5(pol) for (p, q) in kv)


def act(q, ukey):
    return axis_key(rotate(q, vec_of(ukey)))


PERM = [[KEY2IDX[act(q, a)] for (_, a) in AX] for q in Gq]      # 120 × 62 permutation
chk("[H1]", "群作用封閉於 62 軸集（PERM 全 defined，並且每行係 62 之排列）",
    all(sorted(PERM[i]) == list(range(N_AX)) for i in range(N_G)),
    "bijective on axes for all 120 elements = True")

# ================================================================ H2
orbit_lens = []
for q in Gq:
    x, n = qkey_from(qkey(QID)), 0
    while True:
        x = qmul(x, q)
        n += 1
        if qkey(x) == qkey(QID):
            break
    orbit_lens.append(n)
chk("[H2]", "固定 ctx 自治流 g↦h·g 之週期 = ord(h) ≤ 10 < 44（不能覆蓋 44 值集）",
    max(orbit_lens) == MAX_ORD and MAX_ORD < N_D,
    "max orbit = %d < 44 ⟹ 需 ≥ 44 個相異 ctx" % max(orbit_lens))
chk("[H2]", "44、88 ∉ 階集（無元素可生成 44／88 階循環）",
    44 not in census and 88 not in census, "orders = %s" % sorted(census))

# ================================================================ H3 G-等變自映射
def stab_g(ukey):
    return [q for q in Gq if act(q, ukey) == ukey]


eq_report = {}
all_periods = []
for cls in ("V", "F", "E"):
    rep = next(a for c, a in AX if c == cls)
    O = [a for c, a in AX if c == cls]
    S = stab_g(rep)
    fixed = [u for u in O if all(act(q, u) == u for q in S)]
    maps = []
    for img in fixed:
        phi, ok = {}, True
        for q in Gq:
            src, dst = KEY2IDX[act(q, rep)], KEY2IDX[act(q, img)]
            if src in phi and phi[src] != dst:
                ok = False
                break
            phi[src] = dst
        if ok:
            assert sorted(phi.keys()) == sorted(KEY2IDX[u] for u in O), "orbit 不閉"
            maps.append(phi)
    periods = []
    for phi in maps:
        per = set()
        for s in sorted(phi):
            x, n, first = s, 0, None
            while True:
                x = phi[x]
                n += 1
                if x == s:
                    break
                if n > len(phi) + 2:
                    raise RuntimeError("φ 非雙射")
            per.add(n)
        periods.append(sorted(per))
    eq_report[cls] = {"stab": len(S), "orbit": len(O), "n_fixed": len(fixed),
                      "n_maps": len(maps), "periods": periods}
    all_periods += [max(p) for p in periods]
    chk("[H3]", "%s：|Stab| = %d、|orbit| = %d、等變自映射 %d 個、週期 %s"
        % (cls, len(S), len(O), len(maps), periods),
        len(S) * len(O) == N_G and len(maps) == len(fixed) and all(max(p) <= 2 for p in periods),
        "fix = %d ; ×|Stab| = %d" % (len(fixed), len(S) * len(O)))

chk("[H3]", "G-等變自治排程之最大週期 ≤ 2 ⟹ 等變排程零新內容（≤ 2 步後純循環）",
    max(all_periods) <= 2, "max equivariant period = %d" % max(all_periods))

# ================================================================ H4 memo 飽和
gamma = [4 * sin(pi * n / L) ** 2 for n in range(1, N_D + 1)]
memo, writes = {}, 0
for n in range(1, N_D + 1):
    k = ("eig", n)
    if k not in memo:
        memo[k] = gamma[n - 1]
        writes += 1
before = writes
EXTRA = 1000000
for t in range(EXTRA):
    n = (t * 7919) % N_D + 1
    k = ("eig", n)
    if k not in memo:
        memo[k] = gamma[n - 1]
        writes += 1
chk("[H4]", "memo append-only ＋ 飽和：額外 10⁶ 次 force 之新寫入 = 0（總內容 44 值封頂）",
    len(memo) == N_D and writes == before == N_D,
    "|memo| = %d ; writes = %d ; extra = %d" % (len(memo), writes, writes - before))

# ================================================================ H5
rot_of = {}
Msum = [[ZERO, ZERO, ZERO] for _ in range(3)]
for q in Gq:
    cols = [rotate(q, e) for e in ((ONE, ZERO, ZERO), (ZERO, ONE, ZERO), (ZERO, ZERO, ONE))]
    for i in range(3):
        for j in range(3):
            Msum[i][j] = Msum[i][j] + cols[j][i]
allzero = all(c.is_zero() for row in Msum for c in row)
chk("[H5]", "Σ_{q∈2I} R(q) = 0（3×3）⟹ 唯一 G-不變向量 = 0 ⟹ 唯一 G-不變 ctx = rank-0 標量",
    allzero, "ΣR = 0 = %s" % allzero)
mean_gamma = sum(gamma) / N_D
chk("[H5]", "rank-0 ctx 之值 = 45/22 常數 ⟹ res = 1 ⟹ 零判別力",
    abs(mean_gamma - mpf(45) / mpf(22)) < mpf("1e-45"),
    "value = %s = 45/22" % nstr(mean_gamma, 20))

# ================================================================ H6
NHAT = (ZERO, ONE, ZERO)
K = [[0] * N_G for _ in range(N_AX)]
for ai, (_, ukey) in enumerate(AX):
    u = vec_of(ukey)
    for gi, q in enumerate(Gq):
        r = rotate(q, NHAT)
        s = dot(u, r).sign()
        if s == 0:
            s = next(c.sign() for c in r if not c.is_zero())
        K[ai][gi] = s

# (a) 左乘 = 雙射
IDX = {k: i for i, k in enumerate(G)}
LMUL = [[IDX[qkey(qmul(Gq[gi], Gq[j]))] for j in range(N_G)] for gi in range(N_G)]
chk("[H6a]", "左乘 h 為 120 態之雙射（120 × 120 全部 perm）",
    all(sorted(r) == list(range(N_G)) for r in LMUL), "120 bijections = True")

# (b) 微觀態真係移動
moved = 0
for gi in range(N_G):
    for ai in range(N_AX):
        if K[ai][LMUL[gi][0]] != K[ai][0]:
            moved += 1
chk("[H6b]", "微觀態真係移動：K(hg,a) ≠ K(g,a) 之配對數 > 0（forcer 非恒等）",
    moved > 0, "moved pairs for h = G[0] : %d / %d" % (moved, N_G * N_AX))

# (c) C 矩陣不變：全 120 個平移 × 200 抽樣對 ＋ 5 個 h 之全 3844 對
C0 = [[sum(K[ai][t] * K[bi][t] for t in range(N_G)) for bi in range(N_AX)] for ai in range(N_AX)]
import random
rng = random.Random(54)
sample_pairs = [(rng.randrange(N_AX), rng.randrange(N_AX)) for _ in range(200)]
inv_count = 0
for gi in range(N_G):
    pi = LMUL[gi]
    if all(sum(K[ai][pi[t]] * K[bi][pi[t]] for t in range(N_G)) == C0[ai][bi]
           for (ai, bi) in sample_pairs):
        inv_count += 1
chk("[H6c-1]", "C 對全部 120 個平移不變（每 h 抽 200 對）",
    inv_count == N_G, "invariant for %d/120 translations" % inv_count)

full_ok = 0
full_h = [0, 1, 7, 41, 113]
for gi in full_h:
    pi = LMUL[gi]
    ok = True
    for ai in range(N_AX):
        row = K[ai]
        for bi in range(N_AX):
            v = sum(row[pi[t]] * K[bi][pi[t]] for t in range(N_G))
            if v != C0[ai][bi]:
                ok = False
                break
        if not ok:
            break
    full_ok += 1 if ok else 0
chk("[H6c-2]", "C 對 h ∈ {0,1,7,41,113} 之全部 62² = 3844 對逐點不變",
    full_ok == len(full_h), "full-check h = %s ⟹ %d/%d" % (full_h, full_ok, len(full_h)))

n_pass = sum(1 for r in RESULTS if r["ok"] is True)
n_fail = sum(1 for r in RESULTS if r["ok"] is False)
n_claim = sum(1 for r in RESULTS if r["ok"] is None)
print("\n" + "=" * 128)
print("RESULT: %d/%d PASS  (%d FAIL, %d claims excluded)" % (n_pass, n_pass + n_fail, n_fail, n_claim))
print("=" * 128)

with open(os.path.join(DATA, "02_gauge_theorem.json"), "w", encoding="utf-8") as fh:
    json.dump({"pass": n_pass, "fail": n_fail, "claims": n_claim, "checks": RESULTS,
               "order_census": {str(k): v for k, v in census.items()},
               "axis_counts": {"V": nV, "F": nF, "E": nE},
               "equivariant": eq_report, "nhat": "y",
               "C_denominator": 120}, fh, ensure_ascii=False, indent=1)
print("saved: data/02_gauge_theorem.json")
sys.exit(0 if n_fail == 0 else 1)
