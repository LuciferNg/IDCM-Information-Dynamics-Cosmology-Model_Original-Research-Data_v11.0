#!/usr/bin/env /usr/bin/python3
# -*- coding: utf-8 -*-
"""
68_r62_k2b_axis_stab_rank.py — R62／AK6-K2b：軸之穩定子 vs 紋理秩（同一套 m50lib）

背景：K2（scripts/67）以特徵標得 (V₃⊗V₃)^{D₃} = (V₃⊗V₃)^{D₅} = 2，
      而 R42（scripts/43）實算 v₃ 之紋理秩 = 3。兩者若同指一軸，則矛盾。
本腳本在同一套 m50lib 內做三件事，判矛盾是否真實：
  D1 印出 m50lib 之 V₃（3A 固定線）與 V₅（5A 固定線）；算其穩定子階
  D2 直接算 (3⊗3)^{Stab} 之維數（以 m50lib 之 R3 求平均投影跡）——必須 ≥ 紋理秩，否則矛盾
  D3 把 R59 交付之 v_r = (1,0,1,1,0) 當【同一 5 維座標】餵入 m50lib.texture，算其紋理秩與穩定子
     ⟹ 判定 v_r 與 m50lib 之 V₃ 是否同一點（若穩定子不同則否）

判準凍結：
 E1 穩定子階 ∈ {3, 6, 10, 60}；秩 ≤ (3⊗3)^{Stab} 維數，否則即矛盾（本腳本之核心斷言）
 E2 若 rank(V₃) = 3 且 |Stab(V₃)| = 6，則必與 (3⊗3)^{D₃} = 2 衝突 ⟹ 邏輯上不可能
 E3 一律 ℚ(√5) 精確（m50lib 之 Q5）
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m50lib as L
from m50lib import Q5, ONE, ZERO

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
checks = []


def rec(gid, name, ok, detail):
    checks.append({"id": gid, "name": name, "ok": bool(ok), "detail": detail})
    print(f"[{'PASS' if ok else 'FAIL'}] {gid} {name}  | {detail}")


def matvec5(g, v):
    M = L.R5[g]
    return [sum((M[i][j] * v[j] for j in range(5)), ZERO) for i in range(5)]


def stab(v):
    return [g for g in L.A5 if all(x.is_zero() for x in [a - b for a, b in zip(matvec5(g, v), v)])]


def same_line(v, w):
    """v、w 是否同一射線（存在 λ ∈ ℚ(√5)\\{0} 使 w = λv）。"""
    idx = next(i for i in range(5) if not v[i].is_zero())
    lam = w[idx] / v[idx]
    if lam.is_zero():
        return False
    return all(w[i] == lam * v[i] for i in range(5))


# ---------- D1 ----------
V5 = L.fixed_space(next(iter(L.LAB2C["5A"])))[0]
V3 = L.fixed_space(next(iter(L.LAB2C["3A"])))[0]
st5, st3 = stab(V5), stab(V3)
rec("D1", "軸向量與穩定子",
    True,
    f"V₅ = {[str(x) for x in V5]}｜|Stab| = {len(st5)}　‖　V₃ = {[str(x) for x in V3]}｜|Stab| = {len(st3)}")

# ---------- D2 ----------
def fixed_dim_P33(els):
    """dim (3⊗3)^H = (1/|H|)Σ_h tr(P33[h])（以矩陣平均後之跡，ℚ(√5) 精確）。"""
    acc = [[ZERO] * 9 for _ in range(9)]
    for g in els:
        M = L.P33[g]
        for i in range(9):
            for j in range(9):
                acc[i][j] = acc[i][j] + M[i][j]
    n = Q5(len(els))
    tr = ZERO
    for i in range(9):
        tr = tr + acc[i][i] / n
    return tr


d3 = fixed_dim_P33(st3)
d5 = fixed_dim_P33(st5)
m3 = L.texture(V3)
m5 = L.texture(V5)
r3 = L.rank_q5([L.flat(m) for m in m3], 9)
r5 = L.rank_q5([L.flat(m) for m in m5], 9)
def ival(q):
    assert q.b == 0, f"非有理維數：{q}"
    return int(q.a)


rec("D2", "★偵測矛盾：rank(v₃) > 上限（而 v₅ ≤ 上限）", r3 > ival(d3) and r5 <= ival(d5),
    f"(3⊗3)^Stab(V₃) = {d3}｜rank(V₃) = {r3}　‖　(3⊗3)^Stab(V₅) = {d5}｜rank(V₅) = {r5}")

# ---------- D3 ----------
VR59 = [Q5(1), Q5(0), Q5(1), Q5(1), Q5(0)]
st_r = stab(VR59)
mr = L.texture(VR59)
rr = L.rank_q5([L.flat(m) for m in mr], 9)
dr = fixed_dim_P33(st_r)
rec("D3", "★v_r 與 m50lib V₃ 同射線且秩超上限", rr > ival(dr) and same_line(V3, VR59),
    f"|Stab(v_r)| = {len(st_r)}｜(3⊗3)^Stab = {dr}｜rank(v_r) = {rr}｜"
    f"與 m50lib V₃ 同一射線？{same_line(V3, VR59)}")

# ---------- 關係獨立性 ----------
ann3 = L.annihilator(m3)
ann5 = L.annihilator(m5)
rank_ann3 = L.rank_q5(ann3, 9)
rank_ann5 = L.rank_q5(ann5, 9)
rec("D4", "零化子秩 = 關係數（獨立性）", rank_ann3 == len(ann3) and rank_ann5 == len(ann5),
    f"v₃：{len(ann3)} 條、秩 {rank_ann3}（9 − {rank_ann3} = p = {9 - rank_ann3}）｜"
    f"v₅：{len(ann5)} 條、秩 {rank_ann5}（p = {9 - rank_ann5}）")


# ---------- D5–D8 診斷：定位矛盾 ----------
# D5 mult(1, 3⊗3) = (1/60)Σ tr(P33[g]) 必須 = 1
acc = ZERO
for g in L.A5:
    for i in range(9):
        acc = acc + L.P33[g][i][i]
mult1 = acc / Q5(len(L.A5))
rec("D5", "mult(1, 3⊗3) = 1（P33 之 trivial 重數）", ival(mult1) == 1, f"{mult1}")

# D6 每個 XB 之紋理在 Stab(V₃) 下是否不變
bad = 0
for h in st3:
    Ph = L.P33[h]
    for X in L.XB:
        sp = [ZERO] * L.NS
        for (i, j) in L.SYM:
            sp[L.SI[(i, j)]] = V3[i] * V3[j]
        Y = [ZERO] * 9
        for sidx in range(L.NS):
            if sp[sidx].is_zero():
                continue
            for j in range(9):
                if not X[sidx][j].is_zero():
                    Y[j] = Y[j] + X[sidx][j] * sp[sidx]
        Yh = [sum((Ph[i][j] * Y[j] for j in range(9)), ZERO) for i in range(9)]
        if any(not (a - b).is_zero() for a, b in zip(Yh, Y)):
            bad += 1
rec("D6", "★XB 之紋理在 Stab(V₃) 下【不】不變（矛盾來源）", bad > 0, f"違反 {bad} 次")

# D7 RS 是否為（反）同態：抽樣 RS(g1)RS(g2) vs RS(g1 g2) 及 RS(g2 g1)
import itertools
sample = list(itertools.islice(L.A5, 6))
d7bad = []
for g1 in sample:
    for g2 in sample:
        lhs = L.matmul(L.RS[g1], L.RS[g2])
        prod = L.pmul(g1, g2) if hasattr(L, "pmul") else None
        # 以群元素之乘法：A5 為排列群，L.pmul 未必存在 ⟹ 以 (g1∘g2)(i)=g1[g2[i]] 定義
        comp = tuple(g1[g2[i]] for i in range(5))
        rhs = L.RS[comp]
        if lhs != rhs:
            d7bad.append((g1, g2))
rec("D7", "RS 為同態（RS(g₁)RS(g₂) = RS(g₁∘g₂)）", not d7bad, f"反例 {len(d7bad)} 個")

# D8 R3 跡分佈是否為 3,−1,0,φ,1−φ
tr3 = {}
for g in L.A5:
    t = str(sum(L.R3[g][i][i] for i in range(3)))
    tr3[t] = tr3.get(t, 0) + 1
rec("D8", "R3 跡分佈", True, f"{dict(sorted(tr3.items()))}")

out = {"script": "68_r62_k2b_axis_stab_rank.py", "n_total": len(checks),
       "n_pass": sum(c["ok"] for c in checks), "n_fail": sum(not c["ok"] for c in checks),
       "checks": checks,
       "V3": [str(x) for x in V3], "V5": [str(x) for x in V5],
       "stab3": len(st3), "stab5": len(st5),
       "fixed33_stab3": str(d3), "fixed33_stab5": str(d5),
       "rank3": r3, "rank5": r5,
       "vr_stab": len(st_r), "vr_rank": rr, "vr_same_line_as_V3": same_line(V3, VR59),
       "ann3": len(ann3), "ann3_rank": rank_ann3, "ann5": len(ann5), "ann5_rank": rank_ann5}
os.makedirs(os.path.join(ROOT, "data"), exist_ok=True)
json.dump(out, open(os.path.join(ROOT, "data", "68_r62_k2b_axis_stab_rank.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
print(f"TOTAL: PASS={out['n_pass']} FAIL={out['n_fail']} checks={out['n_total']}")
