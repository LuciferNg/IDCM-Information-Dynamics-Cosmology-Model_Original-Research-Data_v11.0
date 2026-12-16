#!/usr/bin/env python3
"""
R58：R42 三重軸方向更正之獨立機核（M52 2026-12-14T01:16 handoff）
  A1 兩軸之顯式向量：fix(R5) = (1,0,1,1,0)｜fix(R5ᵀ) = (−1,1,−1,−1,1)
  A2 兩軸之紋理秩：fix(R5) → 3；fix(R5ᵀ) → 2（R42 用了前者）
  A3 ★ 判別式：ρᵀYρ = Y 只對 fix(R5ᵀ) 軸成立（3/3 基底矩陣）⟹ 正軸 = fix(R5ᵀ)
  A4 零化子條數：fix(R5) 6 條｜fix(R5ᵀ) 7 條
  A5 單項恆等：兩軸皆 Y33 = Y11；★ Y22 = Y33 兩軸皆【不成立】
     ⟹ 更正 M52／M51 之「Y33 = Y11 ⟹ Y22 = Y33」句
  A6 自由參數：9 − 秩 ⟹ 3 vs 2；預言 = 6 − p ⟹ 3 vs 4
     ⟹ R42②「五重軸多 1 個預言」失效（v₅ 4 vs v₃ 4，相等）
  A7 v₅ 不受影響（兩約定之軸相同 = (1,1,1,1,1)；秩 2、7 條）
  A8 R42③ CP 定理不受影響（Y 對 φ 二次齊次 ⟹ λ² 逐元素相等，於正軸重驗）
  A9 下游文檔掃描（機核列名）：誰仍寫「三重軸秩 3／6 條／p = 3」
輸出：data/62_r58_r42_axis_correction.json（含 n_pass／n_fail／n_total）
"""
import glob
import json
import os
import re

import m50lib as L

ONE = L.ONE
LAB = [(1, 1), (1, 2), (1, 3), (2, 1), (2, 2), (2, 3), (3, 1), (3, 2), (3, 3)]
npass = nfail = 0


def gate(name, ok, detail=""):
    global npass, nfail
    if ok:
        npass += 1
        print(f"[PASS] {name}" + (f"  | {detail}" if detail else ""))
    else:
        nfail += 1
        print(f"[FAIL] {name}" + (f"  | {detail}" if detail else ""))


def axis_both(g):
    A = L.R5[g]
    At = [[A[j][i] for j in range(5)] for i in range(5)]
    right = L.fixed_space(g)[0]          # fix(R5)
    rows_t = [[At[i][j] - (ONE if i == j else L.ZERO) for j in range(5)] for i in range(5)]
    left = L.nullspace(rows_t, 5)[0]     # fix(R5ᵀ)
    return right, left


def matmul_at_rho(Y, rho):
    A1 = [[sum(rho[k][i] * Y[k][l] for k in range(3)) for l in range(3)] for i in range(3)]
    return [[sum(A1[i][l] * rho[l][j] for l in range(3)) for j in range(3)] for i in range(3)]


def eq_mats(X, Y):
    return all(X[i][j] == Y[i][j] for i in range(3) for j in range(3))


def rel_str(v):
    return " + ".join(f"{v[i]!r}·Y{a}{b}" for i, (a, b) in enumerate(LAB) if not v[i].is_zero())


g3 = next(iter(L.LAB2C["3A"]))
g5 = next(iter(L.LAB2C["5A"]))
v_right, v_left = axis_both(g3)

print("=" * 84)
print("§A1 兩軸顯式")
print("=" * 84)
print("  fix(R5)  =", [str(x) for x in v_right])
print("  fix(R5ᵀ) =", [str(x) for x in v_left])
gate("A1.1 fix(R5) = (1,0,1,1,0)",
     [str(x) for x in v_right] == ["1", "0", "1", "1", "0"])
gate("A1.2 fix(R5ᵀ) = (−1,1,−1,−1,1)",
     [str(x) for x in v_left] == ["-1", "1", "-1", "-1", "1"])

print()
print("=" * 84)
print("§A2 兩軸之紋理秩（R42 所用 vs 正軸）")
print("=" * 84)
m_right, m_left = L.texture(v_right), L.texture(v_left)
r_right = L.rank_q5([L.flat(m) for m in m_right], 9)
r_left = L.rank_q5([L.flat(m) for m in m_left], 9)
print(f"  fix(R5) 秩 = {r_right}｜fix(R5ᵀ) 秩 = {r_left}")
gate("A2.1 R42 所用軸（fix(R5)）秩 3（= 原判詞）", r_right == 3, f"{r_right}")
gate("A2.2 正軸（fix(R5ᵀ)）秩 2（= M52 宣稱）", r_left == 2, f"{r_left}")

print()
print("=" * 84)
print("§A3 ★ 判別式：ρᵀYρ = Y（ρ = R3[g₃]）")
print("=" * 84)
rho = L.R3[g3]
ok_right = [eq_mats(matmul_at_rho(Y, rho), Y) for Y in m_right]
ok_left = [eq_mats(matmul_at_rho(Y, rho), Y) for Y in m_left]
print(f"  fix(R5) : {ok_right}")
print(f"  fix(R5ᵀ): {ok_left}")
gate("A3.1 fix(R5) 軸【不】滿足不變性", not any(ok_right), f"{ok_right}")
gate("A3.2 ★ fix(R5ᵀ) 軸滿足不變性 3/3 ⟹ 正軸", all(ok_left), f"{ok_left}")

print()
print("=" * 84)
print("§A4 零化子條數")
print("=" * 84)
ann_right, ann_left = L.annihilator(m_right), L.annihilator(m_left)
print(f"  fix(R5) 條數 = {len(ann_right)}｜fix(R5ᵀ) 條數 = {len(ann_left)}")
for k, v in enumerate(ann_left):
    print(f"    正軸 R{k+1}: {rel_str(v)} = 0")
gate("A4.1 fix(R5) 6 條（R42 原判）", len(ann_right) == 6, f"{len(ann_right)}")
gate("A4.2 正軸 7 條", len(ann_left) == 7, f"{len(ann_left)}")

print()
print("=" * 84)
print("§A5 單項恆等（★ 更正 M52／M51 之敘述）")
print("=" * 84)


def has_single(ann, i, j):
    for v in ann:
        if v[i] == -ONE and v[j] == ONE and all(v[k].is_zero() for k in range(9) if k not in (i, j)):
            return True
    return False


i11, i22, i33 = LAB.index((1, 1)), LAB.index((2, 2)), LAB.index((3, 3))
y33_y11 = {"fix(R5)": has_single(ann_right, i11, i33), "fix(R5ᵀ)": has_single(ann_left, i11, i33)}
y22_y33 = {"fix(R5)": has_single(ann_right, i22, i33), "fix(R5ᵀ)": has_single(ann_left, i22, i33)}
print(f"  −Y11+Y33 ∈ 零化子：{y33_y11}")
print(f"  −Y22+Y33 ∈ 零化子：{y22_y33}")
gate("A5.1 兩軸皆含單項恆等 Y33 = Y11", all(y33_y11.values()), f"{y33_y11}")
gate("A5.2 ★ 兩軸皆【不含】Y22 = Y33 ⟹ M52／M51 之推論句不成立", not any(y22_y33.values()),
     f"{y22_y33}")

print()
print("=" * 84)
print("§A6 自由參數與預言計數")
print("=" * 84)
p_right, p_left = r_right, r_left
pred_right, pred_left = 6 - p_right, 6 - p_left
print(f"  fix(R5) : 秩 = p = {p_right}｜關係 = 9 − p = {9 - p_right}｜預言 = 6 − p = {pred_right}")
print(f"  fix(R5ᵀ): 秩 = p = {p_left}｜關係 = 9 − p = {9 - p_left}｜預言 = 6 − p = {pred_left}")
gate("A6.1 正軸 p = 2（R42 原判 p = 3）", p_left == 2, f"{p_left}")
gate("A6.2 ★ 正軸預言 = 4 ＝ v₅ 之 4 ⟹ R42②「五重軸多 1 個」失效",
     pred_left == 4, f"v₃ {pred_left} vs v₅ 4")

print()
print("=" * 84)
print("§A7 v₅ 不受影響")
print("=" * 84)
v5r, v5l = axis_both(g5)
print("  fix(R5) =", [str(x) for x in v5r], "｜fix(R5ᵀ) =", [str(x) for x in v5l])
r5 = L.rank_q5([L.flat(m) for m in L.texture(v5r)], 9)
gate("A7.1 兩約定之 v₅ 軸相同", [str(x) for x in v5r] == [str(x) for x in v5l])
gate("A7.2 v₅ 秩 2（R40 不受影響）", r5 == 2, f"{r5}")

print()
print("=" * 84)
print("§A8 CP 定理不受影響（λ² 齊次性於正軸重驗）")
print("=" * 84)
ok_lam = True
for lam in [L.Q5(2), L.Q5(3), L.Q5(-1), L.Q5(7)]:
    scaled = [lam * x for x in v_left]
    m2 = L.texture(scaled)
    for A, B in zip(m2, m_left):
        for i in range(3):
            for j in range(3):
                if A[i][j] != lam * lam * B[i][j]:
                    ok_lam = False
gate("A8.1 Y(λφ) = λ²Y(φ) 於正軸（λ = 2,3,−1,7）", ok_lam)

print()
print("=" * 84)
print("§A9 下游文檔掃描（仍寫舊值者）")
print("=" * 84)
PAT = ["秩 3", "6 條", "p = 3", "多 1 個", "Y22 = Y33"]
hits = {}
for p in sorted(glob.glob("docs/*.md")) + ["README.md", "SESSION_START.md",
                                          "01_problem_record.md", "final_result.md"]:
    t = open(p, encoding="utf-8").read()
    found = [k for k in PAT if k in t]
    if found:
        hits[os.path.basename(p)] = found
for k, v in hits.items():
    print(f"  {k}: {v}")
gate("A9.1 掃描非空並已落名（更正節見 docs/117）", bool(hits), f"{len(hits)} 檔")

out = {"schema": "m50/62_r58_r42_axis_correction",
       "n_pass": npass, "n_fail": nfail, "n_total": npass + nfail,
       "axis_fixR5": [str(x) for x in v_right], "axis_fixR5T": [str(x) for x in v_left],
       "rank_fixR5": r_right, "rank_fixR5T": r_left,
       "ann_fixR5": len(ann_right), "ann_fixR5T": len(ann_left),
       "invariance_fixR5": ok_right, "invariance_fixR5T": ok_left,
       "single_term": {"Y33=Y11": y33_y11, "Y22=Y33": y22_y33},
       "params": {"fixR5": p_right, "fixR5T": p_left},
       "predictions": {"fixR5": pred_right, "fixR5T": pred_left, "v5": 4},
       "rels_fixR5T": [rel_str(v) for v in ann_left],
       "downstream_docs": hits,
       "total": "PASS" if nfail == 0 else "FAIL"}
with open("data/62_r58_r42_axis_correction.json", "w", encoding="utf-8") as fh:
    json.dump(out, fh, indent=1, ensure_ascii=False)
print(f"\nTOTAL: PASS={npass} FAIL={nfail} checks={npass + nfail} → data/62_r58_r42_axis_correction.json written")