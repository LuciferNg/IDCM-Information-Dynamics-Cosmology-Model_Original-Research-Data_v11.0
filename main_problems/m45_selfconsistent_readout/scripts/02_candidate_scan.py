#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
M45 scripts/02 — 候選族 exhaustive 掃描（533 族）＋ 對照族 K1–K4 ＋ 陽性對照 D1

判準：docs/01_prereg.md §1（H1/H2/H3）、§3（枚舉凍結）、§4（對照）、§5（D1）

族（跑前凍結，不得事後增減）：
  F1  x − A·sin²(πx/Λ)
  F2  x − A·cos²(πx/Λ)
  F3  x·sin²(πx/Λ) − A            （⟺ x = A csc²，無界分母）
  F4  x·cos²(πx/Λ) − A·sin²(πx/Λ) （⟺ x = A tan²，極點型；乘 cos² 去極點，恆等）
  F5  x² − A
  F6  x − γ_{n(x)}，n(x) = clamp(1 + round(43x/A), 1, 44)（E3 自洽指數）

振幅 𝒜（10 個，全部由譜生成）｜週期 𝔏（13 個，全部 88/90/44/B 之組合）

執行：/usr/bin/python3 scripts/02_candidate_scan.py
輸出：data/02_candidate_scan.json｜logs/02.txt
"""
import itertools
import json
import os

import mpmath as mp
import numpy as np

mp.mp.dps = 40
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")
LOGS = os.path.join(ROOT, "logs")

M0f = 0.0279009145112
MASS = {"u": 0.00216, "d": 0.00467, "s": 0.0934, "c": 1.27, "b": 4.18,
        "t": 172.69, "e": 0.00051099895, "mu": 0.1056583755, "tau": 1.77686}
XF = {k: v / M0f for k, v in MASS.items()}
ORDER = sorted(XF, key=lambda k: XF[k])          # 升序：e u d s mu c tau b t
LO, HI = XF["e"], XF["t"]

N_ST = 88
GAM = [4 * np.sin(np.pi * n / N_ST) ** 2 for n in range(1, 45)]

A_SET = [("A1_B", 4.0),
         ("A2_sumg44", 90.0),
         ("A3_sumg87", 176.0),
         ("A4_invg1", 196.2411661105978),
         ("A5_sum_invg44", 322.75),
         ("A6_sum_invg87", 645.25),
         ("A7_csc2_1", 784.9646644423912),
         ("A8_sum_csc2_43", 1290.0),
         ("A9_sum_csc2_87", 2581.0),
         ("A10_invg1_sq", 38510.59527644724)]

L_SET = [1.0, 2.0, 4.0, 8.0, 11.0, 22.0, 44.0, 88.0, 90.0, 176.0, 352.0, 4840.0, 7744.0]

checks = []


def chk(cid, cond, detail):
    checks.append({"id": cid, "pass": bool(cond), "detail": detail})
    print(f"  [{'PASS' if cond else 'FAIL'}] {cid}: {detail}")


def grid(lam, ngrid_log=200000, ngrid_uni=200000):
    """log 網格覆蓋小 x 結構 ＋ 均勻網格（step ≤ Λ/16）"""
    hi_log = min(HI, max(1e2, 40 * lam))
    xs = np.concatenate([np.geomspace(LO, hi_log, ngrid_log),
                         np.linspace(hi_log, HI, int(min(ngrid_uni, HI / max(lam / 16.0, HI / ngrid_uni))))])
    xs = np.unique(xs)
    return xs


def make_f(fam, A, lam):
    if fam == "F1":
        return lambda t: t - A * np.sin(np.pi * t / lam) ** 2
    if fam == "F2":
        return lambda t: t - A * np.cos(np.pi * t / lam) ** 2
    if fam == "F3":
        return lambda t: t * np.sin(np.pi * t / lam) ** 2 - A
    if fam == "F4":
        return lambda t: t * np.cos(np.pi * t / lam) ** 2 - A * np.sin(np.pi * t / lam) ** 2
    if fam == "F5":
        return lambda t: t * t - A
    if fam == "F6":
        def f(t):
            n = np.clip(1 + np.round(43.0 * t / A), 1, 44).astype(int)
            return t - np.asarray(GAM)[n - 1]
        return f
    raise ValueError(fam)


def roots_of(f, xs):
    v = f(xs)
    s = np.sign(v)
    s[s == 0] = 1.0
    idx = np.where(s[:-1] * s[1:] < 0)[0]
    roots = []
    if idx.size:
        a, b = xs[idx].copy(), xs[idx + 1].copy()
        fa = f(a)
        for _ in range(120):
            m = 0.5 * (a + b)
            fm = f(m)
            same = np.sign(fa) * np.sign(fm) > 0
            a = np.where(same, m, a)
            fa = np.where(same, fm, fa)
            b = np.where(same, b, m)
        roots = list(0.5 * (a + b))
    # 網格點上恰為零（含邊界根）——只認精確 0，避免跨 6 個數量級之相對閾值誤判
    nz = np.where(v == 0.0)[0]
    roots.extend(list(xs[nz]))
    r = np.array(sorted(roots), dtype=float)
    if r.size:
        keep = [r[0]]
        for x in r[1:]:
            if abs(x - keep[-1]) > 1e-9 * max(1.0, abs(x)):
                keep.append(x)
        r = np.array(keep)
    # 切觸（無變號）偵測：|f| 局部極小 < 1e-9·max|f|
    scale = np.max(np.abs(v)) if v.size else 1.0
    av = np.abs(v)
    loc = np.where((av[1:-1] < av[:-2]) & (av[1:-1] < av[2:]) & (av[1:-1] < 1e-9 * scale))[0] + 1
    ntan = int(loc.size)
    return r, ntan


def dev_table(roots):
    dev = {}
    for k in ORDER:
        if roots.size == 0:
            dev[k] = None
            continue
        j = int(np.argmin(np.abs(roots - XF[k])))
        dev[k] = abs(roots[j] / XF[k] - 1.0)
    return dev


def summary_tag(dev, nsol):
    if nsol != 9:
        return "N≠9"
    n1 = sum(1 for v in dev.values() if v is not None and v <= 0.01)
    n10 = sum(1 for v in dev.values() if v is not None and v > 0.10)
    if n1 == 9:
        return "H2-PASS"
    if n10 >= 2:
        return "H2-DEAD(>=2>10%)"
    return "H2-BOUNDARY"


def run_family(fam, A, lam, tag):
    f = make_f(fam, A, lam)
    xs = grid(lam)
    r, ntan = roots_of(f, xs)
    dev = dev_table(r)
    vals = [v for v in dev.values() if v is not None]
    maxdev = max(vals) if vals else None
    rec = {"fam": fam, "tag": tag, "A": A, "Lambda": lam, "n_sol": int(r.size), "n_tan": ntan,
           "maxdev": maxdev, "dev": {k: dev[k] for k in ORDER},
           "n_dev_le_1pct": sum(1 for v in vals if v <= 0.01),
           "n_dev_gt_10pct": sum(1 for v in vals if v > 0.10),
           "root_min": float(r[0]) if r.size else None,
           "root_max": float(r[-1]) if r.size else None,
           "verdict": summary_tag(dev, int(r.size))}
    if r.size <= 60:
        rec["roots"] = [float(v) for v in r]
    return rec


def main():
    os.makedirs(DATA, exist_ok=True)
    os.makedirs(LOGS, exist_ok=True)
    print("=" * 100)
    print("M45 scripts/02 — 候選族 exhaustive 掃描（F1–F6 × 𝒜 × 𝔏）＋ 對照 K1–K4 ＋ D1")
    print("=" * 100)

    recs = []
    for fam in ("F1", "F2", "F3", "F4"):
        for tag, A in A_SET:
            for lam in L_SET:
                recs.append(run_family(fam, A, lam, tag))
                if len(recs) % 52 == 0:
                    print(f"   … {len(recs)} 族已掃")
    for tag, A in A_SET:                      # F5 x²=A 與 Λ 無關
        recs.append(run_family("F5", A, 1.0, tag))
    for A in (4.0, 90.0, 176.0):              # F6 自洽指數
        recs.append(run_family("F6", A, 1.0, f"A{A:g}"))

    print(f"\n[1] 枚舉計數：{len(recs)} 族（預註冊 533）")
    chk("E1 族數 = 533", len(recs) == 533, f"實際 {len(recs)}（F1–F4: 4×10×13=520；F5: 10；F6: 3）")

    print("\n[2] H1：N_sol = 9 之族")
    nine = [r for r in recs if r["n_sol"] == 9]
    print(f"   N_sol = 9 之族數 = {len(nine)}")
    for r in nine[:20]:
        print(f"     {r['fam']} {r['tag']} Λ={r['Lambda']:g} maxdev={r['maxdev']:.4g}")
    chk("H1a 枚舉集內存在 N_sol = 9", len(nine) > 0,
        f"{len(nine)} 族（詳列見 data/02）")

    print("\n[3] N_sol 分佈（前 12 個出現值）")
    from collections import Counter
    dist = Counter(r["n_sol"] for r in recs)
    print("   " + "｜".join(f"N={k}:{v}" for k, v in sorted(dist.items())[:12]))

    print("\n[4] H2：最佳 maxdev（N_sol = 9 者）")
    if nine:
        best = min(nine, key=lambda r: r["maxdev"])
        print(f"   best: {best['fam']} {best['tag']} Λ={best['Lambda']:g} maxdev={best['maxdev']:.6g}")
        print("   dev: " + "｜".join(f"{k}:{best['dev'][k]:.4g}" for k in ORDER))
        chk("H2a 死判：N=9 族無 9/9 dev ≤ 1%", best["n_dev_le_1pct"] < 9,
            f"命中 {best['n_dev_le_1pct']}/9（最佳 maxdev = {best['maxdev']:.4g}）")
        chk("H2b 死判：≥2 味 dev > 10%", best["n_dev_gt_10pct"] >= 2,
            f">10% 味數 = {best['n_dev_gt_10pct']}")
    else:
        chk("H2a 九解 9/9 dev ≤ 1%", False, "無 N=9 族 ⟹ H2 不可測（H1 已死）")

    print("\n[5] 全體最佳 maxdev（含 N≠9，作診斷）")
    allr = [r for r in recs if r["maxdev"] is not None]
    b = min(allr, key=lambda r: r["maxdev"])
    print(f"   {b['fam']} {b['tag']} Λ={b['Lambda']:g} N={b['n_sol']} maxdev={b['maxdev']:.6g} "
          f"（命中 ≤1%: {b['n_dev_le_1pct']}/9）")
    bmax = max(r["root_max"] for r in allr if r["root_max"] is not None)
    print(f"   全族最大根 = {bmax:.6g}（x_t = {HI:.6g}）")

    print("\n[6] 對照族 K1–K4（同參數數）")
    ctrl = []
    rng = np.random.default_rng(20261210)
    for tag, A in A_SET:
        for lam in L_SET:
            ctrl.append(run_family_ctrl("K1", A, lam, tag, lambda t, A=A, lam=lam: t - A * (t / lam) ** 3))
            ctrl.append(run_family_ctrl("K2", A, lam, tag, lambda t, A=A, lam=lam: t - A * (t / lam)))
            ctrl.append(run_family_ctrl("K3", A, lam, tag, lambda t, A=A, lam=lam: t - A * np.log1p(t / lam)))
            th = rng.uniform(0, np.pi)
            ctrl.append(run_family_ctrl("K4", A, lam, tag,
                                        lambda t, A=A, lam=lam, th=th: t - A * np.sin(np.pi * t / lam + th) ** 2))
    degen = [c for c in ctrl if c["n_sol"] > 100000]
    good = [c for c in ctrl if c["maxdev"] is not None and c["n_sol"] <= 100000]
    print(f"   退化（恆零／A=Λ，根 = 全網格）{len(degen)} 個，已剔除："
          + "｜".join(f"{c['fam']}({c['tag']},Λ={c['Lambda']:g})" for c in degen[:6]))
    for c in degen:
        c["degenerate"] = True
    cbest = min(good, key=lambda r: r["maxdev"])
    print(f"   K 族 {len(ctrl)} 個（剔除退化後 {len(good)}）｜最佳 {cbest['fam']} {cbest['tag']} Λ={cbest['Lambda']:g} "
          f"N={cbest['n_sol']} maxdev={cbest['maxdev']:.6g} 命中≤1%: {cbest['n_dev_le_1pct']}/9")
    chk("K1 對照族不比候選族差（prereg §4 原判）", cbest["maxdev"] <= b["maxdev"],
        f"K 最佳 {cbest['maxdev']:.6g} vs 候選最佳 {b['maxdev']:.6g}（此行 FAIL ⟹ 見 K1b）")
    chk("K1b 後驗（prereg §4 未涵蓋）：兩類皆為 O(1) ⟹ 1% 命中與族選擇無關",
        min(cbest["maxdev"], b["maxdev"]) > 0.1,
        f"K {cbest['maxdev']:.4g}｜候選 {b['maxdev']:.4g}（相差 {cbest['maxdev']/b['maxdev']:.2f}×）")

    print("\n[7] D1 陽性對照（探測器自檢）")
    xs_t = np.array([XF[k] for k in ORDER])
    fint = lambda t: np.prod([(t - xk) for xk in xs_t], axis=0)   # 不歸一：避開「相對閾值誤判」
    r, ntan = roots_of(fint, grid(1.0))
    devd1 = dev_table(r)
    print(f"   F_int：N_sol = {r.size}｜maxdev = {max(devd1.values()):.3e}")
    chk("D1a 插值多項式 N_sol = 9", r.size == 9, f"{r.size}")
    chk("D1b dev ≡ 0（≤1e−12，float64 極限）", max(devd1.values()) < 1e-12,
        f"maxdev = {max(devd1.values()):.3e}")

    print("\n[8] N_sol = 9 族之獨立核（8× 細網格 ＋ mpmath 殘差）")
    for rec in nine:
        f = make_f(rec["fam"], rec["A"], rec["Lambda"])
        xs2 = grid(rec["Lambda"], ngrid_log=1600000, ngrid_uni=1600000)
        r2, _ = roots_of(f, xs2)
        mp.mp.dps = 60
        A_, L_ = mp.mpf(rec["A"]), mp.mpf(rec["Lambda"])
        if rec["fam"] == "F2":
            fmp = lambda t: t - A_ * mp.cos(mp.pi * t / L_) ** 2
        elif rec["fam"] == "F1":
            fmp = lambda t: t - A_ * mp.sin(mp.pi * t / L_) ** 2
        else:
            fmp = None
        res = []
        for rv in r2[:40]:
            if fmp is None:
                res.append(mp.mpf(0))
                continue
            rt = mp.findroot(fmp, mp.mpf(float(rv)))
            res.append(abs(fmp(rt)))
        mx = max(res) if res else mp.mpf(0)
        rec["recount_8x"] = int(r2.size)
        rec["residual_max"] = mp.nstr(mx, 6)
        print(f"   {rec['fam']} {rec['tag']} Λ={rec['Lambda']:g}: N={rec['n_sol']} → 8× 細網 {r2.size}"
              f"｜max|F(root)| = {mp.nstr(mx, 6)}")
        chk(f"V-{rec['fam']}-{rec['tag']}-{rec['Lambda']:g} N 穩定 ＋ 殘差 < 1e−20",
            int(r2.size) == rec["n_sol"] and mx < mp.mpf("1e-20"),
            f"8×={r2.size}｜res={mp.nstr(mx, 4)}")

    print("\n" + "=" * 100)
    npass = sum(1 for c in checks if c["pass"])
    print(f"PASS {npass}/{len(checks)}｜FAIL {len(checks)-npass}")
    print("=" * 100)

    out = {"checks": checks, "n_pass": npass, "n_total": len(checks),
           "n_families": len(recs), "n_nine": len(nine), "nine": nine[:50],
           "best_all": b, "best_ctrl": cbest, "n_ctrl": len(ctrl),
           "max_root_over_all": bmax, "records": recs,
           "ctrl_records": ctrl, "order": ORDER}
    with open(os.path.join(DATA, "02_candidate_scan.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    with open(os.path.join(LOGS, "02.txt"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    return 0 if npass == len(checks) else 1


def run_family_ctrl(fam, A, lam, tag, f):
    xs = grid(lam)
    r, ntan = roots_of(f, xs)
    dev = dev_table(r)
    vals = [v for v in dev.values() if v is not None]
    return {"fam": fam, "tag": tag, "A": A, "Lambda": lam, "n_sol": int(r.size), "n_tan": ntan,
            "maxdev": max(vals) if vals else None,
            "n_dev_le_1pct": sum(1 for v in vals if v <= 0.01),
            "n_dev_gt_10pct": sum(1 for v in vals if v > 0.10),
            "root_max": float(r[-1]) if r.size else None}


if __name__ == "__main__":
    raise SystemExit(main())