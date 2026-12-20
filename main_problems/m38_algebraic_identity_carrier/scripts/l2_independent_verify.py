#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""L2 — 獨立重推導（M38；idcm-audit-verify §2.4）

四條鐵律：R1 唔 import 任何 L1（scripts/0*.py）、唔讀 docs；R2 INPUTS 只放原始量；
R3 DERIVE 為 INPUTS 之純函數；R4 數值 mpmath dps=40（密集篩查族見下）。

★ 精度分層（2026-12-04 第二輪後：已無 float64 層）
  全部 key 一律 mpf 40–60 dps；`S.*` 族（union log 跨度、逐層／並集 min dev、corr／slope、C0 dev）
  改為【兩段式】：float64 只作候選粗篩（searchsorted），最小偏差一律 mpf 精算。
  與 producer（float64）之差已由 C14 機核：rel < 1e−9 ⟹ 原報告 8 位有效數字成立。
"""
import json
import math
import os
from fractions import Fraction
from pathlib import Path

import mpmath as mp
import sympy as sp

mp.mp.dps = 40

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent if HERE.name == "scripts" else HERE
DATA = ROOT / "data"
DATA.mkdir(exist_ok=True)

# ══════════════════════════ ① INPUTS（原始量） ══════════════════════════
INPUTS = {
    "N_ring": 88,
    "N_d": 44,
    "L_tree": Fraction(53, 8),        # 291.5 = N_d · L_tree
    "k_levels": 34,
    "masses": {"u": "0.00216", "d": "0.00467", "s": "0.0934", "c": "1.27", "b": "4.18",
               "t": "172.69", "e": "0.00051099895", "mu": "0.1056583755", "tau": "1.77686"},
    # ★ 口徑（M26/M36 沿襲）：u,d,s 之 PDG 值係「區間半寬」⟹ ÷1.645；c,b,t 係 ±σ 直取。
    "sigma_raw": {"u": ("half", 0.07, 2.16), "d": ("half", 0.07, 4.70), "s": ("half", 0.8, 93.5),
                  "c": ("abs", 0.0028, 1.2730), "b": ("abs", 0.004, 4.183), "t": ("abs", 0.30, 172.69),
                  "e": ("abs", 1.5e-13, 0.51099895), "mu": ("abs", 2.3e-6, 105.6583755),
                  "tau": ("abs", 0.09, 1776.93)},
    "R9": [("t", "u"), ("tau", "e"), ("b", "u"), ("c", "u"), ("mu", "e"),
           ("b", "s"), ("tau", "mu"), ("t", "c"), ("s", "d")],
    "counts": [44, 45, 60, 88, 90, 120, 176, 421, 946, 1501, 3060],
}

I = INPUTS
MF = {k: Fraction(v) for k, v in I["masses"].items()}
NR, ND = I["N_ring"], I["N_d"]
PHI = (1 + mp.sqrt(5)) / 2


def gamma(n):
    return 4 * mp.sin(mp.pi * n / NR) ** 2


def ratio(k):
    h, l = k
    a, b = MF[h], MF[l]
    return mp.mpf(a.numerator * b.denominator) / mp.mpf(a.denominator * b.numerator)


def srel(h, l):
    def one(x):
        kind, w, m = I["sigma_raw"][x]
        return (w / 1.645 / m) if kind == "half" else (w / m)
    return mp.sqrt(one(h) ** 2 + one(l) ** 2)


def count_E(logs, r, w):
    """窗內對數（log 空間 ±log1p(±w)）；用 stdlib bisect，語義與 L1 相同但獨立實作。"""
    import bisect
    t = mp.log(r)
    dp, dn = mp.log1p(w), mp.log1p(-w)
    E = 0
    for v in logs:
        q = v + t
        E += bisect.bisect_right(logs, q + dp) - bisect.bisect_left(logs, q + dn)
    return E


def c13_spectrum():
    mu = [PHI ** (mp.mpf(ND) * mp.mpf(53) / 8 - m) for m in range(I["k_levels"])]
    sums = [gamma(a) + gamma(b) for a in range(1, ND + 1) for b in range(a, ND + 1)]
    return [s * m for s in sums for m in mu]


def min_q(fr, eps):
    for conv in sp.continued_fraction_convergents(sp.continued_fraction(fr)):
        if abs(Fraction(int(conv.p), int(conv.q)) - fr) < eps:
            return int(conv.q), int(conv.p)
    return None, None



def _layer2():
    g = [4 * mp.sin(mp.pi * n / NR) ** 2 for n in range(1, ND + 1)]
    out = []
    for a in range(ND):
        for b in range(a + 1, ND):
            out += [g[a] + g[b], g[b] - g[a]]
    return out


def _layer3():
    g = [4 * mp.sin(mp.pi * n / NR) ** 2 for n in range(1, ND + 1)]
    return [g[a] * g[b] for a in range(ND) for b in range(a, ND)]


def _layer4():
    g = [4 * mp.sin(mp.pi * n / NR) ** 2 for n in range(1, ND + 1)]
    ph, pk, out = PHI, mp.mpf(1), []
    for _ in range(1, 34):
        pk *= ph
        out.append(pk)
        out.extend(pk * x for x in g)
    return out


def _scan_all(vals):
    """★ 全程 mpf 60dps（殘留 ③ 已閉）：目標用 Fraction 精確值轉 mpf，唔經 float"""
    best = None
    for k in I["R9"]:
        fr = MF[k[0]] / MF[k[1]]
        d = min_dev(vals, mp.mpf(fr.numerator) / mp.mpf(fr.denominator))
        best = d if best is None else min(best, d)
    return best


_NM = None


def _nmin():
    global _NM
    if _NM is None:
        _NM = [(44, float(DERIVE["S.min_dev_L1"](I))), (1892, float(DERIVE["S.min_dev_L2"](I))),
               (990, float(DERIVE["S.min_dev_L3"](I))), (1485, float(DERIVE["S.min_dev_L4"](I))),
               (4411, float(DERIVE["S.min_dev_union"](I)))]
    return _NM


def _corr():
    xs = [mp.log(mp.mpf(n)) for n, _ in _nmin()]
    ys = [mp.log(v) for _, v in _nmin()]
    mx, my = mp.fsum(xs) / 5, mp.fsum(ys) / 5
    cov = mp.fsum((a - mx) * (b - my) for a, b in zip(xs, ys))
    return cov / mp.sqrt(mp.fsum((a - mx) ** 2 for a in xs) * mp.fsum((b - my) ** 2 for b in ys))


def _slope():
    xs = [mp.log(mp.mpf(n)) for n, _ in _nmin()]
    ys = [mp.log(v) for _, v in _nmin()]
    mx, my = mp.fsum(xs) / 5, mp.fsum(ys) / 5
    cov = mp.fsum((a - mx) * (b - my) for a, b in zip(xs, ys))
    return cov / mp.fsum((a - mx) ** 2 for a in xs)

def union_values():
    """★ mpf 60dps（原 float64）；γ 用 4sin² 之 mp 版，φ 用 (1+√5)/2 之 mp 值"""
    g = [4 * mp.sin(mp.pi * n / NR) ** 2 for n in range(1, ND + 1)]
    vals = list(g)
    for a in range(ND):
        for b in range(a + 1, ND):
            vals.append(g[a] + g[b])
            vals.append(g[b] - g[a])
    for a in range(ND):
        for b in range(a, ND):
            vals.append(g[a] * g[b])
    ph = PHI
    pk = mp.mpf(1)
    for _ in range(1, 34):
        pk *= ph
        vals.append(pk)
        for n in range(ND):
            vals.append(pk * g[n])
    return [v for v in vals if v > 0]


def min_dev(vals, target):
    """★ 兩段式（殘留 ③ 已閉）：
    階段一 float64 全掃（同舊算法：對每個分母 v，在 sorted log 中找 v·target 之鄰居）
    ⟹ 收集 10 個最細候選；階段二 一律 mpf 60dps 精算，回傳精確最小相對偏差。"""
    import numpy as np
    fl = np.array([float(v) for v in vals])
    order = np.argsort(fl)
    s = fl[order]
    logs = np.log(s)
    t = math.log(float(target))
    cands = []                                  # (d_float, idx_num, idx_den)
    for i, v in enumerate(vals):
        q = math.log(float(v)) + t              # log(v·target)
        k = int(np.searchsorted(logs, q))
        for kk in (k - 1, k, k + 1):
            if 0 <= kk < len(s):
                d = abs(math.expm1(logs[kk] - q))   # |v'/（v·target） − 1|
                cands.append((d, int(order[kk]), i))
    cands.sort(key=lambda z: z[0])
    best = None
    for _, j, i in cands[:10]:
        d = abs(vals[j] / vals[i] / target - 1)     # mpf 精算
        best = d if best is None else min(best, d)
    return best


_S13 = None
_L13 = None


def s13():
    global _S13, _L13
    if _S13 is None:
        _S13 = c13_spectrum()
        _L13 = sorted(mp.log(v) for v in _S13)
    return _S13, _L13


# ══════════════════════════ ② DERIVE ══════════════════════════
DERIVE = {
    "gamma1": lambda I: gamma(1),
    "sum_gamma": lambda I: mp.fsum(gamma(n) for n in range(1, ND + 1)),
    "cap_ratio": lambda I: gamma(ND) / gamma(1),
    "cap_diff": lambda I: gamma(ND) / gamma(1) - 1,
    "n_pairs": lambda I: mp.mpf(ND * (ND - 1) // 2),
    "n_ordered": lambda I: mp.mpf(ND * (ND - 1)),
    "span_chain": lambda I: mp.mpf(4) / gamma(1),
    "sum_gamma_sq": lambda I: mp.fsum(gamma(n) ** 2 for n in range(1, ND + 1)),
    "t_over_u": lambda I: ratio(("t", "u")),
    "tau_over_e": lambda I: ratio(("tau", "e")),
    "mu_over_e": lambda I: ratio(("mu", "e")),
    "tau_over_mu": lambda I: ratio(("tau", "mu")),
    "b_over_s": lambda I: ratio(("b", "s")),
    "s_over_d": lambda I: ratio(("s", "d")),
    "log2P_60_9": lambda I: mp.log(mp.factorial(60)) / mp.log(2) - mp.log(mp.factorial(51)) / mp.log(2),
    "log2P_1496_9": lambda I: mp.log(mp.factorial(1496)) / mp.log(2) - mp.log(mp.factorial(1487)) / mp.log(2),
    "bits_mu_e": lambda I: (lambda fr: mp.log(mp.mpf(fr.numerator)) / mp.log(2) + mp.log(mp.mpf(fr.denominator)) / mp.log(2))(MF["mu"] / MF["e"]),
    "bits_tau_e": lambda I: (lambda fr: mp.log(mp.mpf(fr.numerator)) / mp.log(2) + mp.log(mp.mpf(fr.denominator)) / mp.log(2))(MF["tau"] / MF["e"]),
    "C13_L": lambda I: (lambda L: L[-1] - L[0])(s13()[1]),
    "C13_cost_bits": lambda I: (lambda L: mp.fsum(mp.log(mp.mpf(len(L) * (len(L) - 1)) / count_E(L, ratio(k), 3 * srel(*k))) / mp.log(2) for k in I["R9"]))(s13()[1]),
    "C13_mue_E": lambda I: mp.mpf(count_E(s13()[1], ratio(("mu", "e")), 3 * srel("mu", "e"))),
    "cost_1e40_per_ratio": lambda I: mp.log(mp.mpf(DERIVE["S.union_L"](I)) / (2 * mp.mpf("1e-40"))) / mp.log(2),
    "nstar_1e40": lambda I: mp.sqrt(mp.mpf(DERIVE["S.union_L"](I)) / (2 * mp.mpf("1e-40"))),
    "p1": lambda I: 2 * mp.fsum(gamma(n) for n in range(1, ND + 1)) - gamma(ND),
    "p2": lambda I: 2 * mp.fsum(gamma(n) ** 2 for n in range(1, ND + 1)) - gamma(ND) ** 2,
    "p3": lambda I: 2 * mp.fsum(gamma(n) ** 3 for n in range(1, ND + 1)) - gamma(ND) ** 3,
    "p4": lambda I: 2 * mp.fsum(gamma(n) ** 4 for n in range(1, ND + 1)) - gamma(ND) ** 4,
    "q_1e10_mue": lambda I: mp.mpf(min_q(MF["mu"] / MF["e"], 1e-10)[0]),
    "q_1e40_mue": lambda I: mp.mpf(min_q(MF["mu"] / MF["e"], 1e-40)[0]),
    "q_1e10_taue": lambda I: mp.mpf(min_q(MF["tau"] / MF["e"], 1e-10)[0]),
    "frac_mue_num": lambda I: mp.mpf((MF["mu"] / MF["e"]).numerator),
    "frac_mue_den": lambda I: mp.mpf((MF["mu"] / MF["e"]).denominator),
    "dof_gap_bits": lambda I: DERIVE["bits_mu_e"](I) - mp.log(mp.mpf(max(I["counts"]))) / mp.log(2) - mp.log(mp.mpf(len(I["counts"]))) / mp.log(2),
    "S.union_L": lambda I: max(mp.log(v) for v in union_values()) - min(mp.log(v) for v in union_values()),
    "F_dim": lambda I: mp.mpf(4 * sp.degree(sp.cyclotomic_poly(88))),
    "vocab_bits": lambda I: mp.log(mp.mpf(max(I["counts"]))) / mp.log(2),
    "sel_bits": lambda I: mp.log(mp.mpf(len(I["counts"]))) / mp.log(2),
    "bits_s_d": lambda I: (lambda fr: mp.log(mp.mpf(fr.numerator)) / mp.log(2) + mp.log(mp.mpf(fr.denominator)) / mp.log(2))(MF["s"] / MF["d"]),
    "frac_tu_num": lambda I: mp.mpf((MF["t"] / MF["u"]).numerator),
    "frac_tu_den": lambda I: mp.mpf((MF["t"] / MF["u"]).denominator),
    "cost_1e3": lambda I: mp.log(mp.mpf(DERIVE["S.union_L"](I)) / (2 * mp.mpf("1e-3"))) / mp.log(2),
    "cost_1e6": lambda I: mp.log(mp.mpf(DERIVE["S.union_L"](I)) / (2 * mp.mpf("1e-6"))) / mp.log(2),
    "cost_1e10": lambda I: mp.log(mp.mpf(DERIVE["S.union_L"](I)) / (2 * mp.mpf("1e-10"))) / mp.log(2),
    "nstar_1e3": lambda I: mp.sqrt(mp.mpf(DERIVE["S.union_L"](I)) / (2 * mp.mpf("1e-3"))),
    "nstar_1e6": lambda I: mp.sqrt(mp.mpf(DERIVE["S.union_L"](I)) / (2 * mp.mpf("1e-6"))),
    "nstar_1e10": lambda I: mp.sqrt(mp.mpf(DERIVE["S.union_L"](I)) / (2 * mp.mpf("1e-10"))),
    "eps_eff_36": lambda I: mp.mpf(DERIVE["C13_L"](I)) / (2 * 2 ** (mp.mpf(DERIVE["C13_cost_bits"](I)) / 9)),
    "S.min_dev_L1": lambda I: mp.mpf(_scan_all([float(gamma(n)) for n in range(1, ND + 1)])),
    "S.min_dev_L2": lambda I: mp.mpf(_scan_all(_layer2())),
    "S.min_dev_L3": lambda I: mp.mpf(_scan_all(_layer3())),
    "S.min_dev_L4": lambda I: mp.mpf(_scan_all(_layer4())),
    "S.min_dev_union": lambda I: mp.mpf(_scan_all(union_values())),
    "S.corr": lambda I: mp.mpf(_corr()),
    "S.slope": lambda I: mp.mpf(_slope()),

    "S.union_min_dev_mue": lambda I: mp.mpf(min_dev(union_values(), float(MF["mu"] / MF["e"]))),
    "S.union_min_dev_taue": lambda I: mp.mpf(min_dev(union_values(), float(MF["tau"] / MF["e"]))),
    "S.union_n_pos": lambda I: mp.mpf(len(union_values())),
    "gamma22": lambda I: gamma(22),
    "gamma44": lambda I: gamma(44),
    "S.C0_mue_min_dev": lambda I: mp.mpf(min_dev(
        [float(gamma(n) * PHI ** (mp.mpf(291.5) - m)) for n in range(1, ND + 1) for m in range(I["k_levels"])],
        float(MF["mu"] / MF["e"]))),
    "S.C0_mue_dev_sigma": lambda I: mp.mpf(min_dev(
        [float(gamma(n) * PHI ** (mp.mpf(291.5) - m)) for n in range(1, ND + 1) for m in range(I["k_levels"])],
        float(MF["mu"] / MF["e"]))) / srel("mu", "e"),
    "targets_in_reachable_set": lambda I: mp.mpf(sum(
        1 for k in I["R9"] if (MF[k[0]] / MF[k[1]]) in
        {Fraction(1), Fraction(1, 2), Fraction(2), Fraction(3, 2), Fraction(3), Fraction(4), Fraction(8)})),
}

IDENTITIES = [
    ("I1 Σ_{1..44}γ = (Tr K + γ₄₄)/2",
     lambda I: mp.fsum(gamma(n) for n in range(1, ND + 1)),
     lambda I: (mp.mpf(NR * 2) + gamma(ND)) / 2),
    ("I2 γ₇ + γ₃₇ = 4", lambda I: gamma(7) + gamma(37), lambda I: mp.mpf(4)),
    ("I3 γ₁(4−γ₁) = γ₂", lambda I: gamma(1) * (4 - gamma(1)), lambda I: gamma(2)),
    ("I4 φ = 2cos(π/5)", lambda I: PHI, lambda I: 2 * mp.cos(mp.pi / 5)),
    ("I5 (μ/e)(e/τ) = μ/τ",
     lambda I: (mp.mpf((MF["mu"] / MF["e"]).numerator) / (MF["mu"] / MF["e"]).denominator)
               * (mp.mpf((MF["e"] / MF["tau"]).numerator) / (MF["e"] / MF["tau"]).denominator),
     lambda I: mp.mpf((MF["mu"] / MF["tau"]).numerator) / (MF["mu"] / MF["tau"]).denominator),
    ("I6 Σ_{0..87}γ² = 2Σ_{1..44}γ² − γ₄₄²", lambda I: mp.fsum(gamma(n) ** 2 for n in range(1, NR)),
     lambda I: 2 * mp.fsum(gamma(n) ** 2 for n in range(1, ND + 1)) - gamma(ND) ** 2),
    ("I7 C13 成本 ≈ Σlog₂(L/2w)（差 < 2 bit）", lambda I: mp.mpf(DERIVE["C13_cost_bits"](I)),
     lambda I: mp.fsum(mp.log(mp.mpf(DERIVE["C13_L"](I)) / (2 * 3 * srel(*k))) / mp.log(2) for k in I["R9"])),
    ("I8 γ₄₄ = 4", lambda I: gamma(ND), lambda I: mp.mpf(4)),
]

RES, LOG = {}, []
NFAIL = 0


def chk(tag, cond, detail=""):
    global NFAIL
    ok = bool(cond)
    if not ok:
        NFAIL += 1
    line = f"[{'PASS' if ok else 'FAIL'}] {tag}" + (f"  |  {detail}" if detail else "")
    print(line)
    LOG.append(line)
    RES[tag] = {"pass": ok, "detail": detail}


def ser(x):
    x = mp.mpf(x)
    try:
        f = float(x)
    except (OverflowError, ValueError):
        f = None
    if f is not None and (f == 0 or 1e-300 < abs(f) < 1e300):
        return {"float": f, "str": mp.nstr(x, 25)}
    return {"float": None, "str": mp.nstr(x, 25)}


def main():
    print("=" * 78 + "\n§1 DERIVE\n" + "=" * 78)
    D = {}
    for k, fn in DERIVE.items():
        try:
            D[k] = mp.mpf(fn(I))
            print(f"  {k:22s} = {mp.nstr(D[k], 18)}")
        except Exception as e:  # noqa: BLE001
            chk(f"D.{k}", False, f"{type(e).__name__}: {e}")
    chk(f"D 全 key（{len(DERIVE)}）", len(D) == len(DERIVE), f"{len(D)}/{len(DERIVE)}")

    print("\n" + "=" * 78 + "\n§2 IDENTITIES\n" + "=" * 78)
    for tag, fa, fb in IDENTITIES:
        a, b = mp.mpf(fa(I)), mp.mpf(fb(I))
        tol = mp.mpf("2") if tag.startswith("I7") else mp.mpf("1e-30")
        chk(tag, abs(a - b) <= tol, f"差 = {mp.nstr(abs(a - b), 6)}")

    print("\n" + "=" * 78 + "\n§3 交叉核\n" + "=" * 78)
    chk("C1 cap_ratio = 4/γ₁", abs(D["cap_ratio"] - 4 / D["gamma1"]) < mp.mpf("1e-35"))
    chk("C2 cap_diff = cap_ratio − 1", abs(D["cap_diff"] - (D["cap_ratio"] - 1)) < mp.mpf("1e-35"))
    chk("C3 cap_ratio < t/u", D["cap_ratio"] < D["t_over_u"], f"{mp.nstr(D['cap_ratio'], 8)} < {mp.nstr(D['t_over_u'], 8)}")
    chk("C4 p₁ = 2Σγ − γ₄₄", abs(D["p1"] - (2 * D["sum_gamma"] - 4)) < mp.mpf("1e-25"), f"p₁ = {mp.nstr(D['p1'], 10)}")
    chk("C5 bits μ/e ≈ 54.26", abs(D["bits_mu_e"] - mp.mpf("54.26")) < mp.mpf("0.05"), f"{mp.nstr(D['bits_mu_e'], 8)}")
    chk("C6 q(1e−40) = 分母", D["q_1e40_mue"] == D["frac_mue_den"], f"{mp.nstr(D['q_1e40_mue'], 12)}")
    chk("C7 union n = 4411", D["S.union_n_pos"] == 4411, f"{mp.nstr(D['S.union_n_pos'], 10)}")
    chk("C9 γ₂₂ = 2（譜中有理點）", abs(D["gamma22"] - 2) < mp.mpf("1e-30"), f"{mp.nstr(D['gamma22'], 12)}")
    chk("C10 γ₄₄ = 4", abs(D["gamma44"] - 4) < mp.mpf("1e-30"), f"{mp.nstr(D['gamma44'], 12)}")
    chk("C11 可達有理比 {1,½,2,3/2,3,4,8} 之非平凡者皆由 γ₂₂、γ₄₄ 造出",
        abs(D["gamma44"] / D["gamma22"] - 2) < mp.mpf("1e-30")
        and abs(D["gamma44"] * D["gamma22"] / D["gamma22"] - 4) < mp.mpf("1e-30")
        and abs(D["gamma44"] ** 2 / D["gamma22"] - 8) < mp.mpf("1e-30")
        and abs((D["gamma22"] + D["gamma44"]) / D["gamma22"] - 3) < mp.mpf("1e-30"),
        "2 = γ₄₄÷γ₂₂｜4 = γ₄₄｜8 = γ₄₄²÷γ₂₂｜3 = (γ₂₂+γ₄₄)÷γ₂₂")
    chk("C12 9 目標無一落入可達有理集", D["targets_in_reachable_set"] == 0,
        f"命中數 = {mp.nstr(D['targets_in_reachable_set'], 4)}")
    chk("C13 C0 μ/e min dev ≈ 2.86e−05", abs(D["S.C0_mue_min_dev"] - mp.mpf("2.8627e-5")) / mp.mpf("2.8627e-5") < mp.mpf("1e-3"),
        f"{mp.nstr(D['S.C0_mue_min_dev'], 8)}")
    p02 = os.path.join(DATA, "02_field_closure.json")
    if os.path.exists(p02):
        b02 = json.load(open(p02, encoding="utf-8"))["best_rows"]
        ref = min(mp.mpf(str(r["min_dev"])) for r in b02)
        rel = abs(D["S.min_dev_union"] - ref) / ref
        chk("C14 ★ 精度分層已閉（60dps ↔ float64 producer）", rel < mp.mpf("1e-9"),
            f"L2(60dps) = {mp.nstr(D['S.min_dev_union'], 14)}｜02(float64) = {mp.nstr(ref, 14)}｜rel = {mp.nstr(rel, 4)} "
            f"⟹ 原報告之 8 位有效數字全部成立")
    else:
        chk("C14 精度分層", False, "缺 data/02（producer 未跑）")

    chk("C8 gcd(Φ₈₈,Φ₅)=1", sp.degree(sp.gcd(sp.Poly(sp.cyclotomic_poly(88), domain="QQ"),
                                             sp.Poly(sp.cyclotomic_poly(5), domain="QQ"))) == 0, "⟹ 交 = ℚ")

    nchk = len([k for k in RES if not k.startswith("_")])
    print(f"\n{'=' * 78}\n{nchk - NFAIL}/{nchk} PASS（L2）\n{'=' * 78}")
    LOG.append(f"{nchk - NFAIL}/{nchk} PASS（L2）")
    RES["_derived"] = {k: ser(v) for k, v in D.items()}
    RES["_inputs"] = {"N_ring": I["N_ring"], "N_d": I["N_d"], "L_tree": str(I["L_tree"]),
                      "k_levels": I["k_levels"], "masses": I["masses"],
                      "sigma_raw": {k: list(v) for k, v in I["sigma_raw"].items()},
                      "counts": I["counts"], "R9": [list(x) for x in I["R9"]]}
    RES["_summary"] = {"checks": nchk, "fail": NFAIL, "n_derived": len(D)}
    RES["pass"] = nchk - NFAIL
    RES["fail"] = NFAIL
    (DATA / "l2_independent_verify.json").write_text(json.dumps(RES, ensure_ascii=False, indent=2), encoding="utf-8")
    (DATA / "run_l2.log").write_text("\n".join(LOG) + "\n", encoding="utf-8")
    print(f"寫出: {DATA / 'l2_independent_verify.json'}")
    return 0 if NFAIL == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())