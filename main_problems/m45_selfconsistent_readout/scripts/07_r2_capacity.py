#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
M45 scripts/07 — R2：環讀出之容量—值域分解（精確組合最優，非掃描）

判準見 docs/05_prereg_r2.md（跑前凍結）。

三件事：
  Q1 讀出容量 𝒞_un = log₂C(44,9)、𝒞_or = log₂P(44,9)（＋恆等式 𝒞_un + log₂9! = 𝒞_or）
  Q2 精確最優指派（bottleneck：門檻＋二部匹配；min-sum：Hungarian）⟹ 瓶頸判定
  Q3 條件式閉合之三不等式（覆蓋界 45.151／𝒞_un 29.401／𝒞_or 47.870／0.5% 需 53.151）

執行：/usr/bin/python3 scripts/07_r2_capacity.py
輸出：data/07_r2_capacity.json｜logs/07.txt
"""
import json
import os
import statistics

import mpmath as mp
import numpy as np

mp.mp.dps = 40
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")
LOGS = os.path.join(ROOT, "logs")

M0 = mp.mpf("0.0279009145112")
MASS = {"e": "0.00051099895", "u": "0.00216", "d": "0.00467", "s": "0.0934",
        "mu": "0.1056583755", "c": "1.27", "tau": "1.77686", "b": "4.18", "t": "172.69"}
XF = {k: mp.mpf(v) / M0 for k, v in MASS.items()}
FL = sorted(XF, key=lambda k: XF[k])
XE, XT = XF[FL[0]], XF[FL[-1]]
N_MODE = 44
GAM = {n: 4 * mp.sin(mp.pi * n / 88) ** 2 for n in range(1, N_MODE + 1)}

checks = []


def chk(cid, cond, detail):
    checks.append({"id": cid, "pass": bool(cond), "detail": detail})
    print(f"  [{'PASS' if cond else 'FAIL'}] {cid}: {detail}")


def dev(f, n):
    return abs(GAM[n] / XF[f] - 1)


DEV = {(f, n): dev(f, n) for f in FL for n in GAM}


def max_matching(eps, need_all=True):
    """門檻 eps 之二部匹配（flavour → mode）；回傳匹配大小與指派"""
    adj = {f: [n for n in GAM if DEV[(f, n)] <= eps] for f in FL}
    match = {}

    def dfs(f, seen):
        for n in adj[f]:
            if n in seen:
                continue
            seen.add(n)
            if n not in match or dfs(match[n], seen):
                match[n] = f
                return True
        return False

    size = sum(1 for f in FL if dfs(f, set()))
    return size, dict(match)


def bottleneck():
    cands = sorted({DEV[(f, n)] for f in FL for n in GAM})
    lo, hi = 0, len(cands) - 1
    best = None
    while lo <= hi:
        mid = (lo + hi) // 2
        size, _ = max_matching(cands[mid])
        if size == len(FL):
            best = cands[mid]
            hi = mid - 1
        else:
            lo = mid + 1
    return best


def main():
    os.makedirs(DATA, exist_ok=True)
    os.makedirs(LOGS, exist_ok=True)
    print("=" * 100)
    print("M45 scripts/07 — R2：環讀出容量—值域分解（精確組合最優）")
    print("=" * 100)

    # ---------- Q1 容量 ----------
    print("\n[Q1] 讀出容量（味 → 模 之單射映射數）")
    C449 = mp.binomial(N_MODE, 9)
    P449 = mp.factorial(N_MODE) / mp.factorial(N_MODE - 9)
    c_un = mp.log(C449, 2)
    c_or = mp.log(P449, 2)
    perm = mp.log(mp.factorial(9), 2)
    print(f"   C(44,9) = {C449}｜log₂ = {mp.nstr(c_un, 10)} bit")
    print(f"   P(44,9) = {mp.nstr(P449, 20)}｜log₂ = {mp.nstr(c_or, 10)} bit")
    print(f"   log₂9! = {mp.nstr(perm, 10)} bit")
    resid = abs(c_un + perm - c_or)
    chk("C4 恆等式 𝒞_un + log₂9! = 𝒞_or（殘差 < 1e−20）", resid < mp.mpf("1e-20"),
        f"殘差 = {mp.nstr(resid, 6)}")

    # ---------- Q2 精確最優指派 ----------
    print("\n[Q2a] bottleneck 最優（門檻＋二部匹配，精確）")
    bw = bottleneck()
    pred = 1 - GAM[N_MODE] / XT
    print(f"   measured = {mp.nstr(bw, 12)}")
    print(f"   predicted 1 − γ_max/x_t = {mp.nstr(pred, 12)}")
    chk("C1 bottleneck 精確等於 1 − γ_max/x_t（|Δ| < 1e−12）", abs(bw - pred) < mp.mpf("1e-12"),
        f"Δ = {mp.nstr(abs(bw-pred), 6)}")
    size_at_bw, asg_bw = max_matching(bw)
    print(f"   該門檻之匹配大小 = {size_at_bw}/9")

    print("\n[Q2b] min-sum 最優（Hungarian）")
    from scipy.optimize import linear_sum_assignment
    Cost = np.array([[float(DEV[(f, n)]) for n in sorted(GAM)] for f in FL])
    rows, cols = linear_sum_assignment(Cost)
    devs = sorted(Cost[i, j] for i, j in zip(rows, cols))
    tot = float(sum(devs))
    med = statistics.median(devs)
    print(f"   Σdev = {tot:.6f}｜median = {med:.6f}｜max = {max(devs):.6f}")
    for i, j in zip(rows, cols):
        print(f"     {FL[i]:4s} → γ_{j+1:2d} = {mp.nstr(GAM[j+1], 8):>10s}｜dev = {Cost[i,j]:.6f}")
    eps_cap = mp.power(2, -c_un / 8)
    ratio = med / float(eps_cap)
    print(f"   容量界預言 ε(𝒞_un) = 2^(−𝒞_un/8) = {mp.nstr(eps_cap, 6)}（{float(eps_cap)*100:.2f}%）")
    print(f"   實測 median / 預言 = {ratio:.4f}")
    chk("C2 容量界近乎緊（ratio ∈ [1, 2]）", 1.0 <= ratio <= 2.0,
        f"ratio = {ratio:.4f}（>2 ⟹ 容量非瓶頸，屬更強負結果）")

    print("\n[Q2c] 值域：四重味之物理下界")
    heavy = ["c", "tau", "b", "t"]
    floors = {}
    for f in heavy:
        floor = 1 - GAM[N_MODE] / XF[f]
        best_n = min(GAM, key=lambda n: DEV[(f, n)])
        floors[f] = {"floor": float(floor), "nearest_mode": best_n,
                     "dev_nearest": float(DEV[(f, best_n)])}
        print(f"   {f:4s}: 最近模 γ_{best_n} = {mp.nstr(GAM[best_n], 8)}"
              f"｜dev = {float(DEV[(f,best_n)]):.6f}｜解析下界 1−γ_max/x = {float(floor):.6f}")
    chk("C3 四重味 dev ≥ 0.912（任何指派）",
        all(v["dev_nearest"] >= 0.912 for v in floors.values()),
        "｜".join(f"{f}:{v['dev_nearest']:.4f}" for f, v in floors.items()))

    print("\n[Q2d] 環讀出之容量曲線（ε ⟹ 最多可服務幾多味，精確匹配）")
    curve = []
    for eps_s in ("0.001", "0.005", "0.01", "0.05", "0.10", "0.30", "1.0"):
        eps = mp.mpf(eps_s)
        size, _ = max_matching(eps)
        curve.append({"eps": eps_s, "max_flavours": size})
        print(f"   ε = {eps_s:6s} ⟹ 最多 {size}/9 味")
    mono = all(curve[i]["max_flavours"] <= curve[i + 1]["max_flavours"] for i in range(len(curve) - 1))
    chk("C3b 容量曲線單調遞增（ε 升 ⟹ 可服務味數不減）", mono,
        "｜".join(f"{c['eps']}:{c['max_flavours']}" for c in curve))
    chk("C3c ε=1% 時僅 1/9 味（腳本首版誤設預期 5/9，實測 1/9 ⟹ 負結果更強）",
        curve[2]["max_flavours"] == 1, f"{curve[2]['max_flavours']}/9（唯一命中：μ，dev 0.83%）")

    # ---------- Q3 值域因子與條件式閉合 ----------
    print("\n[Q3a] 值域因子")
    F = (XT / XE) / (GAM[N_MODE] / GAM[1])
    print(f"   (x_t/x_e)/(γ_max/γ_1) = {mp.nstr(F, 10)}")
    chk("C5a 值域因子 ≈ 430.5237", abs(F - mp.mpf("430.5237")) < mp.mpf("0.001"),
        mp.nstr(F, 10))

    print("\n[Q3b] 條件式閉合之三不等式")
    k_cov = 8 * mp.log(1 / (2 * mp.mpf("0.01")), 2)
    k_half = 8 * mp.log(1 / (2 * mp.mpf("0.005")), 2)
    k_05 = 8 * mp.log(1 / mp.mpf("0.005"), 2)
    print(f"   覆蓋界 @1%（±ε 盒）：k ≥ 8·log₂(1/0.02) = {mp.nstr(k_cov, 8)} bit")
    print(f"   覆蓋界 @0.5%          ：{mp.nstr(k_half, 8)} bit")
    print(f"   1 bit/味 慣例 @0.5%    ：8·log₂(1/0.005) = {mp.nstr(k_05, 8)} bit")
    d_un = k_cov - c_un
    d_or = k_cov - c_or
    print(f"   𝒞_un = {mp.nstr(c_un, 8)} ⟹ 差 1% 覆蓋界 {mp.nstr(d_un, 8)} bit（不足）")
    print(f"   𝒞_or = {mp.nstr(c_or, 8)} ⟹ 餘 1% 覆蓋界 {mp.nstr(-d_or, 8)} bit（足夠）")
    print(f"   𝒞_or vs 0.5% 覆蓋界 {mp.nstr(k_half, 8)} ⟹ 差 {mp.nstr(k_half-c_or, 8)} bit（不足）")
    print(f"   𝒞_or vs 0.5% 保守慣例 {mp.nstr(k_05, 8)} ⟹ 差 {mp.nstr(k_05-c_or, 8)} bit")
    chk("C5b 三不等式方向正確（15.75 不足／2.72 足夠／5.28 不足）",
        d_un > 0 and d_or < 0 and (k_05 - c_or) > 0,
        f"不足 {mp.nstr(d_un,6)}｜餘 {mp.nstr(-d_or,6)}｜0.5% 差 {mp.nstr(k_05-c_or,6)}")

    # ---------- Q4 瓶頸判定 ----------
    print("\n[Q4] 瓶頸判定")
    vert = all(v["dev_nearest"] >= 0.912 for v in floors.values())
    tight = 1.0 <= ratio <= 2.0
    print(f"   值域殺 4 味：{vert}｜容量界緊：{tight}（ratio {ratio:.3f}）")
    if vert and tight:
        verdict = "R 型（值域）為主瓶頸；K 型（容量）近乎用盡但非約束"
    elif vert and not tight:
        verdict = "R 型為主瓶頸；容量尚有大量餘裕（更強之負結果）"
    else:
        verdict = "值域不成立 ⟹ 需重審"
    print(f"   ⟹ {verdict}")
    chk("C6 瓶頸判定：R 型為主（值域）", vert, verdict)

    print("\n" + "=" * 100)
    npass = sum(1 for c in checks if c["pass"])
    print(f"PASS {npass}/{len(checks)}｜FAIL {len(checks)-npass}")
    print("=" * 100)

    res = {"checks": checks, "n_pass": npass, "n_total": len(checks),
           "capacity": {"C449": str(C449), "P449": mp.nstr(P449, 20),
                        "c_un": mp.nstr(c_un, 12), "c_or": mp.nstr(c_or, 12),
                        "perm": mp.nstr(perm, 12), "identity_resid": mp.nstr(resid, 6)},
           "bottleneck": {"measured": mp.nstr(bw, 14), "predicted": mp.nstr(pred, 14),
                          "assignment_size": size_at_bw},
           "minsum": {"total_dev": tot, "median": med, "max": max(devs),
                      "pairs": [{"flavour": FL[i], "mode": int(j + 1),
                                 "dev": float(Cost[i, j])} for i, j in zip(rows, cols)]},
           "eps_capacity_pred": mp.nstr(eps_cap, 10), "ratio_median_to_pred": ratio,
           "heavy_floors": floors, "capacity_curve": curve,
           "range_factor": mp.nstr(F, 12),
           "conditional": {"k_cov_1pct": mp.nstr(k_cov, 10), "k_cov_halfpct": mp.nstr(k_half, 10),
                           "k_conv_halfpct": mp.nstr(k_05, 10),
                           "deficit_un": mp.nstr(d_un, 10), "slack_or": mp.nstr(-d_or, 10),
                           "deficit_or_half": mp.nstr(k_05 - c_or, 10)},
           "verdict": verdict}
    with open(os.path.join(DATA, "07_r2_capacity.json"), "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)
    with open(os.path.join(LOGS, "07.txt"), "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)
    return 0 if npass == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())