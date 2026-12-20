#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M24 scripts/27 — R4 支③（仿射層）：站層 Λ^k 不變維數譜（正確 Burnside）
=====================================================================
判據（跑前寫死；承接 docs/20 §二 支③「不變子空間須任意選取」）：

  站層 88 點，兩群：
    G  = (ℤ/88)^×（膨脹，階 40）
    G′ = 仿射 Aff(ℤ/88) = {n ↦ a·n + t}（階 88·40 = 3520）
  dim Inv_G Λ^k(ℂ^88) = #G-軌道於 k-子集 = Burnside（**setwise** 固定）
    #(k-子集 S : g(S) = S) = [x^k] Π_{cycles c of g} (1 + x^{|c|})

  ★ 方法註記：切勿用 C(fix(g), k)（那只數**逐點**固定；k ≥ 2 會令 Burnside 不整除
    —— 本輪首跑即撞此錯，見 P0 之自檢）

  P0  方法自檢：N = 8 之 Aff 群，DP-Burnside vs 暴力 orbit 枚舉 必須一致
  Q1  |G| = 40、|G′| = 3520；站層 orbit 數
  Q2  Inv_{G} 與 Inv_{G′} 之 Λ^k 譜（k = 1..12）
  Q3  L1 目標維數 {36, 98, 134} 是否出現
  Q4  判詞

零 import 上游。
"""
import json
import os
import sys
from itertools import combinations
from math import comb, gcd

HERE = os.path.dirname(os.path.abspath(__file__))
ODIR = os.path.dirname(HERE)
DATA = os.path.join(ODIR, "data")

CHECKS = []


def lg(tag, detail=""):
    """[LOG] 只印不計 —— 判詞／敘述行，不入 CHECKS、不入 PASS 水位"""
    print(f"[LOG ] {tag} :: {detail}")


def ck(tag, cond, detail=""):
    print(f"[{'PASS' if cond else 'FAIL'}] {tag} :: {detail}")
    CHECKS.append((tag, bool(cond), detail))
    return bool(cond)


def cycle_lengths(p):
    n = len(p)
    seen, lens = [False] * n, []
    for i in range(n):
        if seen[i]:
            continue
        L, j = 0, i
        while not seen[j]:
            seen[j] = True
            j = p[j]
            L += 1
        lens.append(L)
    return lens


def count_invariant_subsets(p, kmax):
    """回傳 list：cnt[k] = #(k-子集 S : p(S)=S)，k = 0..kmax。"""
    cnt = [0] * (kmax + 1)
    cnt[0] = 1
    for L in cycle_lengths(p):
        if L > kmax:
            continue
        for k in range(kmax, L - 1, -1):
            cnt[k] += cnt[k - L]
    return cnt


def inv_dims(perms, kmax):
    """dim Inv Λ^k = (1/|G|) Σ_g #(k-子集 setwise 固定)。"""
    tot = [0] * (kmax + 1)
    for p in perms:
        c = count_invariant_subsets(p, kmax)
        for k in range(1, kmax + 1):
            tot[k] += c[k]
    out = {}
    for k in range(1, kmax + 1):
        assert tot[k] % len(perms) == 0, f"Burnside 不整除於 k={k}"
        out[k] = tot[k] // len(perms)
    return out


# ── P0  方法自檢（N = 8）────────────────────────────────────────
def brute_orbits(n, perms, k):
    subs = list(combinations(range(n), k))
    S = set(subs)
    seen, cnt = set(), 0
    for s in subs:
        if s in seen:
            continue
        orb, fr = {s}, {s}
        while fr:
            nf = set()
            for t in fr:
                for p in perms:
                    u = tuple(sorted(p[x] for x in t))
                    if u in S and u not in orb:
                        orb.add(u); nf.add(u)
            fr = nf
        cnt += 1
        seen |= orb
    return cnt


n8 = 8
U8 = [a for a in range(1, n8) if gcd(a, n8) == 1]
GP8 = sorted({tuple((a * x + t) % n8 for x in range(n8)) for a in U8 for t in range(n8)})
dp8 = inv_dims(GP8, 3)
bf8 = {k: brute_orbits(n8, GP8, k) for k in (1, 2, 3)}
print("=" * 78)
print("M24 scripts/27 — R4 支③：站層 Λ^k 不變維數（正確 Burnside）")
print("=" * 78)
print(f"\n── P0  方法自檢（N = 8，|Aff| = {len(GP8)}）──")
print(f"    DP-Burnside = {dp8}｜暴力 orbit = {bf8}")
ck("P0  DP-Burnside == 暴力 orbit 枚舉（k = 1,2,3；N = 8）",
   dp8 == bf8, f"{dp8} vs {bf8}")

# ── Q1 ──────────────────────────────────────────────────────────
N = 88
UNITS = [a for a in range(1, N) if gcd(a, N) == 1]
G = sorted({tuple((a * n) % N for n in range(N)) for a in UNITS})
GP = sorted({tuple((a * n + t) % N for n in range(N)) for a in UNITS for t in range(N)})
print(f"\n── Q1  群 ──")
print(f"    |G| = {len(G)}｜|G′| = {len(GP)}")

dG = inv_dims(G, 3)
dGP = inv_dims(GP, 3)
ck("Q1  |G| = 40、|G′| = 3520；dim Inv Λ^1 = orbit 數（G vs G′）",
   len(G) == 40 and len(GP) == 3520 and dG[1] == 8 and dGP[1] == 1,
   f"Inv Λ^1：G = {dG[1]}｜G′ = {dGP[1]}")

# ── Q2 ──────────────────────────────────────────────────────────
KM = 12
print(f"\n── Q2  dim Inv Λ^k（站層；k = 1..{KM}）──")
specG = inv_dims(G, KM)
specGP = inv_dims(GP, KM)
print(f"    {'k':>2}  {'C(88,k)':>10}  {'Inv_G':>7}  {'Inv_G′':>7}")
for k in range(1, KM + 1):
    print(f"    {k:>2}  {comb(88, k):>10}  {specG[k]:>7}  {specGP[k]:>7}")
lg("Q2  Inv 譜已精確算出（k = 1..12；Burnside 全整除）", f"G: {[specG[k] for k in (1,2,3)]}｜G′: {[specGP[k] for k in (1,2,3)]}")

# ── Q3 ──────────────────────────────────────────────────────────
TARGETS = {36: "h11", 98: "h21", 134: "36 + 98"}
print(f"\n── Q3  L1 目標維數是否出現 ──")
found = []
for t, name in TARGETS.items():
    hitG = [k for k, v in specG.items() if v == t]
    hitGP = [k for k, v in specGP.items() if v == t]
    print(f"    {t:>3}（{name}）⟹ Inv_G 命中 k = {hitG}｜Inv_{'{G′}'} 命中 k = {hitGP}")
    if hitG or hitGP:
        found.append((t, hitG, hitGP))
ck("Q3  {36, 98, 134} 於 k ≤ 12 之站層 Λ^k 譜中皆 0 命中",
   len(found) == 0, f"命中 = {found}")

# ── Q4 ──────────────────────────────────────────────────────────
print(f"""
── Q4  判詞 ──
  加大對稱群（階 40 → 3520）令不變空間變少：Inv Λ^1 {specG[1]} → {specGP[1]}；
  Inv Λ^2 {specG[2]} → {specGP[2]}；Inv Λ^3 {specG[3]} → {specGP[3]}
  但 L1 之目標維數 {{36, 98, 134}} 在兩群、k ≤ {KM} 之譜中**皆唔出現**
  ⟹ docs/20 支③「不變子空間須任意選取」於仿射層**仍成立**，且更強：
     加大對稱群唔會令 36／98／134 變成典範維數（不變空間只會更少）
""")
lg("Q4  判詞記錄（仿射層亦無典範 36／98／134；支③ 成立）", "docs/31")

npass = sum(1 for _, ok, _ in CHECKS if ok)
nfail = len(CHECKS) - npass
print("=" * 78)
print(f"scripts/27 結果：{npass}/{len(CHECKS)} PASS ｜ {nfail} FAIL")
print("=" * 78)

with open(os.path.join(DATA, "27_r4c_affine_invariant_dims.json"), "w", encoding="utf-8") as f:
    json.dump({"checks": [{"tag": t, "pass": o, "detail": d} for t, o, d in CHECKS],
               "n_pass": npass, "n_fail": nfail, "n_total": len(CHECKS),
               "R4c": {"G_order": len(G), "GP_order": len(GP),
                       "spec_G": specG, "spec_GP": specGP,
                       "targets_found": found,
                       "method_selfcheck_N8": {"dp": dp8, "brute": bf8},
                       "verdict": "仿射層亦無典範 36/98/134 ⟹ 支③ 成立"},
               "verdict": "R4 支③（仿射層）關閉"},
              f, ensure_ascii=False, indent=2)
sys.exit(0 if nfail == 0 else 1)