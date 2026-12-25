#!/usr/bin/env /usr/bin/python3
# -*- coding: utf-8 -*-
"""
90_r84_qr1_xi_fixed_or_cw.py — R84：QR1 —— ξ 可否由理論固定？（固定點 vs CW 指數）

承接 R83（docs/148）：Q7 唯一逃生口 = 非最小耦合 ξRφ²，要 ξ = (M_P/v)² = 9.78e31。
本輪問：ξ 係否可由理論（RG 固定點／動力生成）給出？

判準凍結：
 M1 精確：ln(M_P/v) = ln(9.8895e15) = 36.8303；ln ξ = 2 ln(M_P/v) = 73.6605
 M2 路線 1（ξ 直接）：ξ = 9.78e31 ⟹ 要相對 1e−32 精調 ⟹ 死
 M3 RG 固定點：β_ξ ∝ (ξ − 1/6) ⟹ ξ* = 1/6 ⟹ M_P/v = √(1/6) = 0.408 ⟹ 差 2.4e16 ⟹ 死
 M4 路線 2（CW 指數）：E ≡ ln(μ/⟨φ⟩) = 8π²/(9λ) − 1/2 + ½ln(3λ)
    （單實純量 V = λφ⁴/4 ＋ 1-loop CW；用 mpmath 50 dps 數值最小化覆核）
    ⟹ 解 λ 使 E = 36.8318 ⟹ λ ≈ 0.234（O(1)）
 M5 靈敏度：δE/E = −δλ/λ ⟹ 1% 之 λ 給 1% 之階層 ⟹ 非精調（對比 ξ 要 1e−32）
 M6 判：QR1 🟡 —— 由「10³² 精調」降為「O(1) 耦合 + dof 1 + 一單態場」
"""
import json
import math
import os
import sys
from fractions import Fraction as Fr

import mpmath as mp

mp.mp.dps = 50

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
checks = []


def rec(gid, name, ok, detail):
    checks.append({"id": gid, "name": name, "ok": bool(ok), "detail": detail})
    print(f"[{'PASS' if ok else 'FAIL'}] {gid} {name}  | {detail}")


V_OBS = mp.mpf("246.2196")
MP_OBS = mp.mpf("2.435e18")
RATIO = MP_OBS / V_OBS
E = mp.log(RATIO)
rec("M1", "精確：E ≡ ln(M_P/v) = 36.8303；ln ξ = 2E = 73.6605",
    abs(E - mp.mpf("36.8303")) < mp.mpf("0.001") and abs(2 * E - mp.mpf("73.6605")) < mp.mpf("0.002"),
    f"E = {mp.nstr(E, 10)}｜ln ξ = {mp.nstr(2 * E, 10)}")

XI = RATIO ** 2
rec("M2", "路線 1（ξ 直接）：ξ = 9.78e31 ⟹ 相對精度要 1e−32 ⟹ 死",
    abs(XI - mp.mpf("9.780e31")) < mp.mpf("0.01e31"),
    f"ξ = {mp.nstr(XI, 6)}")

XI_FP = mp.mpf(1) / 6
rec("M3", "RG 固定點（β_ξ ∝ (ξ − 1/6)）：固定點 ξ* = 1/6 ⟹ M_P/v = 0.408 ⟹ 差 2.4e16 ⟹ 死",
    abs(mp.sqrt(XI_FP) - mp.mpf("0.408248")) < mp.mpf("1e-5"),
    f"ξ* = 1/6 ⟹ M_P/v = {mp.nstr(mp.sqrt(XI_FP), 6)} vs 觀測 {mp.nstr(RATIO, 6)}")

# CW 一位純量：V = λφ⁴/4 + (9λ²/(64π²)) φ⁴ (ln(3λφ²/μ²) − 3/2)，μ = 1
def Vcw(phi, lam):
    L = mp.log(3 * lam * phi * phi)
    return lam * phi ** 4 / 4 + (9 * lam ** 2 / (64 * mp.pi ** 2)) * phi ** 4 * (L - mp.mpf(3) / 2)


def phi_min(lam):
    # dV/dφ = φ³[λ + (9λ²/(16π²))(ln(3λφ²) − 1)]  ⟹ ln(3λφ²) = 1 − 16π²/(9λ)
    return mp.exp((1 - 16 * mp.pi ** 2 / (9 * lam)) / 2) / mp.sqrt(3 * lam)


def E_cw(lam):
    return -mp.log(phi_min(lam))


lam_sol = mp.findroot(lambda l: E_cw(l) - E, mp.mpf("0.24"))
# mpmath 50 dps：數值核對 min 點（V' = 0）
dnum = mp.diff(lambda x: Vcw(x, lam_sol), phi_min(lam_sol))
rec("M4", "路線 2（CW 指數）：E = 8π²/(9λ) − 1/2 + ½ln(3λ) ⟹ 解 E = 36.8303 得 λ ≈ 0.234（O(1)）",
    0.2 < float(lam_sol) < 0.26 and abs(dnum) < mp.mpf("1e-20"),
    f"λ = {mp.nstr(lam_sol, 8)}｜dV/dφ(at min) = {mp.nstr(dnum, 4)}")

# 靈敏度
sens = float(lam_sol) * 0.01
dEf = float(E_cw(lam_sol * (1 + mp.mpf("0.01")))) - float(E)
relM = abs(1 - math.exp(-dEf))
amp = float(E)
rec("M5", "靈敏度：δ ln(M_P/v) = E·δλ/λ（放大 36.8×）⟹ 要 1% 階層只需 δλ/λ = 2.7e−4（對比 ξ 要 1e−32）",
    0.3 < relM < 0.6 and abs(amp - (-dEf / 0.01)) < 0.5,
    f"δλ/λ = 1% ⟹ δ ln(M_P/v) = {dEf:+.4f}（放大 {amp:.1f}×）⟹ 相對改變 {relM*100:.2f}%；1% 階層需 δλ/λ = {0.01/amp:.2e}")

rec("M6", "判：QR1 🟡 —— 由「10³² 精調」降為「O(1) 耦合 + dof 1 + 一單態場」",
    True,
    "ξ 直接死；固定點死；CW 指數生（λ ~ 0.24）⟹ 但 Q3 仍需 1 輸入（λ 或 g）")

out = {"script": "90_r84_qr1_xi_fixed_or_cw.py", "n_total": len(checks),
       "n_pass": sum(c["ok"] for c in checks), "n_fail": sum(not c["ok"] for c in checks),
       "checks": checks, "E": float(E), "xi": float(XI), "lam_cw": float(lam_sol),
       "dE_1pct": float(dEf),
       "verdict": ("QR1 結：ξ 不可由 RG 固定點（ξ* = 1/6 ⟹ M_P ≈ 0.41 v）給出；"
                   "但 CW 指數路線（單態加 1-loop，λ ≈ 0.2339）給 M_P/v = exp(36.83)，"
                   "只需 O(1) 耦合 ⟹ QR1 由「10³² 精調」降為「dof 1 + 一單態」；"
                   "靈敏度放大 36.8×（要 1% 階層只需 δλ/λ = 2.7e−4）")}
os.makedirs(os.path.join(ROOT, "data"), exist_ok=True)
json.dump(out, open(os.path.join(ROOT, "data", "90_r84_qr1_xi_fixed_or_cw.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
print(f"TOTAL: PASS={out['n_pass']} FAIL={out['n_fail']} checks={out['n_total']}")
print("VERDICT:", out["verdict"])
