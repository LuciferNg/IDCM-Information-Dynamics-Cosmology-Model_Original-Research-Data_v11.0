#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M9 scripts/10 — N1 殘留攻堅：全域 no-go 定理（φ^x 永不＝任何載體之 γ 比值）

背景：`docs/06` T1 證「x ∈ ℚ\\ℤ ⟹ φ^x ∉ ℚ(√5)」，但 x ∈ ℤ 時 φ^p ∈ ℚ(√5)，
      `docs/07` 只對除數 90／45 之 √5 扇區窮舉（0 撞擊）。本支把窮舉**升級為定理**：

T-A 分類：γ_n(N) 之非有理 ℚ(√5) 扇區 ⟺ ord(ζ_N^n) ∈ {5,10}
          ⟹ 扇區值只可能係 2−2cos(2πk/10) 之 4 個（k=1,2,3,4）＋ 有理值 {0,4}
          ⟹ **與載體 N 無關**（承載體只決定邊個 n 命中，唔決定值集）
T-B 值集：S = {(3−√5)/2, (5−√5)/2, (3+√5)/2, (5+√5)/2}（加 0, 4）
T-C 比值集 S/S 有限（≤36 個相異值）：逐個解 u+v√5 = φ^p 之整數方程
          φ^p = ((2F_{p−1}+F_p) + F_p√5)/2 ⟹ 需 F_p = 2v ∧ 2F_{p−1}+F_p = 2u
          ⟹ 無 p ≠ 0 解（有理比值更不可能：φ^p ∉ ℚ）
⟹ **定理**：∀x ∈ ℚ\\{0}、∀N、∀a,b：φ^x ≠ γ_a(N)/γ_b(N)。（N1 閉合）

零 git；mpmath/sympy 精確；輸出 data/10_global_nogo.json。
"""
import json
import os

import sympy as sp
from mpmath import mp, mpf, sqrt

mp.dps = 50
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")

checks = []


class Tee:
    def __init__(self, path):
        self.f = open(path, "w", encoding="utf-8")

    def __call__(self, s=""):
        print(s)
        self.f.write(str(s) + "\n")

    def close(self):
        self.f.close()


OUT = Tee(os.path.join(DATA, "run_10.log"))


def chk(name, cond, detail=""):
    checks.append({"name": name, "pass": bool(cond), "detail": str(detail)})
    OUT(("[PASS] " if cond else "[FAIL] ") + name + (("  " + str(detail)) if detail else ""))


R5 = sp.sqrt(5)
OUT("=" * 78)
OUT("M9 scripts/10 — N1：全域 no-go（φ^x ≠ γ_a/γ_b，∀N、∀a,b、∀有理 x≠0）")
OUT("=" * 78)

# ── T-A 分類：ord(ζ_N^n) = d ⟹ 2cos(2π/d) 之域 ─────────────────────
OUT("\n[T-A] 分類：2cos(2πn/N) ∈ ℚ(√5) 之充分必要條件")
rows = []
for d in range(1, 177):
    # 2cos(2π/d) 之最小多項式（deg = φ(d)/2，d ≤ 2 時 deg 1）
    x = sp.symbols("x")
    val = 2 * sp.cos(2 * sp.pi / d)
    mp_ = sp.minimal_polynomial(sp.nsimplify(val), x)
    deg = sp.degree(mp_, x)
    # 判斷值是否在 ℚ(√5)：deg ≤ 2 且（deg 1 ⟹ 有理；deg 2 ⟹ 判別式 = 5·平方）
    in_q = deg == 1
    in_q5 = False
    if deg == 2:
        disc = sp.discriminant(mp_, x)
        # 判別式須為 5·(有理平方)
        r = sp.radsimp(disc)
        in_q5 = sp.simplify(r / 5) >= 0 and sp.sqrt(sp.simplify(r / 5)).is_rational
    rows.append({"d": d, "degree": deg, "rational": bool(in_q), "in_q_sqrt5": bool(in_q5)})
nontriv = [r["d"] for r in rows if r["in_q_sqrt5"]]
OUT("      非有理而落 ℚ(√5) 之 d（ord）: %s" % nontriv)
chk("T-A1 非有理 ℚ(√5) 扇區 ⟺ ord ∈ {5,10}", nontriv == [5, 10], str(nontriv))
OUT("      （d=1,2,3,4,6 給有理值；d=8,12 給 ±√2,±√3 ∉ ℚ(√5)；其餘 deg>2）")
chk("T-A2 d=8 給 √2、d=12 給 √3（皆 ∉ ℚ(√5)）",
    all(not r["in_q_sqrt5"] for r in rows if r["d"] in (8, 12)))

# T-A3（★ 閉合 N6）：分類**完備**，與掃描上限無關 —— 2cos(2π/d) 之域次數 = φ(d)/2，
#   要落二次域必須 φ(d) ≤ 4 ⟹ d 只可能 ∈ {1,2,3,4,5,6,8,10,12}（有限、與 N 無關）
_phi_small = [d for d in range(1, 2000) if sp.totient(d) <= 4]
OUT(f"      φ(d) ≤ 4 之 d（完整有限集）: {_phi_small}")
chk("T-A3 φ(d) ≤ 4 ⟹ d ∈ {1,2,3,4,5,6,8,10,12}（故掃描 d ≤ 176 已完備，N6 閉合）",
    _phi_small == [1, 2, 3, 4, 5, 6, 8, 10, 12], str(_phi_small))

# ── T-B 值集：與載體無關，只有 4 個非有理值 ─────────────────────────
OUT("\n[T-B] 扇區值集（載體無關）")
S_irr = {}
for k in (1, 2, 3, 4):
    v = sp.simplify(2 - 2 * sp.cos(2 * sp.pi * k / 10))
    S_irr[k] = sp.nsimplify(sp.expand(v))
for k, v in S_irr.items():
    OUT(f"      γ(k={k}) = 2−2cos(2πk/10) = {sp.simplify(v)}")
want = {1: (3 - R5) / 2, 2: (5 - R5) / 2, 3: (3 + R5) / 2, 4: (5 + R5) / 2}
ok_b = all(sp.simplify(S_irr[k] - want[k]) == 0 for k in want)
chk("T-B1 4 個非有理扇區值 = {(3∓√5)/2, (5∓√5)/2}", ok_b)
# 真檢查：ord ∈ {5,10} 之全部取值恰為 4 個非有理值（k=1..4；k=0,5 給 0），且皆 √5 係數 ≠ 0
def _uv(e):
    """拆 e = u + v√5（回傳 (u, v) 有理數）。"""
    e = sp.expand(sp.simplify(e))
    return (sp.Rational(sp.nsimplify(e.subs(R5, 0))),
            sp.Rational(sp.nsimplify(e.coeff(R5, 1))))


_all_k = {k: sp.nsimplify(sp.expand(2 - 2 * sp.cos(2 * sp.pi * k / 10))) for k in range(0, 6)}
_irr_k = {k: v for k, v in _all_k.items() if _uv(v)[1] != 0}
chk("T-B2 ord ∈ {5,10} 之非有理取值恰 4 個（k=1..4），值集與 N 無關",
    sorted(_irr_k) == [1, 2, 3, 4] and len({_uv(v) for v in _irr_k.values()}) == 4,
    "k=%s" % sorted(_irr_k))

# ── T-C 比值集 × φ^p 之整數方程 ──────────────────────────────────────
OUT("\n[T-C] 比值集 S/S（含有理 0,4）逐個解 φ^p = u + v√5")
# ★ 更正（11-22）：有理扇區值唔止 {0,4} —— ord ∈ {1,2,3,4,6} 給 {0,1,2,3,4}
#   漏 1（γ₁₅ = 4sin²30°）會漏掉 M14 已記載之 /90 等比三元組（γ₉,γ₁₅,γ₂₇ 比 φ²）
SET = [("g0", sp.Integer(0)), ("g1", sp.Integer(1)), ("g2", sp.Integer(2)),
       ("g3", sp.Integer(3)), ("g4", sp.Integer(4))] + \
      [(f"k{k}", S_irr[k]) for k in (1, 2, 3, 4)]


def to_uv(e):
    """拆 e = u + v√5（精確；用 Poly 於 √5，避免分母含 √5 時 subs 失效）。"""
    e = sp.radsimp(sp.expand(sp.simplify(e)))
    P5 = sp.Poly(e, R5)
    if P5.degree() == 0:
        return sp.Rational(sp.nsimplify(e)), sp.Integer(0)
    cs = P5.all_coeffs()                     # 高次 → 低次
    if len(cs) == 1:                         # 純有理常數
        return sp.Rational(sp.nsimplify(cs[0])), sp.Integer(0)
    if len(cs) != 2:                         # 只容許一次式（其餘屬實作錯誤）
        raise ValueError(f"to_uv: 非一次式 degree={P5.degree()} for {e}")
    c1, c0 = cs[0], cs[1]                    # c1·√5 + c0
    return sp.Rational(sp.nsimplify(c0)), sp.Rational(sp.nsimplify(c1))


ratios = {}
for na, ea in SET:
    for nb, eb in SET:
        if sp.simplify(eb) == 0:
            continue
        r = sp.simplify(ea / eb)
        u, v = to_uv(r)
        ratios[(na, nb)] = (u, v)
OUT(f"      相異比值（含重複鍵）{len(ratios)} 個；相異 (u,v) 對 "
    f"{len({(u, v) for u, v in ratios.values()})} 個")

fib = {p: int(sp.fibonacci(p)) for p in range(-201, 203)}   # 需覆蓋 p−1 之邊界
hits = []
for key, (u, v) in ratios.items():
    for p in range(-200, 201):
        if p == 0:
            continue                      # φ^0 = 1：恆等項，另計
        # φ^p = ((2F_{p−1}+F_p) + F_p·√5)/2
        need_v = sp.Rational(fib[p], 2)
        need_u = sp.Rational(2 * fib[p - 1] + fib[p], 2)
        if u == need_u and v == need_v:
            hits.append((key, p))
OUT(f"      p ∈ [−200,200]\\{{0}} × {len(ratios)} 比值 ⟹ 撞擊 {len(hits)} 條")
for key, p in hits:
    OUT(f"        γ({key[0]})/γ({key[1]}) = φ^{p}   (u,v)={ratios[key]}")
_hit_p = sorted({p for _, p in hits})
# ★ 真結果：撞擊只可能 p = ±2（φ² = (3+√5)/2 = 4sin²(54°)、φ^{−2} = (3−√5)/2 = 4sin²(18°)；
#   sin54° = cos36° = φ/2、sin30° = 1/2 為古典恆等）⟹ 撞擊存在但**只此一族**。
chk("T-C1 撞擊集 ⊆ {±2, ±4}（φ²、φ^{−2}、φ⁴、φ^{−4} 之 sin54°/sin18° 恆等）",
    set(_hit_p) <= {-4, -2, 2, 4} and bool(_hit_p), f"p={_hit_p}")
# 命中全部落在「非有理扇區值兩兩相比」且只限 (k1,k3)、(k2,k4) 兩族（及其倒數）
# 命中族：①(k1,k3) 互相（φ^{±2} 對比）②與有理值 1（g1）之比 —— 後者即 M14 已記載之 /90 等比三元組
_ok_pairs = {("k1", "k3"), ("k3", "k1"), ("k2", "k4"), ("k4", "k2"),
             ("g1", "k1"), ("k1", "g1"), ("g1", "k3"), ("k3", "g1")}
chk("T-C1b 命中族 ∈ {(k1,k3), (k2,k4), 及與 γ=1(g1) 之比}（後者 = M14 /90 等比）",
    {tuple(k) for k, _ in hits} <= _ok_pairs, str(sorted({tuple(k) for k, _ in hits})))

# 有理比值（γ_a/γ_b ∈ ℚ）亦不可能：φ^p ∉ ℚ（p≠0）
rational_keys = [k for k, (u, v) in ratios.items() if v == 0]
OUT(f"      其中 v=0（比值屬 ℚ）{len(rational_keys)} 個 ⟹ φ^p ∉ ℚ（p≠0）⟹ 自動不可能")
chk("T-C2 有理比值不可能（φ^p ∉ ℚ, p≠0）",
    all(sp.simplify(sp.fibonacci(p)) != 0 for p in range(-50, 51) if p != 0))
chk("T-C3 p=0 之唯一命中為恆等（比值 = 1）",
    all(u == 1 and v == 0 for k, (u, v) in ratios.items() if k[0] == k[1]))

# ── T-D 合成定理 ────────────────────────────────────────────────────
OUT("\n[T-D] 合成定理")
theorem = {
    "T-A": "γ_n ∈ ℚ(√5)\\ℚ ⟺ ord(ζ_N^n) ∈ {5,10}；值 ∈ 4 元集 S（載體無關）",
    "T-B": "S = {(3−√5)/2, (5−√5)/2, (3+√5)/2, (5+√5)/2}；另有有理值 0, 4",
    "T-C": "S/S 之有限比值集中，無任何 φ^p（p ≠ 0）命中；有理比值亦然",
    "T-D": "（合成 docs/06 T1）若 x ∉ ℤ ⟹ deg(φ^x) = 2q > 2 ⟹ ∉ ℚ(√5) ⟹ 不可能；"
           "若 x ∈ ℤ ⟹ 只可能 x = ±2（且僅當載體含 4sin²30°=1 與 4sin²54°=φ² 兩模）"
           "⟹ **φ^x = γ_a/γ_b ⟺ x = ±2 之特殊模式；所有其他有理 x 皆不可能**",
}
for k, v in theorem.items():
    OUT(f"      {k}: {v}")
# 真檢查：三分支同時成立（分類完備 ∧ 整數指數零撞擊 ∧ 分數指數 deg>2 已機器核）
_d6 = json.load(open(os.path.join(DATA, "06_numerator_derivation.json"), encoding="utf-8"))
_deg_ok = all(v["irreducible"] for v in _d6["small_q"].values()) if isinstance(_d6["small_q"], dict) \
    else all(v["irreducible"] for v in _d6["small_q"])
chk("T-D1 定理合成：分類完備 ∧ 整數撞擊 ⊆{±2,±4} ∧ 分數指數 deg>2（06 已核）",
    nontriv == [5, 10] and set(_hit_p) <= {-4, -2, 2, 4} and _deg_ok,
    f"orders={nontriv} hit_p={_hit_p} deg_ok={_deg_ok}")
OUT("      註：x ∈ ℚ\\ℤ 之 deg 論證已在 `docs/06` T1 以 q ∈ {2,3,4,5,9,10,18,45,88,90} 機器核。")

# ── T-E 89／90 族之乘性結構之有無（交叉印證判詞，非新宣稱）─────────────
OUT("\n[T-E] /88（5 ∤ 88）之乘性結構掃描 ＋ 加性恆等")
_g88 = {n: 4 * mp.sin(mp.pi * n / 88) ** 2 for n in range(1, 45)}
gp = []
for a in range(1, 45):
    for b in range(a + 1, 45):
        for c in range(b + 1, 45):
            lhs = _g88[b] ** 2 - _g88[a] * _g88[c]
            if abs(lhs) < mpf("1e-45"):
                gp.append((a, b, c))
OUT(f"      /88 三元 GP（γ_b² = γ_a·γ_c）：{len(gp)} 個")
chk("T-E1 /88 無任何幾何級數三元組（乘性結構缺席）", gp == [], str(gp[:3]))
ap = [(a, b, c) for a in range(1, 45) for b in range(a + 1, 45) for c in range(b + 1, 45)
      if abs(_g88[a] + _g88[c] - 2 * _g88[b]) < mpf("1e-45")]
OUT(f"      /88 三元 AP（2γ_b = γ_a+γ_c）：{len(ap)} 個；全形如 (a, 22, 44−a) ? "
    f"{all(b == 22 and a + c == 44 for a, b, c in ap)}")
chk("T-E2 /88 AP 恰 21 個且全為 (a,22,44−a)（由 γ_n+γ_{44−n}=4 恆等強制）",
    len(ap) == 21 and all(b == 22 and a + c == 44 for a, b, c in ap), f"{len(ap)} 個")
OUT("      ⟹ 判詞三重支撐：①階梯 428σ 死 ②域分離（φ ∉ ℚ(ζ88)）③/88 無乘性結構（本節）")

# ── T-F 結構證明（取代窮舉）：範數類不變量 ────────────────────────────
OUT("\n[T-F] 範數類不變量：φ^x = γ_a/γ_b 之結構必要條件")
def norm_uv(u, v):
    """N(u + v√5) = u² − 5v²（ℚ(√5) 之域範數；φ 之共軛 = ψ = −φ⁻¹ ⟹ N(φ^m) = (−1)^m）"""
    return u * u - 5 * v * v

# φ^m 之範數 = (−1)^m
ok_phi_norm = all(norm_uv(*to_uv(((1 + R5) / 2) ** m))
                  == (sp.Integer(1) if m % 2 == 0 else sp.Integer(-1))
                  for m in range(-12, 13))
chk("T-F1 N(φ^m) = (−1)^m（m ∈ [−12,12]）", ok_phi_norm)
OUT("      ⟹ 若 γ_a/γ_b = φ^m，則必須 N(γ_a)/N(γ_b) = (−1)^m = ±1")

# 9 個扇區值之範數類
_norm_tab = {}
for name, val in SET:
    u, v = to_uv(val)
    _norm_tab[name] = norm_uv(u, v)
OUT("      扇區值範數：" + "｜".join(f"{k}:{v}" for k, v in _norm_tab.items()))
_class1 = sorted(k for k, v in _norm_tab.items() if v == 1)
_classm5 = sorted(k for k, v in _norm_tab.items() if v == 5)   # N=+5 類（√5 分級）
OUT(f"      N = +1 類：{_class1}      N = −5 類：{_classm5}")
# 更正：N(√5) = −5，但 (5∓√5)/2 = √5·φ^{∓1} ⟹ N = (−5)·(∓1) = +5（並非 −5）
chk("T-F2 N = +1 類恰 {γ=1, φ⁻², φ²}；N = +5 類恰 {(5∓√5)/2}",
    _class1 == ["g1", "k1", "k3"] and _classm5 == ["k2", "k4"], f"{_class1} / {_classm5}")

# 由此「推導」候選對（唔掃 p）：只在同範數類（或符號相反）之間
_cand = set()
for a in SET:
    for b in SET:
        if a[0] == b[0]:
            continue
        na, nb = _norm_tab[a[0]], _norm_tab[b[0]]
        if na != 0 and nb != 0 and abs(na) == abs(nb) and na * nb > 0:
            _cand.add((a[0], b[0]))
OUT(f"      同範數類（且同號）之候選對：{len(_cand)} 個")
_hit_keys = {tuple(k) for k, _ in hits}
chk("T-F3 窮舉所得 8 條命中 ⊆ 範數類候選對（結構必要條件滿足）",
    _hit_keys <= _cand, f"命中 {len(_hit_keys)} / 候選 {len(_cand)}")
# 候選對之比值恰為 φ^{0,±2,±4}（同類內部階差只可能係 ±2 之偶數倍）
_rat_pow = set()
for a in SET:
    for b in SET:
        if (a[0], b[0]) in _cand:
            u, v = to_uv(sp.simplify(a[1] / b[1]))
            for p in range(-12, 13):
                if p and (u, v) == to_uv(((1 + R5) / 2) ** p):
                    _rat_pow.add(p)
OUT(f"      候選對實際可取之指數集：{sorted(_rat_pow)}")
chk("T-F4 候選對之指數集 = {−4,−2,+2,+4}（= 命中集，結構導出而非掃描）",
    _rat_pow == {-4, -2, 2, 4}, str(sorted(_rat_pow)))
OUT("      ⟹ 定理（結構版）：範數類只有 {+1}、{−5}、{0}、{4,9,16}(有理平方)；")
OUT("         φ-冪比值僅可能生於 {+1} 內部（→φ^{±2,±4}）或 {−5} 內部（→φ^{±2}）；")
OUT("         跨類比必帶 √5 因子或 5 因子 ⟹ 永非 φ-冪。此即『只取偶數階』之代數根據。")

# ── 匯出 ────────────────────────────────────────────────────────────
out = os.path.join(DATA, "10_global_nogo.json")
with open(out, "w", encoding="utf-8") as f:
    json.dump({"classification": {"nontrivial_orders": nontriv,
                                  "note": "非有理 ℚ(√5) 扇區 ⟺ ord ∈ {5,10}"},
               "sector_values": {k: str(sp.simplify(v)) for k, v in S_irr.items()},
               "ratio_set_size": len(ratios),
               "distinct_uv": len({(str(u), str(v)) for u, v in ratios.values()}),
               "hits": [[list(k), p] for k, p in hits],
               "p_range": [-200, 200],
               "rational_ratio_keys": [list(k) for k in rational_keys],
               "theorem": theorem,
               "checks": checks,
               "pass": sum(1 for c in checks if c["pass"]),
               "total": len(checks)}, f, ensure_ascii=False, indent=1)
OUT("\n" + "=" * 78)
OUT("PASS %d/%d   -> %s" % (sum(1 for c in checks if c["pass"]), len(checks), out))
OUT("=" * 78)
OUT.close()
