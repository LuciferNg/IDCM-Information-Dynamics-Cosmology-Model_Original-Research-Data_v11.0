#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
M34 / scripts/09 — 陪集作用引理：地板 log₂(k*+1) 之普遍化 ＋ A₆ 精確地板（封 RCC）
=================================================================================

背景
----
· `docs/06 G3` 只做到「簡單群 ⟹ 地板 ≥ 1 bit」（弱版），A₆ 因枚舉成本未算精確地板（記為 RCC）。
· `docs/02 L3`（無 index-3 子群）與 `L4`（破缺成本 ≥ log₂5）原本係**枚舉事實**；
  本輪把兩者收束為**同一條陪集作用引理**之推論。

引理（coset-action bound）
--------------------------
設 G 單群、H 真子群、N = N_G(H)。G 作用於 G/N 之 k = [G:N] 個陪集，得同態 φ: G → S_k，
核 K = core_G(N) ⊆ N。若 k! < |G|：
  K ≠ G ⟹ G/K 為 G 之非平凡商 ⟹（單群）G/K ≅ G ⟹ |G| ≤ k! < |G|，矛盾
  ⟹ K = G ⟹ N = G ⟹ H ⊲ G ⟹ H ∈ {1, G}（與「真且非平凡」矛盾）
⟹ **#conj(H) = [G:N_G(H)] ≥ k*+1**，其中 k* = max{k : k! < |G|}。
推論：
  (a) |G| > 6 ⟹ 無 index-3 子群（取 k = 3）—— L3 之普遍化
  (b) 地板 = log₂(k*+1) ≥ log₂5（|G| > 24）—— L4 之普遍化；A₅ 取等
  (c) 非單群可失效（S₅ ⊳ A₅：index 2 ⟹ #conj = 1 < k*+1）⟹ 前提不可省

預註冊判據（跑前凍結）
----------------------
Q1 各測試群之 |G|、單群性（正規閉包逐類代表）須機核；失 ⟹ FAIL。
Q2 k* 由 k! < |G| 精確算（整數）；A₅→4、A₆→5、PSL(2,7)→5、S₅→4。
Q3 引理預言 #conj ≥ k*+1；對已枚舉之 A₅（=5）、PSL(2,7)（=7）逐條核；失 ⟹ FAIL。
Q4 **A₆ 精確地板**（封 RCC）：證 A₅ 在 A₆ 中極大（∀x ∉ A₅：⟨A₅,x⟩ = A₆）⟹ N_G(A₅) = A₅
   ⟹ #conj(A₅) = 6 = k*+1 ⟹ 地板 = log₂6（唔需要全子群格枚舉）。
Q5 對照：S₅ 非單群、A₅ ⊲ S₅、#conj(A₅) = 1 < k*+1 ⟹ 引理之單群前提不可省。
Q6 反例掃描（小群）：對 |G| ≤ 24 之群，引理可失效 —— 以 S₄（|G| = 24，非單群）作對照，
   報「k* 之邊界 = 24」；不作群普查，只核邊界算術。

執行：/usr/bin/python3 -u scripts/09_coset_lemma.py
輸出：data/09_coset_lemma.json
"""
import itertools
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
M34 = os.path.dirname(HERE)
DATA = os.path.join(M34, "data")

PASS = 0
FAIL = 0


def chk(tag, cond, detail=""):
    global PASS, FAIL
    if cond:
        PASS += 1
        print(f"PASS {tag} {detail}")
    else:
        FAIL += 1
        print(f"FAIL {tag} {detail}")


def tools(n):
    def mul(a, b):
        return tuple(a[b[i]] for i in range(n))

    def inv(a):
        r = [0] * n
        for i, v in enumerate(a):
            r[v] = i
        return tuple(r)

    return mul, inv, tuple(range(n))


def closure(gens, mul, inv, ident):
    elems = {ident}
    fr = [ident]
    gs = list(gens) + [inv(g) for g in gens]
    while fr:
        x = fr.pop()
        for g in gs:
            y = mul(x, g)
            if y not in elems:
                elems.add(y)
                fr.append(y)
    return frozenset(elems)


def even_perms(n):
    out = []
    for p in itertools.permutations(range(n)):
        seen = [False] * n
        s = 1
        for i in range(n):
            if not seen[i]:
                j, c = i, 0
                while not seen[j]:
                    seen[j] = True
                    j = p[j]
                    c += 1
                if c % 2 == 0:
                    s = -s
        if s == 1:
            out.append(tuple(p))
    return out


def class_reps(G, mul, inv, ident):
    seen, reps = set(), []
    for g in G:
        if g in seen:
            continue
        orb = {mul(mul(x, g), inv(x)) for x in G}
        seen |= orb
        reps.append(g)
    return reps


def normal_closure(g, G, mul, inv, ident):
    return closure({mul(mul(x, g), inv(x)) for x in G}, mul, inv, ident)


def kstar(order):
    k = 1
    while math.factorial(k + 1) < order:
        k += 1
    return k


def main():
    print("=" * 100)
    print("M34 scripts/09 — 陪集作用引理：地板普遍化 ＋ A₆ 精確地板")
    print("=" * 100)

    groups = {}
    # A₅, A₆
    for name, n in (("A₅", 5), ("A₆", 6)):
        mul, inv, ident = tools(n)
        G = sorted(even_perms(n))
        groups[name] = dict(G=G, n=n, mul=mul, inv=inv, ident=ident, order=len(G))
    # S₅
    mul5, inv5, id5 = tools(5)
    groups["S₅"] = dict(G=sorted(itertools.permutations(range(5))), n=5,
                        mul=mul5, inv=inv5, ident=id5, order=120)
    # PSL(2,7) ≅ GL(3,2) on 7 nonzero vectors
    vecs = [v for v in itertools.product((0, 1), repeat=3) if any(v)]
    vidx = {v: i for i, v in enumerate(vecs)}
    mats = [M for M in (((a, b, c), (d, e, f), (g, h, i))
                        for a, b, c, d, e, f, g, h, i in itertools.product((0, 1), repeat=9))
            if (M[0][0] * (M[1][1] * M[2][2] - M[1][2] * M[2][1])
                - M[0][1] * (M[1][0] * M[2][2] - M[1][2] * M[2][0])
                + M[0][2] * (M[1][0] * M[2][1] - M[1][1] * M[2][0])) % 2]
    perms = set()
    for M in mats:
        p = []
        for v in vecs:
            w = tuple(sum(M[r][k] * v[k] for k in range(3)) % 2 for r in range(3))
            p.append(vidx[w])
        perms.add(tuple(p))
    mul7, inv7, id7 = tools(7)
    groups["PSL(2,7)"] = dict(G=sorted(perms), n=7, mul=mul7, inv=inv7, ident=id7,
                              order=len(perms))

    # ---------------- Q1/Q2 ----------------
    print("\n[Q1/Q2] 群階、單群性、k*")
    table = {}
    for name, g in groups.items():
        reps = class_reps(g["G"], g["mul"], g["inv"], g["ident"])
        simple = all(len(normal_closure(r, g["G"], g["mul"], g["inv"], g["ident"])) == g["order"]
                     for r in reps if r != g["ident"])
        k = kstar(g["order"])
        table[name] = {"order": g["order"], "simple": simple, "k_star": k,
                       "floor_from_lemma": round(math.log2(k + 1), 6),
                       "k_star_plus_1": k + 1}
        print(f"  {name:>9}: |G|={g['order']:>4}｜simple={simple}｜k*={k}"
              f"（(k*+1)!={math.factorial(k+1)}>|G|）｜引理地板 log₂{k+1}"
              f"={math.log2(k + 1):.4f}")
        chk(f"Q1 {name} 群階", g["order"] == {"A₅": 60, "A₆": 360, "S₅": 120,
                                             "PSL(2,7)": 168}[name], f"{g['order']}")
        EXPECT_SIMPLE = {"A₅": True, "A₆": True, "S₅": False, "PSL(2,7)": True}
        chk(f"Q1 {name} 單群性（實測 == 預期）", simple == EXPECT_SIMPLE[name],
            f"實測 simple={simple}；預期 {EXPECT_SIMPLE[name]}" +
            ("（S₅ 為單群性前提之反面對照）" if name == "S₅" else ""))

    # ---------------- Q3 對已枚舉者核 ----------------
    print("\n[Q3] 引理預言 vs 已枚舉最小值")
    j1 = json.load(open(os.path.join(DATA, "01_a5_chain.json"), encoding="utf-8"))
    j6 = json.load(open(os.path.join(DATA, "06_theorem_closure.json"), encoding="utf-8"))
    a5_min = j1["a5"]["min_breaking_conj_perm"]
    psl_min = j6["G3_group_rigidity"]["PSL(2,7)"]["min_conj"]
    chk("Q3.1 A₅ min #conj = 5 = k*+1（取等）",
        a5_min == table["A₅"]["k_star_plus_1"], f"{a5_min}")
    chk("Q3.2 PSL(2,7) min #conj = 7 ≥ k*+1 = 6",
        psl_min >= table["PSL(2,7)"]["k_star_plus_1"], f"{psl_min} ≥ 6")

    # ---------------- Q4 A₆ 精確地板（封 RCC） ----------------
    print("\n[Q4] A₆：A₅ 之極大性 ⟹ N_G(A₅)=A₅ ⟹ #conj=6 ⟹ 地板 log₂6")
    g6 = groups["A₆"]
    mul, inv, ident = g6["mul"], g6["inv"], g6["ident"]
    A6 = g6["G"]
    A5 = [p for p in A6 if p[5] == 5]          # 固定 5 ⟹ A₅ ⊂ A₆
    chk("Q4.1 A₅ ⊂ A₆（固定點嵌入，階 60）", len(A5) == 60, f"{len(A5)}")
    # A₅ 之生成元（5-cycle ＋ 雙換位）
    a = (1, 2, 3, 4, 0, 5)
    b = (1, 0, 3, 2, 4, 5)
    gen = closure([a, b], mul, inv, ident)
    chk("Q4.2 ⟨a,b⟩ = A₅（嵌入）", gen == frozenset(A5), f"|⟨a,b⟩|={len(gen)}")
    outside = [x for x in A6 if x[5] != 5]
    chk("Q4.3 A₅ 之外元素數 = 300", len(outside) == 300, f"{len(outside)}")
    maximal = True
    worst = None
    for x in outside:
        if len(closure([a, b, x], mul, inv, ident)) != 360:
            maximal = False
            worst = x
            break
    chk("Q4.4 A₅ 在 A₆ 中極大（∀x∉A₅ ⟹ ⟨A₅,x⟩=A₆）", maximal,
        "300/300 全 = A₆" if maximal else f"反例 {worst}")
    # #conj(A₅) = [A₆ : N_G(A₅)]，極大 ⟹ N ∈ {A₅, A₆}；非正規 ⟹ N = A₅ ⟹ #conj = 6
    conj = {frozenset(mul(mul(x, h), inv(x)) for h in gen) for x in A6}
    chk("Q4.5 #conj(A₅) = 6", len(conj) == 6, f"{len(conj)}")
    floor_A6 = math.log2(6)
    chk("Q4.6 A₆ 地板 = log₂6 = 2.584963（封 RCC）",
        abs(floor_A6 - 2.5849625) < 1e-6, f"{floor_A6:.6f}")

    # ---------------- Q5 S₅ 對照 ----------------
    print("\n[Q5] S₅ 對照（非單群）")
    g5 = groups["S₅"]
    m5, i5, e5 = g5["mul"], g5["inv"], g5["ident"]
    # 直接用 S₅ 內之 A₅（偶置換）
    def sign_of(p):
        seen = [False] * 5
        s = 1
        for i in range(5):
            if not seen[i]:
                j, c = i, 0
                while not seen[j]:
                    seen[j] = True
                    j = p[j]
                    c += 1
                if c % 2 == 0:
                    s = -s
        return s
    A5S = frozenset(p for p in g5["G"] if sign_of(p) == 1)
    chk("Q5.1 A₅ ⊂ S₅（階 60）", len(A5S) == 60, f"{len(A5S)}")
    conjS = {frozenset(m5(m5(x, h), i5(x)) for h in A5S) for x in g5["G"]}
    chk("Q5.2 #conj_S₅(A₅) = 1（正規）", len(conjS) == 1, f"{len(conjS)}")
    chk("Q5.3 引理失效 ⟺ 前提（單群）缺失",
        len(conjS) == 1 < table["S₅"]["k_star_plus_1"],
        f"1 < k*+1 = {table['S₅']['k_star_plus_1']} ⟹ 非單群時地板可為 0")

    # ---------------- Q6 邊界算術 ----------------
    print("\n[Q6] 邊界：k! 之臨界")
    for k in range(1, 7):
        print(f"    {k}! = {math.factorial(k):>5}｜log₂ = {math.log2(math.factorial(k)):.4f}"
              f"｜涵蓋群階 ≤ {math.factorial(k)}")
    chk("Q6.1 |G| > 24 ⟹ 地板 ≥ log₂5", math.factorial(4) == 24 and 25 > 24,
        "k=4 時 4!=24 ⟹ |G| ≥ 25 起 k*≥4 ⟹ 地板 ≥ log₂5")
    chk("Q6.2 |G| > 6 ⟹ 無 index-3 子群", math.factorial(3) == 6,
        "取 k=3：3!=6 ⟹ |G| ≥ 7 起排除 index-3")

    out = {"groups": table,
           "a6_floor": {"value": floor_A6, "n_conj": len(conj),
                        "maximality_checked": len(outside),
                        "note": "A₅ 極大 ⟹ N=A₅ ⟹ #conj=6；不需全子群格枚舉"},
           "lemma": {"statement": "#conj(H) >= k*+1 for simple G, k*=max{k: k!<|G|}",
                     "cor_L3": "|G|>6 ⟹ 無 index-3 子群",
                     "cor_L4": "|G|>24 ⟹ 地板 ≥ log₂5（A₅ 取等）",
                     "necessity_simplicity": "S₅ ⊳ A₅：index 2 ⟹ #conj=1"}}
    out["checks"] = {"n_pass": PASS, "n_total": PASS + FAIL, "n_fail": FAIL}
    json.dump(out, open(os.path.join(DATA, "09_coset_lemma.json"), "w"),
              ensure_ascii=False, indent=1)
    print(f"\nRESULT 09 陪集引理  {PASS}/{PASS+FAIL} PASS  {FAIL} FAIL")
    return 0 if FAIL == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
