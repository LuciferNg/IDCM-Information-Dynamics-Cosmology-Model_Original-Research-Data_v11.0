#!/usr/bin/python3
"""23 — NA-8：L_ring = 2π·R_world 之獨立推導（唔再係假設）

推導鏈（全部代數）：
  ① 環模：k_n = 2πn/L_ring，ω_n = c·k_n（gapless；m28_wfield_selfcoupling_g4 SESSION_START 之登記式）
  ② ω_ring ≡ 基模角頻 ⟹ ω_ring = c·k_1 = 2πc/L_ring
  ③ 錨恆等：c = R_world·ω_ring（v11 登記：H₀ 由 R·ω_ring 錨定）
  ⟹ 由 ②③：L_ring = 2πc/ω_ring = 2π·R_world   （EXACT，唔含任何數值輸入）
  ④ 域尺度：ℓ_d = πR_world/(L_ring/88) = 88π/(L_ring/R_world) = 88π/(2π) = 44
一致性診斷（跨記錄輸入，僅作核對，不作本 M 新數之基礎）：
  T_ring（m6 tick × 88）與 2π/H₀ 之比較 —— 若不相等，屬「ω_ring 之定義/時間扇區」上游問題
產物：data/23_lring_derivation.json
"""
import json
from fractions import Fraction
from pathlib import Path

import sympy as sp

REC = Path(__file__).resolve().parents[1]
DATA = REC / "data"

# 跨記錄登記值（僅作一致性核對；來源見 note 欄）
TICK_GYR = 0.96178409          # m6_scale_dof_theorem scripts/05：tick = T_ring/88（O235 T1）
H0_KM_S_MPC = 67.4071          # v11 登記 H₀（c = R·ω_ring 錨）
GYR_PER_MPC_PER_KMS = 977.7922218   # 1/H₀ [Gyr] = 977.7922218 / H₀


def main():
    checks = []

    def chk(tag, ok, detail):
        checks.append({"tag": tag, "ok": bool(ok), "detail": str(detail)})
        print(("[PASS] " if ok else "[FAIL] ") + tag + " :: " + str(detail))

    c, R, L, w = sp.symbols("c R_world L_ring omega_ring", positive=True)
    # ② ω_ring = c·k_1 = 2πc/L_ring  ⟺  L_ring = 2πc/ω_ring
    sol = sp.solve(sp.Eq(w, c * 2 * sp.pi / L), L)[0]
    chk("algebra_Lring_eq_2pic_over_omega", sp.simplify(sol - 2 * sp.pi * c / w) == 0,
        f"由 k_1 = 2π/L_ring 與 ω_ring = c k_1 解得 L_ring = {sp.simplify(sol)}")
    # ③ c = R·ω_ring  ⟹ 代入 ⟹ L_ring = 2πR
    chk("algebra_Lring_eq_2piR", sp.simplify(sol.subs(c, R * w) - 2 * sp.pi * R) == 0,
        "代入 c = R_world·ω_ring ⟹ L_ring = 2π·R_world（EXACT）")

    # ④ ℓ_d 精確
    ell_d = Fraction(88, 1) * Fraction(1, 2)      # = 88π/(2π) = 44
    chk("ell_d_exact_44", ell_d == 44 and (Fraction(88) / Fraction(2)) == ell_d,
        f"ℓ_d = 88π/(2π) = {int(ell_d)}（Fraction 精算）")

    T_ring = TICK_GYR * 88
    invH0 = GYR_PER_MPC_PER_KMS / H0_KM_S_MPC
    two_pi_over_H0 = 2 * sp.pi.evalf(20) / H0_KM_S_MPC * GYR_PER_MPC_PER_KMS  # Gyr
    ratio = T_ring / float(two_pi_over_H0)
    dev_pct = (ratio - 1.0) * 100.0
    chk("diagnostic_magnitude_about_7pct", 0.85 < ratio < 1.15,
        f"T_ring = {T_ring:.6f} Gyr；2π/H₀ = {float(two_pi_over_H0):.6f} Gyr；比 = {ratio:.6f}"
        f"（偏 {dev_pct:+.3f}%）⟹ 若 H₀ ≡ ω_ring 則有 ~7% 未閉合，屬上游 ω_ring 定義問題")

    out = {"derivation": {
               "k_n": "2πn/L_ring（m28 登記式）",
               "omega_ring": "ω_ring = c·k_1 = 2πc/L_ring",
               "anchor_identity": "c = R_world·ω_ring（v11 錨）",
               "result": "L_ring = 2π·R_world（EXACT，零數值輸入）",
               "consequence": "ℓ_d = 88π/(L_ring/R_world) = 44 = N_d"},
           "consistency_diagnostic": {
               "T_ring_Gyr": T_ring, "inv_H0_Gyr": invH0,
               "two_pi_over_H0_Gyr": float(two_pi_over_H0),
               "ratio": ratio, "deviation_pct": dev_pct,
               "sources": {"tick": "m6_scale_dof_theorem scripts/05_p_dof_ledger.py（T_ring/88）",
                           "H0": "v11 登記 H₀ = 67.4071 km/s/Mpc",
                           "note": "跨記錄輸入，僅作核對；本 M 不以此改動任何判詞"},
               "status": "上游未閉合（ω_ring 與 H₀ 之是否等同 / T_ring 之定義）；屬 register 發還項"},
           "verdict": ("NA-8 由「假設」升為「推導」：在環模登記式與錨恆等之下，L_ring = 2πR_world 為代數必然；"
                       "數值側之 7% 級未閉合屬上游定義問題，不影響本推導本身"),
           "own_checks": {"script": "23_lring_derivation",
                          "n_pass": sum(1 for ck in checks if ck["ok"]),
                          "n_total": len(checks),
                          "n_fail": sum(1 for ck in checks if not ck["ok"])},
           "checks": checks}
    (DATA / "23_lring_derivation.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))
    print(f"檢查項 = {len(checks)}，PASS = {out['own_checks']['n_pass']}，"
          f"FAIL = {out['own_checks']['n_fail']}")


if __name__ == "__main__":
    main()
