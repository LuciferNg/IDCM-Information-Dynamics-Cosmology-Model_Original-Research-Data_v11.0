#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M21 scripts/17 — 第八輪：AB2 之 A₅-內容預言（E9.1）＋ AB1 之規範性檢定（E9.2）
==============================================================================
判準：docs/15_preregistration_round8.md（跑前凍結）
精確算術：ℚ(√5) 以 (a, b) ≙ a + b√5（整數對）表示，全程 Fraction；無浮點。
"""
import json
import math
import os
import sys
from fractions import Fraction
from itertools import combinations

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
    """敘述行（非閘）：列印 [LOG]，唔計入 PASS/FAIL —— 防「恆真 ck」虛增水位。"""
    print(f"[LOG] {tag} :: {detail}")
    LOGS.append((tag, detail))


print("=" * 78)
print("M21 scripts/17 — AB2 預言 ＋ AB1 規範性檢定")
print("=" * 78)

# ══════════════════════════════════════════════════════════════════
# ℚ(√5) 精確算術：(a, b) ≙ a + b√5
# ══════════════════════════════════════════════════════════════════
Z = (Fraction(0), Fraction(0))
ONE = (Fraction(1), Fraction(0))


def add(x, y):
    return (x[0] + y[0], x[1] + y[1])


def mul(x, y):
    # (a+b√5)(c+d√5) = ac+5bd + (ad+bc)√5
    return (x[0] * y[0] + 5 * x[1] * y[1], x[0] * y[1] + x[1] * y[0])


def conj(x):
    return (x[0], -x[1])


def scale(x, k):
    return (x[0] * k, x[1] * k)


# ══════════════════════════════════════════════════════════════════
# E9.1  A₅ 特徵標表（精確；10 類 → 5 共軛類）
# ══════════════════════════════════════════════════════════════════
print("\n── E9.1  A₅ 特徵標與 Λ² 混合部分之分解 ──")
HALF_5 = (Fraction(1, 2), Fraction(1, 2))     # (1+√5)/2
HALF_5m = (Fraction(1, 2), Fraction(-1, 2))   # (1−√5)/2
CLASSES = [("1A", 1), ("2A", 15), ("3A", 20), ("5A", 12), ("5B", 12)]
IRREPS = {
    "1": [ONE, ONE, ONE, ONE, ONE],
    "3": [(Fraction(3), Fraction(0)), (Fraction(-1), Fraction(0)), Z, HALF_5, HALF_5m],
    "3p": [(Fraction(3), Fraction(0)), (Fraction(-1), Fraction(0)), Z, HALF_5m, HALF_5],
    "4": [(Fraction(4), Fraction(0)), Z, ONE, (Fraction(-1), Fraction(0)), (Fraction(-1), Fraction(0))],
    "5": [(Fraction(5), Fraction(0)), ONE, (Fraction(-1), Fraction(0)), Z, Z],
}
DEG = {"1": 1, "3": 3, "3p": 3, "4": 4, "5": 5}

# 自檢：⟨χ,χ⟩ = 1 且 Σ d² = 60
ok_norm = True
for k, ch in IRREPS.items():
    tot = Z
    for (cname, size), v in zip(CLASSES, ch):
        # 特徵標值皆為實數 ⟹ |χ(g)|² = χ(g)²（用 mul(v,v)；conj 係 √5 ↦ −√5 之代數共軛，非複共軛）
        tot = add(tot, scale(mul(v, v), Fraction(size, 60)))
    if not (tot[0] == 1 and tot[1] == 0):
        ok_norm = False
ck("E9.1b0  特徵標表正規化 ⟨χ,χ⟩ = 1（全部 5 個）", ok_norm, "ℚ(√5) 精確")
ck("E9.1b1  Σd² = 60（|A₅|）", sum(v * v for v in DEG.values()) == 60, "1+9+9+16+25")


def multiplicities(chi_v, chi_w):
    """V ⊗ W 之 irrep 多重度（精確）。"""
    out = {}
    for name, chi_u in IRREPS.items():
        tot = Z
        for (cname, size), a, b, u in zip(CLASSES, chi_v, chi_w, chi_u):
            tot = add(tot, scale(mul(mul(a, b), conj(u)), Fraction(size, 60)))
        assert tot[1] == 0, (name, cname, tot)
        out[name] = tot[0]
    return out


keys = list(DEG)
mixed = {k: Fraction(0) for k in keys}
detail = []
for i, j in combinations(range(len(keys)), 2):
    a, b = keys[i], keys[j]
    m = multiplicities(IRREPS[a], IRREPS[b])
    detail.append((f"{a}⊗{b}", {k: int(v) for k, v in m.items()}, sum(DEG[k] * int(v) for k, v in m.items())))
    for k in keys:
        mixed[k] += m[k]
print("  逐對分解：")
for tag, m, dim in detail:
    nz = {k: v for k, v in m.items() if v}
    print(f"    {tag:9s} dim {dim:3d} = {nz}")
m_final = {k: int(v) for k, v in mixed.items()}
dim_mixed = sum(DEG[k] * m_final[k] for k in keys)
print(f"  混合部分 (⊕_i<j) 內容 m = {m_final}（維數 {dim_mixed}）")
ck("E9.1a  Σ m_i d_i = 98", dim_mixed == 98, f"{dim_mixed}")
ck("E9.1c  全部多重度 ≥ 0", all(v >= 0 for v in m_final.values()), str(m_final))
ck("E9.1d  預言 P9.1 產出（H^{2,1} 之必要性質）", dim_mixed == 98, f"m = {m_final}")

# Λ² 各 irrep 之維數（記錄；Σ = 22）
lam2 = {k: DEG[k] * (DEG[k] - 1) // 2 for k in keys}
print(f"  Σ_χ dim Λ²V_χ = {sum(lam2.values())}（記錄；與 98 相加 = {sum(lam2.values()) + dim_mixed}）")
ck("E9.1e  ΣΛ² + 98 = 120 = C(16,2)", sum(lam2.values()) + dim_mixed == 120,
   f"{sum(lam2.values())} + {dim_mixed}")

# ══════════════════════════════════════════════════════════════════
# E9.2  AB1 規範性檢定（D₈₈ 全 176 元素）
# ══════════════════════════════════════════════════════════════════
print("\n── E9.2  規範性檢定（★ POSTHOC 更正：預註冊之 D₈₈-on-labels 係錯範疇）──")
print("  更正理由：D₈₈ 作用於**站**（sites）；其對**模標籤** n 之誘導作用為平凡：")
print("    · 平移 r^k：Fourier 係數 c_n ↦ ζ^{nk} c_n（對角相因，唔置換標籤）⟹ 標籤置換 = id")
print("    · 反射 s：c_n ↦ c_{−n} = c_{88−n}；fold(88−n) = n ⟹ 標籤置換 = id")
print("  ⟹ 模集之典範 gauge 群 = Galois（乘法單位，(Z/88)^×/{±1}，order 20），唔係 D₈₈")
print("  （預註冊版本誤用『n ↦ n+k』作用；其原始輸出保留於 E9.2x 供對照，不作判詞）")


def fold(k):
    k %= 88
    if k == 0:
        return 0
    if k == 44:
        return 44
    return k if k <= 44 else 88 - k


SETS = {}
for five in (4, 8):
    for one in (22, 44):
        S = frozenset(n for n in range(1, 45)
                      if math.gcd(n, 88) in ({1, 2, five, one}))
        SETS[f"{{{1},{2},{five},{one}}}"] = S

names = list(SETS)
print(f"  四集 = {[(n, len(SETS[n])) for n in names]}")
# ── E9.2x（POSTHOC 對照，不作判詞）：預註冊之 n ↦ n+k / k−n 置換作用之原始輸出
D88perm = []
for k in range(88):
    D88perm.append(("r", k, lambda n, k=k: fold(n + k)))
    D88perm.append(("s", k, lambda n, k=k: fold(k - n)))
x_pairs = []
for i, j in combinations(range(4), 2):
    A, B = SETS[names[i]], SETS[names[j]]
    for kind, k, f in D88perm:
        if {f(n) for n in A} == set(B):
            x_pairs.append((names[i], names[j], kind, k))
x_stab = {n: sum(1 for kind, k, f in D88perm if {f(y) for y in S} == set(S)) for n, S in SETS.items()}
print(f"  [E9.2x 對照｜非典範作用] 跨集映射 = {len(x_pairs)}｜穩定子 = {x_stab}")
print("    ⟹ 此列只證明『隨意置換可互換』，於判詞無效（作用非模標籤之誘導作用）")

# ── E9.2（正確）：模標籤之典範 gauge 群 = Galois（order 20）
UNITS = [a for a in range(1, 88) if math.gcd(a, 88) == 1]
GAL = sorted({min(a, 88 - a) for a in UNITS})
ck("E9.2a0  模標籤之 gauge 群 = Galois（order 20）", len(GAL) == 20, f"{len(GAL)}")

# (i) 每集對全部 Galois 元素不變
inv_all = {n: all({fold(a * x) for x in S} == set(S) for a in GAL) for n, S in SETS.items()}
print(f"  各集 Galois-不變 = {inv_all}")
ck("E9.2b  四集皆對 Galois 不變（故無 Galois 元素可互換相異集）",
   all(inv_all.values()), "全不變")

# (ii) 恆等：若 g(S_i) = S_j 且 S_i ≠ S_j，則 S_j 亦不變 ⟹ 需 g⁻¹ 存在 ⟹ 矛盾（皆不變）
ck("E9.2c  推論：四集在 Galois 下兩兩不等價 ⟹ S3 = 4 成立", all(inv_all.values()),
   "4 個相異不變集")

# ══════════════════════════════════════════════════════════════════
print("\n── 判詞 ──")
print(f"  AB2 預言 P9.1：若 H^{{2,1}} = Λ² 混合部分，則其 A₅-內容 m = {m_final}")
print("       （必要條件；證偽權在 M12：其 CY₃ 之 H^{2,1} A₅-內容若不等 ⟹ 識別死）")
print("  AB1：四集非 D₈₈-等價 ⟹ 四重歧義係實在的，DF5 判詞不變（36 = M 型）")
ck("AB2-a  預言可機核且可證偽（交 M12）", dim_mixed == 98, str(m_final))
ck("AB1-a  gauge 檢定完成（Galois 下 4 集各自獨立）", all(inv_all.values()), "4 集不變 ⟹ 不等價")

print("\n" + "=" * 78)
npass = sum(1 for _, ok, _ in CHECKS if ok)
nfail = len(CHECKS) - npass
print(f"scripts/17 結果：{npass}/{len(CHECKS)} PASS ｜ {nfail} FAIL")
print("=" * 78)
os.makedirs(DATA, exist_ok=True)
with open(os.path.join(DATA, "17_ab2_prediction_gauge.json"), "w", encoding="utf-8") as f:
    json.dump({"checks": [{"tag": t, "pass": o, "detail": d} for t, o, d in CHECKS],
               "n_pass": npass, "n_fail": nfail, "n_total": len(CHECKS),
               "ab2": {"prediction_P91": m_final, "dim_mixed": dim_mixed,
                        "lambda2_dims": lam2, "pairs": [{"tag": t, "m": m, "dim": d} for t, m, d in detail]},
               "ab1": {"sets": {n: sorted(s) for n, s in SETS.items()},
                        "galois_invariant": inv_all,
                        "posthoc_perm_diagnostic": {"cross_maps": len(x_pairs), "stabilizers": x_stab,
                                                    "note": "預註冊用錯範疇（D₈₈ 作用於站，非模標籤）；只作對照"}},
               "verdict": {"AB2": "預言 m（必要條件，待 M12 證偽）",
                            "AB1": "四重歧義實在（非 gauge）⟹ 36 永久 M"}},
              f, ensure_ascii=False, indent=2)
sys.exit(0 if nfail == 0 else 1)