#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M24 scripts/15 — R1（誘導模高維完成）＋ R6（乘性結構統計）
=========================================================
判據（跑前寫死；承接 docs/17 §5 之 R1／R6）：

  R1  Ind_H χ，χ = A₄ 之 3 維 irrep（A₄ 之 irrep 只 1,1′,1″,3）＋ A₅ 自身之 3/3′/4/5（H = G ⟹ Ind = 原模）
      合併第四輪 25 模 ⟹「全誘導模族」再掃 16／36／98；統一族通過 ⟺ 三值集合 = {16,36,98}
  R6  n 之乘性／算術統計族（n ∈ 1..44）：
        d(n)（因數個數）分塊統計｜n² mod 88 之殘餘類｜gcd(n,44)｜n(44−n) 之和
      統一族 = (固定構作, 以殘餘類／因數值索引)；通過 ⟺ 族內含 98

方法：字符 mpmath dps60（明示數值步驟）；A₄ 3 維字符 (3, −1, 0)（階 1／2／3）已核 ⟨χ,χ⟩ = 1。
零 import 上游。
"""
import json
import os
import sys
from collections import Counter
from itertools import combinations, permutations as _perms
from math import comb, gcd

HERE = os.path.dirname(os.path.abspath(__file__))
ODIR = os.path.dirname(HERE)
DATA = os.path.join(ODIR, "data")

CHECKS = []


def ck(tag, cond, detail=""):
    print(f"{'[PASS]' if cond else '[FAIL]'} {tag} :: {detail}")
    CHECKS.append((tag, bool(cond), detail))
    return bool(cond)


try:
    import mpmath as mp
    mp.mp.dps = 60
except ImportError:
    raise SystemExit("mpmath required")

E5 = tuple(range(5))


def parity(p):
    return sum(1 for i in range(5) for j in range(i + 1, 5) if p[i] > p[j]) % 2


G = [p for p in _perms(range(5)) if parity(p) == 0]
Gset = set(G)


def mul(a, b):
    return tuple(a[b[i]] for i in range(5))


def invp(a):
    r = [0] * 5
    for i, v in enumerate(a):
        r[v] = i
    return tuple(r)


def order(g):
    x, k = E5, 1
    while True:
        x = mul(x, g)
        if x == E5:
            return k
        k += 1


ORD = {g: order(g) for g in G}
CLS, _seen = [], set()
for g in G:
    if g in _seen:
        continue
    c = frozenset(mul(mul(h, g), invp(h)) for h in G)
    CLS.append(c)
    _seen |= c
CLS.sort(key=lambda c: (order(min(c)), min(c)))
CLASS_SIZES = [len(c) for c in CLS]
CLASS_REP = [min(c) for c in CLS]
D = [1, 3, 3, 4, 5]
N_d, B = 44, 4
TARGETS = (16, 36, 98)


def q5mp(x):
    a = mp.mpf(x[0].numerator) / x[0].denominator
    b = mp.mpf(x[1].numerator) / x[1].denominator
    return mp.mpc(a + b * mp.sqrt(5), 0)


from fractions import Fraction
A_ = (Fraction(1, 2), Fraction(1, 2))
B_ = (Fraction(1, 2), Fraction(-1, 2))
CHI_G = {"χ1": [mp.mpc(1)] * 5,
         "χ3": [mp.mpc(3), mp.mpc(-1), mp.mpc(0), q5mp(A_), q5mp(B_)],
         "χ3'": [mp.mpc(3), mp.mpc(-1), mp.mpc(0), q5mp(B_), q5mp(A_)],
         "χ4": [mp.mpc(4), mp.mpc(0), mp.mpc(1), mp.mpc(-1), mp.mpc(-1)],
         "χ5": [mp.mpc(5), mp.mpc(1), mp.mpc(-1), mp.mpc(0), mp.mpc(0)]}
DEG = {"χ1": 1, "χ3": 3, "χ3'": 3, "χ4": 4, "χ5": 5}

print("=" * 78)
print("M24 scripts/15 — R1（誘導高維）＋ R6（乘性統計）")
print("=" * 78)

# ══════════════════════════════════════════════════════════════════
# R1  Ind 之高維完成
# ══════════════════════════════════════════════════════════════════
def closure(gens):
    S, frontier = {E5}, {E5}
    gens = list(gens)
    while frontier:
        new = set()
        for x in frontier:
            for g in gens:
                for z in (mul(x, g), mul(g, x)):
                    if z not in S:
                        S.add(z)
                        new.add(z)
        frontier = new
    return frozenset(S)


subgroups = {frozenset({E5})}
for a in G:
    subgroups.add(closure([a]))
for a, b in combinations(G, 2):
    subgroups.add(closure([a, b]))
subgroups = [S for S in subgroups if S <= Gset]


def perm_char(H):
    Hl = list(H)
    seen, CS = set(), []
    for g in G:
        if g in seen:
            continue
        C = tuple(sorted(mul(g, h) for h in Hl))
        CS.append(set(C))
        seen |= set(C)
    return {g: sum(1 for c in CS if {mul(g, x) for x in c} == c) for g in G}


REPS = {}
for H in subgroups:
    chi = perm_char(H)
    REPS.setdefault(tuple(chi[min(c)] for c in CLS), (len(H), H))
print(f"  子群類 = {len(REPS)}｜階 = {sorted(v[0] for v in REPS.values())}")


def induce(H, chiH):
    chi = {}
    for g in G:
        s = mp.mpc(0)
        for x in G:
            y = mul(mul(invp(x), g), x)
            if y in H:
                s += chiH[y]
        chi[g] = s / len(H)
    return chi


def decompose(chi):
    mult = {}
    for name, cv in CHI_G.items():
        s = mp.mpc(0)
        for k in range(5):
            s += CLASS_SIZES[k] * chi[CLASS_REP[k]] * mp.conj(cv[k])
        s /= 60
        if abs(s.imag) > mp.mpf("1e-30") or abs(s.real - mp.nint(s.real)) > mp.mpf("1e-30"):
            return None, f"non-int {name}: {mp.nstr(s, 16)}"
        mult[name] = int(mp.nint(s.real))
    return mult, None


rows = []
# A₄（|H|=12）之 3 維：字符值 3（e）／−1（階2）／0（階3）
for key, (nH, H) in REPS.items():
    if nH == 12:
        chiH = {g: (mp.mpc(3) if g == E5 else (mp.mpc(-1) if order(g) == 2 else mp.mpc(0)))
                for g in H}
        # 自核 ⟨χ,χ⟩ = 1
        ip = sum(len([x for x in CLS if x <= H and min(x) == min(c)]) * 0 for c in CLS)  # 佔位
        # 以 H 之共軛類計內積
        Hcls, _s = [], set()
        for g in H:
            if g in _s:
                continue
            c = frozenset(mul(mul(h, g), invp(h)) for h in H if True)
            c = frozenset(mul(mul(h, g), invp(h)) for h in H)
            Hcls.append(c)
            _s |= c
        ip = sum(len(c) * abs(chiH[min(c)]) ** 2 for c in Hcls) / 12
        print(f"  A₄ 3 維字符內積 ⟨χ,χ⟩ = {mp.nstr(ip, 12)}（須 1）")
        ck("R1-a  A₄ 3 維字符為真 irrep（⟨χ,χ⟩ = 1）", abs(ip - 1) < mp.mpf("1e-40"), f"{mp.nstr(ip, 12)}")
        chi = induce(H, chiH)
        dim = int(mp.nint(chi[E5].real))
        mult, err = decompose(chi)
        if err:
            print(f"    ⚠ A₄_3dim 分解失敗：{err}")
        else:
            rows.append({"order": nH, "char": "A4_3dim", "dim": dim, "mult": mult})
# A₅ 自身：Ind = 原模（trivial case）
for name, cv in CHI_G.items():
    chiH = {g: cv[[k for k, c in enumerate(CLS) if g in c][0]] for g in G}
    mult, err = decompose(induce(Gset, chiH))
    if err:
        print(f"    ⚠ A₅_{name} 分解失敗：{err}")
    else:
        rows.append({"order": 60, "char": f"A5_{name}", "dim": DEG[name], "mult": mult})

# 合併第四輪之 25 模（直接由 data/13 讀，避免重算）
prev = json.load(open(os.path.join(DATA, "13_character_induced_search.json"), encoding="utf-8"))
prev_rows = prev["table"]
print(f"\n  新增模 = {len(rows)}｜第四輪 = {len(prev_rows)}｜合計 = {len(rows) + len(prev_rows)}")
for r in rows:
    print(f"    |H|={r['order']:>2} {r['char']:<10} dim={r['dim']:>2}｜m = {r['mult']}")


def D1(m_, k):
    return sum(m_.get(nm, 0) * comb(DEG[nm], k) for nm in CHI_G)


def D2(m_, k):
    return sum(m_.get(nm, 0) * comb(DEG[nm] + k - 1, k) for nm in CHI_G)


def D3(m_):
    it = [(DEG[nm], m_.get(nm, 0)) for nm in CHI_G]
    return sum(it[i][1] * it[j][1] * it[i][0] * it[j][0] for i in range(5) for j in range(i + 1, 5))


def D4(m_):
    return sum(m_.get(nm, 0) ** 2 * DEG[nm] for nm in CHI_G)


def D5(m_):
    return D1(m_, 2) + D3(m_)


ALLROWS = [{"order": r["order"], "char": r["char"], "dim": r["dim"], "mult": r["mult"], "src": "R1"}
           for r in rows] + [{"order": t["order"], "char": t["char"], "dim": t["dim"],
                              "mult": t["mult"], "src": "R4"} for t in prev_rows]
bad = [r for r in ALLROWS if D1(r["mult"], 1) != r["dim"]]
ck("R1-b  全誘導模族 Σ m_i d_i = dim（0 違例）", len(bad) == 0,
   f"違例 = {len(bad)}｜模數 = {len(ALLROWS)}")

allvals = []
for r in ALLROWS:
    allvals += [D1(r["mult"], 1), D1(r["mult"], 2), D1(r["mult"], 3),
                D2(r["mult"], 1), D2(r["mult"], 2), D2(r["mult"], 3),
                D3(r["mult"]), D4(r["mult"]), D5(r["mult"])]
print(f"\n  全誘導族評估值 = {len(allvals)}")
for t in TARGETS:
    print(f"    命中 {t} = {sum(1 for x in allvals if x == t)}/{len(allvals)}")
ck("R1-c  全誘導模族（含高維）命中 98 = 0（完成 R1 掃描）",
   sum(1 for x in allvals if x == 98) == 0, f"98 = {sum(1 for x in allvals if x == 98)}")

# ══════════════════════════════════════════════════════════════════
# R6  n 之乘性／算術統計
# ══════════════════════════════════════════════════════════════════
print("\n── R6  乘性結構統計 ──")
MODES = list(range(1, N_d + 1))


def ndiv(n):
    return sum(1 for d in range(1, n + 1) if n % d == 0)


div_table = Counter(ndiv(n) for n in MODES)
print(f"  d(n) 分佈：{dict(sorted(div_table.items()))}")
sq88 = {}
for n in MODES:
    sq88.setdefault((n * n) % 88, []).append(n)
print(f"  n² mod 88 殘餘類數 = {len(sq88)}｜塊大小 = {sorted(Counter(len(v) for v in sq88.values()).items())}")
gcd44 = {}
for n in MODES:
    gcd44.setdefault(gcd(n, 44), []).append(n)
print(f"  gcd(n,44) 塊：{ {k: len(v) for k, v in sorted(gcd44.items())} }")

fam = {
    "d(n) 分佈": sorted(div_table.values(), reverse=True),
    "n²mod88 |block|": [len(v) for _, v in sorted(sq88.items())],
    "n²mod88 Σn": [sum(v) for _, v in sorted(sq88.items())],
    "gcd(n,44) |block|": [len(v) for _, v in sorted(gcd44.items())],
    "gcd(n,44) Σn": [sum(v) for _, v in sorted(gcd44.items())],
}
has98 = {k: v for k, v in fam.items() if any(x == 98 for x in v)}
for k, v in fam.items():
    hit = sorted({x for x in v if x in TARGETS})
    print(f"    {k:<18} 命中 {hit}｜值 = {v[:6]}{' …' if len(v) > 6 else ''}")
print(f"  含 98 之族 = {list(has98)}")
ck("R6-a  乘性族（5 族）含 98 者 = 0", len(has98) == 0, f"{list(has98)}")

nprod = sum(n * (N_d - n) for n in MODES)
nsum = sum(MODES)
print(f"  Σ n = {nsum}｜Σ n(44−n) = {nprod}｜#{'{'}gcd(n,44)=1{'}'} = {len(gcd44[1])}")
ck("R6-b  單統計命中 98 = 0（Σn = 990、Σn(44−n) = 14190、#{gcd=1} = 20）",
   nsum != 98 and nprod != 98 and len(gcd44[1]) != 98, f"{nsum}/{nprod}/{len(gcd44[1])}")

npass = sum(1 for _, ok, _ in CHECKS if ok)
nfail = len(CHECKS) - npass
print("\n" + "=" * 78)
print(f"scripts/15 結果：{npass}/{len(CHECKS)} PASS ｜ {nfail} FAIL")
print("=" * 78)

with open(os.path.join(DATA, "15_highdim_multiplicative.json"), "w", encoding="utf-8") as f:
    json.dump({"checks": [{"tag": t, "pass": o, "detail": d} for t, o, d in CHECKS],
               "n_pass": npass, "n_fail": nfail, "n_total": len(CHECKS),
               "R1": {"new_modules": [{"order": r["order"], "char": r["char"], "dim": r["dim"],
                                       "mult": r["mult"]} for r in rows],
                      "n_total_modules": len(ALLROWS),
                      "hits": {str(t): sum(1 for x in allvals if x == t) for t in TARGETS}},
               "R6": {"div_dist": {str(k): v for k, v in sorted(div_table.items())},
                      "n_sq88_classes": len(sq88), "families_with_98": list(has98),
                      "sum_n": nsum, "sum_n_prod": nprod,
                      "n_coprime44": len(gcd44[1])},
               "verdict": "R1 完成（含高維）：98 = 0；R6：乘性族無 98"},
              f, ensure_ascii=False, indent=2)
sys.exit(0 if nfail == 0 else 1)
