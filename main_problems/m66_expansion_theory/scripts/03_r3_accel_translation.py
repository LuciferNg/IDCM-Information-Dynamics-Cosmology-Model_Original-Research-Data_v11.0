#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
M66 scripts/03 — R3：T3 加速之翻譯層身份（q_eff(z) 自 D_M(z) 反解）

預註冊（跑前凍結；docs/05_r3_prereg.md）：
  D_M(ℓ) = R(1−4^−ℓ)(ℓ+b)，b = 22/Σcos(πn/88)；z = 4^ℓ−1
  翻譯層定義：H_eff ≡ c/D_M'(z)；q_eff ≡ −1 + (1+z) dlnH_eff/dz = −1 − (1+z) D_M''/D_M'
判據 G1–G5：
  G1 q_eff(0) 解析式（並以數值二階差分互核）；報 H_eff(0)（km/s/Mpc）
  G2 q_eff(0) < 0（表觀加速）
  G3 q₀^ΛCDM = 19/120 − 41/60 = −0.525（Fraction）
  G4 |q_eff(0) − q₀^ΛCDM| > 0.1（可分辨）
  G5 兩 H 口徑分開報（H_eff(0)=c/D'(0) vs c/R_world=72.59），禁互換
"""
import json
import sys
from fractions import Fraction
from pathlib import Path

from mpmath import mp, mpf, pi, log, cos, nsum, nstr

mp.dps = 40

ROOT = Path(__file__).resolve().parent.parent
STEM = Path(__file__).stem
OUT = ROOT / "data" / f"{STEM}.json"
LOG = ROOT / "logs" / f"{STEM}.txt"

_lines = []
_results = []


def out(s=""):
    print(s)
    _lines.append(s)


def chk(tag, cond, detail=""):
    ok = bool(cond)
    _results.append((tag, ok, detail))
    out(f"[{'PASS' if ok else 'FAIL'}] {tag} {detail}")
    return ok


LN4 = log(mpf(4))
B = 22 / nsum(lambda n: cos(pi * n / 88), [1, 22])
R_WORLD = mpf("4129.94")           # Mpc（v10 O76 scripts/29:58）
C_LIGHT = mpf("299792.458")        # km/s


def f(ell):
    return (1 - mpf(4) ** (-ell)) * (ell + B)


def fp(ell):
    return LN4 * mpf(4) ** (-ell) * (ell + B) + (1 - mpf(4) ** (-ell))


def fpp(ell):
    return -(LN4 ** 2) * mpf(4) ** (-ell) * (ell + B) + 2 * LN4 * mpf(4) ** (-ell)


def D_M(ell):
    return R_WORLD * f(ell)


def Dp(ell):
    return R_WORLD * fp(ell) / (LN4 * mpf(4) ** ell)


def Dpp(ell):
    return R_WORLD * mpf(4) ** (-2 * ell) * (fpp(ell) - LN4 * fp(ell)) / (LN4 ** 2)


def q_eff(ell):
    # q = −1 − (1+z) D''/D'  ；化簡 = −f''/(ln4·f')
    return -fpp(ell) / (LN4 * fp(ell))


def main():
    out("=== M66 scripts/03 — R3：T3 加速之翻譯層 ===")
    out("")
    out(f"b = {nstr(B, 12)}｜R_world = {nstr(R_WORLD, 9)} Mpc")

    q0_closed = q_eff(mpf(0))
    q0_direct = -1 - (1 + mpf(0)) * Dpp(mpf(0)) / Dp(mpf(0))
    # 數值二階差分互核（h=1e−5；★ 自變量 = z，唔係 ℓ）
    def DM_of_z(z):
        return D_M(log(1 + z) / LN4)
    h = mpf("1e-5")
    Dp_num = (DM_of_z(h) - DM_of_z(-h)) / (2 * h)
    Dpp_num = (DM_of_z(h) - 2 * DM_of_z(0) + DM_of_z(-h)) / (h ** 2)
    q0_num = -1 - Dpp_num / Dp_num
    out(f"q_eff(0) 閉式 = {nstr(q0_closed, 12)}｜直接式 = {nstr(q0_direct, 12)}｜差分 = {nstr(q0_num, 12)}")
    chk("G1", abs(q0_closed - q0_direct) < mpf("1e-30") and abs(q0_closed - q0_num) < mpf("1e-7"),
        f"q_eff(0) = {nstr(q0_closed, 8)}（閉式≡直接式；差分 ±1e−7 內）")

    H0_eff = C_LIGHT / Dp(mpf(0))
    out(f"H_eff(0) = c/D_M'(0) = {nstr(H0_eff, 8)} km/s/Mpc")
    chk("G2", q0_closed < 0, f"q_eff(0) = {nstr(q0_closed, 6)} < 0 ⟹ 表觀加速")

    q_lcdm = Fraction(19, 120) - Fraction(41, 60)
    chk("G3", q_lcdm == Fraction(-21, 40),
        f"q₀^ΛCDM = Ω_m/2 − Ω_Λ = {q_lcdm} = {float(q_lcdm):.6f}")

    diff = abs(q0_closed - mpf(q_lcdm.numerator) / mpf(q_lcdm.denominator))
    chk("G4", diff > mpf("0.1"),
        f"|q_eff(0) − q₀^ΛCDM| = {nstr(diff, 5)} > 0.1 ⟹ 翻譯層可分辨")

    H_cR = C_LIGHT / R_WORLD
    chk("G5", abs(H_cR - mpf("72.59")) < mpf("0.02") and abs(H0_eff - H_cR) > mpf("1"),
        f"c/R_world = {nstr(H_cR, 6)}（≈72.59）vs H_eff(0) = {nstr(H0_eff, 6)} ⟹ 兩口徑，分開報")

    out("")
    out("q_eff(z) 剖面（翻譯層）：")
    prof = []
    for zs in ("0.0", "0.5", "1.0", "2.0", "3.0"):
        z = mpf(zs)
        ell = log(1 + z) / LN4
        q = q_eff(ell)
        prof.append({"z": zs, "ell": nstr(ell, 6), "q_eff": nstr(q, 6)})
        out(f"  z = {zs:<4} ℓ = {nstr(ell, 5):<7} q_eff = {nstr(q, 5)}")

    # 附加診斷（非預註冊判據，只 print／入 data）：
    # q_eff 過零（ℓ_trans）與 ΛCDM 轉折 z = (2Ω_Λ/Ω_m)^{1/3} − 1
    from mpmath import findroot
    ell_t = findroot(lambda e: q_eff(e), mpf("0.35"))
    z_t = mpf(4) ** ell_t - 1
    z_lcdm_t = (2 * mpf(41) / mpf(19)) ** (mpf(1) / 3) - 1
    out("")
    out(f"[診斷] q_eff 過零：ℓ_trans = {nstr(ell_t, 8)} ⟹ z_trans(IDCM 翻譯層) = {nstr(z_t, 6)}")
    out(f"[診斷] ΛCDM 轉折 z = (2Ω_Λ/Ω_m)^(1/3) − 1 = {nstr(z_lcdm_t, 6)}（Ω 取 19/60、41/60）")

    n_pass = sum(1 for _, ok, _ in _results if ok)
    n_tot = len(_results)
    out("")
    out(f"RESULT {n_pass}/{n_tot} PASS")
    out("")
    out("[判詞] T3 🟡：加速 = 翻譯層重建量（非 IDCM 動力學變量）；由零參數 D_M(z) 反解")
    out(f"       q_eff(0) = {nstr(q0_closed,4)}（ΛCDM q₀ = −0.525，差 {nstr(diff,3)}）⟹ 表觀加速存在且與 ΛCDM 可分辨；")
    out("       IDCM 內無 Λ 實體（41/60 只份額）⟹ 「加速」係 4:1 階梯形狀之後果。")

    data = {
        "stem": STEM, "round": "R3", "task": "T3",
        "b": nstr(B, 12), "R_world": nstr(R_WORLD, 9),
        "q_eff_0": nstr(q0_closed, 12),
        "q_eff_0_direct": nstr(q0_direct, 12),
        "q_eff_0_fdiff": nstr(q0_num, 12),
        "H_eff_0": nstr(H0_eff, 8),
        "H_c_over_R": nstr(H_cR, 8),
        "q_lcdm0": str(q_lcdm),
        "delta_q": nstr(diff, 6),
        "profile": prof,
        "ell_trans": nstr(ell_t, 10), "z_trans": nstr(z_t, 8),
        "z_lcdm_trans": nstr(z_lcdm_t, 8),
        "n_pass": n_pass, "n_total": n_tot,
        "checks": [{"tag": t, "ok": ok, "detail": d} for t, ok, d in _results],
    }
    OUT.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    LOG.write_text("\n".join(_lines) + "\n", encoding="utf-8")
    out(f"data -> {OUT}")
    return 0 if n_pass == n_tot else 1


if __name__ == "__main__":
    sys.exit(main())
