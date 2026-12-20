#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
M45 scripts/03 — 連續週期 Λ 之掃描：N(Λ) 階梯、N=9 可達性、inf maxdev、bit 成本
                  ＋ 根密度—精確度前沿（T2 之實測）

判準：docs/01_prereg.md §7（連續調參之 bit 成本）、§1（H1/H2/H3）

三個問題：
 Q1  固定 A，Λ 連續可調時 N_sol = 9 嗎？（若可 ⟹ H1 生但 H3 死：Λ 係連續形參）
 Q2  N_sol = 9 之全部 Λ 中，inf maxdev = ?（≥1% ⟹ H2 於「調參」支亦死）
 Q3  根密度前沿：要 dev ≤ 1% 於 9/9（或 7/9），最少要幾多解 ⟹ 成本 9·log₂N bit
     （根均勻分佈時 dev_f ≈ Δ/(2m_f)，Δ = 跨度/N ⟹ 解析預言 N_min = 跨度/(2·0.01·m_e)）

執行：/usr/bin/python3 scripts/03_tuned_period.py
輸出：data/03_tuned_period.json｜logs/03.txt
"""
import json
import os

import mpmath as mp
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")
LOGS = os.path.join(ROOT, "logs")

M0f = 0.0279009145112
MASS = {"u": 0.00216, "d": 0.00467, "s": 0.0934, "c": 1.27, "b": 4.18,
        "t": 172.69, "e": 0.00051099895, "mu": 0.1056583755, "tau": 1.77686}
XF = {k: v / M0f for k, v in MASS.items()}
ORDER = sorted(XF, key=lambda k: XF[k])
LO, HI = XF["e"], XF["t"]
SPAN = HI - LO

checks = []


def chk(cid, cond, detail):
    checks.append({"id": cid, "pass": bool(cond), "detail": detail})
    print(f"  [{'PASS' if cond else 'FAIL'}] {cid}: {detail}")


def grid(lam, n=150000):
    hi_log = min(HI, max(1e2, 40 * lam))
    step = max(lam / 16.0, HI / n)
    xs = np.concatenate([np.geomspace(LO, hi_log, n), np.arange(hi_log, HI, step)])
    return np.unique(xs)


def f_f1(A, lam):
    return lambda t: t - A * np.sin(np.pi * t / lam) ** 2


def f_f2(A, lam):
    return lambda t: t - A * np.cos(np.pi * t / lam) ** 2


def roots_of(f, xs):
    v = f(xs)
    s = np.sign(v)
    s[s == 0] = 1.0
    idx = np.where(s[:-1] * s[1:] < 0)[0]
    roots = []
    if idx.size:
        a, b = xs[idx].copy(), xs[idx + 1].copy()
        fa = f(a)
        for _ in range(100):
            m = 0.5 * (a + b)
            fm = f(m)
            same = np.sign(fa) * np.sign(fm) > 0
            a = np.where(same, m, a)
            fa = np.where(same, fm, fa)
            b = np.where(same, b, m)
        roots = list(0.5 * (a + b))
    nz = np.where(v == 0.0)[0]
    roots.extend(list(xs[nz]))
    r = np.array(sorted(roots), dtype=float)
    if r.size:
        keep = [r[0]]
        for x in r[1:]:
            if abs(x - keep[-1]) > 1e-9 * max(1.0, abs(x)):
                keep.append(x)
        r = np.array(keep)
    return r


def stats(r):
    dev = {}
    for k in ORDER:
        if r.size == 0:
            dev[k] = None
        else:
            j = int(np.argmin(np.abs(r - XF[k])))
            dev[k] = abs(r[j] / XF[k] - 1.0)
    vals = [v for v in dev.values() if v is not None]
    return {"n": int(r.size), "dev": dev, "maxdev": max(vals) if vals else None,
            "n1": sum(1 for v in vals if v <= 0.01),
            "n10": sum(1 for v in vals if v > 0.10)}


def main():
    os.makedirs(DATA, exist_ok=True)
    os.makedirs(LOGS, exist_ok=True)
    print("=" * 100)
    print("M45 scripts/03 — 連續 Λ 掃描：N=9 可達性｜inf maxdev｜根密度前沿")
    print("=" * 100)

    # ---------- Q1/Q2：F1、F2 × A ∈ {4, 90, 2581} × Λ 連續 ----------
    lams = np.geomspace(0.01, 1e5, 900)
    out = {}
    print("\n[Q1] N(Λ) 掃描（Λ ∈ [1e−2, 1e5]，900 點對數）")
    for fam, ff in (("F1", f_f1), ("F2", f_f2)):
        for A in (4.0, 90.0, 2581.0):
            rows = []
            for lam in lams:
                r = roots_of(ff(A, lam), grid(lam, 60000))
                st = stats(r)
                rows.append({"lam": float(lam), "n": st["n"], "maxdev": st["maxdev"],
                             "n1": st["n1"], "n10": st["n10"]})
            nine = [x for x in rows if x["n"] == 9]
            key = f"{fam}_A{A:g}"
            out[key] = {"rows": rows, "n_nine": len(nine),
                        "nine": nine[:200]}
            if nine:
                b = min(nine, key=lambda x: x["maxdev"])
                print(f"   {key}: N=9 之 Λ 數 = {len(nine)}/{len(rows)}｜"
                      f"inf maxdev = {b['maxdev']:.6g} @ Λ = {b['lam']:.6g}｜命中≤1%: {b['n1']}/9")
            else:
                print(f"   {key}: N=9 之 Λ 數 = 0/{len(rows)}（N 範圍 {min(x['n'] for x in rows)}"
                      f"–{max(x['n'] for x in rows)}）")

    print("\n[Q2] N=9 之總體 inf maxdev（全 6 組）")
    allnine = [(k, x) for k, v in out.items() for x in v["nine"]]
    chk("Q2a 連續 Λ 下存在 N_sol = 9", len(allnine) > 0, f"{len(allnine)} 個 (族,A,Λ) 組合")
    if allnine:
        kb, xb = min(allnine, key=lambda kv: kv[1]["maxdev"])
        print(f"   最佳：{kb} Λ={xb['lam']:.6g} N=9 maxdev={xb['maxdev']:.6g} 命中≤1%: {xb['n1']}/9")
        chk("Q2b 死判：N=9 時無 9/9 ≤ 1%（調參支）", xb["n1"] < 9,
            f"命中 {xb['n1']}/9（inf maxdev = {xb['maxdev']:.6g}）")
        chk("Q2c N=9 時 ≥2 味 dev > 10% ⟹ H2 死", xb["n10"] >= 2, f"{xb['n10']} 味 > 10%")

    print("\n[Q2d] 「N=9 且 maxdev ≤ 1%」之 Λ 測度")
    ok = [x for _, x in allnine if x["maxdev"] is not None and x["maxdev"] <= 0.01]
    lam_range_bits = float(np.log2(1e5 / 0.01))
    print(f"   符合之 Λ 個數 = {len(ok)}｜Λ 掃描範圍 = {lam_range_bits:.4f} bit（10⁷ 倍）")
    chk("Q2d 無任何 Λ 使 N=9 且 9/9 ≤ 1% ⟹ 調參支亦死", len(ok) == 0,
        f"{len(ok)} 個（有 ⟹ 成本仍需計 Λ 精度）")

    # ---------- Q3：根密度前沿（用全窗族 F4：x·cos² − A·sin² ⟺ x = A tan²）----------
    print("\n[Q3] 根密度—精確度前沿（F4 A=4，根準均勻分佈於全窗）")
    front = []
    for lam in np.geomspace(0.5, 4.0, 60):
        f4 = lambda t, lam=lam: t * np.cos(np.pi * t / lam) ** 2 - 4.0 * np.sin(np.pi * t / lam) ** 2
        r = roots_of(f4, grid(lam, 200000))
        st = stats(r)
        if st["n"] > 0 and st["dev"]["e"] is not None:
            front.append({"lam": float(lam), "n": st["n"], "maxdev": st["maxdev"],
                          "dev_e": st["dev"]["e"], "n1": st["n1"], "n10": st["n10"],
                          "law_e": float(st["dev"]["e"] * st["n"] * XF["e"] / HI),
                          "cost_bits": 9 * float(np.log2(max(st["n"], 2)))})
    print(f"   前沿點數 = {len(front)}｜N 範圍 {min(x['n'] for x in front)}–{max(x['n'] for x in front)}")
    law = [x["law_e"] for x in front]
    print(f"   間距律核：dev_e·N·x_e/x_t 之範圍 {min(law):.4g}–{max(law):.4g}（均勻根預言 0.5）")
    law_sorted = sorted(law)
    print(f"   逐點 product median = {law_sorted[len(law_sorted)//2]:.4g}，"
          f"mean = {sum(law)/len(law):.4g}（「最近根距離 ∈ U[0, Δ/2]」之預期內）")
    buckets = {}
    for x in front:
        b = int(np.floor(np.log10(x["n"])))
        buckets.setdefault(b, []).append(x["maxdev"])
    bmin = {b: min(v) for b, v in buckets.items()}
    print("   N 分桶最小 maxdev：" + "｜".join(f"10^{b}:{v:.3g}" for b, v in sorted(bmin.items())))
    chk("Q3a 實測前沿：所有 N 桶之最小 maxdev ≥ 0.5（N ≤ 2.5e4）",
        all(v >= 0.5 for v in bmin.values()), f"min over buckets = {min(bmin.values()):.4g}")
    sparse = [x for x in front if x["n"] <= 1000]
    chk("Q3b 稀疏端（N≤1000）存在 maxdev ≥ 1", (not sparse) or max(x["maxdev"] for x in sparse) >= 1.0,
        f"N≤1000 之 maxdev 最大 = {max(x['maxdev'] for x in sparse):.4g}" if sparse else "無點")
    # 解析門檻
    n_e = HI / (2 * 0.01 * XF["e"])
    n_s = HI / (2 * 0.01 * XF["s"])
    cost_e = 9 * float(np.log2(n_e))
    cost_s = 9 * float(np.log2(n_s))
    print(f"   9/9 ≤ 1% 需解析 m_e ⟹ N ≥ x_t/(2·0.01·x_e) = {n_e:.6g}｜成本 = {cost_e:.4f} bit")
    print(f"   ≥7/9（重味）需解析 m_s ⟹ N ≥ {n_s:.6g}｜成本 = {cost_s:.4f} bit")
    chk("Q3c 9/9 之成本 ≫ M40 預算 8.9773 bit", cost_e > 8.9773, f"{cost_e:.4f} bit")
    chk("Q3d 即使只求 ≥7/9，成本仍 ≫ 8.9773 bit", cost_s > 8.9773, f"{cost_s:.4f} bit")
    chk("Q3e N=9（零選擇）與 1%（需 N≥10⁷）不相容", n_e / 9 > 1e5,
        f"N_min/N_9 = {n_e/9:.4g}")

    print("\n" + "=" * 100)
    npass = sum(1 for c in checks if c["pass"])
    print(f"PASS {npass}/{len(checks)}｜FAIL {len(checks)-npass}")
    print("=" * 100)

    res = {"checks": checks, "n_pass": npass, "n_total": len(checks),
           "scan": out, "frontier": front, "n_min_1pct": n_e, "n_min_7of9": n_s, "cost_1pct_bits": cost_e,
           "cost_7of9_bits": cost_s,
           "lam_range_bits": lam_range_bits, "n_nine_ok": len(ok)}
    with open(os.path.join(DATA, "03_tuned_period.json"), "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)
    with open(os.path.join(LOGS, "03.txt"), "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)
    return 0 if npass == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())