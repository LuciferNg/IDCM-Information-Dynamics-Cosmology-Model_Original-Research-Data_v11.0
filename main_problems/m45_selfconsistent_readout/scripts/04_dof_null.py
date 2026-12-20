#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
M45 scripts/04 — 自由度帳 ＋ null（N1–N4）＋ 排序紅利會計

判準：docs/01_prereg.md §6（null）、§7（bit 成本）

三件事：
 A  一根連續參數可否撐起 8 個獨立比值？（1-參數族最佳擬合之 maxdev）
    ＋ 頻譜 ln-gap 之不規則度（週期結構之否證）
 B  null：隨機 9 點（log-uniform／linear）落 1% 之機率；
    隨機 (A,Λ) 掃描之命中期望 E
 C  會計：排序紅利 log₂9! = 18.4691 bit vs 需求 D = 8.9773 bit
    ⟹ 隱式形態之唯一真優勢，及其被 T1/T2 阻斷之方式

執行：/usr/bin/python3 scripts/04_dof_null.py
輸出：data/04_dof_null.json｜logs/04.txt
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
XF = np.array(sorted(v / M0f for v in MASS.values()))     # 升序 9 點
LO, HI = XF[0], XF[-1]
NMC = 10_000_000
SEED = 20261210

checks = []


def chk(cid, cond, detail):
    checks.append({"id": cid, "pass": bool(cond), "detail": detail})
    print(f"  [{'PASS' if cond else 'FAIL'}] {cid}: {detail}")


def maxdev_sorted(pts):
    """pts: (..., 9) 升序 ⟹ 排序指派之 maxdev"""
    return np.max(np.abs(pts / XF - 1.0), axis=-1)


def main():
    os.makedirs(DATA, exist_ok=True)
    os.makedirs(LOGS, exist_ok=True)
    rng = np.random.default_rng(SEED)
    print("=" * 100)
    print("M45 scripts/04 — 自由度帳＋null＋排序紅利會計")
    print("=" * 100)

    # ---------- A：ln-gap 不規則度 ----------
    print("\n[A1] 頻譜 ln-gap 之不規則度（週期結構之否證）")
    gaps = np.diff(np.log(XF))
    mean_gap = float(np.log(HI / LO) / 9)
    tv = float(np.sum(np.abs(gaps - mean_gap)))
    print("   ln-gaps = " + "｜".join(f"{g:.4f}" for g in gaps))
    print(f"   mean gap = {mean_gap:.4f}｜Σ|g−mean| = {tv:.4f}｜TV/ln-span = {tv/np.log(HI/LO):.4f}")
    chk("A1a 頻譜非週期（TV/ln-span > 0.5）", tv / np.log(HI / LO) > 0.5,
        f"{tv/np.log(HI/LO):.4f}（若為 ⋯λ⋯ 型週期結構此值應 → 0）")

    print("\n[A2] 一參數模型之最佳擬合（8 個比值 vs 1 個自由度）")
    # 錨定 t：x_k = x_t·ρ^{k-8}（單一 ρ）
    grid = np.geomspace(0.3, 60.0, 400000)
    best = (None, None)
    for rho in grid:
        ks = np.arange(9)
        pts = HI * rho ** (ks - 8)
        d = float(maxdev_sorted(np.sort(pts)))
        if best[1] is None or d < best[1]:
            best = (float(rho), d)
    print(f"   幾何族（錨 t）：最佳 ρ = {best[0]:.6f}｜maxdev = {best[1]:.6g}")
    # 錨定 e：x_k = x_e·ρ^k
    best2 = (None, None)
    for rho in grid:
        ks = np.arange(9)
        pts = LO * rho ** ks
        if pts[-1] > 1e6 * HI:
            continue
        d = float(maxdev_sorted(np.sort(pts)))
        if best2[1] is None or d < best2[1]:
            best2 = (float(rho), d)
    print(f"   幾何族（錨 e）：最佳 ρ = {best2[0]:.6f}｜maxdev = {best2[1]:.6g}")
    # 兩參數：等距（a + k·d）
    best3 = (None, 0.0, None)
    for d in np.geomspace(1e-4, 1e4, 20000):
        for a0 in (0.0, LO, LO / 2):
            pts = a0 + d * np.arange(9)
            dd = float(maxdev_sorted(np.sort(pts)))
            if best3[2] is None or dd < best3[2]:
                best3 = (float(a0), float(d), dd)
    print(f"   等距族（2 參數 a,d）：最佳 a = {best3[0]:.6g} d = {best3[1]:.6g}｜maxdev = {best3[2]:.6g}")
    chk("A2a 單參數幾何族（錨 t）最佳 maxdev ≥ 50%（即 ≥50×容差）", best[1] >= 0.5,
        f"{best[1]:.6g}（ρ 上界 {grid[-1]:.1f} 已掃滿）")
    chk("A2b 單參數幾何族（錨 e）最佳 maxdev ≥ 50%", best2[1] >= 0.5, f"{best2[1]:.6g}")
    chk("A2c 兩參數等距族最佳 maxdev ≫ 1%（≥0.5）", best3[2] >= 0.5, f"{best3[2]:.6g}")

    print("\n[A3] 自由度需求（達 1% 需幾個獨立參數）")
    # 每個未命中之比值各需 1 個參數 ⟹ ≥ 命中缺口
    need = 8
    tol_bits = float(np.log2(float(np.mean(gaps) / 0.01)))   # 每參數所需精度（相鄰比值範圍 ~ gap）
    print(f"   8 個比值 ⟹ 至少 8 個獨立參數；每參數精度 1% ⟹ 每參數 ≥ log₂(gap/0.01) ≈ {tol_bits:.3f} bit")
    print(f"   總成本 ≥ 8 × {tol_bits:.3f} = {8*tol_bits:.3f} bit（M40 預算 8.9773）")
    chk("A3a 自由度成本 ≫ 8.9773 bit", 8 * tol_bits > 8.9773, f"{8*tol_bits:.3f} bit")

    # ---------- B：null ----------
    print("\n[B1] N1：W 內 9 點 log-uniform（10⁷ 抽，分塊）")
    hits1 = 0
    for _ in range(10):
        u = rng.uniform(0, 1, size=(1_000_000, 9))
        pts = np.sort(LO * (HI / LO) ** u, axis=1)
        hits1 += int(np.sum(maxdev_sorted(pts) <= 0.01))
    print(f"   命中（9/9 dev ≤ 1%）= {hits1}/1e7")
    chk("B1a N1 命中率 ≈ 0（< 1e−6）", hits1 / NMC < 1e-6, f"{hits1/NMC:.3e}")

    print("\n[B2] N2：W 內 9 點 linear-uniform（10⁷ 抽，分塊）")
    hits2 = 0
    for _ in range(10):
        u = rng.uniform(0, 1, size=(1_000_000, 9))
        pts = np.sort(LO + (HI - LO) * u, axis=1)
        hits2 += int(np.sum(maxdev_sorted(pts) <= 0.01))
    print(f"   命中 = {hits2}/1e7")
    chk("B2a N2 命中率 ≈ 0", hits2 / NMC < 1e-6, f"{hits2/NMC:.3e}")

    print("\n[B3] N3：最佳 N=9 候選之根集 ×∏(1±10%) 擾動（10⁷ 抽）")
    with open(os.path.join(DATA, "02_candidate_scan.json"), encoding="utf-8") as f:
        scan = json.load(f)
    best_roots = np.array(scan["nine"][0]["roots"])          # 最佳 N=9 族之實測根
    assert best_roots.size == 9, best_roots.size
    hits3 = 0
    for _ in range(10):
        pert = np.sort(best_roots * (1 + rng.uniform(-0.1, 0.1, size=(1_000_000, 9))), axis=1)
        hits3 += int(np.sum(maxdev_sorted(pert) <= 0.01))
    print(f"   命中 = {hits3}/1e7（±10% 擾動下，9/9 ≤ 1% 須九點全部同向近零位移）")
    chk("B3a N3 命中率 ≈ 0", hits3 / NMC < 1e-6, f"{hits3/NMC:.3e}")

    print("\n[B4] N4：隨機 (A, Λ) 掃描之命中期望（2000 抽，粗網格）")
    A_pool = np.array([4.0, 90.0, 176.0, 196.2411661105978, 322.75, 645.25,
                       784.9646644423912, 1290.0, 2581.0, 38510.59527644724])
    Lam_pool = np.array([1, 2, 4, 8, 11, 22, 44, 88, 90, 176, 352, 4840, 7744], dtype=float)
    rng4 = np.random.default_rng(SEED + 4)
    hits4 = 0
    n4 = 2000
    for _ in range(n4):
        A = float(rng4.choice(A_pool))
        lam = float(rng4.choice(Lam_pool)) * float(np.exp(rng4.uniform(-1.5, 1.5)))
        xs = np.unique(np.concatenate([np.geomspace(LO, min(HI, max(1e2, 40 * lam)), 60000),
                                       np.arange(min(HI, max(1e2, 40 * lam)), HI,
                                                 max(lam / 16.0, HI / 60000))]))
        v = xs - A * np.sin(np.pi * xs / lam) ** 2
        s = np.sign(v)
        s[s == 0] = 1.0
        idx = np.where(s[:-1] * s[1:] < 0)[0]
        roots = xs[idx] if idx.size else np.array([])
        if roots.size == 0:
            continue
        pts = np.sort(roots)
        # 取最近 9 根到質量（若 N≥9）作寬鬆上界；N<9 直接不命中
        if pts.size >= 9:
            j = np.array([int(np.argmin(np.abs(pts - t))) for t in XF])
            sel = np.sort(pts[j])
            if float(np.max(np.abs(sel / XF - 1))) <= 0.01:
                hits4 += 1
    print(f"   隨機 (A,Λ) 之命中率 = {hits4}/{n4}")
    E = hits4 / n4 * 5400
    print(f"   外推至 5400 個 (A,Λ) 格點之期望命中 E = {E:.3f}")
    chk("B4a E ≪ 1（1% 命中在族空間中非必然）", E < 1.0, f"E = {E:.3f}（若 E ≫ 1 ⟹ 命中屬彩票）")

    # ---------- C：會計 ----------
    print("\n[C] 排序紅利 vs 需求")
    mp.mp.dps = 40
    perm_bits = float(mp.log(mp.factorial(9), 2))
    D = 8.9773
    print(f"   排序紅利 = log₂9! = {perm_bits:.4f} bit｜M40 需求 D = {D} bit")
    print(f"   若隱式形態可零參數命中 ⟹ 淨賺 {D:.4f} bit（第一次質量層盈餘）")
    chk("C1 排序紅利 > 需求（若有零參數解，確有盈餘）", perm_bits > D,
        f"{perm_bits:.4f} > {D}")
    print(f"   但 T1（振幅天花板 2581 < x_t）與 T2（N=9 vs N≥1.7e7）同時阻斷 ⟹ 紅利不可兌現")
    # N=9 之 Λ 測度（由 scripts/03 之 Q1 數據：F1_A4 8/900、F2_A4 12/900）
    meas = (8 + 12) / (2 * 900.0)
    tune_bits = float(np.log2(1 / meas)) if meas > 0 else float("inf")
    print(f"   調 Λ 至 N=9 之測度 ≈ {meas:.4f} ⟹ 成本 ≈ log₂(1/測度) = {tune_bits:.3f} bit（未計精度）")
    chk("C2 僅「選中 N=9」已需額外 bit", tune_bits > 0, f"{tune_bits:.3f} bit")

    print("\n" + "=" * 100)
    npass = sum(1 for c in checks if c["pass"])
    print(f"PASS {npass}/{len(checks)}｜FAIL {len(checks)-npass}")
    print("=" * 100)

    res = {"checks": checks, "n_pass": npass, "n_total": len(checks),
           "gaps": [float(g) for g in gaps], "mean_gap": mean_gap, "tv": tv,
           "fit_geo_t": {"rho": best[0], "maxdev": best[1]},
           "fit_geo_e": {"rho": best2[0], "maxdev": best2[1]},
           "fit_arith": {"a": best3[0], "d": best3[1], "maxdev": best3[2]},
           "dof_cost_bits": 8 * tol_bits, "tol_bits_per_param": tol_bits,
           "null": {"N1": hits1, "N2": hits2, "N3": hits3, "N4": hits4, "n4": n4,
                    "E_grid": E, "NMC": NMC, "seed": SEED},
           "accounting": {"perm_bits": perm_bits, "D": D, "tune_measure": meas,
                          "tune_bits": tune_bits}}
    with open(os.path.join(DATA, "04_dof_null.json"), "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)
    with open(os.path.join(LOGS, "04.txt"), "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)
    return 0 if npass == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())