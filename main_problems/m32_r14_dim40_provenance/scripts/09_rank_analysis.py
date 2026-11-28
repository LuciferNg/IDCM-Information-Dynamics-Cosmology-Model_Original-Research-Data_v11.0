#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""09 — 14 鏈全域排序相關（精確 Fraction 計算；Spearman ＝ 秩之 Pearson）

判準（跑前寫死）：
  G1 Spearman 計算與手算秩一致（自檢：完全單調序列 = ±1）
  G2 報告 ρ(δ, dim) 與 ρ(δ, C_pairs)，並報各 dim 段內 C 之單調性違例數
判讀：兩模型皆為「單調」claim ⟹ 任一違例即否；ρ 只作強弱描述，不作證明。
"""
import json
import os
import sys
from fractions import Fraction

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(HERE, "data")
PRED = json.load(open(os.path.join(OUT, "07A_structural_predictors.json"), encoding="utf-8"))["table"]
BLIND = json.load(open(os.path.join(OUT, "08_blind_test.json"), encoding="utf-8"))

KNOWN = {45: 20, 60: 18, 88: 28, 90: 22, 176: 44, 180: 42}
DELTA = dict(KNOWN)
for m, rec in BLIND["new"].items():
    DELTA[int(m)] = rec["distinct"]

print("=" * 78)
print("M32/09 — 14 鏈全域排序相關（Spearman，精確 Fraction）")
print("=" * 78)


def avg_ranks(vals):
    """平均秩（1-based，同值取平均），Fraction。"""
    order = sorted(range(len(vals)), key=lambda i: vals[i])
    ranks = [Fraction(0)] * len(vals)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and vals[order[j + 1]] == vals[order[i]]:
            j += 1
        r = Fraction(i + j + 2, 2)          # 平均秩 = (i+1 + j+1)/2
        for k in range(i, j + 1):
            ranks[order[k]] = r
        i = j + 1
    return ranks


def pearson(xs, ys):
    n = len(xs)
    mx = sum(xs) / n
    my = sum(ys) / n
    num = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    dx = sum((x - mx) ** 2 for x in xs)
    dy = sum((y - my) ** 2 for y in ys)
    if dx == 0 or dy == 0:
        return None
    import mpmath as mp
    mp.mp.dps = 40
    return mp.mpf(num.numerator) / mp.mpf(num.denominator) / mp.sqrt(
        (mp.mpf(dx.numerator) / mp.mpf(dx.denominator)) *
        (mp.mpf(dy.numerator) / mp.mpf(dy.denominator)))


def spearman(a, b):
    return pearson(avg_ranks(a), avg_ranks(b))


# 自檢
chk = spearman([1, 2, 3, 4], [10, 20, 30, 40])
print(f"  自檢 ρ(嚴格遞增, 嚴格遞增) = {chk}  ⟹ {'✅' if chk == 1 else '🔴'}")

chain = sorted(DELTA)
d = [DELTA[m] for m in chain]
dim = [PRED[str(m)]["dim"] for m in chain]
Cp = [PRED[str(m)]["C_pairs"] for m in chain]

rho_dim = spearman(d, dim)
rho_C = spearman(d, Cp)
rho_Cneg = spearman(d, [-c for c in Cp])
print("-" * 78)
print(f"  鏈數 = {len(chain)}：{chain}")
print(f"  ρ(δ, dim)      = {float(rho_dim):+.4f}")
print(f"  ρ(δ, C_pairs)  = {float(rho_C):+.4f}   （δ 隨 C↓ 而↑ ⟹ 期望負）")
print(f"  ρ(δ, −C_pairs) = {float(rho_Cneg):+.4f}")

print("-" * 78)
print("  dim 段內 C 之單調性檢查（模型 B 之局部形式：同 dim 下 C↓ ⟹ δ↑）")
seg_vio = 0
for dd in sorted(set(dim)):
    seg = [(PRED[str(m)]["C_pairs"], DELTA[m], m) for m in chain if PRED[str(m)]["dim"] == dd]
    if len(seg) < 2:
        continue
    seg.sort(reverse=True)                        # C 由大至小
    ok = all(seg[i][1] <= seg[i + 1][1] for i in range(len(seg) - 1))
    print(f"    dim {dd:<3}：" + "｜".join(f"m{m}(C{c}→δ{x})" for c, x, m in seg) +
          f"  ⟹ {'✅' if ok else '🔴 違例'}")
    seg_vio += 0 if ok else 1

print("-" * 78)
print("  全域違例（模型 A：dim↑ ⟹ δ 非降；模型 B：C↑ ⟹ δ 非增）")
vioA, vioB = [], []
for i, a in enumerate(chain):
    for b in chain[i + 1:]:
        if PRED[str(a)]["dim"] < PRED[str(b)]["dim"] and DELTA[a] > DELTA[b]:
            vioA.append((a, b, PRED[str(a)]["dim"], PRED[str(b)]["dim"], DELTA[a], DELTA[b]))
        if PRED[str(a)]["C_pairs"] > PRED[str(b)]["C_pairs"] and DELTA[a] > DELTA[b]:
            vioB.append((a, b, PRED[str(a)]["C_pairs"], PRED[str(b)]["C_pairs"], DELTA[a], DELTA[b]))
print(f"    模型 A 違例 {len(vioA)} 對｜模型 B 違例 {len(vioB)} 對")
for v in vioA[:6]:
    print(f"      A：m{v[0]}(dim{v[2]},δ{v[4]}) vs m{v[1]}(dim{v[3]},δ{v[5]})")
for v in vioB[:6]:
    print(f"      B：m{v[0]}(C{v[2]},δ{v[4]}) vs m{v[1]}(C{v[3]},δ{v[5]})")
print(f"    段內違例段數 = {seg_vio}")

res = {"chain": chain, "delta": {str(m): DELTA[m] for m in chain},
       "rho_dim": str(rho_dim), "rho_C": str(rho_C),
       "violations_A": len(vioA), "violations_B": len(vioB), "segment_violations": seg_vio}
with open(os.path.join(OUT, "09_rank_analysis.json"), "w", encoding="utf-8") as fh:
    json.dump(res, fh, ensure_ascii=False, indent=1)
print(f"  data/09_rank_analysis.json")
sys.exit(0)
