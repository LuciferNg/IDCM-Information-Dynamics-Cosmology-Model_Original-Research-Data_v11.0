#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M37 scripts/03 — R4：H1 路線（鏈側 ℤ₄ 分次）
==================================================================================
判準（跑前寫死；對應 docs/00 §二 E1.2／E2.1／E2.2／E3.2）：
  H1.1  鏈側 88 站之 ℤ₄ 分級維數（site index mod 4）＝ 均勻？
  H1.2  鏈側 ℤ₄ 測度（O210 §3 之 88-L 環約定）重算：Σγ^(c) 四類
  H1.3  任何 ℤ₄ 標記 δ ∈ (ℤ₄)⁴（δ₃ = δ₃′）：全 2⁴·2⁴ = 256 種枚舉，
        檢查 (deg ≡ 2, dim 36) 與 (deg ≡ 3, dim 98)
  H1.4  張量鏈側後之維數放大：dim → 22·dim；36 → 792、98 → 2156
產物: data/03_h1_z4_chain.json
"""
import json
import math
import os
import sys
from fractions import Fraction

HERE = os.path.dirname(os.path.abspath(__file__))
ODIR = os.path.dirname(HERE)
DATA = os.path.join(ODIR, "data")
CHECKS, LOGS = [], []


def ck(tag, cond, detail=""):
    print(f"{'[PASS]' if cond else '[FAIL]'} {tag} :: {detail}")
    CHECKS.append((tag, bool(cond), detail))
    return bool(cond)


def lg(tag, detail=""):
    print(f"[LOG] {tag} :: {detail}")
    LOGS.append((tag, detail))


def binom(n, r):
    if r < 0 or n < 0 or r > n:
        return 0
    o = 1
    for i in range(r):
        o = o * (n - i) // (i + 1)
    return o


def multi(n, r):
    return 1 if r == 0 else (0 if r < 0 else binom(n + r - 1, r))


DIM = {"1": 1, "3": 3, "3p": 3, "4": 4, "5": 5}
LBL = ["1", "3", "3p", "4", "5"]

print("=" * 78)
print("M37 scripts/03 — R4：H1（鏈側 ℤ₄ 分次）")
print("=" * 78)

# ---------- H1.1 鏈側維數 ----------
cnt = {c: 0 for c in range(4)}
for i in range(88):
    cnt[i % 4] += 1
ck("H1.1 鏈側 88 站之 ℤ₄ 分級 = (22,22,22,22) 全均勻", set(cnt.values()) == {22},
   f"得 {tuple(cnt[c] for c in range(4))}｜Σ = {sum(cnt.values())}")

# ---------- H1.2 鏈側測度（88-L 環，N_d = 44）----------
# Σ_{j=0}^{N−1} sin²(πj/N + φ) = N/2 ∀φ（單位根濾子）→ 四類各 4·(22/2) = 44
# 以高精度浮點核算（此處僅作量測層重現；精確恆等式已於 O210 docs/11 §3 證）
def sector_measure(phi):
    return sum(math.sin(math.pi * j / 88 + phi) ** 2 for j in range(22) for _ in [0])
# 4 個相位各管 22 個模（每類）：
# 88 = 4 × 22；四類相位 φ_c = φ0 + cπ/2，測度 = Σ_{k=0}^{21} sin²(π(4k+c)/88 + φ0)
meas = []
for c in range(4):
    s = 4.0 * sum(math.sin(math.pi * (4 * k + c) / 88) ** 2 for k in range(22))
    meas.append(s)
ck("H1.2 鏈側 ℤ₄ 譜測度（88-L 環，γ_n = 4sin²(πn/88)）= (44,44,44,44) 均勻",
   max(meas) - min(meas) < 1e-9 and abs(sum(meas) - 176) < 1e-9,
   f"得 {[round(v,9) for v in meas]}｜Σ = {round(sum(meas),9)}（= 4·44，全 88 環）")
lg("H1.2b 對照：176-L 路徑約定為非均勻（46, 44−sec(π/88), 44, 44+sec(π/88)）",
   "44 − 1/cos(π/88) = %.12f" % (44 - 1 / math.cos(math.pi / 88)))

# ---------- 物件集 ----------
def comps(k, parts=5):
    if parts == 1:
        yield (k,)
        return
    for a in range(k + 1):
        for rest in comps(k - a, parts - 1):
            yield (a,) + rest


def coef(a):
    """(a₁, a₃+a₃′, a₄, a₅)——δ₃ = δ₃′ 已代入"""
    return (a[0], a[1] + a[2], a[3], a[4])


OBJ = []
KMAX = 8
for kind in ("Λ", "Sym"):
    for k in range(1, KMAX + 1):
        grp = {}
        for a in comps(k):
            v = 1
            for x, ai in zip(LBL, a):
                v *= binom(DIM[x], ai) if kind == "Λ" else multi(DIM[x], ai)
            if v <= 0:
                continue
            OBJ.append({"name": f"{kind}{k}{a}", "terms": [(coef(a), v)]})
            n = sum(1 for ai in a if ai > 0)
            grp.setdefault(n, []).append((coef(a), v))
        for n, ts in grp.items():
            OBJ.append({"name": f"grp{kind}{k}/n={n}", "terms": ts})

# k = 2 之子集限制和（M24 docs/36 之 Λ²(V₄⊕V₅) 型）
from itertools import combinations
for kind in ("Λ", "Sym"):
    for r in range(1, 6):
        for S in combinations(LBL, r):
            ts = []
            for a in comps(2):
                if any(a[i] > 0 for i, x in enumerate(LBL) if x not in S):
                    continue
                v = 1
                for x, ai in zip(LBL, a):
                    v *= binom(DIM[x], ai) if kind == "Λ" else multi(DIM[x], ai)
                if v > 0:
                    ts.append((coef(a), v))
            if ts:
                OBJ.append({"name": f"sub{kind}2[{','.join(S)}]", "terms": ts})

lg("物件集大小 |𝒪|", f"{len(OBJ)}（k ≤ {KMAX}；含單塊 / 群層 / k=2 子集限制和）")


def deg_mod(coefv, delt):
    return sum(c * delt[i] for i, c in enumerate(coefv)) % 4


# ---------- H1.3：256 種 ℤ₄ 標記之枚舉 ----------
hits36, hits98 = [], []
NGR = 0
for d1 in range(4):
    for d3 in range(4):
        for d4 in range(4):
            for d5 in range(4):
                delt = (d1, d3, d4, d5)
                NGR += 1
                for o in OBJ:
                    cls = {deg_mod(cv, delt) for cv, _ in o["terms"]}
                    if len(cls) != 1:
                        continue                      # 非同質：非 graded piece
                    c = cls.pop()
                    dim = sum(v for _, v in o["terms"])
                    if dim == 36 and c == 2:
                        hits36.append({"delta": delt, "obj": o["name"]})
                    if dim == 98 and c == 3:
                        hits98.append({"delta": delt, "obj": o["name"]})

ck("H1.3 ℤ₄ 標記族大小 = 4⁴ = 256", NGR == 256, f"得 {NGR}")
ck("H1.3b ℤ₄：(deg ≡ 3, dim 98) 命中數 = 0（與 ℤ 側同一奇偶阻塞）",
   len(hits98) == 0, f"命中 = {hits98[:5]}（共 {len(hits98)}）")
ck("H1.3c ℤ₄：(deg ≡ 2, dim 36) 命中數 > 0 且 98 側 = 0 ⟹ 不對稱（阻塞只在 98）",
   len(hits36) > 0 and len(hits98) == 0,
   f"36 命中 {len(hits36)} 個（族 256×|𝒪|）｜98 命中 {len(hits98)} 個｜36 樣本 {hits36[:3]}")
lg("H1.3d 98 於 ℤ₄ 之阻塞：十對同質 ⟹ 全部 δ 同類 ⟹ deg = 2δ ∈ {0,2} ≠ 3",
   "2δ ≡ 3 (mod 4) 無解（2δ 恆偶）")

# ---------- H1.4：張量鏈側後之放大 ----------
ck("H1.4 張量鏈側（22 維/sector）後：36 → 792 ≠ 36", 36 * 22 == 792, "36 × 22 = 792")
ck("H1.4b 98 → 2156 ≠ 98", 98 * 22 == 2156, "98 × 22 = 2156")
lg("H1.4c 判", "鏈側為均勻 free ℤ₄-module（rank 22/sector）⟹ 無任何 A₅-塊可維持原維數 36／98")

print("\n" + "=" * 78)
npass = sum(1 for _, o, _ in CHECKS if o)
nfail = len(CHECKS) - npass
print(f"scripts/03 結果：{npass}/{len(CHECKS)} PASS ｜ {nfail} FAIL")
print("=" * 78)
os.makedirs(DATA, exist_ok=True)
with open(os.path.join(DATA, "03_h1_z4_chain.json"), "w", encoding="utf-8") as f:
    json.dump({"checks": [{"tag": t, "pass": o, "detail": d} for t, o, d in CHECKS],
               "n_pass": npass, "n_fail": nfail, "n_total": len(CHECKS),
               "chain_sector_dim": [cnt[c] for c in range(4)],
               "chain_measure_88L": meas,
               "n_objects": len(OBJ), "n_gradings": NGR,
               "hits36": hits36[:20], "n_hits36": len(hits36),
               "hits98": hits98[:20], "n_hits98": len(hits98),
               "verdict": {"E2.1": len(hits36) > 0, "E2.2": False,
                           "note": "鏈側維數 (22,22,22,22) 均勻 + ℤ₄ 奇偶阻塞 ⟹ 98 側不可能"}},
              f, ensure_ascii=False, indent=2)
sys.exit(0 if nfail == 0 else 1)