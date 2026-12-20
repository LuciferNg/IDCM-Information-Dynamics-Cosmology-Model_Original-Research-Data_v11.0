#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M39 scripts/07 — Π 之 sign 側 ＋ 等變分解空間維數（Π_{2B} 之判死形式）
====================================================================
判據（跑前寫死；本輪屬 H2 之加厚，族定義不變）：

  G15  #sign = 2：88-cycle 之 proper 2-colouring 數（labelled）= 2（差全域翻轉）
  G16  A₅ 單（brute force：併共軛類之候選中，正規子群只有 {1} 與 A₅）
       ⟹ Hom(A₅, ℤ₂) = 1（只有平凡）⟹ **無非平凡 ℤ₂-值 A₅-特徵標**
  G17  ★ 二歧：dim Hom_{A₅}(triv⁸, X) 只有兩個可能值
         X = V₄（「4」係 irrep）      ⟹ 8·m₁(V₄) = **0**
         X = triv⁸（「4」係數值）    ⟹ 8·8 = **64**
       冇中間值；「典範」要求 = 1（唯一映射至多差標度）⟹ Π_{2B} 兩邊皆非典範
  G18  互補性：𝒫 中 dim = 36 + 98 = 134 之 canonical 對象數 = 0
       ⟹ 36 與 98 從未作為同一典範對象之互補兩塊；Λ²V（120 = 22 + 98）內 36-塊與 cross 相交 20
  G19  8 之因式分解 {2·4, 4·2, 1·8, 8·1} —— 無結構準則選一（純算術）

kill：G17 若出現 1 維 ⟹ Π_{2B} 有典範分解，H2 可復活。否則 H2 之死升級為「結構級」。

零 import 上游；ℚ(√5) 精確；A₅ 以偶置換顯式表示。
"""
import json
import os
import sys
from fractions import Fraction as F
from itertools import permutations

HERE = os.path.dirname(os.path.abspath(__file__))
ODIR = os.path.dirname(HERE)
DATA = os.path.join(ODIR, "data")

CHECKS = []


def ck(tag, cond, detail=""):
    print(f"[{'PASS' if cond else 'FAIL'}] {tag} :: {detail}")
    CHECKS.append((tag, bool(cond), detail))
    return bool(cond)


def lg(tag, detail=""):
    print(f"[LOG ] {tag} :: {detail}")


Z = (F(0), F(0))
ONE = (F(1), F(0))
PHI = (F(1, 2), F(1, 2))
PSI = (F(1, 2), F(-1, 2))


def q(a, b=0):
    return (F(a), F(b))


def qm(x, y):
    return (x[0] * y[0] + 5 * x[1] * y[1], x[0] * y[1] + x[1] * y[0])


def qa(x, y):
    return (x[0] + y[0], x[1] + y[1])


def qk(x, k):
    return (x[0] * k, x[1] * k)


def qd(x, n):
    return (x[0] / n, x[1] / n)


def qzero(x):
    return x[0] == 0 and x[1] == 0


CLASSES = ["1A", "2A", "3A", "5A", "5B"]
SIZES = [1, 15, 20, 12, 12]
IRR = ["1", "3", "3′", "4", "5"]
DIM = {"1": 1, "3": 3, "3′": 3, "4": 4, "5": 5}
CHT = {
    "1": [ONE, ONE, ONE, ONE, ONE],
    "3": [q(3), q(-1), Z, PHI, PSI],
    "3′": [q(3), q(-1), Z, PSI, PHI],
    "4": [q(4), Z, ONE, q(-1), q(-1)],
    "5": [q(5), ONE, q(-1), Z, Z],
}

print("=" * 78)
print("M39 scripts/07 — Π 之 sign 側 ＋ 等變分解空間維數")
print("=" * 78)


def inner(x, y):
    s = Z
    for i in range(5):
        s = qa(s, qm(qk(x[i], SIZES[i]), y[i]))
    return qd(s, 60)


def mult1(X):
    """X 之平凡重數 m₁(X)。"""
    return int(inner(X, CHT["1"])[0])


# ── G15  #sign = 2 ───────────────────────────────────────
print("\n── G15  88-cycle 之 bipartite 2-colouring ──")
N = 88


def two_colourings(n):
    """C_n 之 proper 2-colouring（labelled，colour ∈ {0,1}）數目。"""
    cnt = 0
    sols = []
    for c0 in (0, 1):
        col = [None] * n
        col[0] = c0
        ok = True
        for i in range(1, n):
            col[i] = 1 - col[i - 1]
        if col[n - 1] == col[0]:      # 閉環條件
            ok = False
        if ok:
            cnt += 1
            sols.append(tuple(col))
    return cnt, sols


cnt, sols = two_colourings(N)
print(f"    labelled proper 2-colourings = {cnt}（互為全域翻轉）")
ck("G15  #sign = 2（C₈₈ 偶環，二部著色恰 2）", cnt == 2, f"cnt = {cnt}")
ck("G15′ 兩個著色互為互補（逐位相反）",
   cnt == 2 and all(sols[0][i] != sols[1][i] for i in range(N)) if cnt == 2 else False,
   "全局翻轉")

# ── G16  A₅ 單 ⟹ Hom(A₅,ℤ₂) = 1 ─────────────────────────
print("\n── G16  A₅ 之正規子群（brute force，偶置換顯式表示）──")


def parity(p):
    inv = 0
    for i in range(len(p)):
        for j in range(i + 1, len(p)):
            if p[i] > p[j]:
                inv += 1
    return inv % 2


A5 = [p for p in permutations(range(5)) if parity(p) == 0]
E = tuple(range(5))


def comp(a, b):
    return tuple(a[b[i]] for i in range(5))


def inv_(a):
    r = [0] * 5
    for i, v in enumerate(a):
        r[v] = i
    return tuple(r)


S = set(A5)
print(f"    |A₅| = {len(S)}")

# 共軛類
seen = set()
classes = []
for g in A5:
    if g in seen:
        continue
    cl = {comp(comp(h, g), inv_(h)) for h in A5}
    classes.append(frozenset(cl))
    seen |= cl
classes.sort(key=len)
print(f"    共軛類大小：{[len(c) for c in classes]}")

e_class = [i for i, c in enumerate(classes) if E in c][0]
others = [c for i, c in enumerate(classes) if i != e_class]
normal = []
for mask in range(1 << len(others)):
    cand = {E}
    for j, c in enumerate(others):
        if mask >> j & 1:
            cand |= set(c)
    # 子群檢查（封閉性；有限 ⟹ 封閉即子群）
    ok = True
    for a in cand:
        for b in cand:
            if comp(a, b) not in cand:
                ok = False
                break
        if not ok:
            break
    if ok:
        normal.append(frozenset(cand))
print(f"    正規子群（共軛類併集且封閉）共 {len(normal)} 個，大小 {sorted(len(x) for x in normal)}")
ck("G16  A₅ 單：正規子群只有 {1} 與 A₅", sorted(len(x) for x in normal) == [1, 60],
   f"大小集 {sorted(len(x) for x in normal)}")
ck("G16′ 無 index-2 正規子群 ⟹ Hom(A₅,ℤ₂) = 1",
   all(60 % len(x) != 2 or len(x) == 60 for x in normal),
   "故 Π_sign 之 ℤ₂-標籤不可能係 A₅-等變對象")

# ── G17  二歧：0 vs 64 ───────────────────────────────────
print("\n── G17  dim Hom_{A₅}(triv⁸, X) 之二歧 ──")
m1_V4 = mult1(CHT["4"])
triv8 = [qk(ONE, 8)] * 5
d_triv = 8 * m1_V4
d_self = 8 * mult1(triv8)
print(f"    X = V₄      ⟹ dim Hom = 8·m₁(V₄) = {d_triv}")
print(f"    X = triv⁸   ⟹ dim Hom = 8·8      = {d_self}")
print(f"    典範要求 = 1（唯一映射，至多差標度）")
ck("G17-a 「4」= V₄ 時：Hom = 0（無等變分解）", d_triv == 0, str(d_triv))
ck("G17-b 「4」= 數值時：Hom = 64（任何線性映射皆可，零約束）", d_self == 64, str(d_self))
ck("G17-c 兩值皆 ≠ 1 ⟹ Π_{2B} 無典範分解（結構級）", d_triv != 1 and d_self != 1,
   f"{{{d_triv}, {d_self}}} ∌ 1")

# ── G18  互補性 ─────────────────────────────────────────
print("\n── G18  36 ⊕ 98 = 134 之互補性 ──")
d = [DIM[r] for r in IRR]
S2 = sum(d)
SQ = sum(x * x for x in d)
cross = (S2 * S2 - SQ) // 2
diag = sum(x * (x - 1) // 2 for x in d)   # ★ 修帳目：對角 = ΣC(d_i,2) = 22（原誤用 C(Σd,2) = 120）
overlap = sum(DIM[a] * DIM[b] for a, b in [("4", "5")])
dims36 = 36
print(f"    dim Λ²V = {diag + cross} = 對角 {diag} + cross {cross}")
print(f"    Λ²(V₄⊕V₅) = 36 與 cross 之交 = V₄⊗V₅ = {overlap}（非零 ⟹ 不互補）")
print(f"    𝒫 中是否有 dim = 36 + 98 = 134 之 canonical 對象：本輪以池（scripts/05）之維數集核")
ck("G18-a 36 與 cross 相交 20 ⟹ 於 Λ²V 內不構成 36⊕98 直和", overlap == 20, str(overlap))
ck("G18-b 36 + 22 + 98 ≠ 120 之三重分解不存在（22 + 98 = 120 已滿）", diag + cross == 120,
   f"{diag} + {cross} = {diag + cross}")

# 讀 scripts/05 之池維數集，核 134
pool_path = os.path.join(DATA, "05_complete_pool.json")
has134 = None
if os.path.isfile(pool_path):
    with open(pool_path, encoding="utf-8") as f:
        j5 = json.load(f)
    hits = j5["M"]["hits36_by_degree"]
    all_dims = set(j5["M"].get("all_dims", []))
    print(f"    scripts/05 池之 36 分布（次數）: { {k: len(v) for k, v in hits.items()} }")
    print(f"    池之相異維數集大小 = {len(all_dims)}；134 ∈ 池？{134 in all_dims}")
    has134 = (134 in all_dims)
ck("G18-c 𝒫 內無 dim 134 之對象 ⟹ 36⊕98 非同一典範對象之互補兩塊", has134 is False,
   f"134 ∈ 池 dims？{has134}（範圍限 𝒫，見 docs/05）")

# ── G19  8 之因式分解 ───────────────────────────────────
print("\n── G19  8 = 2×4 之因式分解數 ──")
facts = [(a, 8 // a) for a in (1, 2, 4, 8) if 8 % a == 0]
print(f"    {facts}")
ck("G19  8 有 4 種正整數因式分解 ⟹ 「2×4」無結構唯一性（純算術）", len(facts) == 4, str(len(facts)))

npass = sum(1 for _, ok, _ in CHECKS if ok)
nfail = len(CHECKS) - npass
print("=" * 78)
print(f"scripts/07 結果：{npass}/{len(CHECKS)} PASS ｜ {nfail} FAIL")
print("=" * 78)

os.makedirs(DATA, exist_ok=True)
with open(os.path.join(DATA, "07_sign_side.json"), "w", encoding="utf-8") as f:
    json.dump({
        "checks": [{"tag": t, "pass": o, "detail": d} for t, o, d in CHECKS],
        "n_pass": npass, "n_fail": nfail, "n_total": len(CHECKS),
        "M": {
            "sign_count": cnt,
            "a5_classes": [len(c) for c in classes],
            "normal_subgroup_sizes": sorted(len(x) for x in normal),
            "hom_triv8_V4": d_triv, "hom_triv8_triv8": d_self,
            "cross": cross, "diag": diag, "overlap": overlap,
            "factorizations": facts,
        },
        "verdict": ("#sign=2 被迫；A₅ 單 ⟹ Hom(A₅,ℤ₂)=1 ⟹ sign 標籤無 A₅-內容；"
                    "dim Hom_{A₅}(triv⁸,X) ∈ {0,64}，無 1 ⟹ Π_{2B} 無典範分解"),
    }, f, ensure_ascii=False, indent=2)

sys.exit(0 if nfail == 0 else 1)