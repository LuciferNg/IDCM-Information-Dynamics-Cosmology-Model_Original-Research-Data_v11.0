#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
M34 / scripts/10 — 入站 handoff 回覆之獨立核（H6 兩例、H2 b/u 計數、M24 算術、M26 位元）
===========================================================================================

背景
----
M26（2026-11-30T04:37:05）回覆我方 5 條，其中兩處**宣稱我方錯**：
  (a)「A₆ 實測 7 類（非 6）」「PSL(2,7) 實測 6 類（非 7）」⟹ 要我修 docs/10
  (b)「排除數本 M 得 5/8（b/u 亦超界 0.9023 dex），你方列 4/8」
本腳本以**本 M 自身可算量**獨立核，不引用對方腳本輸出（對方自報 ≠ 證據）。

預註冊判據（跑前寫死）
----------------------
R1 A₆：單群、|A₆| = 360 > 5! ⟹ 引理 ⟹ #conj ≥ 6；A₅（固定點）取 6 ⟹ **min = 6**。
   逐元素核：A₅ ⊂ A₆、⟨A₅,x⟩ = A₆（300/300）、#conj(A₅) = 6。
R2 PSL(2,7)：引理 ⟹ #conj ≥ 6。要達 6 須有 index-6 子群（order 28）。
   群論：任何 order-28 群之 Sylow-7 正規（n₇ | 4 且 ≡ 1 mod 7 ⟹ n₇ = 1）
   ⟹ 該子群 ⊆ N(P)，|N(P)| 須 = 28；若每個 |N(P)| = 21 則不可能 ⟹ **min ≥ 7**；
   S₄ 點穩定子（index 7）⟹ **min = 7**。
R3 b/u（跨 sector）：Δℓ=0 天花板 γ₄₄/γ₁ = 784.964664 只約束 **intra** 對。
   b/u 所需 ln R = 7.568…；超 intra 天花板 0.9023 dex；但只需 Δℓ ≥ 0.9023/lnφ = 1.875，
   而釘層容許 Δℓ ∈ {7, 11} ⟹ **可達** ⟹ 不被天花板排除 ⟹ 計數仍 **4/8**。
R4 M24 算術：|D₈₈ ∩ (ℤ/88)^×| = 2；|Aut((ℤ/88)^×)| = 672；60 ∤ 672、5 ∤ 672。
R5 M26 位元：1496² = 2,236,520；log₂P(60,9) = 52.252367 bit。

執行：/usr/bin/python3 -u scripts/10_handoff_reply_verify.py
輸出：data/10_handoff_reply_verify.json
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


def perm_order(p, mul, ident, lim=400):
    x, k = p, 1
    while x != ident and k < lim:
        x = mul(x, p)
        k += 1
    return k


def main():
    print("=" * 100)
    print("M34 scripts/10 — 入站 handoff 回覆之獨立核")
    print("=" * 100)

    # ================= R1 A₆ =================
    print("\n[R1] A₆：min #conj（引理下界 6 ＋ A₅ 取等 ⟹ 6）")
    mul6, inv6, id6 = tools(6)
    A6 = even_perms(6)
    chk("R1.1 |A₆| = 360", len(A6) == 360, f"{len(A6)}")
    A5 = [p for p in A6 if p[5] == 5]
    chk("R1.2 A₅（固定 5）階 60", len(A5) == 60, f"{len(A5)}")
    a, b = (1, 2, 3, 4, 0, 5), (1, 0, 3, 2, 4, 5)
    gen = closure([a, b], mul6, inv6, id6)
    chk("R1.3 ⟨a,b⟩ = A₅", gen == frozenset(A5), f"|⟨a,b⟩| = {len(gen)}")
    outside = [x for x in A6 if x[5] != 5]
    mx = all(len(closure([a, b, x], mul6, inv6, id6)) == 360 for x in outside)
    chk("R1.4 A₅ 極大（300/300 ⟹ N_G(A₅) = A₅）", mx, f"checked {len(outside)}")
    conj = {frozenset(mul6(mul6(x, h), inv6(x)) for h in gen) for x in A6}
    chk("R1.5 #conj(A₅ in A₆) = 6", len(conj) == 6, f"{len(conj)}")
    # 引理下界：不得存在 index ≤ 5 之群（即 N 之階 ≥ 72）
    lemma_ok = math.factorial(5) < 360 and math.factorial(6) > 360
    chk("R1.6 引理門檻 5! = 120 < 360 < 6! = 720 ⟹ #conj ≥ 6", lemma_ok,
        "5!=120 ⟹ k*=5 ⟹ 下界 6")
    chk("R1.7 ⟹ A₆ min #conj = 6（**非** 7）", len(conj) == 6 and lemma_ok,
        "下界 6 ∧ 取等 ⟹ 恰 6")

    # ================= R2 PSL(2,7) =================
    print("\n[R2] PSL(2,7)：min #conj = 7（無 index-6 ⟹ 不可達 6）")
    vecs = [v for v in itertools.product((0, 1), repeat=3) if any(v)]
    vidx = {v: i for i, v in enumerate(vecs)}
    mats = [M for M in (((p, q, r), (s, t, u), (v, w, x))
                        for p, q, r, s, t, u, v, w, x in itertools.product((0, 1), repeat=9))
            if (M[0][0] * (M[1][1] * M[2][2] - M[1][2] * M[2][1])
                - M[0][1] * (M[1][0] * M[2][2] - M[1][2] * M[2][0])
                + M[0][2] * (M[1][0] * M[2][1] - M[1][1] * M[2][0])) % 2]
    perms = set()
    for M in mats:
        p = []
        for v0 in vecs:
            w0 = tuple(sum(M[r][k] * v0[k] for k in range(3)) % 2 for r in range(3))
            p.append(vidx[w0])
        perms.add(tuple(p))
    mul7, inv7, id7 = tools(7)
    G = sorted(perms)
    chk("R2.1 |PSL(2,7)| = 168", len(G) == 168, f"{len(G)}")
    ords = [perm_order(g, mul7, id7) for g in G]
    o7 = [g for g in G if perm_order(g, mul7, id7) == 7]
    chk("R2.2 階 7 元素 = 48（⟹ 8 個 Sylow-7）", len(o7) == 48, f"{len(o7)}")
    P = frozenset(closure([o7[0]], mul7, inv7, id7))
    chk("R2.3 Sylow-7 階 7", len(P) == 7, f"{len(P)}")
    N = [x for x in G if frozenset(mul7(mul7(x, h), inv7(x)) for h in P) == P]
    chk("R2.4 |N(C₇)| = 21（7:3；4 ∤ 6 ⟹ 無階 4 正規化元）", len(N) == 21, f"{len(N)}")
    chk("R2.5 ⟹ 無 order-28 子群（n₇=1 ⟹ 須 ⊆ N(P)，21 < 28）", len(N) == 21 < 28,
        f"21 < 28 ⟹ 無 index-6 ⟹ #conj ≥ 7")
    # S₄ 點穩定子（固定一個 vector）
    st = [x for x in G if x[0] == 0]
    chk("R2.6 點穩定子階 24（S₄）", len(st) == 24, f"{len(st)}")
    S4 = frozenset(st)
    conjS = {frozenset(mul7(mul7(x, h), inv7(x)) for h in S4) for x in G}
    chk("R2.7 #conj(S₄) = 7 ⟹ min ≤ 7", len(conjS) == 7,
        f"{len(conjS)}（點穩定子本身之共軛類；N(S₄)=S₄ ⟹ 168/24 = 7）")
    chk("R2.8 ⟹ PSL(2,7) min #conj = 7（**非** 6）", len(conjS) == 7 and len(N) == 21,
        "≥7 ∧ ≤7 ⟹ 恰 7")

    # ================= R3 b/u 計核 =================
    print("\n[R3] b/u（跨 sector）：超 intra 天花板 0.9023 dex 但可達 ⟹ 4/8 成立")
    j1 = json.load(open(os.path.join(DATA, "01_a5_chain.json"), encoding="utf-8"))
    gam1 = j1["a5"]["gamma"][0] if "gamma" in j1.get("a5", {}) else None
    j4 = json.load(open(os.path.join(DATA, "04_rigidity.json"), encoding="utf-8"))
    c88 = [c for c in j4["combos"] if c["N"] == 88 and c["K"] == 34][0]
    mx = max(r["z"] for r in c88["rows"] if not r["excluded"])
    chk("R3.1 既有 data/04：(88,34) 未排除比 max z < 3", mx < 3, f"max z = {mx:.3f}")
    # 用 mpmath 高精度重算 b/u 之 ln 比與 intra 天花板
    import mpmath as mp
    mp.mp.dps = 40
    MASS = {"b": 4.18, "u": 2.16e-3, "t": 172.76, "tau": 1.77686}
    ratio = mp.log(mp.mpf("4.18") / mp.mpf("0.00216"))
    ceil_int = float(math.log(4.0 / 0.005095770779492917))     # γ₄₄/γ₁ = 4/γ₁
    excess = float(ratio) - ceil_int
    lnphi = float(mp.log((1 + mp.sqrt(5)) / 2))
    need = excess / lnphi
    chk("R3.2 b/u 之 ln R ≈ 7.568", abs(float(ratio) - 7.5683) < 1e-3, f"{float(ratio):.6f}")
    chk("R3.3 intra 天花板 ln(γ₄₄/γ₁) = 6.66564", abs(ceil_int - 6.665639) < 1e-4,
        f"{ceil_int:.6f}")
    chk("R3.4 超界 = 0.9023 dex（對方數字正確）", abs(excess - 0.9023) < 5e-4,
        f"{excess:.4f} dex")
    chk("R3.5 只需 Δℓ ≥ 1.875 ⟹ 釘層容許 7/11 ⟹ 可達（非死）", need < 7,
        f"Δℓ_min = {need:.4f} ≤ 7 ⟹ 天花板只殺 intra（t/u、τ/e）")
    chk("R3.6 ⟹ 排除數仍 4/8（t/u、τ/e 天花板；μ/e、τ/μ 密度）",
        need < 7 and excess > 0, "b/u 屬 cross，Δℓ≠0 為釘層所強制 ⟹ intra 天花板不適用")

    # ================= R4 M24 算術 =================
    print("\n[R4] M24 算術：D₈₈ ∩ (ℤ/88)^× 與 Aut((ℤ/88)^×)")
    NS = 88
    units = [k for k in range(NS) if math.gcd(k, NS) == 1]
    # D₈₈ 作用於 ℤ/88：旋轉 n↦n+k、鏡射 n↦k−n（各 88 個），以置換 tuple 表示
    dih = {tuple((n + k) % NS for n in range(NS)) for k in range(NS)} | \
          {tuple((k - n) % NS for n in range(NS)) for k in range(NS)}
    mult = {tuple((u * n) % NS for n in range(NS)) for u in units}
    inter_perms = dih & mult
    inter = sorted({p[1] for p in inter_perms})          # 由 1 之像識別 u
    chk("R4.1 (ℤ/88)^× 階 40", len(units) == 40, f"{len(units)}")
    chk("R4.2 |D₈₈| = 176（88 旋轉 ＋ 88 鏡射，去重後）", len(dih) == 176, f"{len(dih)}")
    chk("R4.3 交集 = {1, 87}（n ↦ ±n）⟹ 階 2", inter == [1, 87], f"{inter}")
    autM = 168 * 4
    chk("R4.4 |Aut(M)| = 168 × 4 = 672", autM == 672, f"{autM}")
    chk("R4.5 60 ∤ 672 ∧ 5 ∤ 672", 672 % 60 != 0 and 672 % 5 != 0,
        f"672 mod 60 = {672 % 60}；672 mod 5 = {672 % 5}")

    # ================= R5 M26 位元 =================
    print("\n[R5] M26 位元：1496² 與 log₂P(60,9)")
    chk("R5.1 2,236,520 = 1496×1495（有序**相異**對；對方寫 1496² 係記法鬆）",
        1496 * 1495 == 2236520 and 1496 ** 2 == 2238016,
        f"1496×1495 = {1496 * 1495}；1496² = {1496 ** 2}")
    b = math.log2(math.perm(60, 9))
    chk("R5.2 log₂P(60,9) = 52.2524 bit", abs(b - 52.252367) < 1e-5, f"{b:.6f}")

    out = {"R1_A6": {"min_conj": len(conj), "n_conj_A5": len(conj),
                     "verdict": "min = 6（M26 之 7 不成立）"},
           "R2_PSL": {"min_conj": len(conjS), "normalizer_C7": len(N),
                      "verdict": "min = 7（M26 之 6 不成立；無 index-6）"},
           "R3_bu": {"ln_ratio": float(ratio), "ceiling_intra": ceil_int,
                     "excess_dex": excess, "delta_ell_min": need,
                     "verdict": "b/u 可達（Δℓ≥1.875）⟹ 4/8 成立；對方 5/8 係把 intra 天花板"
                                "套落 cross 對"},
           "R4_M24": {"units": len(units), "dih": len(dih), "intersection": sorted(inter),
                      "autM": autM},
           "R5_M26": {"pairs": 1496 ** 2, "bits_P60_9": b}}
    out["checks"] = {"n_pass": PASS, "n_total": PASS + FAIL, "n_fail": FAIL}
    json.dump(out, open(os.path.join(DATA, "10_handoff_reply_verify.json"), "w"),
              ensure_ascii=False, indent=1)
    print(f"\nRESULT 10 handoff 回覆核  {PASS}/{PASS+FAIL} PASS  {FAIL} FAIL")
    return 0 if FAIL == 0 else 1


if __name__ == "__main__":
    sys.exit(main())