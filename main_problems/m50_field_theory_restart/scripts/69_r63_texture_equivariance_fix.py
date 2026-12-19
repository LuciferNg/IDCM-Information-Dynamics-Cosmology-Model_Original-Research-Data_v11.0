#!/usr/bin/env /usr/bin/python3
# -*- coding: utf-8 -*-
"""
69_r63_texture_equivariance_fix.py — R63：R42 v₃ 分支之根因定位（等變條件用錯）

根因（scripts/68 診斷）：m50lib._solve_X 以 P33 = kron(R3,R3) 作等變條件；
物理條件係 Y ↦ R3(g)ᵀYR3(g) = Y（ψᵀYψ 單態）。R3 非正交（54/60 個 g），
兩種寫法不等價 ⟹ 下列事實全部 ℚ(√5) 精確。

本腳本只斷言【可核事實】，不重構新基底（重構留 AK7：本輪以生成元建方程得 dim = 0
⟹ RS 與 End 之配對約定未對齊，不造假結果）。

判準凍結：
 F1 dim{Y : R3ᵀYR3 = Y, h ∈ Stab} —— D₃／D₅ 皆 2
 F2 舊 v₅ 紋理滿足 R3ᵀYR3 = Y（違反 0 次）⟹ v₅ 分支合法
 F3 舊 v₃ 紋理違反 R3ᵀYR3 = Y（> 0 次）⟹ v₃ 紋理非物理 ⟹ 其秩 3 係產物
 F4 rank(v₅) = 2 = 上限；rank(v₃) = 3 > 2 ⟹ 明文矛盾（本輪核心發現）
 F5 齊次性 Y(λφ) = λ²Y(φ) 不涉等變性 ⟹ CP 定理（R42 §四）不受影響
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


V3 = L.fixed_space(next(iter(L.LAB2C["3A"])))[0]
V5 = L.fixed_space(next(iter(L.LAB2C["5A"])))[0]


def stab(v):
    out = []
    for g in L.A5:
        M = L.R5[g]
        w = [sum((M[i][j] * v[j] for j in range(5)), ZERO) for i in range(5)]
        if all((a - b).is_zero() for a, b in zip(w, v)):
            out.append(g)
    return out


st3, st5 = stab(V3), stab(V5)


def fixed_dim(els):
    """dim{Y : R3ᵀ Y R3 = Y ∀h∈H}（解線性方程，ℚ(√5) 精確）。"""
    rows = []
    for h in els:
        R = L.R3[h]
        Rt = [[R[a][i] for a in range(3)] for i in range(3)]
        for i in range(3):
            for j in range(3):
                coef = [ZERO] * 9
                for a in range(3):
                    for b in range(3):
                        w = Rt[i][a] * R[b][j]
                        if not w.is_zero():
                            coef[a * 3 + b] = coef[a * 3 + b] + w
                coef[i * 3 + j] = coef[i * 3 + j] - ONE
                if any(not c.is_zero() for c in coef):
                    rows.append(coef)
    return len(L.nullspace(rows, 9))


d3, d5 = fixed_dim(st3), fixed_dim(st5)
rec("F1", "固定子維數（R3ᵀYR3 = Y）", d3 == 2 and d5 == 2,
    f"Stab(V₃)：|H| = {len(st3)} ⟹ dim = {d3}｜Stab(V₅)：|H| = {len(st5)} ⟹ dim = {d5}")


def viol(mats, els):
    bad = 0
    for h in els:
        R = L.R3[h]
        Rt = [[R[a][i] for a in range(3)] for i in range(3)]
        for Y in mats:
            Yn = L.matmul(L.matmul(Rt, Y), R)
            if any(not (Yn[i][j] - Y[i][j]).is_zero() for i in range(3) for j in range(3)):
                bad += 1
    return bad


m3 = L.texture(V3)
m5 = L.texture(V5)
v3b, v5b = viol(m3, st3), viol(m5, st5)
rec("F2", "舊 v₅ 紋理合法（違反 0）", v5b == 0, f"違反 {v5b} 次")
rec("F3", "★舊 v₃ 紋理非物理（違反 > 0）", v3b > 0, f"違反 {v3b} 次 ⟹ 其秩 3 係等變條件用錯之產物")

r3 = L.rank_q5([L.flat(m) for m in m3], 9)
r5 = L.rank_q5([L.flat(m) for m in m5], 9)
rec("F4", "★矛盾明文：rank(v₃) = 3 > 上限 2", r3 == 3 and r3 > d3,
    f"rank(v₃) = {r3} > dim = {d3}｜rank(v₅) = {r5} = dim = {d5}")

lam = Q5(3)
ms = L.texture([lam * x for x in V3])
hom = all(ms[k][i][j] == (lam * lam) * m3[k][i][j] for k in range(3) for i in range(3) for j in range(3))
rec("F5", "齊次性 Y(λφ) = λ²Y(φ) 不受影響（CP 定理仍立）", hom, "λ = 3")

out = {"script": "69_r63_texture_equivariance_fix.py", "n_total": len(checks),
       "n_pass": sum(c["ok"] for c in checks), "n_fail": sum(not c["ok"] for c in checks),
       "checks": checks, "dim_fixed_D3": d3, "dim_fixed_D5": d5,
       "viol_v3": v3b, "viol_v5": v5b, "rank3_old": r3, "rank5": r5,
       "verdict": ("R42 §三 之 v₃ 秩 3 非物理：舊紋理違反 R3ᵀYR3 = Y；上限 2。"
                   "重建正確基底未完成（生成元方程給 dim 0 ⟹ RS/End 配對約定待解，列 AK7）。"
                   "v₅ 分支合法（秩 2 = 上限），惟『v₅ 預言力多 1』之比較須待 v₃ 以正確基底重算。")}
os.makedirs(os.path.join(ROOT, "data"), exist_ok=True)
json.dump(out, open(os.path.join(ROOT, "data", "69_r63_texture_equivariance_fix.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
print(f"TOTAL: PASS={out['n_pass']} FAIL={out['n_fail']} checks={out['n_total']}")
print("VERDICT:", out["verdict"])
