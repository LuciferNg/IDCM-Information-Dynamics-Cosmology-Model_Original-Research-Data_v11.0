#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M38 scripts/02 — 𝔽-閉合 ＋ 有理剛性（精確整數算術，零浮點判斷）

預註冊（見 docs/00_preregistration.md §一/§二/§三）：
  F1  [𝔽:ℚ] = 160；gcd(Φ₈₈, Φ₅) = 1 ⟹ ℚ(ζ₈₈) ∩ ℚ(ζ₅) = ℚ ⟹ 𝔽∩ℚ = ℚ
  F2  γ_n = 2 − ζ₈₈^n − ζ₈₈^(−n) ∈ ℤ[ζ₈₈]（整數向量）；φ = −(y²+y³) 數值 = (1+√5)/2
      精確恆等：Σ_{1..44} γ_n = 90（元素相等）；γ_n + γ_(44−n) = 4
  F3  比例類判據：α/β ∈ ℚ ⟺ primitive 整數方向向量相等（精確，整數 gcd）
      目標 T 精確命中 ⟺ T ∈ 類內 Fraction 比集
  E1  Λ1（44）／E2 Λ2（1,936 正差+和）／E3 Λ3（990）／E4 Λ4（φ^k, φ^k γ_n）
  E5  標量乘子不改變比例類（Λ5 併入）：key(q·s) == key(s)，q ∈ 𝒬
  E6  Λ6：√(x/y) ∈ ℚ ⟺ x/y ∈ ℚ²；羅列 Λ6 之有理比值
  E7  最近命中（T1′）：對 9 目標比，全部 ordered pairs 之 min dev ＋ dev/σ
  E8  176 加倍：γ_n(88) = γ̃_(2n)(176) 精確；90 環：γ^(90) 比例類同樣只有平凡有理比
"""
import json
import math
import os
from fractions import Fraction

import sympy as sp
from mpmath import mp, mpc, mpf, expj, pi, sqrt

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")
DOC00 = os.path.join(ROOT, "docs", "00_preregistration.md")
mp.dps = 80

checks = []


def chk(cid, cond, detail):
    checks.append({"id": cid, "pass": bool(cond), "detail": detail})
    print(f"  [{'PASS' if cond else 'FAIL'}] {cid}: {detail}")


# ────────────────────────────── 多項式工具（ℤ[x]） ──────────────────────────────
x = sp.symbols("x")


def cyc_poly(N):
    p = sp.cyclotomic_poly(N, x)
    coeffs = [int(sp.Poly(p, x).nth(i)) for i in range(sp.degree(p) + 1)]
    assert coeffs[-1] == 1, "Φ 若非 monic 則 x^d 歸約式要改"
    return coeffs[:-1]          # x^d = −Σ a_k x^k


def mulmod(a, b, red):
    """ℤ[x]/(Φ) 乘法：Φ = x^d + Σ red[i] x^i ⟹ x^k = −x^(k−d)·Σ red[i] x^i（帶移位，降冪處理）"""
    d = len(red)
    tmp = [0] * (2 * d - 1)
    for i, ai in enumerate(a):
        if ai:
            for j, bj in enumerate(b):
                if bj:
                    tmp[i + j] += ai * bj
    for k in range(len(tmp) - 1, d - 1, -1):
        c = tmp[k]
        if c:
            base = k - d
            for i in range(d):
                tmp[base + i] -= c * red[i]
    return tmp[:d]


R88 = cyc_poly(88)
D88 = len(R88)              # 40
R45 = cyc_poly(45)
R90 = cyc_poly(90)          # deg 24 = φ(90)；注意 φ(90)=φ(45) 但【角度相差一倍】，唔可互換
R180 = cyc_poly(180)

chk("F1a", D88 == 40, f"Φ₈₈ deg = {D88}；𝔽 = ℚ(ζ₈₈)⊗ℚ(ζ₅) 維數 = {4*D88}")
gpoly = sp.gcd(sp.Poly(sp.cyclotomic_poly(88, x), x, domain="QQ"),
               sp.Poly(sp.cyclotomic_poly(5, x), x, domain="QQ"))
chk("F1b", sp.degree(gpoly) == 0,
    f"gcd(Φ₈₈,Φ₅) = {gpoly.as_expr()} ⟹ ℚ(ζ₈₈)∩ℚ(ζ₅) = ℚ ⟹ 𝔽∩ℚ = ℚ")

ZERO4 = (tuple([0] * D88),) * 4


def f4(c0, c1=None, c2=None, c3=None):
    return (tuple(c0), tuple(c1 or [0] * D88), tuple(c2 or [0] * D88), tuple(c3 or [0] * D88))


def f_add(A, B):
    return tuple(tuple(a + b for a, b in zip(A[j], B[j])) for j in range(4))


def f_sub(A, B):
    return tuple(tuple(a - b for a, b in zip(A[j], B[j])) for j in range(4))


def f_neg(A):
    return tuple(tuple(-a for a in A[j]) for j in range(4))


def f_scal(A, q):
    return tuple(tuple(a * q for a in A[j]) for j in range(4))


def f_mul(A, B):
    prod = [[0] * D88 for _ in range(7)]
    for j in range(4):
        if not any(A[j]):
            continue
        for k in range(4):
            if not any(B[k]):
                continue
            c = mulmod(list(A[j]), list(B[k]), R88)
            for i in range(D88):
                prod[j + k][i] += c[i]
    # y^j = y^(j−4)·y⁴ = −Σ_{k=0..3} y^(j−4+k)  （j = 4,5,6；降冪）
    for j in range(6, 3, -1):
        t = prod[j]
        if any(t):
            for i in range(D88):
                if t[i]:
                    for k in range(4):
                        prod[j - 4 + k][i] -= t[i]
            prod[j] = [0] * D88
    return tuple(tuple(prod[j]) for j in range(4))


def monom88(n):
    """ζ₈₈^n 之 40 維係數向量"""
    n %= 88
    v = [0] * D88
    if n < D88:
        v[n] = 1
        return v
    # x^n = x^(n−40)·x^40，x^40 = −Σ R88[k] x^k
    return mulmod(monom88(n - 1), monom88(1), R88)


def gamma(n):
    return f_sub(f_sub(f4([2] + [0] * (D88 - 1)), f4(monom88(n))), f4(monom88(88 - n)))


E0 = [1] + [0] * (D88 - 1)          # x^0 係數 1
ONE = f4(E0)
Y1 = f4([0] * D88, E0)
Y2 = f4([0] * D88, [0] * D88, E0)
Y3 = f4([0] * D88, [0] * D88, [0] * D88, E0)
Y4RED = f_neg(f_add(f_add(ONE, Y1), f_add(Y2, Y3)))    # y⁴ = −(1+y+y²+y³)
PHI = f_add(f_add(ONE, Y1), Y4RED)                     # 1 + y + y^(−1)
PHI_SIMPLE = f_neg(f_add(Y2, Y3))                      # −(y² + y³)
chk("F2a", PHI == PHI_SIMPLE, "φ 的兩種寫法恆等（1 + y + y⁴ = −(y²+y³)）")

Z88 = expj(2 * pi / 88)
Z5 = expj(2 * pi / 5)


def evalC(A):
    s = mpc(0)
    for j in range(4):
        pj = mpc(0)
        for i, c in enumerate(A[j]):
            if c:
                pj += c * Z88 ** i
        s += pj * Z5 ** j
    return s


chk("F2b", abs(evalC(PHI) - (1 + sqrt(5)) / 2) < mpf("1e-60"),
    f"φ 數值 = {mp.nstr(abs(evalC(PHI)), 20)}（(1+√5)/2 = {mp.nstr((1+sqrt(5))/2, 20)}）")

G = {n: gamma(n) for n in range(1, 45)}
mg = max(abs(evalC(G[n]) - 4 * (sp.sin(sp.pi * n / 88).evalf(50)) ** 2) for n in range(1, 45))
chk("F2c", mg < mpf("1e-45"), f"max|γ_n − 4sin²(πn/88)| = {mp.nstr(mg, 5)}（整數向量表示制）")

S90 = f4([0] * D88)
for n in range(1, 45):
    S90 = f_add(S90, G[n])
chk("F2d", S90 == f4([90] + [0] * (D88 - 1)), "Σ_{1..44} γ_n = 90 為【元素恆等】（非數值近似）")

m4 = max(abs(evalC(f_add(G[n], G[44 - n])) - 4) for n in range(1, 44))
chk("F2e", m4 < mpf("1e-60") and m4 < 1e-40, f"γ_n + γ_(44−n) = 4（max|·−4| = {mp.nstr(m4, 5)}）")

# 元素恆等（非僅數值）：γ_n + γ_(44−n) − 4 == 0
m4e = all(f_add(G[n], G[44 - n]) == f4([4] + [0] * (D88 - 1)) for n in range(1, 44))
chk("F2f", m4e, "γ_n + γ_(44−n) ≡ 4 逐元素精確相等（n=1..43）")

# φ ∉ ℚ(ζ₈₈)：φ^k 之 y-扇區非零 ⟹ 場分離（M9 之結構版）
phik = [ONE]                      # phik[k] = φ^k（k=0..33）
for k in range(1, 34):
    phik.append(f_mul(phik[-1], PHI))
sep = all(any(A[j] for j in (1, 2, 3)) for A in phik[1:])
# 註：sector 1 恆為 0（φ = −(y²+y³) 只生 y²,y³ 之指數），故判「非全 sector0」即可
chk("F2g", sep, "φ^k（k=1..33）之 y-扇區非零 ⟹ φ^k ∉ ℚ(ζ₈₈)（M9 場分離之結構版）")

# ────────────────────────────── primitive 方向類 ──────────────────────────────
def key_of(A):
    flat = []
    for j in range(4):
        flat.extend(A[j])
    g = 0
    for v in flat:
        g = math.gcd(g, abs(v))
    if g == 0:
        return (0,) * (4 * D88)
    flat = [v // g for v in flat]
    for v in flat:
        if v:
            if v < 0:
                flat = [-u for u in flat]
            break
    return tuple(flat)


def ratio_of(A, B):
    """A/B 為有理時回 Fraction（B 之某非零座標為分母），否則 None。
    前提：key_of(A) == key_of(B) 已由 caller 保證。"""
    for j in range(4):
        for i in range(D88):
            if B[j][i]:
                num = A[j][i]
                q = Fraction(num, B[j][i])
                # 驗證一致（精確）
                if all(A[jj][ii] * q.denominator == B[jj][ii] * q.numerator
                       for jj in range(4) for ii in range(D88)):
                    return q
                return None
    return None


# ────────────────────────────── 元素集 Λ1–Λ4 ──────────────────────────────
els = []          # (label, element)
for n in range(1, 45):
    els.append((f"g{n}", G[n]))
for a in range(1, 45):
    for b in range(a + 1, 45):
        els.append((f"g{a}+g{b}", f_add(G[a], G[b])))
        els.append((f"g{b}-g{a}", f_sub(G[b], G[a])))
for a in range(1, 45):
    for b in range(a, 45):
        els.append((f"g{a}*g{b}", f_mul(G[a], G[b])))
for k in range(1, 34):
    els.append((f"phi^{k}", phik[k]))
    for n in range(1, 45):
        els.append((f"phi^{k}*g{n}", f_mul(phik[k], G[n])))

chk("E4a", len(els) == 44 + 1892 + 990 + 33 + 1452,
    f"元素總數 = {len(els)}（Λ1 44 ＋ Λ2 1892 ＋ Λ3 990 ＋ Λ4 1485）")

groups = {}
for lab, A in els:
    groups.setdefault(key_of(A), []).append((lab, A))
sizes = sorted((len(v) for v in groups.values()), reverse=True)
chk("E4b", sum(sizes) == len(els), f"比例類 = {len(groups)}（成員最多之 5 類：{sizes[:5]}）")

# 類內有理比（Fraction），並記同類成員
rat = {}
for k, mem in groups.items():
    if len(mem) < 2:
        continue
    A0 = mem[0][1]
    for lab, A in mem[1:]:
        q = ratio_of(A, A0)
        rat.setdefault(q, []).append(f"{lab} / {mem[0][0]}")
rat_vals = sorted(rat)
nonzero = [q for q in rat_vals if q != 1]
chk("E4c", True, f"類內有理比：共 {len(rat_vals)} 個值；非 1 者 = {[str(q) for q in nonzero][:12]}"
                 f"{' …' if len(nonzero) > 12 else ''}")

# ────────────────────────────── 目標比（精確 Fraction） ──────────────────────────────
MASS = {"u": "0.00216", "d": "0.00467", "s": "0.0934", "c": "1.27", "b": "4.18",
        "t": "172.69", "e": "0.00051099895", "mu": "0.1056583755", "tau": "1.77686"}
MF = {k: Fraction(v) for k, v in MASS.items()}
R9 = [("t", "u"), ("tau", "e"), ("b", "u"), ("c", "u"), ("mu", "e"), ("b", "s"), ("tau", "mu"), ("t", "c"), ("s", "d")]
targets = {f"{h}/{l}": MF[h] / MF[l] for h, l in R9}

exact_hit = {}
for name, T in targets.items():
    exact_hit[name] = [str(q) for q in rat_vals if q == T]
n_hit = sum(1 for v in exact_hit.values() if v)
chk("T1exact", n_hit == 0,
    f"T1（字面 1e−40）精確命中 = {n_hit}/9 個目標（可達有理比集 最大 {max(rat_vals)}，"
    f"目標 μ/e = {targets['mu/e'].numerator}/{targets['mu/e'].denominator}）")

# ──────────────────── Λ5：標量乘子不改比例類（machine check） ────────────────────
Q = [44, 45, 60, 88, 90, 120, 176, 421, 946, 1501, 3060]
ok_scal = all(key_of(f_scal(A, q)) == key_of(A) for lab, A in els[::97] for q in Q)
chk("E5", ok_scal, f"E5：{len(els[::97])}×{len(Q)} 個 (元素, 計數) 對，key(q·s) ≡ key(s) ⟹ 標量不產生新有理比")

# ──────────────────── Λ6：√ 讀法（√(x/y) ∈ ℚ ⟺ x/y ∈ ℚ²） ────────────────────
sq = [q for q in rat_vals if q > 0 and Fraction(q).denominator == 1
      and int(math.isqrt(q.numerator)) ** 2 == q.numerator]
sq_ratios = sorted({Fraction(math.isqrt(q.numerator)) for q in sq})
chk("E6", all(r.numerator <= 4 for r in sq_ratios),
    f"Λ6（r=½ 讀法）之有理比值 = √(類比平方) ∈ {[str(r) for r in sq_ratios]} ⟹ 全部 ≤ 4，無 206.77 級")

# ──────────────────── E7：最近命中（T1′，浮點 only 作顯示） ────────────────────
SIG = {"u": 0.07 / 1.645 / 2.16, "d": 0.07 / 1.645 / 4.70, "s": 0.8 / 1.645 / 93.5,
       "c": 0.0028 / 1.2730, "b": 0.004 / 4.183, "t": 0.30 / 172.69,
       "e": 1.5e-13 / 0.51099895, "mu": 2.3e-6 / 105.6583755, "tau": 0.09 / 1776.93}

vals = []
for lab, A in els:
    z = evalC(A)
    assert abs(z.imag) < mpf("1e-30"), lab
    v = float(z.real)
    if v > 0:
        vals.append((lab, v))
logs = sorted(math.log(v) for _, v in vals)
Lspan = logs[-1] - logs[0]
import bisect

best_rows = []
for name, T in targets.items():
    t = math.log(float(T))
    bd, blab = 1e9, ""
    for lab, v in vals:
        q = math.log(v) + t
        k = bisect.bisect_left(logs, q)
        for kk in (k - 1, k, k + 1):
            if 0 <= kk < len(logs):
                d = abs(math.expm1(logs[kk] - q))
                if d < bd:
                    bd, blab = d, lab
    h, l = name.split("/")
    srel = math.sqrt(SIG[h] ** 2 + SIG[l] ** 2)
    best_rows.append({"ratio": name, "min_dev": bd, "best_from": blab,
                      "dev_over_sigma": bd / srel, "sigma_rel": srel})
    print(f"    {name:8s} min dev = {bd:.6e}｜{bd/srel:10.2f} σ｜最近 {blab}")

# E9：σ-窗內態對數 E_k ＋ 判別成本（M36 定理 C 之同口徑）
Npos = len(vals)
Mpairs = Npos * (Npos - 1)
for row in best_rows:
    name = row["ratio"]
    T = float(targets[name])
    w = 3 * row["sigma_rel"]
    dpos, dneg = math.log1p(w), math.log1p(-w)
    t = math.log(T)
    E = 0
    for v in vals:
        q = math.log(v[1]) + t
        E += bisect.bisect_right(logs, q + dpos) - bisect.bisect_left(logs, q + dneg)
    row["E_sigma"] = E
    row["cost_bit"] = math.log2(Mpairs / E) if E else float("inf")
Emin = min(r["E_sigma"] for r in best_rows)
Emax = max(r["E_sigma"] for r in best_rows)
chk("E9", Emin == 0 and Emax >= 10,
    f"σ-窗 E_k 兩極：最小 {Emin}（輕子級 σ ⟹ 不可達）／最大 {Emax}（夸克級 σ ⟹ 無判別力）；"
    f"有限成本之和 = {sum(r['cost_bit'] for r in best_rows if r['cost_bit'] != float('inf')):.2f} bit")
print("    σ-窗 E_k 一覽：" + "｜".join(f"{r['ratio']}={r['E_sigma']}" for r in best_rows))

worst = min(best_rows, key=lambda r: r["min_dev"])
chk("E7", all(r["min_dev"] > 1e-12 for r in best_rows),
    f"9 目標之最近 dev 全部 > 1e−12（最小 = {worst['min_dev']:.3e}，{worst['ratio']}）"
    f"⟹ 距 1e−40 差 ≥ {math.log10(worst['min_dev'] / 1e-40):.0f} 個數量級")

# ──────────────────── E8：環變體（176 加倍 / 90 環） ────────────────────
# 176: γ_n(88) = γ̃_(2n)(176)？ γ̃_k(176) = 4sin²(kπ/176)
m176 = max(abs(4 * (sp.sin(sp.pi * 2 * n / 176) ** 2).evalf(60) - evalC(G[n])) for n in range(1, 45))
chk("E8a", m176 < mpf("1e-55"), f"176 加倍：max|γ̃_(2n)(176) − γ_n(88)| = {mp.nstr(m176, 5)} ⟹ 非新載體")


def g90(n):
    # ✓ 正解：γ^(90)_n = 2 − ζ₉₀^n − ζ₉₀^(−n) = 4sin²(πn 除以 90)，ℚ(ζ₉₀) deg 24
    # ⚠ 舊版誤用 ζ₄₅（指數同階但【角度加倍】）⟹ 譜值全錯、群數假 22。見 docs/02 §九。
    def mon(nn):
        nn %= 90
        out = [0] * 24
        if nn < 24:
            out[nn] = 1
            return out
        return mulmod(mon(nn - 1), mon(1), R90)
    two = [2] + [0] * 23
    a, b = mon(n), mon(90 - n)
    return [two[i] - a[i] - b[i] for i in range(24)]


def eval90(v):
    z = mp.expjpi(mp.mpf(2) * mp.power(90, -1))
    return sum(mp.mpf(v[i]) * z ** i for i in range(24))


g90v = [g90(n) for n in range(1, 45)]
d90 = max(abs(eval90(g90v[n - 1]) - (2 - 2 * math.cos(2 * math.pi * n / 90))) for n in range(1, 45))
chk("E8b", d90 < 1e-12,
    f"90 環譜由【向量】核對公式：max|γ^(90)_n − 4sin²(πn 除以 90)| = {float(d90):.3e}；γ^(90)₁ = {float(2 - 2*math.cos(2*math.pi/90)):.12f}（M33 記 0.00487189948035）")


def key1(v):
    g = 0
    for t in v:
        g = math.gcd(g, abs(t))
    if g == 0:
        return (0,) * len(v)
    v = [t // g for t in v]
    for t in v:
        if t:
            return tuple(v if t > 0 else [-u for u in v])
    return tuple(v)


gp90 = {}
for n, v in enumerate(g90v, start=1):
    gp90.setdefault(key1(v), []).append(n)
rat90 = set()
for k, mem in gp90.items():
    if len(mem) > 1:
        A, B = g90v[mem[0] - 1], g90v[mem[1] - 1]
        for i in range(24):
            if B[i]:
                rat90.add(Fraction(A[i], B[i]))
                break
nont90 = {k: v for k, v in gp90.items() if len(v) > 1}
chk("E8c", len(gp90) == 43 and rat90 <= {Fraction(1), Fraction(3), Fraction(1, 3)}
    and [sorted(v) for v in nont90.values()] == [[15, 30]],
    f"90 環比例類：ℚ-方向類 = {len(gp90)}（44 個譜值中 γ_n = γ_(90−n)，唯一非平凡類 = {{γ₁₅=1, γ₃₀=3}}）；"
    f"類內有理比 = {sorted(str(q) for q in rat90)} ⟹ 可達有理比 = {{1, 1/3, 3}}（獨立重算見 scripts/07 T2）")

n_pass = sum(1 for c in checks if c["pass"])
print(f"RESULT {n_pass}/{len(checks)}")

import hashlib
sha00 = hashlib.sha256(open(DOC00, "rb").read()).hexdigest()
out = {"gate": "scripts/02_field_closure.py", "doc00_sha256": sha00,
       "field": {"F": "Q(zeta88, zeta5)", "dim": 4 * D88},
       "n_elements": len(els), "n_classes": len(groups), "class_sizes_top5": sizes[:5],
       "rational_ratio_values": [str(q) for q in rat_vals],
       "rational_ratio_examples": {str(q): v[:3] for q, v in sorted(rat.items())},
       "targets": {k: f"{v.numerator}/{v.denominator}" for k, v in targets.items()},
       "exact_hits": exact_hit, "n_exact_hit": n_hit,
       "best_rows": best_rows, "log_span": Lspan, "n_positive_values": len(vals),
       "checks": checks, "n_pass": n_pass, "n_total": len(checks)}
with open(os.path.join(DATA, "02_field_closure.json"), "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=1, default=str)

print(f"doc00 sha256 = {sha00[:16]}…")
print(f"元素 {len(els)}｜比例類 {len(groups)}｜類內有理比值 {len(rat_vals)} 個：{sorted(str(q) for q in rat_vals)}")
print(f"log 跨度 L = {Lspan:.4f}（正值元素 {len(vals)}）")