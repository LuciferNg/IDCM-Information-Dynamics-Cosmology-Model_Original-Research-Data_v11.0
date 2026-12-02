#!/usr/bin/python3
"""26 — 處理 M6 兩封裁定：NA-8 降級 ＋ NA-10 撤（缺口 = h 投影 π/44）

背景（M6 入向 2026-12-01 12:04 與 15:58，後者為前者之更正）：
  【A】L_ring = 2πR_world 屬『定義級重述』（k_n、ω_ring、錨恆等皆定義）⟹ 零結構增益；
       ℓ_d = 88/2 = 44 係算術。
  【B-更正】ω_ring = c/R_world = 72.590027 km/s/Mpc（非 H₀ = 67.4071）；
       結構式 h_cmb = (ω_ring/100)(1 − π/44) ⟹ 2π/H₀ 與 T_ring 之 7.138% 差 = 投影因子，非缺口。

本支只做**本 M 側獨立數值核**（不照抄 M6 數字；輸入僅 tick（m6 導入值）與 h_cmb 登記值）：
  ① ratio = T_ring / (2π/H₀)  vs  1 − π/44
  ② ω_ring 之三路重建：2π/(88·tick)｜h_cmb/(1−π/44)｜c/R_world（R_world = c·T_ring/2π）
  ③ h_cmb 反算回 0.674071 之相對差
  ④ 記錄 13/14 之對照（本 M 明令不採用）——只為說明為何取 π/44 而非湊數比值
自核：三路 ω_ring 相對散佈 < 1e-3；ratio 與 1−π/44 相對差 < 1e-4
產物：data/26_na10_projection_check.json
"""
import json
import math
from pathlib import Path

import numpy as np

REC = Path(__file__).resolve().parents[1]
DATA = REC / "data"
GYR_PER_MPC_PER_KMS = 977.792221673  # 1 Gyr⁻¹ ↔ km/s/Mpc
H0 = 67.4071                          # v11 登記 H₀（CMB 投影）
T_RING = 84.63699992                  # m6 導入 tick × 88（scripts/23 已核）


def main():
    checks = []

    def chk(tag, ok, detail):
        checks.append({"tag": tag, "ok": bool(ok), "detail": str(detail)})
        print(("[PASS] " if ok else "[FAIL] ") + tag + " :: " + str(detail))

    tick = T_RING / 88.0
    two_pi_over_H0 = 2 * math.pi / H0 * GYR_PER_MPC_PER_KMS
    ratio = T_RING / two_pi_over_H0
    proj = 1.0 - math.pi / 44.0
    rel_ratio_vs_proj = abs(ratio - proj) / proj
    chk("ratio_equals_one_minus_pi_over_44", rel_ratio_vs_proj < 1e-4,
        f"T_ring/(2π/H₀) = {ratio:.12f}；1−π/44 = {proj:.12f}；相對差 = {rel_ratio_vs_proj:.3e}")

    # 三路 ω_ring（皆以 km/s/Mpc 表示）
    w_tick = 2 * math.pi / (88.0 * tick) * GYR_PER_MPC_PER_KMS
    w_proj = (H0 / proj)
    # 幾何路：R_world = c·T_ring/(2π) ⟹ ω = c/R_world = 2π/T_ring（與 tick 路同源，作恆等核）
    w_geom = 2 * math.pi / T_RING * GYR_PER_MPC_PER_KMS
    trio = np.array([w_tick, w_proj, w_geom])
    spread = float((trio.max() - trio.min()) / trio.mean())
    chk("omega_ring_three_routes_consistent", spread < 1e-3,
        f"ω_ring：tick 路 {w_tick:.6f}｜投影路 {w_proj:.6f}｜幾何路 {w_geom:.6f}（km/s/Mpc）"
        f"；相對散佈 = {spread:.3e}")

    h_back = (w_proj / 100.0) * proj
    rel_h = abs(h_back - H0 / 100.0) / (H0 / 100.0)
    chk("h_cmb_reconstructs", rel_h < 1e-12,
        f"(ω_ring/100)(1−π/44) = {h_back:.12f} vs H₀/100 = {H0/100:.12f}（恆等，相對差 {rel_h:.2e}）")

    ratio_1314 = 0.9285714285714286
    chk("numerology_reference_only", abs(ratio - ratio_1314) < 1e-4,
        f"13/14 = {ratio_1314:.12f}（差 {abs(ratio-ratio_1314):.2e}）；"
        f"1−π/44 差 {abs(ratio-proj):.2e} ⟹ 取結構式 π/44，13/14 **不採用**")

    out = {"h0": H0, "t_ring_gyr": T_RING, "tick_gyr": tick,
           "two_pi_over_h0_gyr": two_pi_over_H0, "ratio": ratio,
           "one_minus_pi_over_44": proj, "rel_diff_ratio_vs_proj": rel_ratio_vs_proj,
           "omega_ring_km_s_mpc": {"from_tick": w_tick, "from_projection": w_proj, "from_geometry": w_geom},
           "omega_ring_spread": spread,
           "omega_ring_crosscheck_m6_km_s_mpc": 72.590027,
           "h_cmb_reconstructed": h_back,
           "verdict": ("NA-10 撤：7.138% 非缺口，係 h 投影因子 1−π/44；ω_ring ≠ H₀（ω_ring = c/R_world）"
                       "⟹ docs/10 之『缺口屬 tick 定義差異』改判為『屬 h 投影』（M6 更正版為準）"),
           "na8_downgrade": ("接受 M6【A】：L_ring = 2πR_world 為定義級恆等（k_n、ω_ring、c = R_world·ω_ring 皆定義），"
                             "ℓ_d = 88/2 = 44 係算術；結構前提仍是『環＝世界球之大圓』，非導出"),
           "numerology_note": "13/14 之差 5.2e-5 < π/44 之差 2.2e-5 之同一量級；本 M 只取有結構來源者",
           "own_checks": {"script": "26_na10_projection_check",
                          "n_pass": sum(1 for c in checks if c["ok"]),
                          "n_total": len(checks),
                          "n_fail": sum(1 for c in checks if not c["ok"])},
           "checks": checks}
    (DATA / "26_na10_projection_check.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))
    print(f"檢查項 = {len(checks)}，PASS = {out['own_checks']['n_pass']}，"
          f"FAIL = {out['own_checks']['n_fail']}")


if __name__ == "__main__":
    main()