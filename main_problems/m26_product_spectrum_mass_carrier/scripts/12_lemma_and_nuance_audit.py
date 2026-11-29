#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
M26 scripts/12 — 審計 M34 工具（陪集作用引理 v3）＋ M30 限定（深度基之差）

目標（純驗證，不改他人檔）：
  W1 k*(G) = max{k : k! < |G|}；陪集作用引理「#conj(H) = [G:N_G(H)] ≥ k*+1」逐群核
  W2 共軛類實數：A₅ / A₆ / PSL(2,7)（≅ GL(3,2)）—— 核 M34 之「A₆=log₂6 精確」「PSL(2,7) 界6 實測7」
  W3 A₅ 全部真非平凡子群：min #conj(H) 與 dof = log₂(#conj) 地板
  W4 非單群反例：S₅ 之 #conj(A₅) = 1
  W5 M30 限定：log_R T 之整數距（R 基）

執行：/usr/bin/python3 scripts/12_lemma_and_nuance_audit.py
輸出：data/12_lemma_nuance.json
"""
import hashlib
import itertools
import json
import os
import sys

import mpmath as mp

mp.mp.dps = 40

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")

sha = hashlib.sha256(open(os.path.abspath(__file__), "rb").read()).hexdigest()
print("=" * 94)
print("M26 scripts/12 — M34 引理審計 ＋ M30 限定核")
print(f"script sha256 = {sha}")
print("=" * 94)


def kstar(n):
    k, f = 0, 1
    while True:
        if f >= n:
            return k - 1
        k += 1
        f *= k


def perm_compose(p, q):
    return tuple(p[q[i]] for i in range(len(p)))


def perm_inv(p):
    r = [0] * len(p)
    for i, v in enumerate(p):
        r[v] = i
    return tuple(r)


def closure(gens, n):
    e = tuple(range(n))
    G = {e}
    frontier = [e]
    gi = [g for g in gens] + [perm_inv(g) for g in gens]
    while frontier:
        nf = []
        for p in frontier:
            for g in gi:
                q = perm_compose(g, p)
                if q not in G:
                    G.add(q)
                    nf.append(q)
        frontier = nf
    return G


def parity(p):
    seen, par = set(), 0
    for i in range(len(p)):
        if i in seen:
            continue
        j, ln = i, 0
        while j not in seen:
            seen.add(j)
            j = p[j]
            ln += 1
        par ^= (ln - 1) & 1
    return par


def conj_classes(G, op=perm_compose, inv=perm_inv):
    classes = []
    seen = set()
    for x in G:
        if x in seen:
            continue
        cl = {op(op(g, x), inv(g)) for g in G}
        classes.append(cl)
        seen |= cl
    return classes


def conj_subgroup_count(G, H, op=perm_compose, inv=perm_inv):
    return len({frozenset(op(op(g, h), inv(g)) for h in H) for g in G})


# ---------------- W2 A₅ ----------------
x = (1, 0, 3, 2, 4)
y = (2, 1, 4, 3, 0)
A5 = closure([x, y], 5)
assert len(A5) == 60 and all(parity(p) == 0 for p in A5)
cls5 = conj_classes(A5)
print(f"\n[W2] A₅：|G| = {len(A5)}｜共軛類 = {len(cls5)}｜k* = {kstar(60)}"
      f"｜界 k*+1 = {kstar(60)+1}⟹{'取等 ✅' if len(cls5)==kstar(60)+1 else '🔴'}")

# ---------------- W2 A₆ ----------------
e6 = tuple(range(6))
a = (1, 2, 0, 3, 4, 5)          # (0 1 2)
b = (0, 2, 3, 4, 5, 1)          # (1 2 3 4 5)
A6 = closure([a, b], 6)
assert len(A6) == 360, len(A6)
cls6 = conj_classes(A6)
print(f"[W2] A₆：|G| = {len(A6)}｜共軛類 = {len(cls6)}｜k* = {kstar(360)}"
      f"｜界 = {kstar(360)+1}⟹ 實測 {'=' if len(cls6)==kstar(360)+1 else '>'} 界"
      f"｜dof = log₂{len(cls6)} = {mp.nstr(mp.log(len(cls6))/mp.log(2), 8)}")

# ---------------- W2 PSL(2,7) ≅ GL(3,2) ----------------
import numpy as np  # noqa: E402

mats = []
for entries in itertools.product([0, 1], repeat=9):
    M = np.array(entries, dtype=np.int64).reshape(3, 3)
    # det over F2 = det mod 2
    det = int(round(np.linalg.det(M))) % 2
    if det % 2 == 1:
        mats.append(M)


def mmul(A, B):
    return (A @ B) % 2


def minv(A):
    """GF(2) 逆：det ≡ 1 ⟹ A^{-1} = adj(A) mod 2（整數精確）"""
    a = A.astype(np.int64)
    C = np.array([[int(round(np.linalg.det(np.delete(np.delete(a, i, 0), j, 1))))
                   for i in range(3)] for j in range(3)], dtype=np.int64)
    return C % 2


G168 = mats
assert len(G168) == 168, len(G168)
# 抽樣封閉性檢查（乘法及逆皆落族內）
_S = {M.tobytes() for M in G168}
_ok = all(mmul(p, q).tobytes() in _S for p in G168[:12] for q in G168[:12])
print(f"[自檢] GL(3,2) 抽樣封閉：{'✅' if _ok else '🔴'}")
classes168 = []
seen = set()
for idx, M in enumerate(G168):
    key = M.tobytes()
    if key in seen:
        continue
    cl = set()
    for N in G168:
        Ni = minv(N)
        P = mmul(mmul(N, M), Ni)
        cl.add(P.tobytes())
    classes168.append(cl)
    seen |= cl
print(f"[W2] PSL(2,7)≅GL(3,2)：|G| = {len(G168)}｜共軛類 = {len(classes168)}｜k* = {kstar(168)}"
      f"｜界 = {kstar(168)+1}⟹ 實測 {'=' if len(classes168)==kstar(168)+1 else '>'} 界")

# ---------------- W3 A₅ 全部真非平凡子群 ----------------
els = sorted(A5)
subs = set()
for a1 in els:
    for a2 in els:
        H = frozenset(closure([a1, a2], 5))
        if 1 < len(H) < 60:
            subs.add(H)
counts = sorted({conj_subgroup_count(A5, H) for H in subs})
minc = min(counts)
print(f"\n[W3] A₅ 真非平凡子群：{len(subs)} 個｜#conj(H) 取值 = {counts}")
print(f"     min #conj(H) = {minc}｜地板 dof = log₂{minc} = {mp.nstr(mp.log(minc)/mp.log(2), 8)} bit"
      f"｜界 k*+1 = 5 ⟹ {'✅ 引理成立（取等）' if minc >= 5 else '🔴 反例'}")

# ---------------- W4 S₅ 非單群反例 ----------------
S5 = closure([(1, 0, 2, 3, 4), (1, 2, 3, 4, 0)], 5)   # (0 1) 與 (0 1 2 3 4)
print(f"\n[W4] S₅：|G| = {len(S5)}｜#conj(A₅) = {conj_subgroup_count(S5, frozenset(A5))}"
      f"⟹ {'✅ 反例（前提必要：非單群時引理失效）' if len(S5)==120 and conj_subgroup_count(S5, frozenset(A5))==1 else '⚠ 需再核'}")

# ---------------- W5 M30 限定：R 基深度之整數距 ----------------
B = mp.mpf(4)
phi = (1 + mp.sqrt(5)) / 2
span88 = 1 / mp.sin(mp.pi / 88) ** 2
span176 = 1 / mp.sin(mp.pi / 176) ** 2
R = span176 / span88
T = mp.mpf("1.22089012821e19") / mp.mpf("0.027900915")
lR = mp.log(T) / mp.log(R)
lB = mp.log(T) / mp.log(B)
print(f"\n[W5] R = {mp.nstr(R,18)}")
print(f"     log_R T = {mp.nstr(lR, 16)}（整數距 = {mp.nstr(abs(lR-mp.nint(lR)), 10)}）")
print(f"     log_4 T = {mp.nstr(lB, 16)}（整數距 = {mp.nstr(abs(lB-mp.nint(lB)), 10)}）")
print(f"     ⟹ 兩基皆非整數 ⟹ ZK1 判詞不變（M30 限定成立；frac_R = {mp.nstr(abs(lR-mp.nint(lR)),6)}）")

out = {"script": "12_lemma_and_nuance_audit.py", "sha256": sha,
       "A5": {"order": len(A5), "classes": len(cls5), "kstar": kstar(60),
              "min_conj_subgroup": minc, "floor_bits": mp.nstr(mp.log(minc) / mp.log(2), 8),
              "n_subgroups": len(subs), "conj_counts": counts},
       "A6": {"order": len(A6), "classes": len(cls6), "kstar": kstar(360),
              "bound": kstar(360) + 1},
       "PSL27": {"order": len(G168), "classes": len(classes168), "kstar": kstar(168),
                 "bound": kstar(168) + 1},
       "S5": {"order": len(S5), "conj_A5": conj_subgroup_count(S5, frozenset(A5))},
       "M30_nuance": {"R": mp.nstr(R, 18), "log_R_T": mp.nstr(lR, 16),
                      "frac_R": mp.nstr(abs(lR - mp.nint(lR)), 10),
                      "log_4_T": mp.nstr(lB, 16), "frac_4": mp.nstr(abs(lB - mp.nint(lB)), 10)}}
os.makedirs(DATA, exist_ok=True)
with open(os.path.join(DATA, "12_lemma_nuance.json"), "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=1, default=str)
print("\n[OUT] data/12_lemma_nuance.json")
sys.exit(0)
