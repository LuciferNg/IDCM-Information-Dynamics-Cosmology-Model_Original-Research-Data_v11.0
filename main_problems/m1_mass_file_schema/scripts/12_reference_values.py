#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M1 scripts/12 — 參考值表（reference values）

目的：把文檔引用但未落盤之**衍生純量**機器化落 data（`data/16_reference_values.json`），
使 `trace_sweep` 之「文檔數值可追溯」閘可歸零；**禁改 data 遷就文檔，亦禁改文檔遷就 data**。

內容：
  §1 γ 全表（n = 1..44）與 Σγ
  §2 λ_max(k)（k = 1..44；= 4k − Σ_{j<k}γ_j）
  §3 九費米子 m/M₀（同 data/inputs.json）
  §4 池級容量 90·M₀（MeV）
  §5 跨量子含量之 ε-容差與比值（b/28.5 等）
"""
import json
from pathlib import Path

from mpmath import mp, mpf, sin, pi, nstr, fsum

mp.dps = 40
ROOT = Path(__file__).resolve().parent.parent
RAW = json.loads((ROOT / "data/inputs.json").read_text(encoding="utf-8"))
ND = RAW["N_d"]
B = RAW["B"]
M0 = mpf(RAW["M0_MeV"])
EPS = mpf(RAW["eps"])

GAMMA = [B * sin(pi * mpf(n) / (2 * ND)) ** 2 for n in range(1, ND + 1)]
SUM_G = fsum(GAMMA)
LAM = {}
acc = mpf(0)
for k in range(1, ND + 1):
    LAM[k] = 4 * k - acc
    acc += GAMMA[k - 1]

out = {
    "meta": {"script": "12_reference_values", "eps": str(EPS), "N_d": ND, "B": B,
             "purpose": "文檔引用之衍生純量正典（trace_sweep 用）"},
    "sum_gamma": nstr(SUM_G, 15),
    "gamma": {str(n): nstr(GAMMA[n - 1], 15) for n in range(1, ND + 1)},
    "lam_max": {str(k): nstr(LAM[k], 13) for k in range(1, ND + 1)},
    "pool_capacity_MeV": nstr(SUM_G * M0, 13),
    "M_ratio": {k: nstr(mpf(v) / M0, 16) for k, v in RAW["mass_MeV"].items()},
}

# §5 跨量子：b／t 之 E 等分與比值、以及 ε-容差
MR = {k: mpf(v) / M0 for k, v in RAW["mass_MeV"].items()}
out["cross_quantum"] = {
    "b_over_28p5": nstr(MR["b"] / mpf("28.5"), 8),
    "t_over_28p5": nstr(MR["t"] / mpf("28.5"), 8),
    "eps_tol_h_t": nstr(mpf("24.898076881069") * EPS, 8),
    "eps_tol_h_b": nstr(mpf("30.184122161227") * EPS, 8),
    "b_E_split": nstr(MR["b"] / 2, 13),
    "t_E_split": nstr(MR["t"] / 69, 13),
}
# §6 M2 交叉引用之投影量（f_proj 由 M2 供；此處只落其結構衍生 ‖P²−P‖）
FPROJ = mpf("0.771960195963")
out["cross_record_projection"] = {
    "f_proj_source": "M2 §1（結構量；本記錄不重算）",
    "f_proj": nstr(FPROJ, 13),
    "P2_minus_P": nstr(FPROJ * (1 - FPROJ), 13),
}


# §7 判別力相關之衍生純量（文檔引用但未落盤者）
import itertools as _it
MRb = {k: mpf(v) / M0 for k, v in RAW["mass_MeV"].items()}
# (a) γ₁ + γ₂
out["gamma_sum_1_2"] = nstr(GAMMA[0] + GAMMA[1], 11)
# (b) partial 被迫：min_k |Σ_{n≤k}γ_n − 28.5| / 28.5
S = [mpf(0)]
for g in GAMMA:
    S.append(S[-1] + g)
_devs = [(abs(S[k] - mpf("28.5")) / mpf("28.5"), k) for k in range(len(S))]
best = min(_devs)
out["partial_forced"] = {"min_dev": nstr(best[0], 8), "nearest_k": best[1],
                        "min_dev_abs": nstr(best[0] * mpf("28.5"), 8)}
# (c) s、τ 之最佳編碼 dev：MITM 最近和（禁全枚舉；k*=19 之 C(44,19) 不可枚舉）
_half = ND // 2
_T = []
for _lo, _hi in ((0, _half), (_half, ND)):
    _ss, _zz = [[mpf(0)]], [[0]]
    for _m in range(_lo, _hi):
        _ss = _ss + [[v + GAMMA[_m] for v in _ss[-1]]]
        _zz = _zz + [[z + 1 for z in _zz[-1]]]
    _flat = [(float(_ss[i][j]), _zz[i][j]) for i in range(len(_ss)) for j in range(len(_ss[i]))]
    _T.append([sorted([v for v, z in _flat if z == k]) for k in range(0, _hi - _lo + 1)])
_A, _B = _T

def nearest_dev(nm, k):
    import bisect
    t = float(mpf(RAW["mass_MeV"][nm]) / M0)
    best = None
    for ka in range(0, min(k, len(_A) - 1) + 1):
        kb = k - ka
        if kb < 0 or kb >= len(_B):
            continue
        for x in _A[ka]:
            j = bisect.bisect_left(_B[kb], t - x)
            for jj in (j - 1, j, j + 1):
                if 0 <= jj < len(_B[kb]):
                    d = abs(x + _B[kb][jj] - t) / t
                    if best is None or d < best:
                        best = d
    return best

out["best_dev"] = {"s": nstr(mpf(repr(nearest_dev("s", 3))), 8),
                   "tau": nstr(mpf(repr(nearest_dev("tau", 19))), 8)}

(ROOT / "data/16_reference_values.json").write_text(
    json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")

checks = []
checks.append(("λ_max(1) = γ₄₄ = 4", abs(LAM[1] - 4) < mpf("1e-35")))
checks.append(("λ_max(88) 單調遞增", all(LAM[k] < LAM[k + 1] for k in range(1, ND))))
checks.append(("Σγ = 90（精確）", abs(SUM_G - 90) < mpf("1e-35")))
checks.append(("λ_max(18) < m_τ/M₀ ≤ λ_max(19)",
               LAM[18] < MR["tau"] <= LAM[19]))
for nm, ok in checks:
    print(f"[{'PASS' if ok else 'FAIL'}] {nm}")
n_pass = sum(1 for _, ok in checks if ok)
print(f"\nchecks {n_pass}/{len(checks)}  →  data/16_reference_values.json")
print("γ₂ =", out["gamma"]["2"], "| λ_max(18) =", out["lam_max"]["18"], "| λ_max(19) =", out["lam_max"]["19"])
print("90M₀ =", out["pool_capacity_MeV"], "| b/28.5 =", out["cross_quantum"]["b_over_28p5"])