#!/usr/bin/python3
"""
M20 — scripts/10_display_table.py
=================================
**數值顯示表**（供文檔追溯：每個小數值必須可在 data 池找到）

輸出 `data/10_display_table.json`，三節：
  derived  本 M 之精確值（Fraction → dec4/dec6/dec10 三種渲染，同一值）
  external 引用他記錄之值（逐條標 source；**引用登記，非本 M 計算**）
  legacy   本 M 已作廢之值（命名保留，防日後誤引）

★ 只作渲染，不作新計算：所有 derived 值由 Fraction 直接得出。
"""

import sys
import json
from fractions import Fraction as F

OUT = {"derived": {}, "external": {}, "legacy": {}}

def put(name, frac, note=""):
    fr = F(frac) if not isinstance(frac, F) else frac
    v = float(fr)
    OUT["derived"][name] = {
        "fraction": f"{fr.numerator}/{fr.denominator}" if fr.denominator != 1 else str(fr.numerator),
        "dec12": f"{v:.12f}",
        "dec10": f"{v:.10f}",
        "dec6": f"{v:.6f}",
        "dec4": f"{v:.4f}",
        "note": note,
    }

# ---------- derived（本 M 精確值）
put("rho_d_baseline", F(42, 41), "Dirichlet K⁻¹ 基線")
put("rho_u_baseline", F(-2, 41), "同上")
put("rho_d_F1", F(85, 41), "F1 = +L_(2,4)")
put("rho_u_F1", F(-2, 41), "F1")
put("rho_d_F4", F(14, 41), "F4 = +M_(2,4)（平衡，阻挫 0）")
put("rho_u_F4", F(-28, 41), "F4")
put("rho_d_M14", F(21, 41), "M+1(1,4)（ρ_u 命中支線）")
put("rho_u_M14", F(-1, 41), "M+1(1,4)")
put("rho_d_4843", F(48, 119), "(+0,+1,+1)(4,43)（ρ_d 命中支線）")
put("rho_u_4843", F(142, 119), "同上（ρ_u 爆升）")
put("rho_d_16_41", F(16, 41), "M−1(1,4) sum-type")
put("rho_u_16_41", F(-11, 41), "同上")
put("inv_rho_d_F1", F(41, 85), "1/ρ_d(F1)")
put("inv_rho_d_63_41", F(41, 63), "1/ρ_d(F5 三鍵重加)")
put("rho_d_F5", F(63, 41), "F5 = L23+L34+L24")
put("inv_rho_d_F4", F(41, 14), "1/ρ_d(F4)")
put("inv_rho_d_122_41", F(41, 122), "1/ρ_d(F3)")
put("rho_d_F3", F(122, 41), "F3 = −M_(2,4)")
put("gap_width", F(138, 329) - F(48, 119), "ρ_d 禁帶寬 = 138/329 − 48/119")
put("gap_lower", F(48, 119), "禁帶下緣")
put("gap_upper", F(138, 329), "禁帶上緣")
put("half_cell", F(1, 82), "半格 = (1/41)/2")
put("cell", F(1, 41), "格距 1/41")
put("ratio_41_85", F(41, 85), "1/ρ_d(F1) 另一寫法")
put("rho_d_target", F(403503649635, 10**12), "目標 ρ_d（M13 §1.1 權威）")
put("rho_u_target", F(-25888367883, 10**12), "目標 ρ_u（M13 §1.1 權威）")
put("sigma_rho_d_r27", F(4478518, 10**8), "σ_ρd（M12 R27 協方差版）")
put("sigma_rho_u_r27", F(3358390, 10**8), "σ_ρu（M12 R27）")
put("sigma_rho_d_legacy", F(351, 10000), "σ_ρd（R25 獨立傳播，已作廢）")
put("sigma_rho_u_legacy", F(3292, 100000), "σ_ρu（R25，已作廢）")
put("gate_sigma_over_cell_r27", F(18362, 10000), "σ_ρd ÷ 格距（R27）= 1.8362")
put("gate_sigma_over_cell_legacy", F(14391, 10000), "σ_ρd ÷ 格距（R25）= 1.4391")
put("gate_sigma_over_halfcell_r27", F(36724, 10000), "σ_ρd ÷ 半格（R27）= 3.6724")
put("sigma_perp", F(3823, 10**6), "σ_⊥ = σ_d·√(1−ρ²) ≈ 0.003823")
put("slope_data", F(-7472, 10000), "資料線斜率 ≈ −0.7472")
put("slope_lock", F(-111883, 10000), "類內鎖鏈斜率 ≈ −11.1883")
put("corr_reduced_var", F(85362, 10**6), "√(1−ρ²) ≈ 0.085362")
put("z_d_F1_r27", F(37282, 1000), "z_d(F1) R27 ≈ 37.282")
put("chi_maha_min_c1", F(17058, 1000), "類1 最小 χ_Maha ≈ 17.06")
put("chi_maha_min_c2", F(13847, 1000), "類2 最小 χ_Maha ≈ 13.85")
put("chi_naive_min", F(3097, 1000), "獨立相加最小 χ（舊 σ）= 3.097")
put("chi_naive_min_r27", F(2427, 1000), "獨立相加最小 χ（R27）= 2.427")
put("gamma_max", F(399512810052, 10**11), "γ_44 = 3.99512810052")
put("sum_gamma", F(88), "Σγ（/90 約定）")

# ---------- external（引用他記錄；非本 M 計算）
OUT["external"] = {
    "corr_delta_d_delta_s": {"value": "-0.942292", "source": "M12 docs/42 §三"},
    "corr_delta_u_delta_s": {"value": "0.942292", "source": "M12 docs/42 §三"},
    "corr_rho_u_rho_d": {"value": "-0.99635", "source": "M13 docs/20 §1.1（自報）"},
    "z_rho_d_vs_3_8": {"value": "-0.6365", "source": "M13 docs/20 §1.1"},
    "z_rho_u_vs_0": {"value": "0.7709", "source": "M13 docs/20 §1.1"},
    "p3_m_Xi0": {"value": "0.054461", "source": "M12 docs/42 §四（P3）"},
    "p3_m_Xi_minus": {"value": "0.019061", "source": "M12 docs/42 §四（P3）"},
    "p3_sigma_rho_u_5sigma": {"value": "0.0051777", "source": "M12 docs/42 §四（P3）"},
    "m23_catalog_floor_chi": {"value": "2.1688", "source": "M23 data/08_audit_verify.json（R25 口徑；已被 docs/13 取代）"},
    "m23_sc1_floor_maha2": {"value": "8.84463", "source": "M23 docs/13 §四（R27, @(1,25)）"},
    "m23_t1_23_z_r27": {"value": "13.864", "source": "M23 docs/13 §四"},
    "m23_t1_24_maha2": {"value": "10.9265", "source": "M23 docs/13 §四"},
    "m23_t1x_maha2": {"value": "119.389", "source": "M23 docs/13 §四"},
    "m23_t1p_maha2": {"value": "74997", "source": "M23 docs/13 §四"},
    "m23_t3a_maha2": {"value": "140.692", "source": "M23 docs/13 §四"},
    "m23_t3b_maha2": {"value": "136.02", "source": "M23 docs/13 §四"},
    "m23_t2_best_rd": {"value": "42/107", "source": "M23 docs/13 §四（T2 近命中最佳點）"},
    "m23_t2_best_ru": {"value": "-2/107", "source": "同上"},
    "m23_t2_density_pct": {"value": "0.000223484", "source": "M23 docs/13 §四（Maha²<1 密度 %）"},
    "m23_l5_R0_pct": {"value": "86.6808", "source": "M23 handoff 2026-12-03（946 對之 R=0 佔比；本 M 類域為 87.58%）"},
    "m12_R44_recompute": {"value": "-1.21888107072", "source": "M12 handoff 2026-12-04（其獨立重算 2ρ_d+ρ_u−2；與本 M 12 位差 2.11e−9）"},
    "m13_2rhod_rhou": {"value": "0.781118931387", "source": "M13 handoff 2026-12-04（2ρ_d+ρ_u；≠2 ⟹ 不在 L5 不變類）"},
    "m23_catalog_sel_bits": {"value": "20.371", "source": "M23 final_result（自報）"},
    "m23_best_chi_free": {"value": "0.0123", "source": "M23 final_result（自報）"},
    "m20_rebuild_minchi": {"value": "3.09696", "source": "M23 獨立重建本 M 之值"},
    "m23_shape_ratio": {"value": "0.39390", "source": "M23 docs/03 §三（C2b）"},
    "m12_r11_old_rho_u": {"value": "-0.056448002", "source": "M12 R11（歷史值，已作廢）"},
}

# ---------- legacy（本 M 作廢值；命名保留）
OUT["legacy"] = {
    "rho_u_target_bug": {"value": "-0.2589", "note": "scripts/09 首版分母寫錯（10**11），已修"},
    "sigma_rho_d_r25": {"value": "0.03510", "note": "R25 獨立傳播，已被 R27 取代"},
    "scripts06_fake_hits": {"value": "0.707", "note": "scripts/06 假命中 χ（Woodbury 錯），已作廢"},
}

with open("data/10_display_table.json", "w", encoding="utf-8") as fh:
    json.dump(OUT, fh, ensure_ascii=False, indent=1)

print("=" * 80)
print("M20 / scripts/10 — 數值顯示表")
print("=" * 80)
print(f"  derived = {len(OUT['derived'])} ｜ external = {len(OUT['external'])} ｜ legacy = {len(OUT['legacy'])}")
for k, v in OUT["derived"].items():
    print(f"  {k:<26} {v['fraction']:>12}  {v['dec10']}  {v['dec4']}")
print("  （已寫 data/10_display_table.json）")
sys.exit(0)
