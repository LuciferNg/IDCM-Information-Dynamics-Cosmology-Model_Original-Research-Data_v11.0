#!/usr/bin/env python3
"""
R60：handoff 回執處理之機核（M52 R18／M51 R29）
判準（凍結於此，先於執行）：
  G1 R5 之特徵標逐類 = (5, 1, −1, 0, 0) ⟹ 與 5 維 irrep 相符
  G2 ⟨χ(R5), χ(R5)⟩ = 1（不可約）
  G3 perm5 之特徵標 = 不動點數 = (5, 1, 2, 0, 0)
  G4 ⟨χ(perm5), χ(R5)⟩ = 0 ⟹ dim Hom_{A₅}(perm5, R5) = 0（R5 ≇ perm5）
  G5 dim fix_{A₅}(R5) = 0（全群固定子空間為零）
  G6 v_r = (1,0,1,1,0) 之不動群 = ⟨g₃⟩（6 個元素）⟹ 只單元素固定
  G7 5 之對應：(N,n_s)=(1,2) ⟹ 5；(3,·) ⟹ 9/15/27（皆 ≠ 5）
輸出：data/64_r60_handoff_receipts.json
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import m50lib as L  # noqa: E402

npass = nfail = 0


def gate(name, cond, info=""):
    global npass, nfail
    if cond:
        npass += 1
        print(f"[PASS] {name}" + (f"  | {info}" if info else ""))
    else:
        nfail += 1
        print(f"[FAIL] {name}" + (f"  | {info}" if info else ""))


def cls(g):
    for k, v in L.LAB2C.items():
        if g in v:
            return k
    return "?"


CL = ["1A", "2A", "3A", "5A", "5B"]
SIZE = {k: len(L.LAB2C[k]) for k in CL}

chi, fixpts = {}, {}
for k in CL:
    trs, fps = set(), set()
    for g in L.LAB2C[k]:
        A = L.R5[g]
        trs.add(sum(A[i][i] for i in range(5)))
        fps.add(sum(1 for i in range(5) if g[i] == i))
    chi[k] = str(next(iter(trs)))
    fixpts[k] = int(next(iter(fps)))

print("=" * 84)
print("§G1–G4 R5 之特徵標（對象：m50lib.R5，即本方 texture 所用之 5 維表示）")
print("=" * 84)
print(f"  χ(R5)   = {[str(chi[k]) for k in CL]}")
print(f"  χ(perm5)= {[str(fixpts[k]) for k in CL]}")
gate("G1 χ(R5) = (5,1,−1,0,0)", [chi[k] for k in CL] == ["5", "1", "-1", "0", "0"],
     "5-irrep 之特徵標")
ip = sum(SIZE[k] * int(chi[k]) ** 2 for k in CL)
gate("G2 ⟨χ,χ⟩ = 1（R5 不可約）", ip == 60, f"{ip}/60")
gate("G3 χ(perm5) = (5,1,2,0,0)", [fixpts[k] for k in CL] == [5, 1, 2, 0, 0],
     "不動點數")
hom = sum(SIZE[k] * fixpts[k] * int(chi[k]) for k in CL)
gate("G4 ⟨χ_perm5, χ_R5⟩ = 0 ⟹ Hom(perm5, R5) = 0", hom == 0, f"{hom}/60")

print()
print("=" * 84)
print("§G5 全 A₅ 固定子空間 / §G6 v_r 之不動群")
print("=" * 84)
Z, ONE = L.Q5(0), L.Q5(1)
rows = []
for g in L.A5:
    M = L.R5[g]
    for i in range(5):
        rows.append([M[i][j] - (ONE if i == j else Z) for j in range(5)])
fix_all = L.nullspace(rows, 5)
print(f"  dim fix_(A₅)(R5) = {len(fix_all)}")
gate("G5 dim fix_{A₅}(R5) = 0", len(fix_all) == 0)

vr = [ONE, Z, ONE, ONE, Z]


def fixed(v, g):
    A = L.R5[g]
    return all(sum(A[i][j] * v[j] for j in range(5)) == v[i] for i in range(5))


stab = [g for g in L.A5 if fixed(vr, g)]
g3 = next(iter(L.LAB2C["3A"]))
g5 = next(iter(L.LAB2C["5A"]))
print(f"  v_r = (1,0,1,1,0)：不動群 |Stab(v_r)| = {len(stab)}；g₃ 固定？{fixed(vr, g3)}；g₅ 固定？{fixed(vr, g5)}")
gate("G6 |Stab(v_r)| = 6 ⟹ 只 ⟨g₃⟩ 固定、非 A₅ 固定", len(stab) == 6 and fixed(vr, g3) and not fixed(vr, g5),
     f"|Stab| = {len(stab)}")

print()
print("=" * 84)
print("§G7 (N, n_s) 之代數（僅代入 M51 R29 之 β₁ = N + 2N·n_s）")
print("=" * 84)
tab = {}
for N in (1, 3):
    for n_s in (1, 2, 4):
        tab[f"N={N},n_s={n_s}"] = N + 2 * N * n_s
print(f"  {tab}")
gate("G7 (1,2) ⟹ 5 且 (3,1/2/4) ⟹ 9/15/27 皆 ≠ 5",
     tab["N=1,n_s=2"] == 5 and all(tab[f"N=3,n_s={k}"] != 5 for k in (1, 2, 4)))

out = {
    "schema": "m50/64_r60_handoff_receipts",
    "n_pass": npass, "n_fail": nfail, "n_total": npass + nfail,
    "chi_R5": {k: chi[k] for k in CL},
    "chi_perm5": {k: fixpts[k] for k in CL},
    "inner_R5": f"{ip}/60",
    "inner_perm5_R5": f"{hom}/60",
    "dim_fix_A5": len(fix_all),
    "stab_vr": len(stab),
    "beta1_table": tab,
}
with open(os.path.join(HERE, "..", "data", "64_r60_handoff_receipts.json"), "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=1)
print()
print(f"TOTAL: PASS={npass} FAIL={nfail} checks={npass + nfail}")
sys.exit(0 if nfail == 0 else 1)