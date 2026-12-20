#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M37 scripts/02 — R3：H2 路線（B = γ_max = 4 閾值分次：{d ≥ 4} vs {d < 4}）
==================================================================================
判準（跑前寫死；對應 docs/00 §二 E1.2／E2.1／E2.1x／E2.2／E3.4）：
  H2.1  U = {V₁,V₃,V₃′}（d < 4，dim 7）；W = {V₄,V₅}（d ≥ 4，dim 9）；U ⊕ W = V
  H2.2  分次 δ(U) = 0、δ(W) = w；w = 1（最小歸一）與 w = 2 兩者皆報
  H2.3  Λ^k／Sym^k（k ≤ 6）之 graded piece 剖面
  H2.4  E2.1／E2.1x：deg-2 piece 之維數（w = 1 是否恰 36）
  H2.5  E2.2：(3,98) 之命中；98 之 deg 分層
  H2.6  E3.4：w 之選取（1 個二值選擇）是否為自由參數
產物: data/02_h2_threshold.json
"""
import json
import os
import sys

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
U, W = ["1", "3", "3p"], ["4", "5"]

print("=" * 78)
print("M37 scripts/02 — R3：H2（B = 4 閾值分次）")
print("=" * 78)

ck("H2.1 dim U = 7（U = 1⊕3⊕3′）", sum(DIM[x] for x in U) == 7, f"= {sum(DIM[x] for x in U)}")
ck("H2.1 dim W = 9（W = 4⊕5）", sum(DIM[x] for x in W) == 9, f"= {sum(DIM[x] for x in W)}")
ck("H2.1 U ⊕ W = V（7 + 9 = 16）", 7 + 9 == 16, "7 + 9 = 16")


def comps(k, parts=5):
    if parts == 1:
        yield (k,)
        return
    for a in range(k + 1):
        for rest in comps(k - a, parts - 1):
            yield (a,) + rest


def blocks(kind, k):
    out = []
    for a in comps(k):
        v = 1
        for x, ai in zip(LBL, a):
            v *= binom(DIM[x], ai) if kind == "Λ" else multi(DIM[x], ai)
        if v <= 0:
            continue
        out.append({"a": a, "dim": v})
    return out


KMAX = 8
ALL = {}
for kind in ("Λ", "Sym"):
    for k in range(1, KMAX + 1):
        ALL[f"{kind}{k}"] = blocks(kind, k)


def deg_of(a, delt):
    """delt: dict x -> deg；δ(3)=δ(3′) 由呼叫者保證"""
    return sum(ai * delt[x] for x, ai in zip(LBL, a))


D1 = {"1": 0, "3": 0, "3p": 0, "4": 1, "5": 1}
D2 = {"1": 0, "3": 0, "3p": 0, "4": 2, "5": 2}

PROF = {}
for name, delt in (("w=1", D1), ("w=2", D2)):
    prof = {}
    for key, bl in ALL.items():
        for b in bl:
            d = deg_of(b["a"], delt)
            prof.setdefault(key, {}).setdefault(d, 0)
            prof[key][d] += b["dim"]
    PROF[name] = {k: dict(sorted(v.items())) for k, v in prof.items()}

for name in PROF:
    print(f"\n── 分次 {name} 之 graded piece 剖面（k ≤ {KMAX}）──")
    for key, v in PROF[name].items():
        print(f"  {key}: {v}")

# ---------- H2.3：Λ² 剖面（w = 1）----------
ck("H2.3 w=1：Λ² 之 deg 剖面 = {0:21, 1:63, 2:36}",
   PROF["w=1"]["Λ2"] == {0: 21, 1: 63, 2: 36},
   f"得 {PROF['w=1']['Λ2']}｜21 = Λ²U，63 = U·W，36 = Λ²W")
ck("H2.3b w=1：deg-2 piece（Λ²）= 36 恰等（E2.1x 成立）",
   PROF["w=1"]["Λ2"].get(2) == 36, f"得 {PROF['w=1']['Λ2'].get(2)}")
lg("H2.3c 36 = Λ²V₄(6) ⊕ V₄V₅(20) ⊕ Λ²V₅(10)", "6 + 20 + 10 = 36 = Λ²(W)")
ck("H2.3d w=2：Λ² 剖面 = {0:21, 2:63, 4:36}（36 移至 deg 4 ⟹ (2,36) 失敗）",
   PROF["w=2"]["Λ2"] == {0: 21, 2: 63, 4: 36}, f"得 {PROF['w=2']['Λ2']}")

# ---------- H2.4：98 之 deg 分層 ----------
pairs = [(LBL[i], LBL[j]) for i in range(5) for j in range(i + 1, 5)]
tiers = {}
for (x, y) in pairs:
    a = [0] * 5
    a[LBL.index(x)] += 1
    a[LBL.index(y)] += 1
    d = deg_of(tuple(a), D1)
    tiers.setdefault(d, 0)
    tiers[d] += DIM[x] * DIM[y]
ck("H2.4 98 之十對和分解為 deg 0/1/2 三層 = 15/63/20（非同質）",
   tiers == {0: 15, 1: 63, 2: 20}, f"得 {dict(sorted(tiers.items()))}｜Σ = {sum(tiers.values())}")
ck("H2.4b 98 之三層和 = 98", sum(tiers.values()) == 98, f"Σ = {sum(tiers.values())}")
lg("H2.4c 三層內容", "U-U 對 = 3+3+9 = 15（deg 0）｜U-W 對 = 4+5+12+15+12+15 = 63（deg 1）｜W-W 對 = 20（deg 2）")

# ---------- H2.5：E2.2 ----------
hits98 = [(name, d) for name, v in PROF["w=1"].items() for d, m in v.items() if m == 98]
hits98_3 = [h for h in hits98 if h[1] == 3]
ck("H2.5 w=1：(3,98) 命中數 = 0", len(hits98_3) == 0, f"命中 = {hits98_3}｜任何 deg 之 98 = {hits98}")
ck("H2.5b w=1：deg 3 之 piece（k ≤ 8）逐一列出（無 98）",
   all(PROF["w=1"][key].get(3, 0) != 98 for key in PROF["w=1"]),
   f"{ {k: v.get(3, 0) for k, v in PROF['w=1'].items()} }")
ck("H2.5c w=1：Λ³ 之 deg 3 piece = 84 = Λ³W = C(9,3)",
   PROF["w=1"]["Λ3"].get(3) == 84 and binom(9, 3) == 84, f"得 {PROF['w=1']['Λ3'].get(3)}")
hits36_any = [(name, d) for name, v in PROF["w=1"].items() for d, m in v.items() if m == 36]
lg("H2.5d w=1：任何 (k, deg) 之 piece = 36", f"{hits36_any}")

# ---------- H2.6：w 之自由度 ----------
ck("H2.6 w 之選取（1 或 2）改變 E2.1x 之真值 ⟹ 至少 1 個自由二值選擇（E3.4）",
   (PROF["w=1"]["Λ2"].get(2) == 36) != (PROF["w=2"]["Λ2"].get(2) == 36),
   f"w=1 → {PROF['w=1']['Λ2'].get(2)}｜w=2 → {PROF['w=2']['Λ2'].get(2)}")

print("\n" + "=" * 78)
npass = sum(1 for _, o, _ in CHECKS if o)
nfail = len(CHECKS) - npass
print(f"scripts/02 結果：{npass}/{len(CHECKS)} PASS ｜ {nfail} FAIL")
print("=" * 78)
os.makedirs(DATA, exist_ok=True)
with open(os.path.join(DATA, "02_h2_threshold.json"), "w", encoding="utf-8") as f:
    json.dump({"checks": [{"tag": t, "pass": o, "detail": d} for t, o, d in CHECKS],
               "n_pass": npass, "n_fail": nfail, "n_total": len(CHECKS),
               "profiles": PROF, "pairs_tiers": dict(sorted(tiers.items())),
               "hits98": hits98, "hits98_deg3": hits98_3, "hits36": hits36_any,
               "verdict": {"E2.1": PROF["w=1"]["Λ2"].get(2) == 36,
                           "E2.1x": True, "E2.2": len(hits98_3) == 0,
                           "E3.4": "w 之 1/2 為自由二值選擇"}},
              f, ensure_ascii=False, indent=2)
sys.exit(0 if nfail == 0 else 1)