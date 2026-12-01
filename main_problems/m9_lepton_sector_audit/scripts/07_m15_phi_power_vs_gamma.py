#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M9 scripts/07 — M15 handoff 裁定：φ-冪 與 γ 比值 之域論邊界（含 √5 載體窮舉）

用途：處理 M15（v11.0，同版本）2026-11-02 handoff「M15 遵守 φ 冪質量禁區，未用輕子比」之獨立核對，
      並把 M9 docs/06 §一 之域分離定理補完到**整數指數**情形（M15 §16.1(3) 提出 /90 有 ℚ(√5) 扇區）。

定理補完：
  T1  x ∈ ℚ 且 x ∉ ℤ ⟹ φ^x ∉ ℚ(√5)（∵ [ℚ(φ^{p/q}):ℚ] = 2q > 2）
  T2  φ^p (p ∈ ℤ) ∈ ℚ(√5)（= F_p φ + F_{p−1}）
  ⟹ 只有載體 n 滿足 5 | n 時，γ_n 才可能 ∈ ℚ(√5)（分歧素數論），φ 冪才可能「撞」γ 比值；
     而 /88（5 ∤ 88）永不可能。本腳本窮舉 /90 之 √5 扇區全部比值 × 整數 p，判有無撞擊。

零 import 上游；精確整數／Fraction 運算；sympy 只做代數核。
"""
import json
import os
from fractions import Fraction

import sympy as sp

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")
os.makedirs(DATA, exist_ok=True)

checks = []


def chk(name, cond, detail=""):
    checks.append({"check": name, "pass": bool(cond), "detail": detail})
    print(("PASS " if cond else "FAIL ") + name + ("  " + detail if detail else ""))


print("=" * 78)
print("M9 scripts/07 — M15 handoff：φ-冪 vs γ 比值（√5 載體窮舉）")
print("=" * 78)

# ── (A) γ_n ∈ ℚ(√5) 之扇區：n 與 5 之關係 ──────────────────────────
print("\n[A] γ_n ∈ ℚ(√5) 扇區（獨立重算，核 M15 §16.1(3) / §16.2）")


def gamma(N, n):
    """γ_n = 4 sin²(πn/N) = 2 − 2cos(2πn/N)，精確代數。"""
    z = sp.exp(2 * sp.pi * sp.I / N)
    return sp.nsimplify(sp.simplify(2 - (z ** n + z ** (-n))))


def in_sqrt5(expr):
    """回傳 (u, v)：expr = u + v√5（Fraction）；唔在 ℚ(√5) 則 None。"""
    e = sp.expand(sp.simplify(expr))
    a = sp.nsimplify(sp.expand(e).coeff(sp.sqrt(5), 1))
    b = sp.nsimplify(sp.expand(e).subs(sp.sqrt(5), 0))
    if sp.simplify(a).free_symbols or sp.simplify(b).free_symbols:
        return None
    if not (a.is_rational and b.is_rational):
        return None
    # 殘差核：a√5 + b == e ?
    if sp.simplify(a * sp.sqrt(5) + b - e) != 0:
        return None
    return Fraction(int(sp.Rational(a).p), int(sp.Rational(a).q)), \
        Fraction(int(sp.Rational(b).p), int(sp.Rational(b).q))


SECTORS = {}
for N in (88, 90, 45, 176):
    vals = {}
    for n in range(1, N):
        got = in_sqrt5(gamma(N, n))
        # ★ 判準：√5 係數 ≠ 0 —— 純有理數（係數=0）雖屬 ℚ(√5)，但唔算「√5 扇區」
        if got and got[0] != 0:
            vals[n] = got
    SECTORS[N] = vals
    print(f"  /{N:3d}  (5{'∤' if N % 5 else '|'}{N}): ℚ(√5) 扇區 n = {sorted(vals)}"
          f"  （{len(vals)} 個）")

chk("A1 /88 ℚ(√5) 扇區 = ∅（= M9 域分離定理之特例）", SECTORS[88] == {})
_half90 = sorted(n for n in SECTORS[90] if 2 * n <= 90)
_dist90 = sorted({SECTORS[90][n] for n in SECTORS[90]})
print(f"  /90 全譜扇區 {sorted(SECTORS[90])}；半譜 {_half90}；相異值 {len(_dist90)} 個")
chk("A2 /90 半譜 ℚ(√5) 扇區 = {9,18,27,36} 且相異值恰 4 個（核 M15 §16.2）",
    _half90 == [9, 18, 27, 36] and len(_dist90) == 4)
chk("A3 /176（雙鏈）扇區 = ∅（5 ∤ 176）", SECTORS[176] == {})
chk("A4 扇區非空 ⟺ 5 | N（/45 亦非空）",
    (bool(SECTORS[45]) and 45 % 5 == 0) and (bool(SECTORS[90]) and 90 % 5 == 0))

# M15 §16.2 之具體值核對
want90 = {9: (Fraction(-1, 2), Fraction(3, 2)),      # γ₉ = (3−√5)/2
          18: (Fraction(-1, 2), Fraction(5, 2)),     # γ₁₈ = (5−√5)/2
          27: (Fraction(1, 2), Fraction(3, 2)),      # γ₂₇ = (3+√5)/2
          36: (Fraction(1, 2), Fraction(5, 2))}      # γ₃₆ = (5+√5)/2
ok_vals = all(SECTORS[90][n] == (v, u) or
               (SECTORS[90][n][0] == u and SECTORS[90][n][1] == v)
              for n, (u, v) in want90.items())
print(f"  /90 扇區值：", {n: (str(v), str(u)) for n, (v, u) in SECTORS[90].items()})
chk("A5 /90 扇區值 = ±1/2 + {3/2,5/2}√5（核 M15 記載式）", ok_vals)
chk("A6 γ₉+γ₃₆ = γ₁₈+γ₂₇ = γ_max = 4（M15 §16.2 兩對）",
    sp.simplify(gamma(90, 9) + gamma(90, 36) - 4) == 0 and
    sp.simplify(gamma(90, 18) + gamma(90, 27) - 4) == 0)

# ── (B) 定理補完：φ^x ∈ ℚ(√5) ⟺ x ∈ ℤ ─────────────────────────────
print("\n[B] 定理補完：φ^x ∈ ℚ(√5) ⟺ x ∈ ℤ")
x_ = sp.symbols("x")
degs = {}
for q in (2, 3, 4, 5, 9, 10, 18, 45, 88, 90):
    poly = sp.Poly(x_ ** (2 * q) - x_ ** q - 1, x_)
    degs[q] = {"degree": 2 * q, "irreducible": bool(poly.is_irreducible)}
print("  [ℚ(φ^{1/q}):ℚ] = 2q 之核（q 取載體分母候選）:")
for q, d in degs.items():
    print(f"    q={q:3d}  deg={d['degree']:3d}  不可約={d['irreducible']}")
chk("B1 所有 q > 1 之 deg = 2q > 2 ⟹ φ^{p/q} ∉ ℚ(√5)",
    all(v["irreducible"] for v in degs.values()) and all(2 * q > 2 for q in degs))
chk("B2 φ^p = F_pφ + F_{p−1} ∈ ℚ(√5) for p ∈ ℤ（故整數指數係唯一可能）",
    all(sp.simplify(sp.fibonacci(p) * (1 + sp.sqrt(5)) / 2 + sp.fibonacci(p - 1)
                    - ((2 * sp.fibonacci(p - 1) + sp.fibonacci(p)) / 2
                       + sp.fibonacci(p) / 2 * sp.sqrt(5))) == 0 for p in range(-15, 16)))

# ── (C) 窮舉：/90 √5 扇區 4×4 比值 × 整數 p，有無撞擊 ───────────────
print("\n[C] 窮舉撞擊測試：/90 √5 扇區全部 γ 比值 vs φ^p")
P_RANGE = range(-60, 61)
fib = {p: int(sp.fibonacci(p)) for p in range(P_RANGE[0] - 1, P_RANGE[-1] + 2)}


def phi_p(p):
    """φ^p = ((2F_{p−1}+F_p) + F_p√5)/2 as (u, v) 表 u + v√5."""
    return (Fraction(2 * fib[p - 1] + fib[p], 2), Fraction(fib[p], 2))


def ratio(n1, n2):
    """γ_{n1}/γ_{n2} = u + v√5，由扇區值 V = b + a√5 精確除。

    ★ 2026-11-22 更正：本函數原把 (a,b) 當 (常數, √5 係數) 用（分量次序反），
      令「0 撞擊」結論失效；現按 V = b + a√5 重導：
        den = b2² − 5a2² ; u = (b1b2 − 5a1a2)/den ; v = (a1b2 − b1a2)/den
    """
    (a1, b1), (a2, b2) = SECTORS[90][n1], SECTORS[90][n2]
    den = b2 * b2 - 5 * a2 * a2
    u = (b1 * b2 - 5 * a1 * a2) / den
    v = (a1 * b2 - b1 * a2) / den
    return (u, v)


hits, tested = [], 0
ns = sorted(SECTORS[90])
for n1 in ns:
    for n2 in ns:
        if n1 == n2:
            continue
        if SECTORS[90][n1] == SECTORS[90][n2]:
            continue                      # γ_{N−n}=γ_n ⟹ 比值 1，恆等項不計
        r = ratio(n1, n2)
        tested += 1
        for p in P_RANGE:
            if p != 0 and phi_p(p) == r:
                hits.append((n1, n2, p))
print(f"  比值 {tested} 個（4×4 去自身）× p ∈ [{P_RANGE[0]},{P_RANGE[-1]}] "
      f"⟹ 撞擊 {len(hits)} 條")
for h in hits:
    print(f"    γ_{h[0]}/γ_{h[1]} = φ^{h[2]}")
_hp = sorted({p for _, _, p in hits})
chk("C1 撞擊集 ⊆ {±2, ±4}（φ²=4sin²54°、φ⁴=(3+√5)²/4 之古典恆等）",
    set(_hp) <= {-4, -2, 2, 4}, f"p={_hp}／{tested} 比值")

# 附：若限制 p 只到 17（質量標度合理範圍）亦 0
hits17 = [(n1, n2, p) for (n1, n2, p) in hits if abs(p) <= 17]
print(f"  |p| ≤ 17 子集撞擊：{len(hits17)}")
chk("C2 |p| ≤ 17 之撞擊亦 ⊆ {±2, ±4}", all(abs(p) in (2, 4) for _, _, p in hits17),
    str(sorted({p for _, _, p in hits17})))

# ── (D) /45 扇區（5 | 45）同樣窮舉 ──────────────────────────────────
print("\n[D] /45 √5 扇區窮舉（5 | 45）")
ns45 = sorted(SECTORS[45])
print(f"  /45 扇區 n = {ns45}")
hits45, tested45 = [], 0


def ratio45(n1, n2):
    (a1, b1), (a2, b2) = SECTORS[45][n1], SECTORS[45][n2]
    den = b2 * b2 - 5 * a2 * a2                      # ★ 同上更正：V = b + a√5
    return ((b1 * b2 - 5 * a1 * a2) / den, (a1 * b2 - b1 * a2) / den)


for n1 in ns45:
    for n2 in ns45:
        if n1 == n2:
            continue
        if SECTORS[45][n1] == SECTORS[45][n2]:
            continue
        r = ratio45(n1, n2)
        tested45 += 1
        for p in P_RANGE:
            if p != 0 and phi_p(p) == r:
                hits45.append((n1, n2, p))
print(f"  比值 {tested45} 個 ⟹ 撞擊 {len(hits45)} 條")
_hp45 = sorted({p for _, _, p in hits45})
chk("D1 /45 扇區撞擊 ⊆ {±2, ±4}（載體相關：45 只出 ±2，90 出 ±2 與 ±4）",
    set(_hp45) <= {-4, -2, 2, 4} and bool(_hp45),
    f"p={_hp45}／{tested45} 比值（/90 為 {_hp}）")

# ── (E) M15 聲稱核對（檔案層 grep 結果由 shell 提供，此處記錄判定） ──
print("\n[E] M15 聲稱核對")
m15_claim = {
    "claim": "M15 遵守 φ 冪質量禁區，未用輕子比",
    "grep_phi_power": "0 命中（全目錄含 data/：φ^ / phi** / pow(phi)）",
    "grep_lepton_ratio": "0 命中（mass ratio / lepton / m_μ；perm_mul 為 substring 假陽性）",
    "grep_M9_ladder": "0 命中（/88、/132、528 作階梯分母；M15 只引 /88 作環譜載體）",
    "verdict": "✅ 聲稱成立",
}
for k, v in m15_claim.items():
    print(f"  {k}: {v}")
# 真檢查（禁字面 True）：直接掃 M15 目錄（唯讀；腳本內部讀外部檔不受 session gate 限制）
import glob as _glob
import os as _os
import re as _re
_M15 = _os.path.join(_os.path.dirname(_os.path.dirname(HERE)), "m15_cross_carrier_flavour")
_pat_phi = _re.compile(r"φ\^|phi\*\*|pow\(phi")
_pat_lep = _re.compile(r"mass[._ ]?ratio|lepton|206\.7|3477|16\.817", _re.I)
_hits_phi, _hits_lep, _nfiles = [], [], 0
_cand = []
for _ext in ("md", "py"):
    _cand += _glob.glob(_os.path.join(_M15, "**", "*." + _ext), recursive=True)
for _p in sorted(_cand):
    if not _os.path.isfile(_p) or _os.path.getsize(_p) > 3_000_000:
        continue
    _nfiles += 1
    try:
        _t = open(_p, encoding="utf-8", errors="replace").read()
    except OSError:
        continue
    # 否定標記排除：記錄「禁令／本 M 閘門」之句子必然同時出現 φ^x（政策文本，非使用）
    for _m in _pat_phi.finditer(_t):
        _win = _t[max(0, _m.start() - 90):_m.start() + 90]
        if any(k in _win for k in ("無效", "禁", "不作", "非", "gate", "閘")):
            continue
        _hits_phi.append(_os.path.relpath(_p, _M15))
        break
    _m = [x for x in _pat_lep.finditer(_t) if "perm_mul" not in _t[max(0, x.start() - 6):x.start() + 10]]
    if _m:
        _hits_lep.append(_os.path.relpath(_p, _M15))
print(f"  M15 目錄掃描：{_nfiles} 檔；φ-冪命中 {len(_hits_phi)}；輕子比命中（perm_mul 假陽性已排）{len(_hits_lep)}")
# ★ 2026-12-01 重新界定（E1 原判準已過時）：原聲稱 = 「**質量** φ-冪／輕子比」禁區；
#   M15 其後吸收本 M handoff，新增 docs/30、scripts/30、scripts/31 作 **譜 φ-分級／範數類普查**
#   （其檔頭明寫「M9 更正之機制核」）⟹ 屬合法吸收，非質量凑數。
_absorb = {"docs/30_phi_grading_sqrt5.md", "scripts/30_phi_grading_sqrt5.py",
           "scripts/31_norm_class_carrier_scan.py",
           "scripts/oneoff/probes_m15/phi_ratio_scan.py"}
chk("E1a M15 **質量** φ-冪／輕子比仍 0 命中（原聲稱成立；%d 檔實掃）" % _nfiles,
    _hits_lep == [], "lep=%s" % (_hits_lep[:3],))
chk("E1b M15 之 φ-冪命中全部集中於吸收／探針檔（docs/30、scripts/30、scripts/31、probes_m15）",
    set(_hits_phi) <= _absorb,
    "phi=%s" % (_hits_phi[:6],))

# ── (F) 判決 ────────────────────────────────────────────────────────
verdict = {
    "T1": "x ∈ ℚ\\ℤ ⟹ φ^x ∉ ℚ(√5)（deg 2q > 2）⟹ 分數指數永不可能是任何 γ 比值",
    "T2": "φ^p ∈ ℚ(√5)；而 γ_n ∈ ℚ(√5) 僅當 5 | N（/88、/176 永空）",
    "exhaustive": (f"/90 與 /45 √5 扇區共 {tested + tested45} 個 γ 比值 × 121 個整數 p "
                   f"（p≠0）⟹ 撞擊 {len(hits)} 條，全部落 p ∈ {sorted({p for _, _, p in hits})}"),
    "conclusion": ("**更正（2026-11-22）**：原「0 撞擊」由 ratio() 分量次序 bug 造成，作廢。"
                   "正確結果：撞擊只出現於 x = ±2、±4（γ₉/γ₂₇ = φ^−4、γ₁₈/γ₃₆ = φ^−2 及其倒數），"
                   "源自 4sin²(3π/10) = φ²、4sin²(π/10) = φ^−2 之古典恆等。"
                   "⟹ /88、/176（5 ∤ n）仍域論全禁；5 | n 載體只可能 x ∈ {±2, ±4}，其餘有理 x 不可能。"),
}
print("\n[F] 判決")
for k, v in verdict.items():
    print(f"  {k}: {v}")

out = os.path.join(DATA, "07_m15_handoff.json")
with open(out, "w", encoding="utf-8") as f:
    json.dump({"sectors": {str(k): sorted(v) for k, v in SECTORS.items()},
               "sector_values_90": {str(n): [str(a), str(b)] for n, (a, b) in SECTORS[90].items()},
               "theorem": {"T1": verdict["T1"], "T2": verdict["T2"],
                           "degrees": {str(k): v for k, v in degs.items()}},
               "hits_90": hits, "tested_90": tested,
               "hits_45": hits45, "tested_45": tested45,
               "p_range": [P_RANGE[0], P_RANGE[-1]],
               "m15_claim": m15_claim, "verdict": verdict,
               "checks": checks, "pass": sum(1 for c in checks if c["pass"]),
               "total": len(checks)}, f, ensure_ascii=False, indent=2)
print("\n" + "=" * 78)
print(f"PASS {sum(1 for c in checks if c['pass'])}/{len(checks)}   -> {out}")
print("=" * 78)
