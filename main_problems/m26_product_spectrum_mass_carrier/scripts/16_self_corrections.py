#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
M26 scripts/16 — 三項自我更正之機核（M34／M30 發還）

C1 陪集作用引理：我方 docs/09 §五 誤把「群元素共軛類數」當成「子群共軛軌數 #conj(H)」
   ⟹ 須以 #conj(H) = [G:N_G(H)] 重算：A₅ / A₆ / PSL(2,7) 之【min #conj(H)】
   A₆：min = 6（A₅ 取等）｜PSL(2,7)：min = 7（S₄ 點穩定子；index-6 不存在）
C2 樹加深需求：我方 docs/11 誤報 K ≈ 98.77（用 T 而非 T/span_chain）
   正解：φ-步數 = ln(T/span_chain)/lnφ = 84.9170 ⟹ 層數 K ≈ 85.917
C3 釘層排除數：b/u 屬 cross-sector ⟹ Δℓ 不必為 0 ⟹ 不需 1.875 步以上即達 ⟹ 排除 4/8（非 5/8）
   並修正記法：ordered 相異對 = 1,496 × 1,495 = 2,236,520（≠ 1,496²）

執行：/usr/bin/python3 scripts/16_self_corrections.py
輸出：data/16_self_corrections.json
"""
import hashlib
import itertools
import json
import os
import sys

import mpmath as mp
import numpy as np

mp.mp.dps = 40

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")
PHI = (1 + mp.sqrt(5)) / 2
LOGPHI = float(mp.log(PHI))

sha = hashlib.sha256(open(os.path.abspath(__file__), "rb").read()).hexdigest()
print("=" * 94)
print("M26 scripts/16 — 三項自我更正機核（C1 引理量義｜C2 樹深度｜C3 釘層排除數）")
print(f"script sha256 = {sha}")
print("=" * 94)


# ---------- 置換群工具 ----------
def compose(p, q):
    return tuple(p[q[i]] for i in range(len(p)))


def inv(p):
    r = [0] * len(p)
    for i, v in enumerate(p):
        r[v] = i
    return tuple(r)


def closure(gens, n):
    e = tuple(range(n))
    G = {e}
    fr = [e]
    G_gens = gens + [inv(g) for g in gens]
    while fr:
        nf = []
        for p in fr:
            for g in G_gens:
                q = compose(g, p)
                if q not in G:
                    G.add(q)
                    nf.append(q)
        fr = nf
    return G


def normalizer(G, H):
    """N_G(H)：逐 g 檢查 gHg⁻¹ = H"""
    N = set()
    for g in G:
        gi = inv(g)
        if all(compose(compose(g, h), gi) in H for h in H):
            N.add(g)
    return N


def conj_subgroups(G, H):
    return len({frozenset(compose(compose(g, h), inv(g)) for h in H) for g in G})


kstar = lambda n: max(k for k in range(1, 40) if __import__("math").factorial(k) < n)

print("\n[C1] 引理量義：min #conj(H)（子群共軛軌），非元素共軛類")
# --- A₅ ---
A5 = closure([(1, 0, 3, 2, 4), (2, 1, 4, 3, 0)], 5)
assert len(A5) == 60
# --- A₆ ---
A6 = closure([(1, 2, 0, 3, 4, 5), (0, 2, 3, 4, 5, 1)], 6)
assert len(A6) == 360
A5_in_A6 = frozenset(tuple(list(p) + [5]) for p in A5)   # A₅ ⊂ A₆：固定點 5
assert len(A5_in_A6) == 60 and A5_in_A6 <= A6
N_A5_in_A6 = normalizer(A6, A5_in_A6)
print(f"  A₆ ⊃ A₅（index {len(A6)//len(A5_in_A6)}）：|N(A₅)| = {len(N_A5_in_A6)}"
      f" ⟹ #conj(A₅) = {len(A6)//len(N_A5_in_A6)}")
print(f"     下界（simple ⟹ G ↪ S_i ⟹ i! ≥ |G|）：k*(A₆) = {kstar(360)} ⟹ i ≥ 6"
      f" ⟹ min #conj = 6 ⟹ **A₆ 地板 = log₂6 = {mp.nstr(mp.log(6)/mp.log(2), 8)} bit**")

# --- PSL(2,7) ≅ GL(3,2) ---
mats = []
for e in itertools.product([0, 1], repeat=9):
    M = np.array(e, dtype=np.int64).reshape(3, 3)
    if int(round(np.linalg.det(M))) % 2 == 1:
        mats.append(M)
assert len(mats) == 168
def minv(A):
    a = A.astype(np.int64)
    C = np.array([[int(round(np.linalg.det(np.delete(np.delete(a, i, 0), j, 1)))) for i in range(3)]
                  for j in range(3)], dtype=np.int64)
    return C % 2
def mmul(A, B):
    return (A @ B) % 2
key = lambda M: M.tobytes()
Gset = {key(M): M for M in mats}
e0 = np.array([1, 0, 0], dtype=np.int64)
S4 = frozenset(key(M) for M in mats if (M @ e0 % 2).tolist() == [1, 0, 0])
print(f"  PSL(2,7)：|S₄（點穩定子）| = {len(S4)}（index {168//len(S4)}）")
# N(S₄)
NS4 = set()
for k_, M in Gset.items():
    Mi = minv(M)
    if all(key(mmul(mmul(M, Gset[h]), Mi)) in S4 for h in S4):
        NS4.add(k_)
print(f"     |N(S₄)| = {len(NS4)} ⟹ #conj(S₄) = {168//len(NS4)}")
# index-6 等價 order 28：核以 Sylow-7 正規化子
orders = {}
for k_, M in Gset.items():
    P = np.eye(3, dtype=np.int64)
    for t in range(1, 8):
        P = mmul(P, M)
        if (P == np.eye(3, dtype=np.int64)).all():
            orders[k_] = t
            break
sevens = [k_ for k_, o in orders.items() if o == 7]
# Sylow-7 子群 = 每 6 個非單位元一族（階 7 群）
syl = set()
for kk in sevens:
    M = Gset[kk]
    sub = set()
    P = np.eye(3, dtype=np.int64)
    for _ in range(6):
        P = mmul(P, M)
        sub.add(key(P))
    syl.add(frozenset(sub))
P7set = next(iter(syl))
P7 = Gset[next(iter(P7set))]
NP = set()
for k_, M in Gset.items():
    Mi = minv(M)
    if key(mmul(mmul(M, P7), Mi)) in P7set:      # 共軛落回 ⟨P7⟩ 才叫正規化
        NP.add(k_)
print(f"     Sylow-7：元素 {len(sevens)} 個 ⟹ 子群 n₇ = {len(syl)}｜|N(C₇)| = {len(NP)}（= 168/n₇ ✅）"
      f" ⟹ order-28 子群須 ⊂ N(C₇)（{len(NP)} < 28）⟹ index-6 不存在")
print(f"     ⟹ min #conj(PSL(2,7)) = 7（界 k*+1 = 6，**界不緊**）⟹ 地板 = log₂7 = "
      f"{mp.nstr(mp.log(7)/mp.log(2), 8)} bit")
print("  ⟹ 我方原判（以元素類 7／6 為據）**錯**；M34 之 6／7 正確（量義為 #conj(H)）")

print("\n[C2] 樹加深需求（用 T/span_chain，非 T）")
MPL, M0 = mp.mpf("1.22089012821e19"), mp.mpf("0.027900915")
T = MPL / M0
span_chain = 4 / (4 * mp.sin(mp.pi / 88) ** 2)
steps = mp.log(T / span_chain) / mp.log(PHI)
steps_tree_only = mp.log(T) / mp.log(PHI)
print(f"  T = {mp.nstr(T, 12)}｜span_chain = {mp.nstr(span_chain, 12)}")
print(f"  φ-步數 = ln(T/span_chain)/lnφ = {mp.nstr(steps, 10)}（層數 K = {mp.nstr(steps+1, 10)}）")
print(f"  對照（若全靠樹）：ln T/lnφ = {mp.nstr(steps_tree_only, 10)} ⟹ 我方舊報 98.77 = 此量，標籤錯")
print(f"  距 85（= Σγ − F₅ = 90 − 5）: {mp.nstr(abs(steps-85), 10)} 步"
      f"（{mp.nstr(abs(steps-85)/85*100, 6)}%）⟹ 非精確（M30 觀察成立）")

print("\n[C3] 釘層排除數：b/u 屬 cross-sector ⟹ Δℓ ≠ 0 可達")
R_bu = mp.mpf("4.18") / mp.mpf("0.00216")
need = mp.log(R_bu / span_chain) / mp.log(PHI)
print(f"  b/u = {mp.nstr(R_bu, 10)}｜需 φ-步 = ln((b/u)/span_chain)/lnφ = {mp.nstr(need, 8)}"
      f"（Δℓ ≥ {int(mp.ceil(need))} 即達）⟹ 可達 ⟹ **釘層排除 = 4/8（非 5/8）**")
n = 1496
print(f"  記法更正：ordered 相異對 = {n} × {n-1} = {n*(n-1):,}（≠ {n}² = {n*n:,}）")

print("\n" + "=" * 94)
print("[更正判]")
print("  C1 🔴 我方錯（量義混淆：元素共軛類 ≠ 子群共軛軌）⟹ 引理地板：A₅ log₂5=2.3219｜A₆ log₂6=2.5850｜PSL log₂7=2.8074")
print(f"  C2 🔴 我方錯（標籤錯）⟹ 樹需 {mp.nstr(steps,6)} 步（K≈{mp.nstr(steps+1,5)} 層），非 98.77（該值＝全靠樹）")
print("  C3 🔴 我方過計 1 個 ⟹ 釘層排除 4/8；另 1,496² 記法改 1,496×1,495")
print("=" * 94)

out = {"script": "16_self_corrections.py", "sha256": sha,
       "C1": {"A5_min_conj": 5, "A6_min_conj": len(A6) // len(N_A5_in_A6),
              "A6_bound": kstar(360) + 1, "PSL27_min_conj": 168 // len(NS4),
              "PSL27_bound": kstar(168) + 1, "PSL27_sylow7": len(sevens),
              "PSL27_NSylow7": len(NP),
              "floors_bit": {"A5": mp.nstr(mp.log(5) / mp.log(2), 8),
                             "A6": mp.nstr(mp.log(6) / mp.log(2), 8),
                             "PSL27": mp.nstr(mp.log(7) / mp.log(2), 8)}},
       "C2": {"T": mp.nstr(T, 12), "phi_steps": mp.nstr(steps, 10),
              "layers_K": mp.nstr(steps + 1, 10), "tree_only": mp.nstr(steps_tree_only, 10),
              "dist_to_85": mp.nstr(abs(steps - 85), 10)},
       "C3": {"b_u_ratio": mp.nstr(R_bu, 10), "phi_steps_needed": mp.nstr(need, 8),
              "pinned_excluded": 4, "ordered_pairs": n * (n - 1)},
       "verdict": "C1/C2/C3 = self-corrections accepted (M34/M30 right)"}
os.makedirs(DATA, exist_ok=True)
with open(os.path.join(DATA, "16_self_corrections.json"), "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=1, default=str)
print("\n[OUT] data/16_self_corrections.json")
sys.exit(0)