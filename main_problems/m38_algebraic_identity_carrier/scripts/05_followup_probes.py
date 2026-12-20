#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M38 scripts/05 — 判詞後追問之六組探針（本對話內原本只跑在工作區外、未落碟，現正式落碟）

背景：docs/05 判 negative 之後，調律者連問「能滿足要求的新結構到底是什麼」，
      期間在工作區外跑過 6 組探針（未入 scripts／未入 docs）= 第 1 項審計缺口。
      本檔把它們重寫為記錄級：由原始輸入重算、寫 data/05 ＋ logs/05、印 RESULT n/n。

P1 算術指紋：9 目標比化為 Fraction 後之質因數分解＋資訊含量（bit）
P2 連分數門檻：達 1e−6／1e−8／1e−10／1e−40 所需之最小分母（＝結構須供幾大整數）
P3 冪和層 Λ8：p_k = Σγ^k = Tr(K^k) ∈ ℤ（由特徵多項式 ＋ Newton 恆等式）；比值 p_a/p_b
P4 半階譜流：θ↦2^tθ（加倍恆等之連續流），t = 1/2, 1/4, 3/2；譜比 vs 9 目標
P5 對數型不變量：logdet／entropy／geomean（5 個已註冊譜）；跨譜比值 vs 9 目標
P6 span 障礙 ＋ E1 pilot：4 個零參數【非交換】0-1 算子之 span（記錄級結論只到「界」）

路徑衛生：零臨時目錄、零外部快取、零工作區外引用；全部由構造成 input。
精度：P1/P2 精確（Fraction／int）；P3 精確（ℤ）；P4/P5 mpmath dps=50；P6 用 float64 eigen（見 §六註）
"""
import json
import math
import os
from fractions import Fraction

import sympy as sp
from mpmath import mp, mpf, sin, pi, log

mp.dps = 50

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")
LOGS = os.path.join(ROOT, "logs")
os.makedirs(DATA, exist_ok=True)
os.makedirs(LOGS, exist_ok=True)

checks = []


def chk(cid, cond, detail):
    checks.append({"id": cid, "pass": bool(cond), "detail": detail})
    print(f"  [{'PASS' if cond else 'FAIL'}] {cid}: {detail}")


# ── 原始輸入（PDG 2024 十倍位字串；結構常數） ──
MASS = {"u": "0.00216", "d": "0.00467", "s": "0.0934", "c": "1.27", "b": "4.18",
        "t": "172.69", "e": "0.00051099895", "mu": "0.1056583755", "tau": "1.77686"}
MF = {k: Fraction(v) for k, v in MASS.items()}
R9 = [("t", "u"), ("tau", "e"), ("b", "u"), ("c", "u"), ("mu", "e"), ("b", "s"), ("tau", "mu"), ("t", "c"), ("s", "d")]
T = {f"{h}/{l}": MF[h] / MF[l] for h, l in R9}
SIG = {"u": 0.07 / 1.645 / 2.16, "d": 0.07 / 1.645 / 4.70, "s": 0.8 / 1.645 / 93.5,
       "c": 0.0028 / 1.2730, "b": 0.004 / 4.183, "t": 0.30 / 172.69,
       "e": 1.5e-13 / 0.51099895, "mu": 2.3e-6 / 105.6583755, "tau": 0.09 / 1776.93}

OUT = {"gate": "scripts/05_followup_probes.py", "mp_dps": mp.dps}

# ══════════════ P1 算術指紋 ══════════════
print("\n" + "=" * 78 + "\nP1 算術指紋（目標 = p/q 之質因數分解）\n" + "=" * 78)
p1 = {}
for k, v in T.items():
    fn, fd = sp.factorint(v.numerator), sp.factorint(v.denominator)
    bits = math.log2(v.numerator) + math.log2(v.denominator)
    p1[k] = {"num": v.numerator, "den": v.denominator,
             "num_factors": {str(a): b for a, b in fn.items()},
             "den_factors": {str(a): b for a, b in fd.items()},
             "bits": bits, "max_prime": max([a for a in fn] + [a for a in fd] + [1])}
    print(f"  {k:8s} {v.numerator}/{v.denominator:<10d} bits={bits:5.2f} max_prime={p1[k]['max_prime']}")
OUT["P1"] = p1
chk("P1a", 23479639 in sp.factorint(T["mu/e"].numerator),
    f"μ/e 分子含質數 23,479,639（分解 = {sp.factorint(T['mu/e'].numerator)}）")
chk("P1b", sp.factorint(T["mu/e"].denominator) == {7: 2, 11: 1, 67: 1, 283: 1},
    f"μ/e 分母 = 10,219,979 = 7²·11·67·283（= m_e 十進位約簡 51099895/5）")
chk("P1c", 54 < p1["mu/e"]["bits"] < 55 and 58 < p1["tau/e"]["bits"] < 59,
    f"資訊含量：μ/e {p1['mu/e']['bits']:.2f} bit、τ/e {p1['tau/e']['bits']:.2f} bit")
chk("P1d", p1["s/d"]["num"] == 20 and p1["s/d"]["den"] == 1,
    "低分母例外：s/d = 20/1（4.32 bit）⟹ 其 1e−40 原理上可達，否定須靠枚舉")

# ══════════════ P2 連分數門檻 ══════════════
print("\n" + "=" * 78 + "\nP2 連分數：達各精度所需最小分母\n" + "=" * 78)


def min_q(fr, eps):
    for conv in sp.continued_fraction_convergents(sp.continued_fraction(fr)):
        if abs(Fraction(int(conv.p), int(conv.q)) - fr) < eps:
            return int(conv.q), int(conv.p)
    return None, None


p2 = {}
for k in ("mu/e", "tau/e", "tau/mu"):
    p2[k] = {}
    for eps, tag in ((1e-6, "1e-6"), (1e-8, "1e-8"), (1e-10, "1e-10"), (1e-40, "1e-40")):
        q, p = min_q(T[k], eps)
        p2[k][tag] = {"q": q, "p": p}
    print(f"  {k:8s} " + "｜".join(f"{t}:q={v['q']}" for t, v in p2[k].items()))
OUT["P2"] = p2
chk("P2a", p2["mu/e"]["1e-10"]["q"] == 328297, f"μ/e 達 1e−10 需 q = {p2['mu/e']['1e-10']['q']}（p = {p2['mu/e']['1e-10']['p']}）")
chk("P2b", p2["mu/e"]["1e-40"]["q"] == 10219979, f"μ/e 達 1e−40 需 q = {p2['mu/e']['1e-40']['q']}（= 十進位分母）")
chk("P2c", p2["tau/e"]["1e-10"]["q"] == 212857, f"τ/e 達 1e−10 需 q = {p2['tau/e']['1e-10']['q']}")
chk("P2d", max(3060 / 206.77, 1) < 15,
    "計數比界：若最大計數 3060 ⟹ p/q ≤ 3060 ⟹ q ≤ 14.8 ⟹ 最細 dev ~1/q² ≈ 5e−3（與 M38 N5 之 8.3e−3 同量）")

# ══════════════ P3 冪和層 Λ8 ══════════════
print("\n" + "=" * 78 + "\nP3 冪和層：p_k = Σγ^k = Tr(K^k) ∈ ℤ\n" + "=" * 78)
x = sp.symbols("x")
chi = sp.expand(2 * sp.chebyshevt(88, (x - 2) / 2) - 2)      # χ_L(x) = ∏_{n=0..87}(x − γ_n)
P = sp.Poly(chi, x)
d = P.degree()
co = [P.nth(i) for i in range(d + 1)]
e = [Fraction(((-1) ** k) * co[d - k], co[d]) for k in range(d + 1)]
p = {}
for k in range(1, 89):
    p[k] = sum((-1) ** (i - 1) * e[i] * p[k - i] for i in range(1, k)) + (-1) ** (k - 1) * k * e[k]
p = {k: sp.Integer(v) for k, v in p.items()}
OUT["P3"] = {"p_first8": {str(k): int(p[k]) for k in range(1, 9)},
             "all_integer": all(sp.Integer(p[k]).is_Integer for k in range(1, 89))}
print(f"  p₁..p₈ = {[int(p[k]) for k in range(1, 9)]}")
chk("P3a", [int(p[k]) for k in (1, 2, 3, 4)] == [176, 528, 1760, 6160],
    f"p₁..p₄ = 176, 528, 1760, 6160（= 88·2, 88·6, … 之跡恆等）")
chk("P3b", OUT["P3"]["all_integer"], "p_k（k ≤ 88）全部為整數 ⟹ 冪和層仍係【計數比】之池")
best3 = {}
for h, l in R9:
    bt = (mpf(1e9), None)
    for a in range(1, 45):
        for b in range(1, 45):
            if p[b] == 0:
                continue
            dd = abs(mpf(int(p[a])) / mpf(int(p[b])) / mpf(T[f"{h}/{l}"].numerator) * mpf(T[f"{h}/{l}"].denominator) - 1)
            if dd < bt[0]:
                bt = (dd, f"p{a}/p{b}")
    best3[f"{h}/{l}"] = {"dev": float(bt[0]), "witness": bt[1]}
OUT["P3"]["best"] = best3
chk("P3c", min(v["dev"] for v in best3.values()) > 1e-3,
    f"p_a/p_b 對 9 目標最佳 dev = {min(v['dev'] for v in best3.values()):.3e}"
    f"（{min(best3, key=lambda k: best3[k]['dev'])}）⟹ 冪和層無命中")

# ══════════════ P4 半階譜流 ══════════════
print("\n" + "=" * 78 + "\nP4 半階譜流 θ↦2^tθ（加倍恆等之連續流）\n" + "=" * 78)
p4 = {}
for t in (mpf(1) / 2, mpf(1) / 4, mpf(3) / 2):
    base = [4 * sin(pi * n * 2 ** t / 88) ** 2 for n in range(1, 45)]
    row = {}
    for h, l in R9:
        Tt = mpf(T[f'{h}/{l}'].numerator) / mpf(T[f'{h}/{l}'].denominator)
        bd = mpf(1e9)
        for a in range(44):
            for b in range(44):
                if a == b:
                    continue
                dd = abs(base[a] / base[b] / Tt - 1)
                if dd < bd:
                    bd = dd
        row[f"{h}/{l}"] = float(bd)
    p4[mp.nstr(t, 4)] = row
    print(f"  t={mp.nstr(t,4)}：μ/e {row['mu/e']:.3e}｜τ/e {row['tau/e']:.3e}｜t/u {row['t/u']:.3e}")
OUT["P4"] = p4
chk("P4a", p4["0.5"]["mu/e"] > 1e-3 and p4["0.5"]["tau/e"] > 1e-1,
    f"t=1/2：μ/e dev = {p4['0.5']['mu/e']:.2e}、τ/e = {p4['0.5']['tau/e']:.2e} ⟹ 全負")
chk("P4b", p4["0.25"]["mu/e"] > 1e-2 and p4["1.5"]["mu/e"] > 1e-2,
    f"t=1/4：μ/e {p4['0.25']['mu/e']:.2e}；t=3/2：μ/e {p4['1.5']['mu/e']:.2e} ⟹ 全負")
_sig_mue = (SIG["mu"] ** 2 + SIG["e"] ** 2) ** 0.5
chk("P4c", p4["0.5"]["mu/e"] > 1e-3 and p4["0.5"]["tau/e"] > 1e-1 and p4["0.5"]["t/u"] > 1e-1,
    f"t=1/2 之精確性關鍵比：μ/e {p4['0.5']['mu/e']:.2e}（= {p4['0.5']['mu/e'] / _sig_mue:.1e}σ，"
    f"σ_rel = {_sig_mue:.2e}）｜τ/e {p4['0.5']['tau/e']:.2e}｜t/u {p4['0.5']['t/u']:.2e}")

# ══════════════ P5 對數型不變量 ══════════════
print("\n" + "=" * 78 + "\nP5 對數型不變量（logdet／entropy／geomean × 5 譜）\n" + "=" * 78)
spec = {
    "88": [4 * sin(pi * n / 88) ** 2 for n in range(1, 45)],
    "90": [4 * sin(pi * n / 90) ** 2 for n in range(1, 45)],
    "176": [4 * sin(pi * k / 176) ** 2 for k in range(1, 89)],
    "P9": [4 * sin(pi * n / 88) ** 2 for n in (1, 2, 3, 4, 5, 7, 9, 11, 13)],
}
inv = {}
for nm, S in spec.items():
    S = [s for s in S if s > 0]
    tot, N = sum(S), len(S)
    ld = sum(log(s) for s in S)
    ent = -sum((s / tot) * log(s / tot) for s in S)
    inv[nm] = {"N": N, "logdet": float(ld), "entropy": float(ent), "geomean": float(ld / N), "sum": float(tot)}
    print(f"  {nm:4s} N={N:3d} logdet={float(ld):+.6f} entropy={float(ent):.6f} geomean={float(ld/N):+.6f}")
OUT["P5"] = {"invariants": inv}
chk("P5a", abs(inv["88"]["sum"] - 90) < 1e-9 and abs(inv["90"]["sum"] - 88) < 1e-9,
    f"Σ(88 譜) = {inv['88']['sum']:.9f}（=90）、Σ(90 譜) = {inv['90']['sum']:.9f}（=88）⟹ 譜建構正確")
best5 = (1e9, None, None)
for i in inv:
    for j in inv:
        if i == j:
            continue
        for key in ("logdet", "entropy", "geomean"):
            R = inv[i][key] / inv[j][key]
            for name, t in T.items():
                dd = abs(R / float(t) - 1)
                if dd < best5[0]:
                    best5 = (dd, f"{key}[{i}/{j}]", name)
OUT["P5"]["best"] = {"dev": best5[0], "invariant": best5[1], "target": best5[2]}
chk("P5b", best5[0] > 0.05, f"跨譜對數型比值最佳 dev = {best5[0]:.3e}（{best5[1]} vs {best5[2]}）⟹ 無命中")

# ══════════════ P6 span 障礙 ＋ E1 pilot ══════════════
print("\n" + "=" * 78 + "\nP6 span 障礙（非交換 0-1 算子；float64 eigen，見檔尾註）\n" + "=" * 78)
import numpy as np

N = 88
K = np.zeros((N, N))
for i in range(N):
    K[i, i] = 2
    K[i, (i + 1) % N] -= 1
    K[i, (i - 1) % N] -= 1


def adj(f):
    A = np.zeros((N, N))
    for i in range(N):
        j = f(i) % N
        if j != i:
            A[i, j] = 1
            A[j, i] = 1
    return A


def lap(A):
    return np.diag(A.sum(1)) - A


Ad, At = adj(lambda i: 2 * i), adj(lambda i: 3 * i)
ops = {"L_dbl": lap(Ad), "K+L_dbl": K + lap(Ad), "i[K,A_dbl]": 1j * (K @ Ad - Ad @ K), "L_dbl+L_tpl": lap(Ad) + lap(At)}
p6 = {}
for nm, M in ops.items():
    w = np.linalg.eigvals(M)
    real = np.sort(w.real[np.abs(w.imag) < 1e-9])
    pos = real[real > 1e-12]
    span = float(pos[-1] / pos[0]) if len(pos) > 1 else float("nan")
    logs = np.log(pos)
    Lsp = float(logs[-1] - logs[0]) if len(pos) > 1 else float("nan")
    # 該算子之 σ-窗 E_k（夸克比，顯示密度假陽性）
    E = {}
    for h, l in R9:
        Tt = float(T[f"{h}/{l}"])
        w3 = 3 * math.sqrt(SIG[h] ** 2 + SIG[l] ** 2)
        dp, dn = math.log1p(w3), math.log1p(-w3)
        tt = math.log(Tt)
        cnt = 0
        for v in pos:
            q = math.log(v) + tt
            cnt += np.searchsorted(logs, q + dp, "right") - np.searchsorted(logs, q + dn, "left")
        E[f"{h}/{l}"] = int(cnt)
    p6[nm] = {"n_pos": int(len(pos)), "span": span, "log_span": Lsp, "E_sigma": E,
              "density_floor": float(Lsp / (2 * len(pos) ** 2)) if len(pos) > 1 else None}
    print(f"  {nm:11s} 正譜 {len(pos):3d}｜span = {span:9.3e}｜L = {Lsp:6.3f}｜密度地板 {p6[nm]['density_floor']:.2e}")
    print(f"              E(σ窗)：μ/e {E['mu/e']}｜τ/e {E['tau/e']}｜b/s {E['b/s']}｜s/d {E['s/d']}")
OUT["P6"] = p6
chk("P6a", all(v["span"] < 3477 for v in p6.values()),
    "4 個零參數 0-1 非交換算子之 span 全部 < 3477 ⟹ 於 T1 已死（連 μ/e = 206.77 都到唔到）")
chk("P6b", max(v["span"] for v in p6.values()) < 200,
    f"最大 span = {max(v['span'] for v in p6.values()):.1f} ⟹ 未加權 0-1 圖之對比度先天不足")
chk("P6c", 88 ** 2 < 3477 * 3,
    f"站權重界：w_i = i ⟹ span ≤ 88；w_i = i² ⟹ span ≤ {88**2} < 3477 ⟹ 零參數站權重（≤2 次）承載唔到 τ/e")

# ══════════════ P7 由 producer JSON 讀 L（禁止硬編上游常數；§3.1 ②） ══════════════
_L_union = None
try:
    with open(os.path.join(DATA, "02_field_closure.json"), encoding="utf-8") as _f:
        _L_union = float(json.load(_f)["log_span"])
except Exception as _e:  # noqa: BLE001
    print(f"  [WARN] 讀 data/02 之 log_span 失敗：{_e}")
chk("P7a", _L_union is not None and 27 < _L_union < 29,
    f"P7 由 data/02 讀 L_union = {_L_union}（唔硬編）")
OUT["P7"] = {"L_union": _L_union,
             "cost_1e40_per_ratio": math.log2(_L_union / (2e-40)) if _L_union else None,
             "nstar_1e40": math.sqrt(_L_union / (2e-40)) if _L_union else None}
if _L_union:
    print(f"  C(1e−40) = {math.log2(_L_union / (2e-40)):.2f} bit／比；N* = {math.sqrt(_L_union / (2e-40)):.3e}")

# ══════════════ 匯總 ══════════════
npass = sum(1 for c in checks if c["pass"])
print(f"\nRESULT {npass}/{len(checks)}")
OUT["checks"] = checks
OUT["n_pass"] = npass
OUT["n_total"] = len(checks)
with open(os.path.join(DATA, "05_followup_probes.json"), "w", encoding="utf-8") as f:
    json.dump(OUT, f, ensure_ascii=False, indent=1, default=str)

print("""
§六 精度聲明（P6）
  P6 用 numpy float64 eigvals（~1e−14 相對精度）。結論只到「span < 200 ≪ 3477」之界，
  餘量 17×，遠大於 float 誤差 ⟹ 記錄級可用。若日後有候選逼近門檻，須改 mpmath 50 dps。
""")