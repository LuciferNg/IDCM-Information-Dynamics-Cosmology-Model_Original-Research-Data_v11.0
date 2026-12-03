#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""L2 — 獨立重推導（M28；idcm-audit-verify §2.4）

鐵律
  R1 唔准 import／call 任何 L1 腳本（scripts/0[0-9]_*.py）；唔准讀 docs/
  R2 INPUTS 只放原始量（鏈長、計數、上游已封結論）
  R3 DERIVE 每個 key 係 INPUTS 之純函數（零隨機、零檔案 IO）
  R4 mpmath dps = 40；禁 float 累加

產出 data/l2_independent_verify.json（L3 之唯一期望值來源）＋ data/run_l2.log
"""
import json
import sys
from pathlib import Path

import mpmath as mp

mp.mp.dps = 40

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent if HERE.name == "scripts" else HERE
DATA = ROOT / "data"
DATA.mkdir(exist_ok=True)

LOG = []
RES = {}
NFAIL = 0


def chk(tag, cond, detail=""):
    global NFAIL
    ok = bool(cond)
    if not ok:
        NFAIL += 1
    line = f"[{'PASS' if ok else 'FAIL'}] {tag}" + (f"  |  {detail}" if detail else "")
    print(line)
    LOG.append(line)
    RES[tag] = {"pass": ok, "detail": detail}
    return ok


def hdr(s):
    print("\n" + "=" * 78 + f"\n{s}\n" + "=" * 78)
    LOG.append("\n" + "=" * 78 + f"\n{s}\n" + "=" * 78)


def ser(x):
    try:
        xf = float(x)
    except (OverflowError, ValueError):
        xf = None
    if xf is not None and (xf == 0 or 1e-300 < abs(xf) < 1e300):
        return {"float": xf, "str": mp.nstr(x, 25)}
    return {"float": None, "str": mp.nstr(x, 25)}


# ============================================================================
# ① INPUTS — 原始量（零推導結果）
# ============================================================================
INPUTS = {
    "N_d": 44,                 # 鏈自由度計數
    "N_ring": 88,              # 環站點數 = 2N_d（已封 O211）
    "C_ring": 88,              # 環鏈長 = 2 N_d
    "mu2": 2,                  # 上游已封：Σγ_even − Σγ_odd（O34/O39）
    "Omega_L_num": 41,         # 能量份額 41/60（3:16:41，已封）
    "Omega_L_den": 60,
    "sum_gamma": 90,           # 環鏈 Σγ（已封，O211/O124）
    "M0_MeV": "27.900915",     # O38 標度錨
    "N_O38": "1.80188e40",     # M₀/(ħω_ring)（已註冊 O38）
    "T_cmb_MeV": "2.348e-10",  # 2.7255 K
    "g_star": "106.75",        # 早期宇宙相對論自由度
    "M_Pl_MeV": "1.220890e22",
    "MeV2_to_cm2": "3.89379e-22",
    "MeV_to_g": "1.78266192e-27",
    "c_cm_s": "2.99792458e10",
    "Omega_h2_thermal_ref": "0.12",
    "sigv_ref": "3e-26",
}

# ============================================================================
# ② DERIVE — INPUTS → 值（純函數；helper 先算基本量，避免巨型 lambda）
# ============================================================================
def _W2(I):
    return mp.mpf(I["Omega_L_num"]) / I["Omega_L_den"] * I["sum_gamma"]


def _lam(I):
    return mp.mpf(I["mu2"]) / (2 * _W2(I))


def _g4(I):
    return 24 * _lam(I)


def _a(I):
    return mp.mpf(I["M0_MeV"]) / mp.sqrt(_W2(I))


def _mh(I):
    return mp.sqrt(4 * mp.mpf(I["mu2"])) * _a(I)


def _am(I):
    return -4 * _g4(I) / (32 * mp.pi)            # = a·m_h（散射長 × 質量）


def _sig_low_times_m2(I):
    return 8 * mp.pi * _am(I) ** 2


def _sigv_cm3_s(I):
    return 8 * mp.pi * _am(I) ** 2 / _mh(I) ** 2 * mp.mpf("3.89379e-22") * mp.mpf("2.99792458e10")


def _m_mode(n, I):
    return 2 * mp.mpf(I["M0_MeV"]) * mp.sin(mp.pi * n / I["C_ring"])


def _amp_nn(n, I):
    """O125 樹層振幅 M = M₀ω_n²/(4m_n² − m_h²)，單位 MeV^-1。"""
    mn = _m_mode(n, I)
    return mp.mpf(I["M0_MeV"]) * (mn / mp.mpf(I["M0_MeV"])) ** 2 / (4 * mn ** 2 - _mh(I) ** 2)


def _sigma_MeV2(n, I):
    mn = _m_mode(n, I)
    return _amp_nn(n, I) ** 2 / (32 * mp.pi * 4 * mn ** 2)


def _sm(n, I):
    """σ/m（cm²/g）。"""
    return _sigma_MeV2(n, I) * mp.mpf(I["MeV2_to_cm2"]) / (_m_mode(n, I) * mp.mpf(I["MeV_to_g"]))


def _Gamma_tot(I):
    """Γ_total = Σ_n |M_n|²β_n/(32π m_h)，M_n = (m_h²−2m_n²)/v（導數耦合）。"""
    mh = mp.sqrt(8) * mp.mpf(I["M0_MeV"])
    v = mp.sqrt(mp.mpf(I["Omega_L_num"]) / I["Omega_L_den"] * I["sum_gamma"]) * mp.mpf(I["M0_MeV"])
    tot = mp.mpf(0)
    for n in range(1, I["N_d"]):
        mn = _m_mode(n, I)
        if 2 * mn >= mh:
            continue
        b = mp.sqrt(1 - 4 * mn ** 2 / mh ** 2)
        tot += ((mh ** 2 - 2 * mn ** 2) / v) ** 2 * b / (32 * mp.pi * mh)
    return tot


def _sigma_MeV2_D(n, I):
    """Layer D（m_h = √8M₀）之 σ，MeV^-2。"""
    mn = _m_mode(n, I)
    mhD = mp.sqrt(8) * mp.mpf(I["M0_MeV"])
    amp = mp.mpf(I["M0_MeV"]) * (mn / mp.mpf(I["M0_MeV"])) ** 2 / (4 * mn ** 2 - mhD ** 2)
    return amp ** 2 / (32 * mp.pi * 4 * mn ** 2)


DERIVE = {
    "W2": lambda I: _W2(I),
    "lam_C": lambda I: _lam(I),
    "g4": lambda I: _g4(I),
    "Vpp": lambda I: 4 * mp.mpf(I["mu2"]),
    "field_scale": lambda I: _a(I),
    "mh_C": lambda I: _mh(I),
    "mh_A": lambda I: mp.mpf(I["M0_MeV"]) / 2,
    "layer_ratio": lambda I: (mp.mpf(I["M0_MeV"]) / 2) / _mh(I),
    "g3_MeV": lambda I: _g4(I) * mp.mpf(I["M0_MeV"]),
    "g3sq_over_m2": lambda I: (_g4(I) * mp.mpf(I["M0_MeV"])) ** 2 / _mh(I) ** 2,
    "g4_over_m2": lambda I: _g4(I) / _mh(I) ** 2,
    "M_thr": lambda I: 4 * _g4(I),
    "a_times_m": lambda I: _am(I),
    "sigma_low_times_m2": lambda I: _sig_low_times_m2(I),
    "sum_int": lambda I: mp.fsum(4 * mp.sin(mp.pi * k / I["C_ring"]) ** 2 for k in range(1, I["N_d"] + 1)),
    "sum_half": lambda I: mp.fsum(4 * mp.sin(mp.pi * (n + mp.mpf("0.5")) / I["C_ring"]) ** 2 for n in range(I["N_d"])),
    "sum_half_full": lambda I: mp.fsum(4 * mp.sin(mp.pi * (n + mp.mpf("0.5")) / I["C_ring"]) ** 2 for n in range(I["C_ring"])),
    "gamma1_int": lambda I: 4 * mp.sin(mp.pi / I["C_ring"]) ** 2,
    "gamma1_dir90": lambda I: 4 * mp.sin(mp.pi / 90) ** 2,
    "gamma_min_half": lambda I: 4 * mp.sin(mp.pi * mp.mpf("0.5") / I["C_ring"]) ** 2,
    "lam_B": lambda I: ((1 + mp.sqrt(5)) / 2) ** 4 / 4 - mp.mpf(1) / 4,
    "lamB_over_lamC": lambda I: ((((1 + mp.sqrt(5)) / 2) ** 4 - 1) / 4) / _lam(I),
    "one_over_OmegaL_alg": lambda I: 4 / (((1 + mp.sqrt(5)) / 2) ** 4 - 1),
    "OmegaL_rel_diff": lambda I: (4 / (((1 + mp.sqrt(5)) / 2) ** 4 - 1) - mp.mpf(I["Omega_L_num"]) / I["Omega_L_den"]) / (mp.mpf(I["Omega_L_num"]) / I["Omega_L_den"]),
    "sigma_ratio_C_over_A": lambda I: (mp.mpf(I["M0_MeV"]) / 2) ** 2 / _mh(I) ** 2,
    "mh_ratio_C_over_A": lambda I: _mh(I) / (mp.mpf(I["M0_MeV"]) / 2),
    "mh_reduction_pct": lambda I: (1 - _mh(I) / (mp.mpf(I["M0_MeV"]) / 2)) * 100,
    "sixtyone_half_over_OmegaL_alg": lambda I: mp.mpf(123) / 2 / (4 / (((1 + mp.sqrt(5)) / 2) ** 4 - 1)),
    "k_crit": lambda I: mp.sin(mp.pi / I["C_ring"]) / mp.sqrt(_W2(I)),
    "kappa_lat_over_kcrit": lambda I: (mp.mpf(1) / 16) / (mp.sin(mp.pi / I["C_ring"]) / mp.sqrt(_W2(I))),
    "n_decay_channels_C": lambda I: mp.mpf(sum(
        1 for k in range(1, I["N_d"] + 1)
        if 4 * mp.mpf(I["M0_MeV"]) * mp.sin(mp.pi * k / I["C_ring"]) < _mh(I))),
    "n_decay_channels_A": lambda I: mp.mpf(sum(
        1 for k in range(1, I["N_d"] + 1)
        if 4 * mp.mpf(I["M0_MeV"]) * mp.sin(mp.pi * k / I["C_ring"]) < mp.mpf(I["M0_MeV"]) / 2)),
    "a_fm": lambda I: _am(I) / _mh(I) * mp.mpf("197.3269804"),
    "a_MeV_inv": lambda I: _am(I) / _mh(I),
    "sigma_low_MeV_inv2": lambda I: _sig_low_times_m2(I) / _mh(I) ** 2,
    "sigma_low_cm2": lambda I: _sig_low_times_m2(I) / _mh(I) ** 2 * mp.mpf("3.89379e-22"),
    "sigma_over_m_cm2_per_g": lambda I: (_sig_low_times_m2(I) / _mh(I) ** 2 * mp.mpf("3.89379e-22"))
                                      / (_mh(I) * mp.mpf("1.78266192e-27")),
    "y_t": lambda I: mp.mpf("163000") / mp.mpf(I["M0_MeV"]),
    "sigma_v_cm3_s": lambda I: _sigv_cm3_s(I),
    "Omega_h2_thermal": lambda I: mp.mpf("0.12") * mp.mpf("3e-26") / _sigv_cm3_s(I),
    "frac_h_dm": lambda I: (mp.mpf("0.12") * mp.mpf("3e-26") / _sigv_cm3_s(I)) / mp.mpf("0.12"),
    # ---- 第二輪（P5／P8）
    "two_mh": lambda I: 2 * _mh(I),
    "low44_twisted": lambda I: 2 * mp.fsum(4 * mp.sin(mp.pi * (j + mp.mpf("0.5")) / I["C_ring"]) ** 2 for j in range(22)),
    "gamma_ratio": lambda I: (4 * mp.sin(mp.pi / I["C_ring"]) ** 2) / (4 * mp.sin(mp.pi * mp.mpf("0.5") / I["C_ring"]) ** 2),
    "tau_h_s": lambda I: mp.mpf("6.582119569e-22") / (mp.mpf("0.008479") / _mh(I)),
    "Gamma_over_H": lambda I: (mp.mpf("0.2436") * _mh(I) ** 3 * (_sig_low_times_m2(I) / _mh(I) ** 2))
                             / (mp.mpf("1.66") * mp.sqrt(mp.mpf(I["g_star"])) * _mh(I) ** 2 / mp.mpf(I["M_Pl_MeV"])),
    "mh_over_Tcmb": lambda I: _mh(I) / mp.mpf(I["T_cmb_MeV"]),
    "sigma_over_m_max": lambda I: max(_sm(n, I) for n in range(1, I["N_d"] + 1)),
    "T_kd_MeV": lambda I: mp.mpf("1.66") * mp.sqrt(mp.mpf(I["g_star"]))
                          / (mp.mpf("0.2436") * max(_sigma_MeV2(n, I) for n in range(1, I["N_d"] + 1))
                             * mp.mpf(I["M_Pl_MeV"])),
    # ---- 第三輪（域壁張力）
    "v_phys": lambda I: mp.mpf(I["M0_MeV"]),
    "v_A": lambda I: mp.mpf(I["M0_MeV"]) * mp.sqrt(123) / 8,
    "mh_sqrt2": lambda I: mp.sqrt(2) * mp.mpf(I["M0_MeV"]),
    "mh_implied_by_v": lambda I: mp.sqrt(8) * mp.mpf(I["M0_MeV"]),
    "v_over_mh": lambda I: mp.sqrt(123) / 4,
    "sigma_wall_MeV3": lambda I: 8 * mp.mpf(I["M0_MeV"]) ** 3 / (3 * mp.sqrt(123)),
    "sigma_over_M03": lambda I: 8 / (3 * mp.sqrt(123)),
    "sigma_cuberoot": lambda I: (8 * mp.mpf(I["M0_MeV"]) ** 3 / (3 * mp.sqrt(123))) ** (mp.mpf(1) / 3),
    "ratio_wall_A_over_C": lambda I: (mp.sqrt(mp.mpf(1) / 32) / mp.sqrt(_lam(I)))
                                     * ((mp.mpf(I["M0_MeV"]) * mp.sqrt(123) / 8) / mp.mpf(I["M0_MeV"])) ** 3,
    # ---- 第四輪（P5 唯一性）
    "W2_twisted": lambda I: mp.mpf(I["Omega_L_num"]) / I["Omega_L_den"] * (2 * I["N_d"]),
    "dev_twisted_pct": lambda I: (mp.mpf(I["Omega_L_num"]) / I["Omega_L_den"] * (2 * I["N_d"]) / _W2(I) - 1) * 100,
    "lam_twisted": lambda I: mp.mpf(I["mu2"]) / (2 * (mp.mpf(I["Omega_L_num"]) / I["Omega_L_den"] * (2 * I["N_d"]))),
    "g4_twisted": lambda I: 24 * (mp.mpf(I["mu2"]) / (2 * (mp.mpf(I["Omega_L_num"]) / I["Omega_L_den"] * (2 * I["N_d"])))),
    "E_J_twisted": lambda I: 2 * (mp.mpf(I["Omega_L_num"]) / I["Omega_L_den"] * (2 * I["N_d"])),
    # ---- 第五輪（弦張力）
    "hw_ring_MeV": lambda I: mp.mpf(I["M0_MeV"]) / mp.mpf(I["N_O38"]),
    "xi_fm": lambda I: mp.mpf("197.3269804") / _mh(I),
    "L_ring_fm": lambda I: 2 * mp.pi * mp.mpf("197.3269804") / (mp.mpf(I["M0_MeV"]) / mp.mpf(I["N_O38"])),
    "ln_ring_over_xi": lambda I: mp.log((2 * mp.pi * mp.mpf("197.3269804") / (mp.mpf(I["M0_MeV"]) / mp.mpf(I["N_O38"])))
                                       / (mp.mpf("197.3269804") / _mh(I))),
    "mu_string_MeV2": lambda I: 2 * mp.pi * mp.mpf(I["M0_MeV"]) ** 2
                                 * mp.log((2 * mp.pi * mp.mpf("197.3269804") / (mp.mpf(I["M0_MeV"]) / mp.mpf(I["N_O38"])))
                                          / (mp.mpf("197.3269804") / _mh(I))),
    "Gmu": lambda I: (2 * mp.pi * mp.mpf(I["M0_MeV"]) ** 2
                      * mp.log((2 * mp.pi * mp.mpf("197.3269804") / (mp.mpf(I["M0_MeV"]) / mp.mpf(I["N_O38"])))
                               / (mp.mpf("197.3269804") / _mh(I)))) / mp.mpf(I["M_Pl_MeV"]) ** 2,
    # ---- 第六輪（P11）
    # ---- 第十一輪（κ／禁區）
    "kappa_canon": lambda I: (mp.fsum(4 * mp.sin(k * mp.pi / I["N_ring"]) ** 2 for k in range(2, I["N_d"] + 1, 2))
                              - mp.fsum(4 * mp.sin(k * mp.pi / I["N_ring"]) ** 2 for k in range(1, I["N_d"] + 1, 2))),
    "kappa_crit": lambda I: mp.sin(mp.pi / I["N_ring"]) / mp.sqrt(_W2(I)),
    "kappa_lat_over_crit": lambda I: (mp.mpf(1) / 16) / (mp.sin(mp.pi / I["N_ring"]) / mp.sqrt(_W2(I))),
    "m_deltaW_kappa_mu2": lambda I: 2 * mp.mpf(I["M0_MeV"]) * mp.sqrt(mp.mpf(2)),
    "g7_over_g1": lambda I: (mp.sin(7 * mp.pi / I["N_ring"]) / mp.sin(mp.pi / I["N_ring"])) ** 2,
    "m_kappa_lat": lambda I: 2 * mp.mpf(I["M0_MeV"]) * mp.sqrt(mp.mpf(1) / 16),
    "Gmu_orders_D": lambda I: mp.log10(mp.mpf("1e-7") / ((2 * mp.pi * (mp.sqrt(mp.mpf(I["Omega_L_num"]) / I["Omega_L_den"] * I["sum_gamma"]) * mp.mpf(I["M0_MeV"])) ** 2)
                                                     * mp.log((2 * mp.pi * mp.mpf("197.3269804") / (mp.mpf(I["M0_MeV"]) / mp.mpf(I["N_O38"])))
                                                              / (mp.mpf("197.3269804") / (mp.sqrt(8) * mp.mpf(I["M0_MeV"]))))
                                                     / mp.mpf(I["M_Pl_MeV"]) ** 2)),
    # ---- 第十輪（P14）
    "n_open_channels": lambda I: max(n for n in range(1, I["N_d"]) if 2 * _m_mode(n, I) < mp.sqrt(8) * mp.mpf(I["M0_MeV"]) - mp.mpf("1e-30")),
    "beta_21": lambda I: mp.sqrt(1 - 4 * _m_mode(21, I) ** 2 / (mp.sqrt(8) * mp.mpf(I["M0_MeV"])) ** 2),
    "g0_single": lambda I: (mp.sqrt(8) * mp.mpf(I["M0_MeV"])) ** 3
                           / (32 * mp.pi * (mp.sqrt(mp.mpf(I["Omega_L_num"]) / I["Omega_L_den"] * I["sum_gamma"]) * mp.mpf(I["M0_MeV"])) ** 2),
    "Gamma_total_MeV": lambda I: _Gamma_tot(I),
    "Gamma_over_mh": lambda I: _Gamma_tot(I) / (mp.sqrt(8) * mp.mpf(I["M0_MeV"])),
    "tau_thr_s": lambda I: mp.mpf("6.582119569e-22") / _Gamma_tot(I),
    # ---- 第九輪（Layer D）
    "mh_D": lambda I: mp.sqrt(8) * mp.mpf(I["M0_MeV"]),
    "v_D": lambda I: mp.sqrt(mp.mpf(I["Omega_L_num"]) / I["Omega_L_den"] * I["sum_gamma"]) * mp.mpf(I["M0_MeV"]),
    "gamma_22": lambda I: 4 * mp.sin(mp.pi * (I["N_d"] / 2) / I["N_ring"]) ** 2,
    "two_m22": lambda I: 2 * mp.mpf(I["M0_MeV"]) * mp.sqrt(4 * mp.sin(mp.pi * (I["N_d"] / 2) / I["N_ring"]) ** 2),
    "mu2_layerC": lambda I: (4 * mp.mpf(I["M0_MeV"]) / mp.sqrt(123)) ** 2 / 4,
    "sigma_wall_D": lambda I: 4 * mp.sqrt(2) / 3 * mp.sqrt(_lam(I))
                              * (mp.sqrt(mp.mpf(I["Omega_L_num"]) / I["Omega_L_den"] * I["sum_gamma"]) * mp.mpf(I["M0_MeV"])) ** 3,
    "sigma_wall_M03_D": lambda I: (4 * mp.sqrt(2) / 3 * mp.sqrt(_lam(I))
                                   * (mp.sqrt(mp.mpf(I["Omega_L_num"]) / I["Omega_L_den"] * I["sum_gamma"]) * mp.mpf(I["M0_MeV"])) ** 3)
                                  / mp.mpf(I["M0_MeV"]) ** 3,
    "xi_D_fm": lambda I: mp.mpf("197.3269804") / (mp.sqrt(8) * mp.mpf(I["M0_MeV"])),
    "mu_str_coeff_D": lambda I: 2 * mp.pi * (mp.sqrt(mp.mpf(I["Omega_L_num"]) / I["Omega_L_den"] * I["sum_gamma"]) * mp.mpf(I["M0_MeV"])) ** 2,
    "ln_1Mpc_D": lambda I: mp.log(mp.mpf("3.0856775814913673e37") / (mp.mpf("197.3269804") / (mp.sqrt(8) * mp.mpf(I["M0_MeV"])))),
    "ln_Lring_D": lambda I: mp.log((2 * mp.pi * mp.mpf("197.3269804") / (mp.mpf(I["M0_MeV"]) / mp.mpf(I["N_O38"])))
                                   / (mp.mpf("197.3269804") / (mp.sqrt(8) * mp.mpf(I["M0_MeV"])))),
    "ln_gap_Lring_Mpc": lambda I: mp.log((2 * mp.pi * mp.mpf("197.3269804") / (mp.mpf(I["M0_MeV"]) / mp.mpf(I["N_O38"])))
                                          / mp.mpf("3.0856775814913673e37")),
    "Gmu_D": lambda I: (2 * mp.pi * (mp.sqrt(mp.mpf(I["Omega_L_num"]) / I["Omega_L_den"] * I["sum_gamma"]) * mp.mpf(I["M0_MeV"])) ** 2)
                       * mp.log((2 * mp.pi * mp.mpf("197.3269804") / (mp.mpf(I["M0_MeV"]) / mp.mpf(I["N_O38"])))
                                / (mp.mpf("197.3269804") / (mp.sqrt(8) * mp.mpf(I["M0_MeV"])))) / mp.mpf(I["M_Pl_MeV"]) ** 2,
    "tau_D_s": lambda I: mp.mpf("7.812e-19") * (4 * mp.mpf(I["M0_MeV"]) / mp.sqrt(123)) / (mp.sqrt(8) * mp.mpf(I["M0_MeV"])),
    "T_kd_D_MeV": lambda I: mp.mpf("1.66") * mp.sqrt(mp.mpf(I["g_star"]))
                            / (mp.mpf("0.2436") * max(_sigma_MeV2_D(n, I) for n in range(1, I["N_d"] + 1) if n != I["N_d"] // 2)
                               * mp.mpf(I["M_Pl_MeV"])),
    "mh_over_T_D": lambda I: mp.sqrt(8) * mp.mpf(I["M0_MeV"]) / mp.mpf(I["T_cmb_MeV"]),
    # ---- 第七輪（P4/P7/P9/P10/P13）
    "OmL_alg": lambda I: 4 / (((1 + mp.sqrt(5)) / 2) ** 4 - 1),
    "OmL_rel_diff": lambda I: (4 / (((1 + mp.sqrt(5)) / 2) ** 4 - 1)) / (mp.mpf(I["Omega_L_num"]) / I["Omega_L_den"]) - 1,
    "W2_alg": lambda I: (4 / (((1 + mp.sqrt(5)) / 2) ** 4 - 1)) * I["sum_gamma"],
    "lam_A": lambda I: mp.mpf(1) / 32,
    "lam_B": lambda I: mp.mpf(1) / 512,
    "lam_ratio_A_C": lambda I: (mp.mpf(1) / 32) / _lam(I),
    "m_ratio_A_C": lambda I: mp.sqrt(123) / 8,
    "W2_layerA": lambda I: mp.mpf(32),
    "W2_layerB": lambda I: mp.mpf(512),
    "g4_over_OmDM": lambda I: (24 * _lam(I)) / ((mp.mpf(16) / 60) / (mp.mpf(I["Omega_L_num"]) / I["Omega_L_den"])),
    "trace_L": lambda I: 2 * I["N_ring"],
    "sum_P_rep": lambda I: I["N_ring"] + 2,
    "sum_T_rep": lambda I: I["N_ring"],
    "delta_P_T": lambda I: (I["N_ring"] + 2) - I["N_ring"],
    "Gmu_orders_below_1e-7": lambda I: mp.log10(mp.mpf("1e-7")
                                                 / ((2 * mp.pi * mp.mpf(I["M0_MeV"]) ** 2
                                                     * mp.log((2 * mp.pi * mp.mpf("197.3269804") / (mp.mpf(I["M0_MeV"]) / mp.mpf(I["N_O38"])))
                                                              / (mp.mpf("197.3269804") / _mh(I)))) / mp.mpf(I["M_Pl_MeV"]) ** 2)),
}

# ============================================================================
# ③ IDENTITIES — 兩條獨立路徑（差 < 1e−30）
# ============================================================================
IDENTITIES = [
    ("I1 g₄⟨W⟩² = 24（24λ·⟨W⟩² vs 12μ²）",
     lambda I: _g4(I) * _W2(I),
     lambda I: 12 * mp.mpf(I["mu2"])),
    ("I2 g₃²/m² = 72λ = 3g₄（兩路徑）",
     lambda I: (_g4(I) * mp.mpf(I["M0_MeV"])) ** 2 / _mh(I) ** 2,
     lambda I: 72 * _lam(I)),
    ("I3 g₄/m² = 3/M₀²（層無關 vs 數值）",
     lambda I: _g4(I) / _mh(I) ** 2,
     lambda I: 3 / mp.mpf(I["M0_MeV"]) ** 2),
    ("I4 Σγ(整數 1..44) = 90：直接 vs 2N+2",
     lambda I: mp.fsum(4 * mp.sin(mp.pi * k / I["C_ring"]) ** 2 for k in range(1, I["N_d"] + 1)),
     lambda I: mp.mpf(2 * I["N_d"]) + 2),
    ("I5 Σγ(半整數 0..43) = 88 = 2N（直接 vs 奇諧波和 = 0）",
     lambda I: mp.fsum(4 * mp.sin(mp.pi * (n + mp.mpf("0.5")) / I["C_ring"]) ** 2 for n in range(I["N_d"])),
     lambda I: mp.mpf(2 * I["N_d"])),
    ("I6 a·m_h = −g₄/(8π)（兩路徑）",
     lambda I: -4 * _g4(I) / (32 * mp.pi),
     lambda I: -_g4(I) / (8 * mp.pi)),
    ("I7 σ_low·m² = 8π(a m)² = 32/(1681π)",
     lambda I: 8 * mp.pi * _am(I) ** 2,
     lambda I: 32 / (1681 * mp.pi)),
    ("I8 g₄ = 3m_h²/M₀²（反解 vs 24λ）",
     lambda I: 3 * _mh(I) ** 2 / mp.mpf(I["M0_MeV"]) ** 2,
     lambda I: 24 * _lam(I)),
    ("I9 全半整數集（88 模）= 176 = 4N_d",
     lambda I: mp.fsum(4 * mp.sin(mp.pi * (n + mp.mpf("0.5")) / I["C_ring"]) ** 2 for n in range(I["C_ring"])),
     lambda I: mp.mpf(4 * I["N_d"])),
]


def main():
    hdr("§0 輸入（原始量；唔准含推導結果）")
    I = dict(INPUTS)
    for k, v in I.items():
        print(f"  {k:16s} = {v}")

    hdr("§1 DERIVE：由 INPUTS 純函數重算")
    D = {}
    for key, fn in DERIVE.items():
        try:
            D[key] = mp.mpf(fn(I))
            print(f"  {key:26s} = {mp.nstr(D[key], 20)}")
        except Exception as e:  # noqa: BLE001
            chk(f"D.{key} 可推導", False, f"例外：{type(e).__name__}: {e}")
            continue
    chk(f"D 全部 key 可推導（{len(DERIVE)} 個）", len(D) == len(DERIVE),
        f"成功 {len(D)}/{len(DERIVE)}")

    hdr("§2 IDENTITIES：兩條獨立路徑（差 < 1e−30）")
    for tag, fa, fb in IDENTITIES:
        a, b = mp.mpf(fa(I)), mp.mpf(fb(I))
        d = abs(a - b)
        chk(tag, d < mp.mpf("1e-30"), f"差 = {mp.nstr(d, 6)}")

    hdr("§3 交叉核（唔涉 docs）")
    chk("C1 1/λ_C = ⟨W⟩²", abs(1 / D["lam_C"] - D["W2"]) < mp.mpf("1e-30"))
    chk("C2 m_h 兩式（√8·a vs 4M₀/√123）",
        abs(D["mh_C"] - 4 * mp.mpf(I["M0_MeV"]) / mp.sqrt(123)) < mp.mpf("1e-25"))
    chk("C3 通道數 C < A", D["n_decay_channels_C"] < D["n_decay_channels_A"],
        f"{mp.nstr(D['n_decay_channels_C'], 3)} vs {mp.nstr(D['n_decay_channels_A'], 3)}")
    chk("C4 半整數扇區 gapless：γ_min < γ_1/3",
        D["gamma_min_half"] < D["gamma1_int"] / 3,
        f"比 = {mp.nstr(D['gamma1_int'] / D['gamma_min_half'], 6)}")
    chk("C5 κ_lat 超臨界 > 1", D["kappa_lat_over_kcrit"] > 1,
        mp.nstr(D["kappa_lat_over_kcrit"], 8))
    chk("C6 61.5/Ω_Λ(alg) = λ_B/λ_C",
        abs(D["sixtyone_half_over_OmegaL_alg"] - D["lamB_over_lamC"]) < mp.mpf("1e-30"))
    chk("C7 61.5/Ω_Λ(rational 41/60) = 90 ≠ λ_B/λ_C",
        abs(mp.mpf(123) / 2 / (mp.mpf(41) / 60) - 90) < mp.mpf("1e-30")
        and abs(mp.mpf(123) / 2 / (mp.mpf(41) / 60) - D["lamB_over_lamC"]) > mp.mpf("1e-3"))

    hdr("§4 匯總")
    nchk = len([k for k in RES if not k.startswith("_")])
    print(f"檢查項 = {nchk}，FAIL = {NFAIL}")
    _pas = nchk - NFAIL
    print(f"{_pas}/{nchk} PASS（L2）")
    LOG.append(f"{_pas}/{nchk} PASS（L2）")

    RES["_inputs"] = {k: (v if not isinstance(v, mp.mpf) else mp.nstr(v, 30)) for k, v in I.items()}
    RES["_derived"] = {k: ser(v) for k, v in D.items()}
    # 精確式字串（供 L3 str 模式；文檔以分數／根號書寫，數值 token 抽唔到）
    RES["_fractions"] = {
        "g4_frac": "16/41",
        "lamC_frac": "2/123",
        "M_thr_frac": "64/41",
        "a_times_m_frac": "−2/(41π)",
        "g3sq_frac": "48/41",
        "layer_ratio_frac": "√123/8",
        "mh_ratio_frac": "8/√123",
        "sigma_low_frac": "32/(1681π",
        "half_integer_tag": "n+½",
    }
    RES["_summary"] = {"checks": nchk, "fail": NFAIL, "n_derived": len(D)}
    RES["pass"] = nchk - NFAIL
    RES["fail"] = NFAIL

    out = DATA / "l2_independent_verify.json"
    out.write_text(json.dumps(RES, ensure_ascii=False, indent=2), encoding="utf-8")
    (DATA / "run_l2.log").write_text("\n".join(LOG) + "\n", encoding="utf-8")
    print(f"\n寫出: {out}\n寫出: {DATA / 'run_l2.log'}")
    print(f"{_pas}/{nchk} PASS（L2）")
    return 0 if NFAIL == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
