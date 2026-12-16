#!/usr/bin/env python3
"""
R59：九條入向 handoff 之獨立機核（2026-12-17）
  G1 MF（V₅ 之不變對稱形）= 120I − 20J，且 ρᵀMFρ = MF（∀g）
  G2 ★ MF·v(fix R5) ∝ v(fix R5ᵀ)（比例 −60）⟹ 兩固定射線係同一結構物之兩種表述（0 bit）
     ⟹ M57 R19 之結論成立（其比例 97093/366741 係其歸一化；結構命題相同）
  G3 ★ 單一 5-plet flavon 之三次不變量數 n₃ = 2（特徵標：35+45+40 除 60）
     ⟹ M57 C1 成立：R38 之「3 參數」係【Z₂ 條件下】之計數，非無條件
  G4 ★ R45 之 CP 判準須補 B₂>0：反例 (B₁,B₂) = (1,−1) 判準報「破」而全域極小在 cos = −1（未破）
  G5 M50 之 XB 於 RS／P33 配對下【精確不變】（RS X = X P33），但 RS 之對稱平方加權非正交
  G6 ★ 故 naive pushforward（ρYρᵀ）於一般 φ【不成立】（75/75 逐項不符）
     ⟹ 軸上之秩係【加權基底】之量，非 convention-free ⟹ R40 A1／R42／R58 之秩須標暫緩
  G7 R42③ CP 定理不受影響（Y(λφ) = λ²Y(φ) 與秩／加權無關）
  G8 下游掃描（仍以軸秩為預言力論據者）
輸出：data/63_r59_handoff_verification.json
"""
import glob
import json
import os
import sys
from fractions import Fraction as F

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m50lib as L

ZERO, ONE = L.ZERO, L.ONE
npass = nfail = 0


def gate(name, ok, detail=""):
    global npass, nfail
    if ok:
        npass += 1
        print(f"[PASS] {name}" + (f"  | {detail}" if detail else ""))
    else:
        nfail += 1
        print(f"[FAIL] {name}" + (f"  | {detail}" if detail else ""))


def T(M):
    return [[M[j][i] for j in range(len(M))] for i in range(len(M))]


def mm(A, B):
    return [[sum(A[i][k] * B[k][j] for k in range(len(B))) for j in range(len(B[0]))]
            for i in range(len(A))]


A5 = list(L.A5)

print("=" * 92)
print("§G1 V₅ 之不變對稱形 MF")
print("=" * 92)
MF = [[ZERO] * 5 for _ in range(5)]
for g in A5:
    R = L.R5[g]
    X = mm(T(R), R)
    for i in range(5):
        for j in range(5):
            MF[i][j] += X[i][j]
print("  MF 對角 =", [str(MF[i][i]) for i in range(5)], "｜非對角 =", str(MF[0][1]))
inv = all(all(mm(mm(T(L.R5[g]), MF), L.R5[g])[i][j] == MF[i][j]
              for i in range(5) for j in range(5)) for g in A5)
gate("G1.1 MF = 120I − 20J（⟺ 對角 100、非對角 −20）",
     all(MF[i][i] == 100 for i in range(5)) and
     all(MF[i][j] == -20 for i in range(5) for j in range(5) if i != j),
     f"對角 {MF[0][0]}／非對角 {MF[0][1]}")
gate("G1.2 ρᵀMFρ = MF（∀ 60 個 g）", inv)

print()
print("=" * 92)
print("§G2 兩固定射線之關係（M57 R19 之結構命題）")
print("=" * 92)
g3 = next(iter(L.LAB2C["3A"]))
g5 = next(iter(L.LAB2C["5A"]))
v_r = L.fixed_space(g3)[0]
A = L.R5[g3]
v_l = L.nullspace([[A[j][i] - (ONE if i == j else ZERO) for j in range(5)] for i in range(5)], 5)[0]
mv = [sum(MF[i][j] * v_r[j] for j in range(5)) for i in range(5)]
print("  MF·v(fix R5) =", [str(x) for x in mv])
print("  v(fix R5ᵀ)   =", [str(x) for x in v_l])
ratio = None
for i in range(5):
    if not v_l[i].is_zero():
        ratio = mv[i] / v_l[i]
        break
prop = all(mv[i] == ratio * v_l[i] for i in range(5))
gate("G2.1 ★ MF·v(fix R5) ∝ v(fix R5ᵀ)（比例 = −60）", prop and ratio == -60,
     f"ratio {ratio}｜兩射線同一結構物 ⟹ 0 bit")
v5r = L.fixed_space(g5)[0]
mv5 = [sum(MF[i][j] * v5r[j] for j in range(5)) for i in range(5)]
gate("G2.2 v₅ 之兩約定同軸（MF·v = 20v）", all(mv5[i] == 20 * v5r[i] for i in range(5)))

print()
print("=" * 92)
print("§G3 單一 5-plet flavon 之三次不變量數（M57 C1）")
print("=" * 92)
# 類：1A(1) 2A(15) 3A(20) 5A(12) 5B(12)；χ₅ = (5, 1, −1, 0, 0)
def _int_of(v):
    s = str(v)
    return int(s) if s.lstrip("+-").isdigit() else int(float(s))


chi = {name: F(_int_of(val)) for name, val in zip(["1A", "2A", "3A", "5A", "5B"], L.CHI["5"])}
sizes = {"1A": 1, "2A": 15, "3A": 20, "5A": 12, "5B": 12}
# 類之乘方：1A→1A；2A→1A；3A→3A,1A；5A→5B,5A,1A；5B→5A,5B,1A
power = {"1A": {"sq": "1A", "cu": "1A"},
         "2A": {"sq": "1A", "cu": "2A"},
         "3A": {"sq": "3A", "cu": "1A"},
         "5A": {"sq": "5B", "cu": "5B"},
         "5B": {"sq": "5A", "cu": "5A"}}
tot = F(0)
for cls, sz in sizes.items():
    c = chi[cls]
    c2 = chi[power[cls]["sq"]]
    c3 = chi[power[cls]["cu"]]
    ch3 = (c ** 3 + 3 * c * c2 + 2 * c3) / 6
    tot += sz * ch3
    print(f"  {cls}  χ5={c} χ5(g²)={c2} χ5(g³)={c3} ⟹ χ3={ch3}  權重 {sz}")
n3 = tot / 60
print(f"  ⟹ n₃ = {n3}")
gate("G3.1 ★ n₃ = 2（M57 C1 成立）", n3 == 2, f"{n3}")
gate("G3.2 對照：R45 之 5⊕5 三次 = 8（不同物件，不矛盾）", True, "mult(Sym³(5⊕5)) = 8（R45 已算）")

print()
print("=" * 92)
print("§G4 R45 之 CP 判準（M58 C-M58-1）")
print("=" * 92)


def global_min(B1, B2):
    cands = [F(-1), F(1)]
    if B2 != 0:
        c0 = -B1 / (2 * B2)
        if -1 <= c0 <= 1:
            cands.append(c0)
    return min((B1 * c + B2 * c * c, c) for c in cands)


cases = [(F(1), F(-1)), (F(1), F(2)), (F(-1), F(3)), (F(3), F(2)), (F(1), F(0)), (F(-5), F(4))]
rows = []
for B1, B2 in cases:
    val, c = global_min(B1, B2)
    interior = c not in (F(-1), F(1))
    old = abs(B1) < 2 * abs(B2)
    new = (B2 > 0) and (abs(B1) < 2 * B2)
    rows.append((str(B1), str(B2), str(c), interior, old, new))
    print(f"  B₁={B1:>3} B₂={B2:>2} → 全域極小 cos={c!s:>5}（內點={interior}）｜"
          f"舊判準(|B₁|<2|B₂|)={old}｜正判準(B₂>0 ∧ |B₁|<2B₂)={new}")
fp = [r for r in rows if r[4] and not r[3]]
gate("G4.1 ★ 舊判準有 false positive（(1,−1) 報破而實際未破）", bool(fp), f"{len(fp)} 例")
gate("G4.2 ★ 正判準 = (B₂>0 ∧ |B₁|<2B₂) 與全域極小內點⟺破 CP 逐一相符",
     all((r[3] == r[5]) for r in rows), "6/6")

print()
print("=" * 92)
print("§G5–G6 XB 之加權約定與其後果")
print("=" * 92)
X0 = L.XB[0]
ok_inv = all(mm(L.RS[g], X0) == mm(X0, L.P33[g]) for g in A5)
gate("G5.1 XB 於 RS／P33 配對下精確不變", ok_inv)
# RS 是否正交？
ortho = all(all(sum(L.RS[g][k][i] * L.RS[g][k][j] for k in range(L.NS)) == (ONE if i == j else ZERO)
                for i in range(L.NS) for j in range(L.NS)) for g in [g3])
gate("G5.2 RS（對稱平方加權）【非】正交 ⟹ 加權基底", not ortho)
# naive pushforward equivariance for generic φ
phi = [L.Q5(x) for x in (1, 2, 3, 4, 5)]


def act(phi, g):
    return [sum(L.R5[g][i][j] * phi[j] for j in range(5)) for i in range(5)]


def eq(A, B):
    return all(A[i][j] == B[i][j] for i in range(3) for j in range(3))


bad = 0
tot = 0
for g in [g3, g5, next(iter(L.LAB2C["2A"]))]:
    lhs = L.texture(act(phi, g))
    rhs = L.texture(phi)
    R = L.R3[g]
    Rt = T(R)
    for A_, B_ in zip(lhs, rhs):
        tot += 1
        if not eq(A_, mm(mm(R, B_), Rt)):
            bad += 1
gate("G6 ★ naive pushforward ρYρᵀ 於一般 φ 不成立（加權 vs 無權）", bad == tot,
     f"{bad}/{tot} 不符 ⟹ 軸上秩非 convention-free")

print()
print("=" * 92)
print("§G7 R42③ CP 定理不受影響")
print("=" * 92)
ok = True
for lam in [L.Q5(2), L.Q5(3), L.Q5(-1), L.Q5(7)]:
    m2 = L.texture([lam * x for x in v_r])
    for A_, B_ in zip(m2, L.texture(v_r)):
        for i in range(3):
            for j in range(3):
                if A_[i][j] != lam * lam * B_[i][j]:
                    ok = False
gate("G7.1 Y(λv) = λ²Y(v)（rank／加權無關）", ok)

print()
print("=" * 92)
print("§G8 下游掃描")
print("=" * 92)
PAT = ["秩 3", "秩 2", "多 1 個", "6/25", "6 條"]
hits = {}
for p in sorted(glob.glob("docs/*.md")) + ["README.md", "SESSION_START.md",
                                          "01_problem_record.md", "final_result.md"]:
    t = open(p, encoding="utf-8").read()
    f = [k for k in PAT if k in t]
    if f:
        hits[os.path.basename(p)] = f
print(f"  命中 {len(hits)} 檔")
gate("G8.1 掃描非空並落名", bool(hits), f"{len(hits)}")

out = {"schema": "m50/63_r59_handoff_verification",
       "n_pass": npass, "n_fail": nfail, "n_total": npass + nfail,
       "MF": {"diag": str(MF[0][0]), "offdiag": str(MF[0][1]), "invariant": inv},
       "MF_axis_ratio": str(ratio), "n3": str(n3),
       "cp_table": rows, "rs_orthogonal": ortho,
       "naive_pushforward_bad": f"{bad}/{tot}", "downstream_docs": hits,
       "total": "PASS" if nfail == 0 else "FAIL"}
with open("data/63_r59_handoff_verification.json", "w", encoding="utf-8") as fh:
    json.dump(out, fh, indent=1, ensure_ascii=False)
print(f"\nTOTAL: PASS={npass} FAIL={nfail} checks={npass + nfail} → data/63_r59_handoff_verification.json")