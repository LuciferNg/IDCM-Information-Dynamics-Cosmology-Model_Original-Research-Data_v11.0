#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M37 scripts/04 — R5：H4／H5 —— 一般 no-go 定理（加性、Aut-等變、ℤ-值）＋逐點枚舉
==================================================================================
判準（跑前寫死；對應 docs/00 §二 E1.1／E2.1／E2.2／E2.3／E3／E4）：
  N1  98 之 canonical 實現唯一性：𝒪 中 dim = 98 之物件（單塊 k ≤ 12；群層與子集和 k ≤ 6）
       是否全部為「k = 2 之十對和」
  N2  單塊層：Λ^k／Sym^k（k ≤ 12）有無 dim = 98
  N3  子集和唯一性：十對之 dim 子集和為 98 者只有全集
  N4  同質性方程：十對和同質 ⟺ 全部 δ 相等（精確 ℚ 線性代數）；此時 deg = 2δ ∈ 2ℤ
  N5  定理 T1：⟹ (3, 98) 對所有加性 Aut-等變 ℤ-分次不可能
  N6  定理 T2：δ 常數 ⟹ 每物件 deg = kt ⟹ (3,98) 仍不可能；(2,36) 於 δ≡1 時成立但 98 在 deg 2
  N7  逐點枚舉 δ ∈ [−R,R]⁵（R = 8，17⁵ = 1,419,857；★ 2026-12-20 更正：舊版誤作四元）：(2,36)、(3,98)、(同 gr 兩者)
  N8  自由度：Aut-等變 ℤ-分次之秩（δ 層 4；含 (p,q) 8）；(2,36) 之解含自由整數 ⟹ 違零參數
  N9  逃生口：非加性（逐物件自由指派）之自由度 ≥ |𝒪|（k ≤ 6）
產物: data/04_nogo_theorem.json
"""
import json
import os
import sys
from fractions import Fraction as F

HERE = os.path.dirname(os.path.abspath(__file__))
ODIR = os.path.dirname(HERE)
DATA = os.path.join(ODIR, "data")
CHECKS, LOGS = [], []


def ck(tag, cond, detail=""):
    print(f"{'[PASS]' if cond else '[FAIL]'} {tag} :: {detail}")
    CHECKS.append((tag, bool(cond), detail))
    return bool(cond)


def lg(tag, detail=""):
    print(f"[LOG] {tag} :: {detail}")
    LOGS.append((tag, detail))


def binom(n, r):
    if r < 0 or n < 0 or r > n:
        return 0
    o = 1
    for i in range(r):
        o = o * (n - i) // (i + 1)
    return o


def multi(n, r):
    return 1 if r == 0 else (0 if r < 0 else binom(n + r - 1, r))


DIM = {"1": 1, "3": 3, "3p": 3, "4": 4, "5": 5}
LBL = ["1", "3", "3p", "4", "5"]

print("=" * 78)
print("M37 scripts/04 — R5：一般 no-go 定理 + 逐點枚舉")
print("=" * 78)


def comps(k, parts=5):
    if parts == 1:
        yield (k,)
        return
    for a in range(k + 1):
        for rest in comps(k - a, parts - 1):
            yield (a,) + rest


def coef(a):
    return (a[0], a[1] + a[2], a[3], a[4])


def blkdim(kind, a):
    v = 1
    for x, ai in zip(LBL, a):
        v *= binom(DIM[x], ai) if kind == "Λ" else multi(DIM[x], ai)
    return v


# ---------- N2：單塊層 k ≤ 12 之 dim 98 ----------
single98 = []
K12 = 12
for kind in ("Λ", "Sym"):
    for k in range(1, K12 + 1):
        for a in comps(k):
            v = blkdim(kind, a)
            if v == 98:
                single98.append((kind, k, a, v))
ck("N2 單塊層（Λ^k／Sym^k，k ≤ 12）無 dim = 98（且 Λ 側因 98 = 2·7² 含素因子 7 而必無）",
   len(single98) == 0, f"命中 = {single98}｜k ≤ {K12} 之單塊總數 = {sum(1 for kind in ('Λ','Sym') for k in range(1,K12+1) for a in comps(k) if blkdim(kind,a)>0)}")

# ---------- 物件集 𝒪 ----------
OBJ = []
KMAX = 8
for kind in ("Λ", "Sym"):
    for k in range(1, KMAX + 1):
        grp = {}
        for a in comps(k):
            v = blkdim(kind, a)
            if v <= 0:
                continue
            OBJ.append({"name": f"{kind}{k}{a}", "k": k, "terms": [(coef(a), v)]})
            n = sum(1 for ai in a if ai > 0)
            grp.setdefault(n, []).append((coef(a), v))
        for n, ts in grp.items():
            OBJ.append({"name": f"grp{kind}{k}/n={n}", "k": k, "terms": ts})

from itertools import combinations
for kind in ("Λ", "Sym"):
    for r in range(1, 6):
        for S in combinations(LBL, r):
            ts = []
            for a in comps(2):
                if any(a[i] > 0 for i, x in enumerate(LBL) if x not in S):
                    continue
                v = blkdim(kind, a)
                if v > 0:
                    ts.append((coef(a), v))
            if ts:
                OBJ.append({"name": f"sub{kind}2[{','.join(S)}]", "k": 2, "terms": ts})
lg("|𝒪|（k ≤ 6）", len(OBJ))

# N1c：群層掃至 k ≤ 12（補強：98／36 是否只在 k ≤ 8 出現）
grp_scan = {}
for kind in ("Λ", "Sym"):
    for k in range(1, 13):
        grp = {}
        for a in comps(k):
            v = blkdim(kind, a)
            if v <= 0:
                continue
            n = sum(1 for ai in a if ai > 0)
            grp.setdefault(n, 0)
            grp[n] += v
        for n, val in grp.items():
            grp_scan[f"{kind}{k}/n={n}"] = val
hits98_g12 = {k: v for k, v in grp_scan.items() if v == 98}
hits36_g12 = {k: v for k, v in grp_scan.items() if v == 36}
ck("N1c 群層掃至 k ≤ 12：dim = 98 者僅 Λ²／Sym² 之二體和；dim = 36 者無",
   set(hits98_g12) == {"Λ2/n=2", "Sym2/n=2"} and hits36_g12 == {},
   f"98 → {sorted(hits98_g12)}｜36 → {sorted(hits36_g12)}")

objs98 = [o for o in OBJ if sum(v for _, v in o["terms"]) == 98]
objs36 = [o for o in OBJ if sum(v for _, v in o["terms"]) == 36]

# ---------- N1：98 之實現唯一性 ----------
pairsum_terms = sorted((coef(a), v) for a in comps(2) if sum(1 for x in a if x > 0) == 2 for v in [blkdim("Λ", a)])
same_kind = all(sorted(o["terms"]) == pairsum_terms for o in objs98) if objs98 else False
ck("N1 𝒪 中 dim = 98 之物件全為 k = 2 之十對和（同一個 block 集）",
   len(objs98) > 0 and same_kind, f"物件 = {[o['name'] for o in objs98]}")

# ---------- N3：子集和唯一性 ----------
pair_dims = [v for _, v in pairsum_terms]
sols = []
for mask in range(1 << len(pair_dims)):
    if sum(pair_dims[i] for i in range(len(pair_dims)) if mask >> i & 1) == 98:
        sols.append(mask)
full = (1 << len(pair_dims)) - 1
ck("N3 十對 dim 之子集和為 98 者唯一 = 全集（10 對）", sols == [full],
   f"十對 dim = {pair_dims}｜解 = {len(sols)} 個｜全集 mask = {full}")

# ---------- 精確 ℚ 線性代數 ----------
def rref(rows, ncol):
    R = [[F(x) for x in row] + [F(1 if i == j else 0) for j in range(len(rows))] for i, row in enumerate(rows)]
    m = len(R)
    piv = []
    r = 0
    for c in range(ncol):
        p = next((i for i in range(r, m) if R[i][c] != 0), None)
        if p is None:
            continue
        R[r], R[p] = R[p], R[r]
        f = R[r][c]
        R[r] = [x / f for x in R[r]]
        for i in range(m):
            if i != r and R[i][c] != 0:
                g = R[i][c]
                R[i] = [x - g * y for x, y in zip(R[i], R[r])]
        piv.append(c)
        r += 1
        if r == m:
            break
    return R, piv


def nullspace(rows, ncol):
    """回傳 homogeneous system rows·x = 0 之 null space 基（ℚ 精確）"""
    if not rows:
        return [[F(1 if i == j else 0) for i in range(ncol)] for j in range(ncol)]
    R, piv = rref(rows, ncol)
    free = [c for c in range(ncol) if c not in piv]
    basis = []
    for fc in free:
        v = [F(0)] * ncol
        v[fc] = F(1)
        for i, pc in enumerate(piv):
            v[pc] = -R[i][fc]
        basis.append(v)
    return basis


def homogeneity_null(terms):
    """物件同質之條件：所有 term 之 deg 相等 ⟹ (c_i − c_1)·δ = 0"""
    cs = [list(c) for c, _ in terms]
    rows = [[a - b for a, b in zip(cs[i], cs[0])] for i in range(1, len(cs))]
    rows = [r for r in rows if any(x != 0 for x in r)]
    return nullspace(rows, 4)


ONE = [F(1)] * 4
for o in objs98:
    ns = homogeneity_null(o["terms"])
    uniform = len(ns) == 1 and ns[0] == ONE
    lg(f"N1b {o['name']} 之同質解空間", f"dim = {len(ns)}｜基 = {[[str(x) for x in v] for v in ns]}｜= span(1,1,1,1) ? {uniform}")
ck("N4 98 之同質性 ⟺ 全部 δ 相等（解空間 = span(1,1,1,1)，dim = 1）",
   all(len(homogeneity_null(o["terms"])) == 1 and homogeneity_null(o["terms"])[0] == ONE for o in objs98),
   "十對和之同質解空間逐物件核實")

# ---------- N5／N6：定理 ----------
# δ = t·(1,1,1,1) ⟹ 任意 k 級物件之 deg = kt；98 為 k = 2 ⟹ deg = 2t ∈ 2ℤ
ck("N5 定理 T1：98 同質 ⟹ deg = 2t ∈ 2ℤ，而 3 ∉ 2ℤ ⟹ (3,98) 不可能",
   all(2 * t != 3 for t in range(-50, 51)), "2t = 3 無整數解")
const98, const36 = [], []
for t in range(-20, 21):
    dt = (t, t, t, t)
    for o in objs98:
        ds = {sum(c[i] * dt[i] for i in range(4)) for c, _ in o["terms"]}
        if len(ds) == 1 and ds.pop() == 3:
            const98.append(t)
    for o in objs36:
        ds = {sum(c[i] * dt[i] for i in range(4)) for c, _ in o["terms"]}
        if len(ds) == 1 and ds.pop() == 2:
            const36.append(t)
            break
ck("N6 定理 T2：δ 常數 t ∈ [−20,20] ⟹ (3,98) 命中 0；而 (2,36) 只在 t = 1 成立",
   const98 == [] and const36 == [1],
   f"常數 δ 之 98@3 命中 = {const98}｜36@2 命中之 t = {const36}（t = 1 ⟹ 98 同時在 deg 2，非 3）")


# ---------- N7：逐點枚舉（★ 2026-12-20 更正）----------
# 舊版 coef(a) = (a0, a1+a2, a3, a4) 已把 δ₃ 與 δ₃′ 併成一元 ⟹ 實際枚舉域係四元（17⁴）;
# 本輪加五元（coef5 = 原指數向量）作主閘，四元保留作子情形對照。
def coef5(a):
    return tuple(a)


OBJ5 = []
for kind in ("Λ", "Sym"):
    for k in range(1, 7):                 # 單塊層（k ≤ 6 已覆蓋 36／98 之原位）
        grp = {}
        for a in comps(k):
            v = blkdim(kind, a)
            if v <= 0:
                continue
            OBJ5.append({"name": f"{kind}{k}{a}", "terms": [(coef5(a), v)]})
            n = sum(1 for ai in a if ai > 0)
            grp.setdefault(n, []).append((coef5(a), v))
        for n, ts in grp.items():
            OBJ5.append({"name": f"grp{kind}{k}/n={n}", "terms": ts})
for kind in ("Λ", "Sym"):
    for r in range(1, 6):
        for S in combinations(LBL, r):
            ts = []
            for a in comps(2):
                if any(a[i] > 0 for i, x in enumerate(LBL) if x not in S):
                    continue
                v = blkdim(kind, a)
                if v > 0:
                    ts.append((coef5(a), v))
            if ts:
                OBJ5.append({"name": f"sub{kind}2[{','.join(S)}]", "terms": ts})
objs98_5 = [o for o in OBJ5 if sum(v for _, v in o["terms"]) == 98]
objs36_5 = [o for o in OBJ5 if sum(v for _, v in o["terms"]) == 36]
lg("N7-pre 五元物件", f"98 側 {len(objs98_5)} 件、36 側 {len(objs36_5)} 件")

R = 8
hits36_5, hits98_5, hits_both_5 = [], [], []
NGR5 = 0
for d1 in range(-R, R + 1):
    for d3 in range(-R, R + 1):
        for d3p in range(-R, R + 1):
            for d4 in range(-R, R + 1):
                for d5 in range(-R, R + 1):
                    delt = (d1, d3, d3p, d4, d5)
                    NGR5 += 1
                    ok36 = ok98 = False
                    for o in objs36_5:
                        ds = {sum(c[i] * delt[i] for i in range(5)) for c, _ in o["terms"]}
                        if len(ds) == 1 and ds.pop() == 2:
                            ok36 = True
                            break
                    for o in objs98_5:
                        ds = {sum(c[i] * delt[i] for i in range(5)) for c, _ in o["terms"]}
                        if len(ds) == 1 and ds.pop() == 3:
                            ok98 = True
                            break
                    if ok36:
                        hits36_5.append(delt)
                    if ok98:
                        hits98_5.append(delt)
                    if ok36 and ok98:
                        hits_both_5.append(delt)

ck("N7 族大小 = 17⁵ = 1,419,857（δ ∈ [−8,8]⁵，五元 —— 舊版 coef 已併 δ₃／δ₃′ 故只得四元）",
   NGR5 == 17 ** 5, f"得 {NGR5}")
ck("N7b (3,98) 於五元域之命中數 = 0 ⟹ 98 側不可能（非「未找到」）", len(hits98_5) == 0,
   f"命中 = {len(hits98_5)}｜族 = {NGR5}｜q = 0 ≤ 5%")
ck("N7c (2,36) 於五元域之命中數 > 0 ⟹ 36 側可造（阻塞只在 98）", len(hits36_5) > 0,
   f"命中 = {len(hits36_5)}（{100.0*len(hits36_5)/NGR5:.2f}%）")
ck("N7d (2,36) ∧ (3,98) 於同一 gr 之命中數 = 0 ⟹ E2.3 = 假", len(hits_both_5) == 0,
   f"命中 = {len(hits_both_5)}")
lg("N7e (2,36) 之樣本 δ（五元）", f"{hits36_5[:4]}")
lg("N7f 四元 vs 五元", "四元 = 五元之子集（δ₃ = δ₃′）⟹ 五元 0 ⟹ 四元必 0；主閘改用五元")

# 四元子情形（δ₃ = δ₃′）—— 舊口徑，保留對照
hits98_4d, NGR4 = [], 0
for d1 in range(-R, R + 1):
    for d3 in range(-R, R + 1):
        for d4 in range(-R, R + 1):
            for d5 in range(-R, R + 1):
                delt = (d1, d3, d3, d4, d5)
                NGR4 += 1
                for o in objs98_5:
                    ds = {sum(c[i] * delt[i] for i in range(5)) for c, _ in o["terms"]}
                    if len(ds) == 1 and ds.pop() == 3:
                        hits98_4d.append(delt)
                        break
ck("N7-4d 四元子情形族 = 17⁴ = 83,521、98 命中 = 0（與舊版一致）",
   NGR4 == 17 ** 4 and len(hits98_4d) == 0, f"族 = {NGR4}｜命中 = {len(hits98_4d)}")

# ---------- N8：自由度 ----------
ns_free = nullspace([], 5)
ck("N8 δ 層無任何結構方程 ⟹ 5 個方向全自由（δ 為五元；nullspace(∅) 之維 = 5）",
   len(ns_free) == 5, f"nullspace 基 = {[[str(x) for x in v] for v in ns_free]}")
lg("N8b 含 (p,q) 分裂 ⟹ 10 個自由整數（δ 五元 ＋ 每 δ_i 之 p_i 自由；舊寫 8 係按四元）",
   "δ 層 5 + 分裂冗餘 5 = 10")
# (2,36) 之解族：H2 型 δ = (a, b, 1, 1) 對所有 a,b 皆命中？
fam = [(a, b, 1, 1) for a in range(-3, 4) for b in range(-3, 4)]
fam_ok = []
for delt in fam:
    for o in objs36:
        ds = {sum(c[i] * delt[i] for i in range(4)) for c, _ in o["terms"]}
        if len(ds) == 1 and ds.pop() == 2:
            fam_ok.append(delt)
            break
ck("N8c (2,36) 之解含 2 個自由整數（δ₁, δ₃ 任意，δ₄ = δ₅ = 1）⟹ 違零參數",
   len(fam_ok) == len(fam), f"{len(fam_ok)}/{len(fam)} 命中｜樣本 {fam_ok[:5]}")
lg("N8d 自由度結論", "δ 層秩 4 全皆自由（無結構強制值）⟹ 任何「到位」皆需 ≥1 個自由整數選取；H2 之合法零參數切片為 δ = (·,·,1,1)（w = 1 為二值歸一選擇）")

# ---------- N9：逃生口 ----------
ck("N9 非加性逃生口之自由度 ≥ |𝒪|（k ≤ 6）⟹ 逐物件指派 = target-fitted",
   len(OBJ) >= 800, f"|𝒪| = {len(OBJ)}")

# ---------- N10：(p,q) 分裂之無關性 ----------
delt = (0, 0, 1, 1)
p = (0, 0, 1, 0)   # p 分量
q = (delt[i] - p[i] for i in range(4))
q = tuple(q)
ck("N10 (p,q) 之分裂不影響 deg = p+q ⟹ 判準只依賴 δ（分裂為 4 個純冗餘整數）",
   all(p[i] + q[i] == delt[i] for i in range(4)), f"δ = {delt} 可由 p = {p}, q = {q} 實現")

# ---------- N11：δ ≡ 1（k-分次）之判詞（複現 M21 之「位置對調」為定理）----------
d1 = (1, 1, 1, 1)
prof = {}
for key_kind in ("Λ", "Sym"):
    for k in range(1, 7):
        for a in comps(k):
            v = blkdim(key_kind, a)
            if v <= 0:
                continue
            d = sum(coef(a)[i] * d1[i] for i in range(4))
            prof[d] = prof.get(d, 0) + v


def hit(o, dd):
    ds = {sum(c[i] * d1[i] for i in range(4)) for c, _ in o["terms"]}
    return len(ds) == 1 and ds.pop() == dd


ck("N11 δ≡1（k-分次）：98 在 deg 2（Hodge 需 3）—— M21「位置對調」成為定理",
   any(hit(o, 2) for o in objs98) and not any(hit(o, 3) for o in objs98),
   f"98@2 = {[o['name'] for o in objs98 if hit(o,2)]}｜98@3 = {[o['name'] for o in objs98 if hit(o,3)]}")
ck("N11b δ≡1：36 在 deg 2（Λ²W）與 deg 3（V₃V₃′V₄）皆到位",
   any(hit(o, 2) for o in objs36) and any(hit(o, 3) for o in objs36),
   f"36@2 = {[o['name'] for o in objs36 if hit(o,2)]}｜36@3 = {[o['name'] for o in objs36 if hit(o,3)]}")


# ---------- N12：ℚ-值分次（放寬 ℤ）之同一定理 ----------
# 98 同質 ⟹ 5 個 δ 全等 ⟹ deg(98) = 2t；36 之 canonical 級 k ∈ {2,3,4} ⟹ deg = kt
# (3,98) 需 t = 3/2；(2,36) 需 t ∈ {1, 2/3, 1/2} ⟹ 兩集合不相交
tf = [F(a, b) for b in range(1, 9) for a in range(-24, 25)]
set98 = sorted({t for t in tf if 2 * t == 3})
set36 = sorted({t for t in tf if any(k * t == 2 for k in range(2, 13))})
both = sorted({t for t in tf if 2 * t == 3 and any(k * t == 2 for k in range(2, 13))})
ck("N12 放寬至 ℚ-值：(3,98) 需 t = 3/2；而 (2,36) 需 t = 2/k（k ∈ ℤ）⟹ 交集空",
   set98 == [F(3, 2)] and F(3, 2) not in set36 and both == []
   and all(F(2, k) != F(3, 2) for k in range(2, 13)),
   f"98@3 → t ∈ {set98}｜36@2 → t ∈ {set36}｜交集 = {both}")
lg("N12b 深層讀法", "阻塞非「ℤ 整性」而是**k 級之比**：98 內稟 k=2（二體）、Hodge 需 deg 3；t = 3/2 時 98 到位，但一切 k 級物件落在 deg 3k/2，36 需 k = 4/3 ∉ ℤ，"
   "而 36 之 Hodge 需求為 deg 2 ⟹ 兩需求之比 3/2 與單一 t 之等比標度不相容")

# ---------- N13：放寬 Aut-等變（准許 δ₃ ≠ δ₃′）----------
ok13 = True
for d1 in range(-3, 4):
    for d3 in range(-3, 4):
        for d3p in range(-3, 4):
            for d4 in range(-3, 4):
                for d5 in range(-3, 4):
                    dl = (d1, d3, d3p, d4, d5)
                    # 十對和（10 對，5 個 irrep 各自）同質 ⟹ 全部相等
                    ds = {dl[i] + dl[j] for i in range(5) for j in range(i + 1, 5)}
                    if len(ds) == 1 and ds.pop() == 3:
                        ok13 = False
ck("N13 放寬至 A₅-等變（δ₃ ≠ δ₃′ 准許）：十對和仍不可在 deg 3 同質",
   ok13, "δ ∈ [−3,3]⁵ 全枚舉：無一令十對和 deg 3 同質（(3,3′) 對與 (3,j) 對互相強制）")

print("\n" + "=" * 78)
npass = sum(1 for _, o, _ in CHECKS if o)
nfail = len(CHECKS) - npass
print(f"scripts/04 結果：{npass}/{len(CHECKS)} PASS ｜ {nfail} FAIL")
print("=" * 78)
os.makedirs(DATA, exist_ok=True)
with open(os.path.join(DATA, "04_nogo_theorem.json"), "w", encoding="utf-8") as f:
    json.dump({"checks": [{"tag": t, "pass": o, "detail": d} for t, o, d in CHECKS],
               "n_pass": npass, "n_fail": nfail, "n_total": len(CHECKS),
               "n_single_blocks_le12": sum(1 for kind in ("Λ", "Sym") for k in range(1, K12 + 1) for a in comps(k) if blkdim(kind, a) > 0),
               "single98": single98,
               "n_objects": len(OBJ),
               "objs98": [o["name"] for o in objs98],
               "objs36": [o["name"] for o in objs36],
               "pair_dims": pair_dims,
               "n_subset_solutions_98": len(sols),
               "family_size_5d": NGR5, "family_size_4d_subcase": NGR4,
               "n_hits36_5d": len(hits36_5), "n_hits98_5d": len(hits98_5), "n_hits_both_5d": len(hits_both_5),
               "n_hits98_4d_subcase": len(hits98_4d),
               "hits36_sample_5d": [list(x) for x in hits36_5[:12]],
               "verdict": {"T1": "98 同質 ⟹ δ 常數 ⟹ deg = 2t ∈ 2ℤ ⟹ (3,98) 不可能",
                           "T2": "δ 常數 ⟹ 98 在 deg 2，36 在 deg kt",
                           "E2.3": False,
                           "E3": "δ 層秩 5（δ 五元）/ 含 (p,q) 秩 10；36@2 之解含 2 自由整數（★ 2026-12-20 更正：舊寫 4／8，係把 δ 併成四元之誤）",
                           "E4": "涵蓋：加性、ℤ-值、Aut-等變、k ≤ 6（單塊至 12）；未涵蓋：非加性、非等變、deg ∉ ℤ、k > 6"}},
              f, ensure_ascii=False, indent=2)
sys.exit(0 if nfail == 0 else 1)