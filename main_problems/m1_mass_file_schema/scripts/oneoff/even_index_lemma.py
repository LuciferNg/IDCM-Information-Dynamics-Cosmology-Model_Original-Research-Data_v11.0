#!/usr/bin/env python3
"""R7¹⁶-a：偶索引支撐 ≤4 ⟹ U ∈ {−2,0,2}（精確有理算術）—— data/48_even_index_lemma.json

結構
    a = 2b（b = 1…22），u_{2b} = 2cos(πb/22) =: x_b ∈ ℚ(c)^+，c := 2cos(π/22)
    ℚ(c) 之次數 = φ(22)/2 = 5；u_{44} = −2 提供 ℚ 方向
    ⟹ 任一有號和 Σ ε_b x_b ∈ ℚ ⟺ 其 ℚ(c) 部分為 0，此時值 = 常數分量 Σ ε_b r_b

本支
    ① 精確求 c 之 minpoly（sympy）
    ② 以 Chebyshev 遞推把 x_b 寫成 c 之多項式，再 mod minpoly 約化 ⟹ 有理座標向量 (r_b; 其餘 4 維)
    ③ 偶索引全部有號子集（≤4 項）用 **Fraction 精確算術** 求和；判「有理」⟺ 非恒定分量全 0
    ④ 檢查所有有理和之值 ∈ {−2, 0, 2}
"""
import itertools
import json
import os
from fractions import Fraction

import sympy as sp

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE) if os.path.basename(HERE) == "oneoff" else HERE
if not os.path.isdir(os.path.join(ROOT, "data")):
    ROOT = os.path.dirname(ROOT)

x = sp.symbols("x")
mp_c = sp.minimal_polynomial(2 * sp.cos(sp.pi / 22), x)
DEG = int(sp.degree(mp_c, x))
coeffs = [sp.Rational(c) for c in sp.Poly(mp_c, x).all_coeffs()]     # 降冪（coeffs[0] = 首項）
print(f"[INFO] minpoly(c) = {mp_c}（次數 {DEG}）")

# 以 x^DEG = -(a_{DEG-1}x^{DEG-1} + … + a_0) 約化
# monic[i] := x^i 之係數（all_coeffs 為降冪 ⟹ 需反轉）
monic = [coeffs[DEG - i] / coeffs[0] for i in range(DEG + 1)]   # monic[DEG] = 1
red = {DEG: [-monic[i] for i in range(DEG)]}                         # x^DEG ≡ 該向量


def to_vec(poly):
    """poly（c 之多項式）→ 長 DEG 之 Fraction 座標向量（由高次逐級約化）"""
    p = sp.Poly(sp.expand(poly), x)
    maxd = max(e for (e,), _ in p.terms())
    v = [Fraction(0)] * (maxd + 1)
    for (e,), co in p.terms():
        r = sp.Rational(co)
        v[e] += Fraction(r.p, r.q)
    for e in range(maxd, DEG - 1, -1):
        coeff = v[e]
        if coeff == 0:
            continue
        v[e] = Fraction(0)
        for i in range(DEG):                       # x^e ≡ −x^{e−DEG}·Σ monic[i] x^i
            r = sp.Rational(-monic[i])
            v[i + e - DEG] += coeff * Fraction(r.p, r.q)
    return (v + [Fraction(0)] * DEG)[:DEG]


# Chebyshev 遞推：x_0 = 2，x_1 = c，x_{b+1} = c·x_b − x_{b−1}
X = {0: sp.Integer(2), 1: x}
for b in range(2, 23):
    X[b] = sp.expand(x * X[b - 1] - X[b - 2])

VEC = {b: to_vec(X[b]) for b in range(0, 23)}
table = {b: {"rational_part": str(VEC[b][0]),
             "is_rational": all(v == 0 for v in VEC[b][1:])} for b in range(1, 23)}

rat_single = [b for b in range(1, 23) if table[b]["is_rational"]]
print(f"[INFO] x_b ∈ ℚ 之 b：{rat_single}（r_b = {[table[b]['rational_part'] for b in rat_single]}）")

# ③ 偶索引 a = 2b（b = 1…22）之全部有號子集 ≤4
EVENB = list(range(1, 23))
hits = {}
for k in range(1, 5):
    for comb in itertools.combinations(EVENB, k):
        for sg in itertools.product((1, -1), repeat=k):
            vec = [Fraction(0)] * DEG
            for i in range(k):
                vb = VEC[comb[i]]
                for j in range(DEG):
                    vec[j] += sg[i] * vb[j]
            if all(v == 0 for v in vec[1:]):
                hits.setdefault(str(vec[0]), []).append((comb, sg))
vals = sorted(hits, key=lambda s: Fraction(s))
print(f"[INFO] 偶索引支撐 ≤4 之有理和取值：{vals}")

chk = []


def C(name, ok, detail=""):
    chk.append({"name": name, "ok": bool(ok), "detail": detail})


C(f"c = 2cos(π/22) = ζ₄₄ + ζ₄₄^{{−1}} 之 minpoly 次數 = 10（ℚ(ζ₄₄)^+；原寫 5，錯）", DEG == 10, str(mp_c))
C("單項有理者僅 b = 11（x = 0）與 b = 22（x = −2）",
  rat_single == [11, 22], f"b = {rat_single}｜r = {[table[b]['rational_part'] for b in rat_single]}")
C("★ 引理：偶索引支撐 ≤4 之有理和只取 {−2, 0, 2}",
  vals == ["-2", "0", "2"], f"實得 {vals}")
C("⟹ 每個有理和皆為偶數（含 0）",
  all(int(Fraction(v)) % 2 == 0 for v in vals), str(vals))

out = {
    "kind": "even_index_lemma",
    "minpoly_c": str(mp_c),
    "degree": DEG,
    "notes": "x_b = 2cos(πb/22)；有理 ⟺ ℚ(c) 部分為 0；本支以 Fraction 精確算術窮盡",
    "single_rational_b": rat_single,
    "rational_sum_values": vals,
    "witnesses": {k: {"modes": [{"b": int(bb), "sigma": int(ss)}
                               for bb, ss in zip(hits[k][0][0], hits[k][0][1])],
                      "count": len(hits[k])} for k in vals},
    "n_rational_sums": sum(len(v) for v in hits.values()),
    "conclusion": "偶索引支撐 ≤4 之有理和 ∈ {−2,0,2} ⟹ 全偶 ⟹ R7¹⁵-a 之引理成立（精確算術）",
    "checks": chk,
    "n_pass": sum(1 for c in chk if c["ok"]),
    "n_total": len(chk),
    "n_fail": sum(1 for c in chk if not c["ok"]),
}
with open(os.path.join(ROOT, "data", "48_even_index_lemma.json"), "w", encoding="utf-8") as fh:
    json.dump(out, fh, ensure_ascii=False, indent=1)

print("")
for k in vals:
    comb0, sg0 = hits[k][0]
    print(f"  U = {k:>3s}｜例：" + ", ".join(f"{'+' if s > 0 else '−'}x{b_}(=γ{2*b_})" for b_, s in zip(comb0, sg0))
          + f"｜共 {len(hits[k])} 種寫法")
print("")
for c in chk:
    print(("PASS  " if c["ok"] else "FAIL  ") + c["name"] + (f"  [{c['detail']}]" if c["detail"] else ""))
print(f"RESULT {out['n_pass']}/{out['n_total']} PASS")
raise SystemExit(0 if out["n_fail"] == 0 else 1)
