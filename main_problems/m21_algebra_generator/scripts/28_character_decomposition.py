#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M21 scripts/28 — 第二十二輪：A₅ 特徵標分解之**獨立重算**（只由置換群自身建 χ，唔查表、唔引 M24）
=========================================================================================
動機（入站 M24 docs/42–51）：其稱「36 = m₄(Sym²V)·dim V₄ = 9·4，零參數零選擇唯一」、
「Λ²V ≅ 8·(3⊕3′⊕4⊕5)、trivial 重數 0」、「2B = m(Λ²V) = Σdim/2 = 8」、
「98 於重數層全 0」。本支全部由 A₅ 置換群自行重建，唔引用其任何數字。

χ 之構造（全部可用置換群直接算）：
  χ5(g) = #fixed points（5 點置換表示）
  χ4(g) = χ5(g) − 1
  χ3 + χ3′ = χ_{Λ²(4)} = (χ4(g)² − χ4(g²))/2
  χ_V(g) = 1 + (χ3+χ3′)(g) + χ4(g) + χ5(g)
  χ_{Λ²V}(g) = (χ_V(g)² − χ_V(g²))/2
  χ_{Sym²V}(g) = (χ_V(g)² + χ_V(g²))/2
  χ_{Sym³V}(g) = (χ_V(g)³ + 3χ_V(g)χ_V(g²) + 2χ_V(g³))/6
重數 m_ρ = (1/|G|) Σ_g χ_W(g)·χ_ρ(g)（χ4 為整數；χ3／χ3′ 需分離時用正交性另行處理）
判準（跑前寫死）：
  E20.1 Λ²V 之 trivial 重數 = 0
  E20.2 Λ²V 之四個非平凡重數**均勻** = 8
  E20.3 Sym²V 重數 (1,3,3′,4,5) = (5,5,5,9,13)
  E20.4 Sym³V 重數 (1,3,3′,4,5) = (16,41,41,56,66)
  E20.5 Λ³V 重數 (1,3,3′,4,5) = (11,28,28,39,45)（與本 O scripts/23 之維數分解一致）
  E20.6 36 = m₄(Sym²V)·dim V₄ = 9·4 ⟹ **deg 2 有零選擇等型分量、維數 36**
  E20.7 16 = m₁(Sym³V)（deg 3）
  E20.8 2B = 8 = m(Λ²V 均勻值) = Σdim/2 = 16/2 ⟹ B = 4
  E20.9 98 於 Λ²V／Sym²V／Sym³V 之等型分量維數 D_λ 全 ≠ 98（重數層無 98）
  E20.10 98 = ½(Σdim² − Σd²) = (256 − 60)/2（既有恆等式之重寫，非新證）
產物: data/28_character_decomposition.json
"""
import itertools
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ODIR = os.path.dirname(HERE)
DATA = os.path.join(ODIR, "data")
CHECKS = []
LOGS = []


def ck(tag, cond, detail=""):
    print(f"{'[PASS]' if cond else '[FAIL]'} {tag} :: {detail}")
    CHECKS.append((tag, bool(cond), detail))
    return bool(cond)


def lg(tag, detail=""):
    print(f"[LOG] {tag} :: {detail}")
    LOGS.append((tag, detail))


def compose(p, q):
    return tuple(p[q[i]] for i in range(len(q)))


def inv(p):
    r = [0] * len(p)
    for i, pi in enumerate(p):
        r[pi] = i
    return tuple(r)


def parity(p):
    n, seen, par = len(p), [False] * len(p), 0
    for i in range(n):
        if not seen[i]:
            j, L = i, 0
            while not seen[j]:
                seen[j] = True
                j = p[j]
                L += 1
            par ^= (L - 1) & 1
    return par


print("=" * 78)
print("M21 scripts/28 — A₅ 特徵標分解（獨立重算）")
print("=" * 78)

A5 = [p for p in itertools.permutations(range(5)) if parity(p) == 0]
G = len(A5)
assert G == 60
idp = tuple(range(5))


def fixed(p):
    return sum(1 for i in range(5) if p[i] == i)


def chi_perm(p):
    """5 點置換表示之特徵標 = 1 + χ4（**非** 5 維不可約）"""
    return fixed(p)


def chi_sym2_4(p):
    """Sym²(V₄) 之特徵標（dim 10 = 1 ⊕ 4 ⊕ 5）"""
    return (chi4(p) ** 2 + chi4(compose(p, p))) // 2


def chi5(p):
    """★ 真 5 維不可約特徵標 = χ_{Sym²V₄} − 1 − χ4（A₅ 之 5 維 irrep）"""
    return chi_sym2_4(p) - 1 - chi4(p)


def chi4(p):
    return fixed(p) - 1


def chi_lam2_4(p):
    """χ_{Λ²V₄} = (χ4(p)² − χ4(p²))/2 ；= χ3 + χ3′"""
    return (chi4(p) ** 2 - chi4(compose(p, p))) // 2


def chiV(p):
    return 1 + chi_lam2_4(p) + chi4(p) + chi5(p)


def chi_lam2V(p):
    return (chiV(p) ** 2 - chiV(compose(p, p))) // 2


def chi_sym2V(p):
    return (chiV(p) ** 2 + chiV(compose(p, p))) // 2


def chi_sym3V(p):
    p2, p3 = compose(p, p), compose(compose(p, p), p)
    return (chiV(p) ** 3 + 3 * chiV(p) * chiV(p2) + 2 * chiV(p3)) // 6


def chi_lam3V(p):
    # Λ³V：用 χ_Λ2V·χ_V − χ_{Λ³} = ... 用標準公式：χ_{Λ³}(g) = (χ(g)³ − 3χ(g)χ(g²) + 2χ(g³))/6
    p2, p3 = compose(p, p), compose(compose(p, p), p)
    return (chiV(p) ** 3 - 3 * chiV(p) * chiV(p2) + 2 * chiV(p3)) // 6


def mult(chiW, chiR):
    s = sum(chiW(g) * chiR(g) for g in A5)
    assert s % G == 0, (s, G)
    return s // G


# 維數自檢
lg("維數自檢", f"χ_V(e)={chiV(idp)}（應 16）｜Λ²={chi_lam2V(idp)}（120）｜Sym²={chi_sym2V(idp)}（136）"
   f"｜Λ³={chi_lam3V(idp)}（560）｜Sym³={chi_sym3V(idp)}（816）")
ck("E20.0  維數自檢全中（16／120／136／560／816）",
   (chiV(idp), chi_lam2V(idp), chi_sym2V(idp), chi_lam3V(idp), chi_sym3V(idp)) == (16, 120, 136, 560, 816),
   f"{chiV(idp)}/{chi_lam2V(idp)}/{chi_sym2V(idp)}/{chi_lam3V(idp)}/{chi_sym3V(idp)}")

# 重數（只用 χ1、χ4、χ5 可分離；χ3／χ3′ 之和由 Λ²4 給）
def m_of(chiW, chiR):
    return mult(chiW, chiR)


def decompose(chiW, dim):
    m1 = m_of(chiW, lambda p: 1)
    m4 = m_of(chiW, chi4)
    m5 = m_of(chiW, chi5)
    m33 = m_of(chiW, chi_lam2_4)          # m3 + m3′
    # m33 = m₃ + m₃′（兩者各貢獻維數 3）⟹ 貢獻 3·m33，**唔係** 6·m33
    rest = dim - (m1 * 1 + m4 * 4 + m5 * 5 + m33 * 3)
    assert rest == 0, f"未分解殘量 {rest}"
    return {"1": m1, "3+3'": m33, "4": m4, "5": m5}, m33


D2, s2 = decompose(chi_lam2V, 120)
D2s, s2s = decompose(chi_sym2V, 136)
D3, s3 = decompose(chi_lam3V, 560)
D3s, s3s = decompose(chi_sym3V, 816)
print(f"  Λ²V  : m1={D2['1']}, m3+m3'={D2['3+3\'' ]}, m4={D2['4']}, m5={D2['5']}")
print(f"  Sym²V: m1={D2s['1']}, m3+m3'={D2s['3+3\'' ]}, m4={D2s['4']}, m5={D2s['5']}")
print(f"  Λ³V  : m1={D3['1']}, m3+m3'={D3['3+3\'' ]}, m4={D3['4']}, m5={D3['5']}")
print(f"  Sym³V: m1={D3s['1']}, m3+m3'={D3s['3+3\'' ]}, m4={D3s['4']}, m5={D3s['5']}")

ck("E20.1  Λ²V 之 trivial 重數 = 0", D2["1"] == 0, str(D2["1"]))
ck("E20.2  Λ²V 四個非平凡重數均勻 = 8（m3=m3′=8 由和 16 且對稱）",
   D2["4"] == 8 and D2["5"] == 8 and D2["3+3'"] == 16, str(D2))
ck("E20.3  Sym²V 重數 (5, 5+5=10, 9, 13) ⟹ m3=m3′=5、m4=9、m5=13",
   (D2s["1"], D2s["3+3'"], D2s["4"], D2s["5"]) == (5, 10, 9, 13), str(D2s))
ck("E20.4  Sym³V 重數 (16, 41+41=82, 56, 66)",
   (D3s["1"], D3s["3+3'"], D3s["4"], D3s["5"]) == (16, 82, 56, 66), str(D3s))
ck("E20.5  Λ³V 重數 (11, 28+28=56, 39, 45)（與 scripts/23 之維數分解一致）",
   (D3["1"], D3["3+3'"], D3["4"], D3["5"]) == (11, 56, 39, 45), str(D3))

D4_sym2 = D2s["4"] * 4
ck("E20.6  36 = m₄(Sym²V)·dim V₄ = 9·4 ⟹ **deg 2 有零選擇等型分量、維數 36**",
   D2s["4"] == 9 and D4_sym2 == 36, f"m4={D2s['4']}, D₄={D4_sym2}")

D1_sym3 = D3s["1"] * 1
ck("E20.7  16 = m₁(Sym³V)·1（deg 3）", D1_sym3 == 16, f"m1={D3s['1']}")

Sdim = chiV(idp)
m_uniform = D2["4"]
ck("E20.8  2B = 8 = m(Λ²V 均勻值) = Σdim/2 = 16/2 ⟹ B = 4",
   m_uniform == 8 and Sdim // 2 == 8 and 2 * 4 == 8, f"m={m_uniform}, Σdim/2={Sdim//2}")

# E20.9：重數層有無 98
cands = []
for name, D in (("Λ²", D2), ("Sym²", D2s), ("Λ³", D3), ("Sym³", D3s)):
    vals = {"1": D["1"], "3": D["3+3'"] // 2, "3p": D["3+3'"] // 2, "4": D["4"], "5": D["5"]}
    dims = {"1": 1, "3": 3, "3p": 3, "4": 4, "5": 5}
    for k, m in vals.items():
        Dlam = m * dims[k]
        cands.append((name, k, m, Dlam))
        if Dlam == 98:
            pass
hit98 = [c for c in cands if c[3] == 98]
ck("E20.9  98 於 Λ²／Sym²／Λ³／Sym³ 之等型分量維數 D_λ 全 ≠ 98（重數層無 98）",
   len(hit98) == 0, f"候選 {len(cands)} 個，命中 {len(hit98)}")
lg("E20.9 明細", "; ".join(f"{n}:{k}→{D}" for n, k, m, D in cands))

DEG = [1, 3, 3, 4, 5]
lhs = (sum(DEG) ** 2 - sum(d * d for d in DEG)) // 2
ck("E20.10 98 = ½(Σdim² − Σd²) = (256 − 60)/2 = 98（既有恆等式之重寫，非新證）",
   lhs == 98, f"{lhs}")

print("\n" + "=" * 78)
npass = sum(1 for _, ok, _ in CHECKS if ok)
nfail = len(CHECKS) - npass
print(f"scripts/28 結果：{npass}/{len(CHECKS)} PASS ｜ {nfail} FAIL")
print("=" * 78)
os.makedirs(DATA, exist_ok=True)
with open(os.path.join(DATA, "28_character_decomposition.json"), "w", encoding="utf-8") as f:
    json.dump({"checks": [{"tag": t, "pass": o, "detail": d} for t, o, d in CHECKS],
               "n_pass": npass, "n_fail": nfail, "n_total": len(CHECKS),
               "mult": {"Lambda2": D2, "Sym2": D2s, "Lambda3": D3, "Sym3": D3s},
               "verdict": {
                   "h11_canonical_deg2": "36 = m₄(Sym²V)·dim V₄ = 9·4 —— 零選擇等型分量，deg 2 ✓",
                   "h21_multiplicity": "98 於重數層零命中（四族 × 5 型 全 ≠ 98）",
                   "2B": "8 = m(Λ²V) 均勻值 = Σdim/2 ⟹ B = 4"}},
              f, ensure_ascii=False, indent=2)
sys.exit(0 if nfail == 0 else 1)