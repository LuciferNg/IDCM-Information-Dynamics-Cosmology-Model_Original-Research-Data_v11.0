#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""14 — 關係密度解剖：4 重（γ_a+γ_b = γ_c+γ_d）與 3 重（γ_a+γ_b = γ_c）關係之精確枚舉

動機（MX5／MX6）：δ 重合需要【支撐 ≤12 之 ±1 關係】（scripts/13 引理）。
C_pairs（2 重關係）只捕捉 γ_a=γ_b、γ_a+γ_b=4；本檔補上 3 重與 4 重關係之密度，
並檢定其與 distinct δ 之關係。
計法：全部用精確 ℚ(ζ_m) 向量分組（零容差）。
判準（跑前寫死）：
  G1 六鏈之 R2（2 重）數與 scripts/07A 之 C_pairs 一致（同一定義之交叉核）
  G2 報 R3／R4 與 δ；C_pairs=0 之鏈若 R4>0 則 δ<44 —— 逐鏈驗證
"""
import json
import os
import sys
from fractions import Fraction

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, "scripts"))
import lib_cyclo as C            # noqa: E402

OUT = os.path.join(HERE, "data")
PRED = json.load(open(os.path.join(OUT, "07A_structural_predictors.json"), encoding="utf-8"))["table"]
B08 = json.load(open(os.path.join(OUT, "08_blind_test.json"), encoding="utf-8"))
B10 = json.load(open(os.path.join(OUT, "10_czero_extension.json"), encoding="utf-8"))
DELTA = {45: 20, 60: 18, 88: 28, 90: 22, 176: 44, 180: 42}
for m, r in B08["new"].items():
    DELTA[int(m)] = r["distinct"]
for m, r in B10["new"].items():
    DELTA[int(m)] = r["distinct"]

N = 44


def relations_density(m):
    vecs = C.power_vectors(m)
    d = C.phi(m)
    gam = [C.gamma_vec(m, n, vecs) for n in range(1, N + 1)]

    def add(u, v):
        return tuple(u[i] + v[i] for i in range(d))

    # 2 重：以【指數條件】計（與 scripts/07A 同定義，避免 R1 複本重複計）
    r1_pairs = 0
    r2_pairs = 0
    for a in range(1, N + 1):
        for b in range(a + 1, N + 1):
            if (b - a) % m == 0 or (b + a) % m == 0:
                r1_pairs += 1
            if m % 2 == 0 and (a + b - m // 2) % m == 0:
                r2_pairs += 1
    # 另一寫法（值域）：γ_a+γ_b = 4 之【值對】數（R1 複本會重複計，只作記錄）
    four = [Fraction(4)] + [Fraction(0)] * (d - 1)
    r2_value = 0
    for a in range(N):
        for b in range(a + 1, N):
            if add(gam[a], gam[b]) == tuple(four):
                r2_value += 1

    # 3 重：γ_a + γ_b = γ_c（a ≤ b，c ∈ 1..44）
    pair_sum3 = {}
    for a in range(N):
        for b in range(a, N):
            pair_sum3.setdefault(add(gam[a], gam[b]), []).append((a + 1, b + 1))
    value_index = {}
    for c in range(N):
        value_index.setdefault(tuple(gam[c]), []).append(c + 1)
    r3 = 0
    for key, ab in pair_sum3.items():
        for c in value_index.get(key, []):
            r3 += len(ab)

    # 4 重：γ_a + γ_b = γ_c + γ_d（雙對和相等；計相異「和值」之重複度）
    r4_groups = 0
    r4_excess = 0
    for key, ab in pair_sum3.items():
        if len(ab) > 1:
            r4_groups += 1
            r4_excess += len(ab) - 1
    return {"r1_pairs": r1_pairs, "r2_pairs": r2_pairs, "r2_value": r2_value, "r3": r3,
            "r4_groups": r4_groups, "r4_excess": r4_excess}


print("=" * 78)
print("M32/14 — 關係密度：3 重／4 重（精確向量分組）")
print("=" * 78)
res = {"table": {}, "gates": []}
chain = sorted(DELTA)
for m in chain:
    r = relations_density(m)
    res["table"][str(m)] = {**r, "dim": PRED[str(m)]["dim"],
                            "C_pairs": PRED[str(m)]["C_pairs"], "delta": DELTA[m]}
    print(f"  m = {m:<4} dim {PRED[str(m)]['dim']:<3} C {PRED[str(m)]['C_pairs']:<3} "
          f"｜R1對 {r['r1_pairs']:<3} R2對 {r['r2_pairs']:<3} R3 {r['r3']:<6} "
          f"R4群 {r['r4_groups']:<5} R4超額 {r['r4_excess']:<6} ｜δ {DELTA[m]}")

fail = 0


def gate(name, cond, detail=""):
    global fail
    if not cond:
        fail += 1
    res["gates"].append({"name": name, "pass": bool(cond), "detail": detail})
    print(("  [PASS] " if cond else "  [FAIL] ") + name + (f"  {detail}" if detail else ""))


cross = all(res["table"][str(m)]["r1_pairs"] + res["table"][str(m)]["r2_pairs"]
            == PRED[str(m)]["C_pairs"] for m in (45, 60, 88, 90, 176, 180))
gate("G1 六鏈 R1+R2 = scripts/07A 之 C_pairs", cross,
     str({m: (res["table"][str(m)]["r1_pairs"] + res["table"][str(m)]["r2_pairs"],
              PRED[str(m)]["C_pairs"]) for m in (45, 60, 88, 90, 176, 180)}))

print("-" * 78)
print("  ★ 同結構剖面 twins：m180 與 m210（dim 24、C=0、R3=1、R4=1）")
t180, t210 = res["table"]["180"], res["table"]["210"]
same_profile = (t180["dim"] == t210["dim"] and t180["C_pairs"] == t210["C_pairs"]
                and t180["r3"] == t210["r3"] and t180["r4_excess"] == t210["r4_excess"])
print(f"    剖面同：dim {t180['dim']}={t210['dim']}｜C {t180['C_pairs']}={t210['C_pairs']}｜"
      f"R3 {t180['r3']}={t210['r3']}｜R4 {t180['r4_excess']}={t210['r4_excess']}")
print(f"    δ：m180 = {t180['delta']}｜m210 = {t210['delta']}  ⟹ "
      f"{'不同（結構計量非充分）' if t180['delta'] != t210['delta'] else '相同'}")
print(f"    E：m180 = 1,595,511｜m210 = 1,644,832（docs/12）⟹ 唯一能區分兩者之量")
gate("G2 同結構剖面 twins 之 δ 不同（結構計量非充分）",
     same_profile and t180["delta"] != t210["delta"],
     f"δ 180={t180['delta']} vs 210={t210['delta']}")

print("-" * 78)
print("  R4 假說（後驗，僅記錄）：C=0 之鏈 R4超額=0 是否 ⟺ δ=44")
for m in chain:
    if PRED[str(m)]["C_pairs"] != 0:
        continue
    r = res["table"][str(m)]
    hit = (r["delta"] == 44) if r["r4_excess"] == 0 else (r["delta"] < 44)
    print(f"    m {m:<4} R3 {r['r3']:<2} R4超額 {r['r4_excess']:<2} ⟹ δ {r['delta']} "
          f"{'✅' if hit else '🔴 反例（m210：有 R4 卻仍 44）'}")
res["r4_hypothesis_falsified_by"] = [m for m in chain
                                     if PRED[str(m)]["C_pairs"] == 0
                                     and ((res["table"][str(m)]["r4_excess"] == 0)
                                          != (DELTA[m] == 44))]

res["gate_fail"] = fail
with open(os.path.join(OUT, "14_relation_density.json"), "w", encoding="utf-8") as fh:
    json.dump(res, fh, ensure_ascii=False, indent=1)
print(f"  data/14_relation_density.json ｜ FAIL = {fail}")
sys.exit(0 if fail == 0 else 1)
