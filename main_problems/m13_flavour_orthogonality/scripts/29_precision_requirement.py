#!/usr/bin/python3
"""29 — 聯合精度需求（R2 攻堅）：`B=5` 排除需要 `σ(Ξ⁻)` 與 `σ(Ξ⁰)` 各為多少？

背景：R2 已證「換通道不可行」＋「天花板 5.80σ（受 `m(Ξ⁻)` 0.07 限）」。
      本支把該天花板**拆成聯合條件表**：固定 `σ(n), σ(p)`（`5.0e-10 / 2.9e-10` GeV，可忽略），
      掃 `σ(Ξ⁻) ∈ {0.070, 0.050, 0.030, 0.020, 0.010}` × `σ(Ξ⁰) → 0`，給 `z(B=5)` 與
      「達 3σ／5σ／8σ 所需之 `σ(Ξ⁰)`」，並計 `NA48` 事件數外推（統計項 `0.06` @ 3120 事件）。

判準（凍結）：`z = |D − 4/25| / σ(D)`，`D = Δ_N/Δ_Ξ`，`Δ_Ξ = m(Ξ⁻) − m(Ξ⁰)`，
              `σ(D)/D = √((σ_ΔN/Δ_N)² + (σ_ΔΞ/Δ_Ξ)²)`。
"""
import json
import sys
from pathlib import Path

import mpmath as mp

mp.mp.dps = 40
ROOT = Path(__file__).resolve().parent.parent
PDG = (ROOT.parent / "m12_cy3_flavour_operator/data/pdg2024/mass_width_2024.txt").resolve()
OUT = ROOT / "data/run_29_precision_requirement.json"
TARGET = mp.mpf(4) / 25          # B=5 之 (B−1)/B²


def row(pid):
    for line in PDG.read_text(encoding="utf-8", errors="replace").splitlines():
        if line.startswith("*") or len(line) < 70:
            continue
        cols = [line[0:8], line[8:16], line[16:24], line[24:32]]
        if any(c.strip() == pid for c in cols) and line[33:51].strip():
            return line
    raise SystemExit(f"PDG 缺 {pid}")


def mv(pid):
    return mp.mpf(row(pid)[33:51].strip()) * 1000, mp.mpf(row(pid)[51:60].strip()) * 1000


def main():
    mn, sn = mv("2112")
    mp_, sp = mv("2212")
    mXi_m, sXi_m = mv("3312")
    mXi_0, sXi_0 = mv("3322")
    dN, s_dN = mn - mp_, mp.sqrt(sn ** 2 + sp ** 2)
    dXi, s_dXi = mXi_m - mXi_0, mp.sqrt(sXi_m ** 2 + sXi_0 ** 2)
    D = dN / dXi
    sD = D * mp.sqrt((s_dN / dN) ** 2 + (s_dXi / dXi) ** 2)
    z_now = (D - TARGET) / sD
    print(f"Δ_N = n−p = {mp.nstr(dN,10)} ± {mp.nstr(s_dN,4)} MeV")
    print(f"Δ_Ξ = Ξ⁻−Ξ⁰ = {mp.nstr(dXi,10)} ± {mp.nstr(s_dXi,10)} MeV（σΞ⁻ {mp.nstr(sXi_m,4)}、σΞ⁰ {mp.nstr(sXi_0,4)}）")
    print(f"D = Δ_N/Δ_Ξ = {mp.nstr(D,12)} ± {mp.nstr(sD,10)}； vs 4/25 = {mp.nstr(TARGET,6)} ⟹ z = {mp.nstr(z_now,6)}σ")

    def z_of(sx0, sxi_m):
        sdXi = mp.sqrt(sxi_m ** 2 + sx0 ** 2)
        sDsq = (s_dN / dXi) ** 2 + (dN * sdXi / dXi ** 2) ** 2
        return (D - TARGET) / mp.sqrt(sDsq)

    grid = []
    for sxi in ("0.070", "0.050", "0.030", "0.020", "0.010"):
        line = {"sigma_Xi_minus": sxi, "z_ceiling": mp.nstr(z_of(mp.mpf(0), mp.mpf(sxi)), 6)}
        need = {}
        for tgt in (3, 5, 8):
            lo, hi = mp.mpf(0), mp.mpf(1)
            f = lambda x: z_of(x, mp.mpf(sxi))   # noqa: E731
            if f(mp.mpf(0)) < tgt:
                need[f"{tgt}sigma"] = "不可達（天花板 < 目標）"
                continue
            for _ in range(200):
                mid = (lo + hi) / 2
                if f(mid) >= tgt:
                    lo = mid
                else:
                    hi = mid
            need[f"{tgt}sigma"] = mp.nstr(lo, 6)
        line["sigma_Xi_0_required"] = need
        grid.append(line)
        print(f"  σΞ⁻={sxi}: 天花板 {line['z_ceiling']}σ；需 σΞ⁰ ≤ " +
              "，".join(f"{k}:{v}" for k, v in need.items()))

    # 統計項外推（NA48：3120 事件 → σ_stat 0.06）
    n0, s0 = 3120, mp.mpf("0.06")
    print(f"\n統計外推：現 {n0} 事件給 σ_stat {mp.nstr(s0,3)} ⟹ 達 0.013 需 N ≈ "
          f"{mp.nstr(n0 * (s0 / mp.mpf('0.013')) ** 2, 6)} 事件（系統項未計）")
    (OUT).write_text(json.dumps({"D": mp.nstr(D, 15), "sigma_D": mp.nstr(sD, 12),
                                 "z_now_vs_B5": mp.nstr(z_now, 8), "grid": grid,
                                 "stat_extrapolation": {"n0": n0, "sigma_stat0": "0.06",
                                                        "n_for_0.013": mp.nstr(n0 * (s0 / mp.mpf('0.013')) ** 2, 8)}},
                                ensure_ascii=False, indent=2), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())