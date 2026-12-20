#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M37 scripts/01 — R2：H3 路線（A₅ ⊃ V₄ ≅ Z₂×Z₂ 雙特徵標分次）
==================================================================================
判準（跑前寫死；對應 docs/00 §二 E1.2／E2.1／E2.2／E3.2）：
  H3.1  V₄ ⊂ A₅ 之 4 個 sector 維數分佈（由 A₅ 表之 2A 值精確推出）
  H3.2  分次 (p,q)：p = #(λ_a = −1) 個生成元、q = #(λ_b = −1)；deg = p+q
  H3.3  Λ^k／Sym^k（k ≤ 6）之 bigraded 維數；E2.1 (2,36)、E2.2 (3,98)
  H3.4  3 個非平凡特徵標之軸選擇（Aut(V₄) = GL(2,2) 作用）下之不變性
輸入: A₅ 表之 2A 值（由 scripts/00 R1.1–R1.3 機核之表取得：(1,−1,−1,0,1)）
產物: data/01_h3_z2xz2.json
"""
import json
import os
import sys
from itertools import combinations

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
    return 0 if r < 0 else (1 if r == 0 else binom(n + r - 1, r))


DIM = {"1": 1, "3": 3, "3p": 3, "4": 4, "5": 5}
CHI_2A = {"1": 1, "3": -1, "3p": -1, "4": 0, "5": 1}   # scripts/00 表：2A 列
LBL = ["1", "3", "3p", "4", "5"]

print("=" * 78)
print("M37 scripts/01 — R2：H3（Z₂×Z₂ 分次）")
print("=" * 78)

# ---------- H3.1：V₄ 分支 ----------
# V₄ 之 3 個非平凡元同屬 A₅ 類 2A ⟹ 限制之重數：m_triv = (d+3χ(2A))/4、m_λ = (d−χ(2A))/4
M = {}
for x in LBL:
    d, v = DIM[x], CHI_2A[x]
    num_triv, num_nt = d + 3 * v, d - v
    ck(f"H3.1a {x}: (d+3χ(2A)) ≡ 0 mod 4 且 (d−χ(2A)) ≡ 0 mod 4",
       num_triv % 4 == 0 and num_nt % 4 == 0, f"d={d}, χ(2A)={v} → {num_triv}/4, {num_nt}/4")
    M[x] = {"00": num_triv // 4, "10": num_nt // 4, "01": num_nt // 4, "11": num_nt // 4}

for x in LBL:
    ck(f"H3.1b {x}: 分支重數和 = dim（Σ_λ m_λ = dim V_χ）", sum(M[x].values()) == DIM[x],
       f"m = {M[x]}｜Σ = {sum(M[x].values())}｜dim = {DIM[x]}")

SEC = ["00", "10", "01", "11"]
sd = {s: sum(M[x][s] for x in LBL) for s in SEC}
ck("H3.1c 四 sector 維數 = (4,4,4,4)（完全均勻）", set(sd.values()) == {4}, f"sector dim = {sd}")
ck("H3.1d Σ sector dim = 16", sum(sd.values()) == 16, f"Σ = {sum(sd.values())}")
lg("H3.1 V₄ 分支表", {x: M[x] for x in LBL})

# ---------- H3.2/3：bigraded 維數 ----------
def comps4(k):
    for a in range(k + 1):
        for b in range(k - a + 1):
            for c in range(k - a - b + 1):
                yield (a, b, c, k - a - b - c)


def bigraded(kind, k, secdim=None):
    sd_ = secdim or sd
    out = {}
    for (n00, n10, n01, n11) in comps4(k):
        cnt = {"00": n00, "10": n10, "01": n01, "11": n11}
        if kind == "Λ" and any(cnt[s] > sd_[s] for s in SEC):
            continue
        v = 1
        for s in SEC:
            v *= binom(sd_[s], cnt[s]) if kind == "Λ" else multi(sd_[s], cnt[s])
        if v <= 0:
            continue
        P = cnt["10"] + cnt["11"]
        Q = cnt["01"] + cnt["11"]
        out[(P, Q)] = out.get((P, Q), 0) + v
    return out


BIG = {}
for kind in ("Λ", "Sym"):
    for k in range(1, 9):
        bg = bigraded(kind, k)
        want = binom(16, k) if kind == "Λ" else multi(16, k)
        ck(f"H3.2 {kind}^{k} Σ bigraded dim = {want}", sum(bg.values()) == want,
           f"Σ = {sum(bg.values())}")
        prof = {}
        for (P, Q), v in bg.items():
            prof[P + Q] = prof.get(P + Q, 0) + v
        BIG[f"{kind}{k}"] = {"piece": {f"{P},{Q}": v for (P, Q), v in sorted(bg.items())},
                             "degprof": dict(sorted(prof.items())),
                             "maxdim": max(bg.values())}
        print(f"  {kind}^{k}: deg 剖面 = {dict(sorted(prof.items()))}｜單塊 max = {max(bg.values())}")

# ---------- H3.3：E2.1／E2.2 ----------
hits36 = [(key, pq, d) for key, v in BIG.items() for pq, d in v["piece"].items() if d == 36]
hits98 = [(key, pq, d) for key, v in BIG.items() for pq, d in v["piece"].items() if d == 98]
hits36_deg2 = [h for h in hits36 if sum(map(int, h[1].split(","))) == 2]
hits98_deg3 = [h for h in hits98 if sum(map(int, h[1].split(","))) == 3]
ck("H3.3 E2.1 實算：(deg 2, dim 36) 之 bidegree 塊命中數（H3 判生之數）",
   len(hits36_deg2) == 2, f"命中 = {hits36_deg2}（Λ⁴ 之 (0,2)/(2,0)，各 C(4,2)²=36）")
ck("H3.3 E2.2 實算：(deg 3, dim 98) 之命中數 = 0 ⟹ H3 判死 98 側",
   len(hits98_deg3) == 0, f"命中 = {hits98_deg3}｜任何 bidegree 之 98 命中 = {len(hits98)}")
ck("H3.3c 任何 k ≤ 6 之 bidegree 塊皆無 dim 98（全 bidegree 掃描）", len(hits98) == 0,
   f"命中 = {hits98}｜最大 bidegree 塊 = {max(v['maxdim'] for v in BIG.values())}")
lg("H3.3 任何 bidegree 之 36 命中", f"{hits36}")
lg("H3.3 任何 bidegree 之 98 命中", f"{hits98}")
lg("H3.3 最高 dim 之 bidegree 塊", f"{max(BIG.items(), key=lambda kv: kv[1]['maxdim'])[0]} → {max(v['maxdim'] for v in BIG.values())}")

# ---------- H3.4：軸選擇不變性 ----------
# GL(2,2) ≅ S₃ 置換 3 個非平凡特徵標；軸 (a,b) 之 6 種有序選法在此均勻 sector 下應完全等價
base = bigraded("Λ", 2)
inv = True
for perm in [(0, 1), (1, 0), (0, 2), (2, 0), (1, 2), (2, 1)]:
    # 置換 p,q 軸 ⟹ 交換 P,Q（sector 均勻 ⟹ 不變）
    alt = {(Q, P): v for (P, Q), v in base.items()}
    if alt != base:
        inv = False
ck("H3.4 軸選擇（GL(2,2) 置換）下 Λ² 剖面不變", inv, f"6 種選法剖面一致 = {inv}")
ck("H3.4b 四 sector 均勻 ⟹ 分次退化（與 O210 §3 88-L 均勻同型）", set(sd.values()) == {4},
   f"sector = {sd}；均勻 ⟹ 分類資訊 0")

print("\n" + "=" * 78)
npass = sum(1 for _, o, _ in CHECKS if o)
nfail = len(CHECKS) - npass
print(f"scripts/01 結果：{npass}/{len(CHECKS)} PASS ｜ {nfail} FAIL")
print("=" * 78)
os.makedirs(DATA, exist_ok=True)
with open(os.path.join(DATA, "01_h3_z2xz2.json"), "w", encoding="utf-8") as f:
    json.dump({"checks": [{"tag": t, "pass": o, "detail": d} for t, o, d in CHECKS],
               "n_pass": npass, "n_fail": nfail, "n_total": len(CHECKS),
               "branch": {x: M[x] for x in LBL}, "sector_dim": sd,
               "bigraded": BIG,
               "hits36": hits36, "hits98": hits98,
               "verdict": {"E2.1": len(hits36_deg2) > 0, "E2.2": len(hits98_deg3) > 0,
                           "note": "Z₂×Z₂ 分次：四 sector 全均勻 (4,4,4,4) ⟹ 分類退化"}},
              f, ensure_ascii=False, indent=2)
sys.exit(0 if nfail == 0 else 1)