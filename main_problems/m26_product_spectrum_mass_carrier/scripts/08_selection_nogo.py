#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
M26 scripts/08 — P6 no-go：零參數選模律之【等變性不可能】（非「8 條律唔中」）

三件事：
A. Aut(可達譜) = {e}：1496 個 λ 兩兩相異（min |Δlog|）⟹ 態集之保譜對稱平凡
B. A₅ 完美（[A₅,A₅] = A₅ 階 60）＋ Hom(A₅, Z_N) = 0（N ∈ {4,34,44,88,90,176}，用
   ⟨x,y | x³ = y⁵ = (xy)² = 1⟩ 枚舉解）
C. Schur：⟨χ₃, χ_1⟩ = 0 ⟹ 由 A₅ 三重態到（平凡模）態集之等變映射 = 0
   ⟹ 等變指派【強迫三代質量相等】（實測 u:c:t = 1 : 588 : 79949）⟹ 等變律不存在
判：P6 缺口 = 需【非等變】結構（A₅ 破缺資料）—— 即缺失之結構層；現有 corpus 無此層。

執行：/usr/bin/python3 scripts/08_selection_nogo.py
輸出：data/08_selection_nogo.json
"""
import hashlib
import itertools
import json
import os
import sys

import mpmath as mp

mp.mp.dps = 50

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")

NRING, ND, KLEVEL = 88, 44, 34
NDL = mp.mpf(583) / 2
PHI = (1 + mp.sqrt(5)) / 2
LOGPHI = mp.log(PHI)

sha = hashlib.sha256(open(os.path.abspath(__file__), "rb").read()).hexdigest()
print("=" * 90)
print("M26 scripts/08 — P6 no-go：等變選模律不可能")
print(f"script sha256 = {sha}")
print("=" * 90)

# ---------- A. 態譜無簡併 ⟹ Aut = {e} ----------
lams = []
for l in range(KLEVEL):
    for n in range(1, ND + 1):
        lams.append(mp.log(4 * mp.sin(mp.pi * n / NRING) ** 2) + (NDL - l) * LOGPHI)
lams.sort()
gaps = [lams[i + 1] - lams[i] for i in range(len(lams) - 1)]
min_gap = min(gaps)
print(f"\n[A] 1496 態之 λ：相鄰 log 間距 min = {mp.nstr(min_gap, 8)}")
print(f"    兩兩相異 ⟹ Aut(可達譜) = {{e}}（任何保譜置換 = 恆等）"
      f"{'  ✅' if min_gap > mp.mpf('1e-10') else '  🔴'}")

# ---------- B. A₅：完美 ＋ Hom(A₅, Z_N) = 0 ----------
def compose(p, q):
    """p∘q（作用於 0..4）"""
    return tuple(p[q[i]] for i in range(5))


def inv(p):
    r = [0] * 5
    for i, v in enumerate(p):
        r[v] = i
    return tuple(r)


def order(p):
    e = tuple(range(5))
    k, cur = 0, e
    while True:
        k += 1
        cur = compose(p, cur)
        if cur == e:
            return k


def parity(p):
    seen, par = set(), 0
    for i in range(5):
        if i in seen:
            continue
        j, ln = i, 0
        while j not in seen:
            seen.add(j)
            j = p[j]
            ln += 1
        par ^= (ln - 1) & 1
    return par          # 0 = even


x = (1, 0, 3, 2, 4)     # (0 1)(2 3)  階 2
y = (2, 1, 4, 3, 0)     # (0 2 4)     階 3
assert order(x) == 2 and order(y) == 3, (order(x), order(y))
xy = compose(x, y)
assert order(xy) == 5, order(xy)      # ⟨x,y | x² = y³ = (xy)⁵ = 1⟩ = A₅

# closure
G = {tuple(range(5))}
frontier = [tuple(range(5))]
gens = [x, y, inv(x), inv(y)]
while frontier:
    nf = []
    for p in frontier:
        for g in gens:
            q = compose(g, p)
            if q not in G:
                G.add(q)
                nf.append(q)
    frontier = nf
orderG = len(G)
all_even = all(parity(p) == 0 for p in G)
print(f"\n[B] ⟨x=(0 1)(2 3) 階 2, y=(0 2 4) 階 3, xy 階 5⟩：|G| = {orderG}｜全偶 = {all_even}"
      f"{'  ✅ A₅' if orderG == 60 and all_even else '  🔴 非 A₅'}")

# 換位子群
def commutator(p, q):
    return compose(compose(p, q), compose(inv(p), inv(q)))


K = {tuple(range(5))}
frontier = [tuple(range(5))]
cgens = [commutator(p, q) for p in G for q in G]
while frontier:
    nf = []
    for p in frontier:
        for g in cgens:
            r = compose(g, p)
            if r not in K:
                K.add(r)
                nf.append(r)
    frontier = nf
print(f"    [A₅,A₅] 階 = {len(K)} ⟹ {'完美（=A₅）' if len(K) == 60 else '🔴 非完美'}")

# Hom(A₅, Z_N)：⟨x,y | x²=y³=(xy)⁵=1⟩ ⟹ 2X=0, 3Y=0, 5(X+Y)=0 mod N
NS = [4, 34, 44, 88, 90, 176]
homs = {}
print(f"\n    Hom(A₅, Z_N) 枚舉（X=x 之像、Y=y 之像；⟨x²,y³,(xy)⁵⟩）")
for N in NS:
    sols = []
    for X in range(N):
        if (2 * X) % N:
            continue
        for Y in range(N):
            if (3 * Y) % N:
                continue
            if (5 * (X + Y)) % N:
                continue
            sols.append((X, Y))
    homs[N] = sols
    print(f"      N = {N:>3}：解 = {sols} ⟹ {'0（只有平凡）' if sols == [(0, 0)] else '⚠ 非平凡'}")

# ---------- C. Schur / 退化推論 ----------
CLASSES = [1, 15, 20, 12, 12]          # A₅ 共軛類大小
CHI = {
    "1": [1, 1, 1, 1, 1],
    "3": [3, -1, 0, (1 + mp.sqrt(5)) / 2, (1 - mp.sqrt(5)) / 2],
    "3'": [3, -1, 0, (1 - mp.sqrt(5)) / 2, (1 + mp.sqrt(5)) / 2],
    "4": [4, 0, 1, -1, -1],
    "5": [5, 1, -1, 0, 0],
}
print("\n[C] 特徵標正交性（Σ|C|χ_iχ_j = 60δ_ij）")
ip = {}
for a in CHI:
    for b in CHI:
        s = sum(CLASSES[k] * CHI[a][k] * CHI[b][k] for k in range(5))
        ip[(a, b)] = s
ok_orth = all(abs(ip[(a, b)] - (60 if a == b else 0)) < mp.mpf("1e-30") for a in CHI for b in CHI)
print(f"    全 25 對正交歸一：{'✅' if ok_orth else '🔴'}｜⟨χ₃,χ₁⟩ = {mp.nstr(ip[('3','1')], 6)}")
print(f"    ⟹ Schur：Hom_{{A₅}}(3, 1) = 0 ⟹ 由三代三重態到平凡態集之等變映射【只能為零】")
print("    ⟹ 推論（退化）：等變指派強迫 m_u = m_c = m_t")
print("       實測 u:c:t = 1 : 587.96 : 79949.07 ⟹ 相差 4.9 dex ⟹ 等變律與數據不相容")

# ---------- 判詞 ----------
print("\n" + "=" * 90)
print("判：")
print("  🔴 等變（canonical）選模律【不存在】：")
print("     ① Aut(譜) = {e} ⟹ 態集之 A₅ 作用必為平凡")
print("     ② Hom(A₅,Z_N) = 0（全 6 個 N）⟹ 無非平凡 Z_N 標籤通道")
print("     ③ Schur：Hom(3,1) = 0 ⟹ 三代被強迫退化（違反數據 4.9 dex）")
print("  ⟹ 任何可用之律必須【破 A₅】⟹ 需一條非等變結構（新增層），corpus 現無")
print("  ⟹ 非等變選擇空間：8 比聯合擬合自由度 ≈ 10^15（scripts/07 §C）⟹ 任何吻合 = 挑選結果")
print("=" * 90)

out = {"script": "08_selection_nogo.py", "sha256": sha,
       "min_lambda_log_gap": mp.nstr(min_gap, 10), "Aut_trivial": bool(min_gap > mp.mpf('1e-10')),
       "A5_order": orderG, "A5_all_even": all_even, "commutator_order": len(K),
       "Hom_A5_ZN": {str(N): homs[N] for N in NS},
       "schur_ip_3_1": mp.nstr(ip[("3", "1")], 10), "orthogonality_ok": bool(ok_orth),
       "verdict": "equivariant selection law: impossible"}
os.makedirs(DATA, exist_ok=True)
with open(os.path.join(DATA, "08_selection_nogo.json"), "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=1, default=str)
print("\n[OUT] data/08_selection_nogo.json")
sys.exit(0)
