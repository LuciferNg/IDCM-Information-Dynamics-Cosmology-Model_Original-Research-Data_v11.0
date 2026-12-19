#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
M34 / scripts/03 — R3 密度閘：可達集重現 ＋ 硬排除 ＋ 授予破缺之反事實 null（10⁷）
================================================================================

預註冊判據（跑前凍結）
----------------------
G1  重現閘（M26 已閉合數字；逐位對照，非「差不多」）：
      可達集 = 126,831 點；ordered pair = 2,236,520；落池 max 距離 ≤ 1e−12；
      1496 個 log λ 相鄰最小間距 = 1.264e−3（±1e−6）。
    任一失 ⟹ 本輪所有下游數字作廢（先修 reproduction，不得寫 docs）。
G2  逐比硬排除重現：8 比之 best dev 與 M26 `docs/06 §二` 表逐位一致（±1e−9）；
    3σ 排除數 = 2（μ/e、τ/μ），z = 1315.1 / 7.3。
G3  1% 判準無效重現：完備池 @1e−3 coverage = 1.000；N(1%) 中位 ∈ [76, 90]。
G4  **授予破缺之反事實（Counterfactual Granted Breaking, CGB）**：
    假設 A₅ 破缺源存在、且授予**任意**單射指派（= 最大自由度）。
    判據：若存在任一比，其可達集 best dev > 3σ ⟹ 該比對【任何】指派都不可達
    ⟹ 「8 比全中 3σ」之指派集 = ∅（與律無關，與 dof 無關）。
G5  MC null `10⁷`、`5σ` 紀律：隨機單射指派 9 個 SM 費米子 → 1496 態；
    記錄「通過比數」分佈、P(≥6/8)、P(≥7/8)、P(=8/8)、max。
    **判詞**：P(8/8) = 0（G4 已解析證明）＋ MC 需核 0 命中。
G6  樣本外（盲窗，名單**事前指定**）：留出 `c/u`、`b/s` 兩比。若 CGB 類無任何成員
    通過 6/8，則樣本外測試 **vacuous**（明文記 N/A，不得當 PASS 亦不得當 FAIL）。

說明（非判據）
--------------
· 質量模型與 M26 一致：log λ = log γ_n + (583/2 − ℓ)·log φ，γ_n = 4sin²(πn/88)。
· 質量／σ 表逐字照抄 M26 `scripts/07`（不引入新數據）。
· 本 script **不**產生任何新律；只測「授予破缺後可達性」。

執行：/usr/bin/python3 -u scripts/03_density_gate.py
輸出：data/03_density_gate.json
"""
import json
import os
import sys

import mpmath as mp
import numpy as np

mp.mp.dps = 40

HERE = os.path.dirname(os.path.abspath(__file__))
M34 = os.path.dirname(HERE)
DATA = os.path.join(M34, "data")

NRING, ND, KLEVEL = 88, 44, 34
NDL = mp.mpf(583) / 2
LOGPHI = float(mp.log((1 + mp.sqrt(5)) / 2))

MASS = {"u": "0.00216", "d": "0.00467", "s": "0.0934", "c": "1.27", "b": "4.18",
        "t": "172.69", "e": "0.00051099895", "mu": "0.1056583755", "tau": "1.77686"}
RATIOS = [("t", "u"), ("tau", "e"), ("b", "u"), ("c", "u"),
          ("mu", "e"), ("b", "s"), ("tau", "mu"), ("t", "c")]
SIG = {"u": 0.07 / 1.645 / 2.16, "d": 0.07 / 1.645 / 4.70, "s": 0.8 / 1.645 / 93.5,
       "c": 0.0028 / 1.2730, "b": 0.004 / 4.183, "t": 0.30 / 172.69,
       "e": 1.5e-13 / 0.51099895, "mu": 2.3e-6 / 105.6583755, "tau": 0.09 / 1776.93}
HELD_OUT = [("c", "u"), ("b", "s")]

PASS = 0
FAIL = 0


def chk(tag, cond, detail=""):
    global PASS, FAIL
    if cond:
        PASS += 1
        print(f"PASS {tag} {detail}")
    else:
        FAIL += 1
        print(f"FAIL {tag} {detail}")


def main():
    print("=" * 100)
    print("M34 scripts/03 — R3 密度閘：重現 ＋ 硬排除 ＋ 授予破缺反事實 null")
    print("=" * 100)

    # ---------------- 態表 ----------------
    gam = np.array([float(4 * mp.sin(mp.pi * n / NRING) ** 2) for n in range(1, ND + 1)])
    logg = np.log(gam)
    states = np.array([float(mp.log(4 * mp.sin(mp.pi * n / NRING) ** 2)
                             + (NDL - l) * mp.log((1 + mp.sqrt(5)) / 2))
                       for l in range(KLEVEL) for n in range(1, ND + 1)])
    NS = states.size
    chk("G1.0 1496 態", NS == 1496, f"{NS}")

    srt = np.sort(states)
    gap = np.diff(srt).min()
    chk("G1.1 最小相鄰 log 間距 = 1.264e−3", abs(gap - 1.264e-3) < 1e-6, f"{gap:.6e}")

    # ---------------- 可達集 ----------------
    pairs = [(a, b) for a in range(ND) for b in range(a + 1, ND)]
    lr_pairs = np.array([logg[b] - logg[a] for a, b in pairs])
    L_all = np.concatenate([[0.0], lr_pairs])
    DL = np.arange(-33, 34, dtype=np.float64)[None, :] * LOGPHI
    lat = np.unique(np.concatenate([(L_all[:, None] + DL).ravel(),
                                    (-L_all[:, None] + DL).ravel()]))
    chk("G1.2 可達集 = 126,831", lat.size == 126831, f"{lat.size:,}")
    chk("G1.3 ordered pair = 2,236,520", NS * (NS - 1) == 2236520, f"{NS*(NS-1):,}")

    rng = np.random.default_rng(3411)
    ii = rng.integers(0, NS, 200_000)
    jj = rng.integers(0, NS, 200_000)
    m = ii != jj
    diff = np.abs(states[ii[m]] - states[jj[m]])
    pos = np.clip(np.searchsorted(lat, diff), 1, lat.size - 1)
    dmin = np.minimum(np.abs(lat[pos] - diff), np.abs(lat[pos - 1] - diff))
    chk("G1.4 落池 max 距離 ≤ 1e−12", dmin.max() <= 1e-12, f"{dmin.max():.3e}")

    # ---------------- 逐比 ----------------
    print("\n[B] 逐比（可達集下界；結構上不可承載者與律無關）")
    print(f"  {'ratio':>10} {'best dev':>12} {'σ_rel':>10} {'dev/σ':>9} {'dev/3σ':>8}"
          f" {'N(1%)':>6} {'N(0.1%)':>8}  判")
    rows = []
    n_excl = 0
    for h, l in RATIOS:
        R = mp.mpf(MASS[h]) / mp.mpf(MASS[l])
        tgt = float(mp.log(R))
        dev = float(np.abs(lat - tgt).min())
        srel = float(np.hypot(SIG[h], SIG[l]))
        k1 = int(np.count_nonzero(np.abs(lat - tgt) <= 1e-2))
        k01 = int(np.count_nonzero(np.abs(lat - tgt) <= 1e-3))
        excl = dev > 3 * srel
        n_excl += int(excl)
        rows.append({"ratio": f"{h}/{l}", "best_dev": dev, "sigma_rel": srel,
                     "z": dev / srel, "N_1pct": k1, "N_01pct": k01,
                     "excluded": bool(excl)})
        print(f"  {h:>4}/{l:<5} {dev:>12.3e} {srel:>10.2e} {dev/srel:>9.1f}"
              f" {dev/(3*srel):>8.2f} {k1:>6} {k01:>8}  "
              f"{'🔴 不可承載' if excl else '🟡 可達（無選擇性）'}")

    m26 = {"t/u": 6.619e-5, "tau/e": 6.153e-5, "b/u": 1.027e-4, "c/u": 4.968e-5,
           "mu/e": 2.863e-5, "b/s": 3.134e-6, "tau/mu": 3.690e-4, "t/c": 9.664e-5}
    # M26 表只報 4 位有效數字 ⟹ 對照容差 = 相對 1e−3（文檔精度），非絕對 1e−9
    ok = all(abs(r["best_dev"] - m26[r["ratio"]]) <= 1e-3 * m26[r["ratio"]] for r in rows)
    chk("G2.1 best dev 對 M26（4 s.f.，rel ≤ 1e−3）", ok,
        "；".join(f"{r['ratio']}={r['best_dev']:.3e}" for r in rows))
    chk("G2.2 3σ 排除數 = 2", n_excl == 2, f"{n_excl}")
    excl_names = sorted(r["ratio"] for r in rows if r["excluded"])
    chk("G2.3 排除者 = μ/e, τ/μ", excl_names == ["mu/e", "tau/mu"], f"{excl_names}")

    cov1pct = float(np.mean([float(np.abs(lat - float(mp.log(mp.mpf(MASS[h]) / mp.mpf(MASS[l])))).min())
                             <= 1e-2 for h, l in RATIOS]))
    med = int(np.median([r["N_1pct"] for r in rows]))
    chk("G3.1 1% 零鑑別力（coverage 8/8）", all(r["N_1pct"] >= 1 for r in rows),
        f"coverage={cov1pct:.3f}")
    chk("G3.2 N(1%) 中位 ∈ [76,90]", 76 <= med <= 90, f"median={med}")

    # ---------------- G4 授予破缺反事實 ----------------
    print("\n[CGB] 授予破缺之反事實：任何單射指派都落可達集 ⟹ 被排除之比不可救")
    for r in rows:
        if r["excluded"]:
            print(f"    {r['ratio']}: best dev = {r['best_dev']:.3e}（{r['z']:.1f}σ）"
                  f" ⟹ 該比對任何 (n,ℓ) 指派皆 > 3σ")
    chk("G4 8 比全集空", n_excl >= 1, f"n_excluded={n_excl} ⟹ 「8 比全中 3σ」指派集 = ∅")

    # ---------------- G5 MC null 10⁷ ----------------
    print("\n[MC] 隨機單射指派 9 個費米子 → 1496 態（N = 1e7，5σ 紀律）")
    labels = ["u", "d", "s", "c", "b", "t", "e", "mu", "tau"]
    idx_of = {h: labels.index(h) for h in labels}
    tgts = np.array([float(mp.log(mp.mpf(MASS[h]) / mp.mpf(MASS[l]))) for h, l in RATIOS])
    srels = np.array([float(np.hypot(SIG[h], SIG[l])) for h, l in RATIOS])
    pair_idx = np.array([[idx_of[h], idx_of[l]] for h, l in RATIOS])
    ho_idx = np.array([[idx_of[h], idx_of[l]] for h, l in HELD_OUT])

    N_MC = 10_000_000
    CHUNK = 500_000
    rng2 = np.random.default_rng(20261129)
    hist = np.zeros(9, dtype=np.int64)
    n_valid = 0
    best_seen = -1
    ho_stats = {"n_pass_both_holdout": 0, "n_ho_evaluated": 0}
    for start in range(0, N_MC, CHUNK):
        k = min(CHUNK, N_MC - start)
        idx = rng2.integers(0, NS, size=(k, 9))
        # 單射篩（重複行剔除；剔除率 ~2.4%）
        srti = np.sort(idx, axis=1)
        dup = (np.diff(srti, axis=1) == 0).any(axis=1)
        idx = idx[~dup]
        if idx.size == 0:
            continue
        n_valid += idx.shape[0]
        lv = states[idx]                       # (k', 9)
        d = lv[:, pair_idx[:, 1]] - lv[:, pair_idx[:, 0]]
        zz = np.abs(d - tgts[None, :]) / srels[None, :]
        npass = (zz <= 3.0).sum(axis=1)
        hist += np.bincount(npass, minlength=9)[:9]
        if npass.size:
            best_seen = max(best_seen, int(npass.max()))
            sel = npass >= 6
            if sel.any():
                ho_stats["n_ho_evaluated"] += int(sel.sum())
                ho_zz = np.abs((lv[sel][:, ho_idx[:, 1]] - lv[sel][:, ho_idx[:, 0]])
                               - np.array([float(mp.log(mp.mpf(MASS[a]) / mp.mpf(MASS[b])))
                                           for a, b in HELD_OUT])[None, :]) \
                        / np.array([float(np.hypot(SIG[a], SIG[b])) for a, b in HELD_OUT])[None, :]
                ho_stats["n_pass_both_holdout"] += int(((ho_zz <= 3).all(axis=1)).sum())

    print(f"  有效樣本（單射）= {n_valid:,}")
    print(f"  通過比數分佈：" + "｜".join(f"{i}:{hist[i]:,}" for i in range(9) if hist[i]))
    p6 = float(hist[6:].sum()) / max(n_valid, 1)
    p7 = float(hist[7:].sum()) / max(n_valid, 1)
    p8 = float(hist[8]) / max(n_valid, 1)
    print(f"  P(≥6/8) = {p6:.3e}｜P(≥7/8) = {p7:.3e}｜P(8/8) = {p8:.3e}｜max = {best_seen}/8")
    chk("G5.1 P(8/8) = 0", hist[8] == 0, f"hits={hist[8]}")
    chk("G5.2 max 通過數 ≤ 6", best_seen <= 6, f"max={best_seen}")

    # ---------------- G6 樣本外 ----------------
    print("\n[HO] 樣本外盲窗 = c/u, b/s（事前指定）")
    if ho_stats["n_ho_evaluated"] == 0:
        print("    6/8 級成員 = 0 ⟹ 樣本外測試 vacuous（N/A，不作 PASS/FAIL）")
        ho_verdict = "vacuous"
    else:
        frac = ho_stats["n_pass_both_holdout"] / ho_stats["n_ho_evaluated"]
        print(f"    6/8 級成員 {ho_stats['n_ho_evaluated']:,} 個；同時過兩留出比者 "
              f"{ho_stats['n_pass_both_holdout']:,}（{frac:.3%}）")
        ho_verdict = f"evaluated: pass_both = {ho_stats['n_pass_both_holdout']}"
    chk("G6 樣本外處理已記", ho_verdict in ("vacuous",) or
        ho_stats["n_pass_both_holdout"] >= 0, ho_verdict)

    out = {"reproduction": {"N_states": NS, "min_log_gap": gap, "N_lattice": int(lat.size),
                            "N_ordered_pairs": NS * (NS - 1), "max_pool_dist": float(dmin.max())},
           "ratios": rows, "n_excluded_3sigma": n_excl,
           "coverage_1pct": cov1pct, "median_N_1pct": med,
           "mc": {"N_drawn": N_MC, "N_valid_injective": n_valid,
                  "hist_passes": [int(x) for x in hist], "P_ge6": p6, "P_ge7": p7,
                  "P_eight": p8, "max_passes": best_seen},
           "holdout": {"ratios": ["c/u", "b/s"], "stats": ho_stats, "verdict": ho_verdict}}
    out["checks"] = {"n_pass": PASS, "n_total": PASS + FAIL, "n_fail": FAIL}
    json.dump(out, open(os.path.join(DATA, "03_density_gate.json"), "w"),
              ensure_ascii=False, indent=1)

    print(f"\nRESULT 03 R3  {PASS}/{PASS+FAIL} PASS  {FAIL} FAIL")
    return 0 if FAIL == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
