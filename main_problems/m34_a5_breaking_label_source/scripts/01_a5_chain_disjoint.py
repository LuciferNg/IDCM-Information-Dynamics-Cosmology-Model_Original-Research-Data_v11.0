#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
M34 / scripts/01 — A₅ 與鏈載體之【代數不相交】＋ 破缺成本下界（純精確群論）
========================================================================

預註冊判據（跑前凍結；本檔於**首次執行前**修訂過一次 Q4.b 之措辭，見下註）
------------------------------------------------------------------------
Q1  A₅ 精確置換群：|G| = 60、階分佈 {1:1, 2:15, 3:20, 5:24}、換位子群 = G（完美）、
    正規子群只 2 個（單群）。任一項失 ⟹ FAIL（其後判詞全部失效）。
Q2  子群枚舉（兩生成元閉包完備）：總數 = 59；階多重集 {1:1, 2:15, 3:10, 4:5, 5:6, 6:10, 10:6, 12:5, 60:1}。
Q3  **無 index 3 子群**（等價：無階 20 子群）。若存在 ⟹ 「3 世代 = A₅ 軌道」可能成立
    ⟹ L3 引理失效 ⟹ FAIL（必須改判）。
Q4  置換層：非平凡子群共軛類之共軛數最小值 = 5 ⟹ 任何「揀代表」之 A₅ 破缺 dof ≥ log₂5。
    ★ 註（修訂留痕）：初稿誤寫「表徵層最小 = log₂10」（手算漏 χ₃|Z₅ = triv ⊕ 2-dim）。
    修訂為**定理級判據**「凡 χ₃ 含 H-不變線之 H，其共軛數 ≥ 5」，實際最小值由機算記錄
    （不預設數值）。修訂發生於任何執行之前，屬合法預註冊調整。
Q4.b χ₃ 表（標準 A₅ 表，輸入）必須**通過全部正交關係**（精確 ℚ(√5) 算）：行正交、列正交、
    Σd² = 60。失 ⟹ FAIL（表不可用）。
Q5  `Aut(C_88)` 恰 = D_88（階 176）；元素階 ⊆ {1,2,4,8,11,22,44,88}，**無 3、無 5**
    ⟹ `Hom(A₅, Aut(C_88)) = 1`（A₅ 單群 ＋ 60 ∤ 176）。
Q6  44 點 A₅-集之軌道分解多重集數 = 249（M21 `BR1` 之外部宣稱，本輪獨立重算）；
    並計其相異實現數（決定「計數恆等式能固定幾多」）。
Q7  `CA1` 重現：整數 d_i ≥ 1、5 件、Σd² = 60、Σd = 16 ⟹ 解集唯一 = {1,3,3,4,5}；
    並核 Σd(d−1) = 44。

判死規則（事前寫死）
--------------------
· Q3／Q5 任一失 ⟹ 本 M 核心判詞（載體不相交 ＋ 破缺成本 ≥ log₂5）作廢 ⟹ 全 M 判 partial。
· Q1／Q2／Q4.b／Q6／Q7 屬重現閘；失 ⟹ 先修，不得寫 docs。

執行：/usr/bin/python3 scripts/01_a5_chain_disjoint.py
輸出：data/01_a5_chain.json
"""
import itertools
import json
import math
import os
import sys
from fractions import Fraction

HERE = os.path.dirname(os.path.abspath(__file__))
M34 = os.path.dirname(HERE)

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


# ------------------------------------------------ ℚ(√5) 精確算
def q5(a, b):
    return (Fraction(a), Fraction(b))

Q5_ZERO = q5(0, 0)


def q5_add(x, y):
    return (x[0] + y[0], x[1] + y[1])


def q5_sub(x, y):
    return (x[0] - y[0], x[1] - y[1])


def q5_mul(x, y):
    # (a+b√5)(c+d√5) = (ac+5bd) + (ad+bc)√5
    return (x[0] * y[0] + 5 * x[1] * y[1], x[0] * y[1] + x[1] * y[0])


def q5_iszero(x):
    return x[0] == 0 and x[1] == 0


def q5_str(x):
    a, b = x
    if b == 0:
        return f"{a}"
    return f"{a} + {b}√5"


PHI = q5(Fraction(1, 2), Fraction(1, 2))          # (1+√5)/2
PHI_BAR = q5(Fraction(1, 2), Fraction(-1, 2))     # (1−√5)/2 = 1−φ


# ------------------------------------------------ A₅ 置換工具
def perm_mul(a, b):
    return tuple(a[b[i]] for i in range(len(b)))


def perm_inv(a):
    r = [0] * len(a)
    for i, v in enumerate(a):
        r[v] = i
    return tuple(r)


def perm_order(a):
    n = len(a)
    k, p = 0, tuple(range(n))
    while True:
        k += 1
        p = perm_mul(p, a)
        if p == tuple(range(n)):
            return k


def sign(p):
    n = len(p)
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
    return s


def closure(gens):
    elems = {tuple(range(5))}
    frontier = [tuple(range(5))]
    gs = list(gens) + [perm_inv(g) for g in gens]
    while frontier:
        x = frontier.pop()
        for g in gs:
            y = perm_mul(x, g)
            if y not in elems:
                elems.add(y)
                frontier.append(y)
    return frozenset(elems)


def conj_set(H, g):
    gi = perm_inv(g)
    return frozenset(perm_mul(perm_mul(g, h), gi) for h in H)


def main():
    print("=" * 96)
    print("M34 scripts/01 — A₅ ↔ 鏈載體代數不相交 ＋ 破缺成本下界")
    print("=" * 96)

    A5 = frozenset(p for p in itertools.permutations(range(5)) if sign(p) == 1)
    chk("Q1.a |A₅|=60", len(A5) == 60, f"n={len(A5)}")

    orders = {}
    for g in A5:
        orders[perm_order(g)] = orders.get(perm_order(g), 0) + 1
    chk("Q1.b 階分佈", orders == {1: 1, 2: 15, 3: 20, 5: 24},
        f"{dict(sorted(orders.items()))}")

    comms = set()
    for a in A5:
        for b in A5:
            comms.add(perm_mul(perm_mul(a, b), perm_mul(perm_inv(a), perm_inv(b))))
    Dc = closure(comms)
    chk("Q1.c 完美 [G,G]=G", len(Dc) == 60, f"|[G,G]|={len(Dc)}")

    # 共軛類（元素層）
    el_classes = []
    seen = set()
    for g in A5:
        if g in seen:
            continue
        orb = {perm_mul(perm_mul(x, g), perm_inv(x)) for x in A5}
        seen |= orb
        el_classes.append(sorted(orb))
    el_classes.sort(key=lambda c: (len(c), perm_order(c[0])))
    print("  元素共軛類:", [(len(c), perm_order(c[0])) for c in el_classes])
    chk("Q1.d 共軛類 = 5", len(el_classes) == 5,
        f"sizes={[len(c) for c in el_classes]}")

    # 子群
    subs = set()
    for g in A5:
        subs.add(closure([g]))
    for a, b in itertools.combinations(sorted(A5), 2):
        subs.add(closure([a, b]))
    subs = sorted(subs, key=lambda s: (len(s), sorted(s)))
    mult = {}
    for s in subs:
        mult[len(s)] = mult.get(len(s), 0) + 1
    chk("Q2.a 子群數 59", len(subs) == 59, f"n={len(subs)}")
    chk("Q2.b 階多重集",
        mult == {1: 1, 2: 15, 3: 10, 4: 5, 5: 6, 6: 10, 10: 6, 12: 5, 60: 1},
        f"{dict(sorted(mult.items()))}")

    normal = [s for s in subs if all(conj_set(s, g) == s for g in A5)]
    chk("Q1.e 正規子群只 2", len(normal) == 2, f"orders={sorted(len(s) for s in normal)}")

    idx3 = [s for s in subs if len(s) == 20]
    chk("Q3 無 index-3 子群（階 20）", len(idx3) == 0, f"n={len(idx3)}")

    classes = []
    seen = set()
    for s in subs:
        if s in seen:
            continue
        orb = {conj_set(s, g) for g in A5}
        seen |= orb
        classes.append((len(s), len(orb), len(A5) // len(s)))
    classes.sort()
    print("  子群共軛類（階, 共軛數, index）:")
    for h, n, ix in classes:
        print(f"    |H|={h:>2}  #conj={n:>2}  [G:H]={ix:>2}")
    nontrivial = [(h, n, ix) for h, n, ix in classes if h not in (1, 60)]
    min_conj = min(n for h, n, ix in nontrivial)
    chk("Q4 置換層最小共軛數 = 5", min_conj == 5,
        f"min #conj = {min_conj} ⟹ dof ≥ log₂{min_conj} = {math.log2(min_conj):.4f} bit")

    # ------------------------------------------------ χ₃ 表 ＋ 正交關係核
    # 標準 A₅ 表（輸入）；類序固定 = 1A, 2A, 3A, 5A, 5B
    c_by_order = {}
    for c in el_classes:
        c_by_order.setdefault(perm_order(c[0]), []).append(c)
    for k in c_by_order:
        c_by_order[k].sort()
    cls_ord = [c_by_order[1][0], c_by_order[2][0], c_by_order[3][0],
               c_by_order[5][0], c_by_order[5][1]]
    cls_size = [len(c) for c in cls_ord]                    # [1,15,20,12,12]
    CHI = {
        "χ1": [q5(1, 0)] * 5,
        "χ3": [q5(3, 0), q5(-1, 0), q5(0, 0), PHI, PHI_BAR],
        "χ3p": [q5(3, 0), q5(-1, 0), q5(0, 0), PHI_BAR, PHI],
        "χ4": [q5(4, 0), q5(0, 0), q5(1, 0), q5(-1, 0), q5(-1, 0)],
        "χ5": [q5(5, 0), q5(1, 0), q5(-1, 0), q5(0, 0), q5(0, 0)],
    }
    chk("Q4.b.0 類大小序", cls_size == [1, 15, 20, 12, 12], f"{cls_size}")

    # 行正交（實表：χ* = χ）
    ok_row = True
    for a in CHI:
        for b in CHI:
            s = Q5_ZERO
            for c in range(5):
                s = q5_add(s, q5_mul((Fraction(cls_size[c]), Fraction(0)),
                                    q5_mul(CHI[a][c], CHI[b][c])))
            s = (s[0] / 60, s[1] / 60)
            want = q5(1, 0) if a == b else Q5_ZERO
            if s != want:
                ok_row = False
                print(f"    row fail {a},{b}: {q5_str(s)}")
    chk("Q4.b.1 行正交", ok_row)

    # 列正交：Σ_i χ_i(c)χ_i(c') = δ_{cc'} · |C_G(c)|，|C_G(c)| = |G| / |class|
    ok_col = True
    for c in range(5):
        for d in range(5):
            s = Q5_ZERO
            for a in CHI:
                s = q5_add(s, q5_mul(CHI[a][c], CHI[a][d]))
            want = (Fraction(60, cls_size[c]) if c == d else Fraction(0), Fraction(0))
            if s != want:
                ok_col = False
                print(f"    col fail {c},{d}: {q5_str(s)} want {want}")
    chk("Q4.b.2 列正交", ok_col)
    chk("Q4.b.3 Σd²=60", sum(CHI[k][0][0] ** 2 for k in CHI) == 60,
        f"Σd²={sum(CHI[k][0][0]**2 for k in CHI)}")

    # χ₃ 之 H-不變線重數 m(H) = (1/|H|) Σ_{h∈H} χ₃(h)
    cls_of = {}
    for ci, c in enumerate(cls_ord):
        for g in c:
            cls_of[g] = ci
    tgt = []

    def triv_mult(H):
        s = Q5_ZERO
        for h in H:
            s = q5_add(s, CHI["χ3"][cls_of[h]])
        return (s[0] / len(H), s[1] / len(H))

    for h, n, ix in classes:
        H = [s for s in subs if len(s) == h][0]
        m = triv_mult(H)
        tgt.append({"|H|": h, "#conj": n, "[G:H]": ix,
                    "triv_mult": (float(m[0]), float(m[1]))})
    print("  χ₃|_H 之 trivial 重數:")
    for r in tgt:
        print(f"    |H|={r['|H|']:>2} #conj={r['#conj']:>2}  m={r['triv_mult'][0]:.3f}"
              f"+{r['triv_mult'][1]:.3f}√5")
    with_line = [(r["|H|"], r["#conj"]) for r in tgt
                 if 1 < r["|H|"] < 60
                 and r["triv_mult"][0] + r["triv_mult"][1] * math.sqrt(5) > 0.999]
    rep_min = min(with_line, key=lambda x: x[1])
    chk("Q4.b.4 表徵層最小共軛 ≥ 5",
        rep_min[1] >= 5 and min_conj == 5,
        f"具不變線者 |H| ∈ {[h for h, _ in with_line]}；最小共軛數 = {rep_min[1]} "
        f"(|H|={rep_min[0]}) ⟹ dof ≥ log₂{rep_min[1]} = {math.log2(rep_min[1]):.4f} bit")

    # ------------------------------------------------ C_88
    N = 88
    rot = tuple((i + 1) % N for i in range(N))
    ref = tuple((-i) % N for i in range(N))
    elems = {tuple(range(N))}
    frontier = [tuple(range(N))]
    while frontier:
        x = frontier.pop()
        for g in (rot, ref):
            y = tuple(x[g[i]] for i in range(N))
            if y not in elems:
                elems.add(y)
                frontier.append(y)

    def order_n(p):
        k, cur = 0, tuple(range(N))
        while True:
            k += 1
            cur = tuple(p[cur[i]] for i in range(N))
            if cur == tuple(range(N)):
                return k

    chk("Q5.a |Aut(C_88)| = 176", len(elems) == 176, f"n={len(elems)}")
    eo = sorted({order_n(p) for p in elems})
    chk("Q5.b 無階 3／5", (3 not in eo) and (5 not in eo), f"element orders = {eo}")
    chk("Q5.c Hom(A₅,D₈₈)=1", math.gcd(60, 176) == 4,
        f"gcd={math.gcd(60,176)}；A₅ 單群 ⟹ 像 ∈ {{1,A₅}}；|A₅|=60 ∤ 176 ⟹ 像=1")

    # ------------------------------------------------ A₅-集
    ORB = [1, 5, 6, 10, 12, 15, 20, 30, 60]
    idx_count = {ix: n for h, n, ix in classes}

    def decomps(total):
        res = []

        def rec(rem, i, cur):
            if rem == 0:
                res.append(tuple(cur))
                return
            if i >= len(ORB):
                return
            s = ORB[i]
            k = 0
            while k * s <= rem:
                rec(rem - k * s, i + 1, cur + [s] * k)
                k += 1

        rec(total, 0, [])
        return res

    def n_sets(d):
        from collections import Counter
        cnt = 1
        for s, m in Counter(d).items():
            base = idx_count.get(s, 0)
            if base == 0:
                return 0
            cnt *= math.comb(base + m - 1, m)
        return cnt

    dec44 = decomps(44)
    chk("Q6 44 點分解 = 249", len(dec44) == 249, f"n={len(dec44)}")
    sets = {t: {"n_decomps": len(decomps(t)),
                "n_sets": sum(n_sets(d) for d in decomps(t))}
            for t in (3, 5, 30, 33, 44, 45, 60, 88, 176)}
    print("  A₅-集 (N, #軌道分解多重集, #相異實現):")
    for t, v in sets.items():
        print(f"    N={t:>3}  decomps={v['n_decomps']:>4}  sets={v['n_sets']:>12,}")

    # ------------------------------------------------ CA1
    sols = []
    for d1 in range(1, 8):
        for d2 in range(d1, 8):
            for d3 in range(d2, 8):
                for d4 in range(d3, 8):
                    for d5 in range(d4, 8):
                        if (d1*d1 + d2*d2 + d3*d3 + d4*d4 + d5*d5 == 60
                                and d1+d2+d3+d4+d5 == 16):
                            sols.append((d1, d2, d3, d4, d5))
    chk("Q7 CA1 度集唯一", sols == [(1, 3, 3, 4, 5)], f"{sols}")
    degs = [1, 3, 3, 4, 5]
    chk("Q7.b 44 = Σd(d−1)", sum(d * (d - 1) for d in degs) == 44,
        f"Σd(d−1)={sum(d * (d - 1) for d in degs)}")

    out = {"a5": {"order": 60, "orders": orders, "n_subgroups": len(subs),
                  "subgroup_order_mult": {str(k): v for k, v in mult.items()},
                  "conj_classes": classes,
                  "min_breaking_conj_perm": min_conj,
                  "min_breaking_bits_perm": round(math.log2(min_conj), 6),
                  "chi3_triv_mult": tgt,
                  "min_breaking_conj_rep": rep_min[1],
                  "min_breaking_bits_rep": round(math.log2(rep_min[1]), 6)},
           "chain": {"n": N, "aut_order": len(elems), "aut_element_orders": eo,
                     "hom_a5_aut_trivial": True},
           "a5_sets": {str(k): v for k, v in sets.items()},
           "ca1": {"solutions": [list(s) for s in sols],
                   "sum_dd1": sum(d * (d - 1) for d in degs)}}
    os.makedirs(os.path.join(M34, "data"), exist_ok=True)
    out["checks"] = {"n_pass": PASS, "n_total": PASS + FAIL, "n_fail": FAIL}
    json.dump(out, open(os.path.join(M34, "data", "01_a5_chain.json"), "w"),
              ensure_ascii=False, indent=1)
    print(f"\nRESULT 01 A₅/鏈  {PASS}/{PASS+FAIL} PASS  {FAIL} FAIL")
    return 0 if FAIL == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
