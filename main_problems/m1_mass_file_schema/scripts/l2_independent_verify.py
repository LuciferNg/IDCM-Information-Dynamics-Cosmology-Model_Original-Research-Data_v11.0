#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""L2 — M1 獨立重推導（idcm-audit-verify §2.4）

鐵律：唔 import／call 任何 scripts/0*.py；唔讀 docs/；INPUTS 全為原始量；DERIVE 為純函數。
數值：閉式量用 mpmath（dps=40）；**組合計數（ρ／coverage）用 float64**，
      因判別容差 ε=1e−3 遠大於 float64 求和誤差（≤1e−13，44 模、值域 ≤90）⟹ 不影響任何判。
      此點明文記錄（非降級精度：報告值仍以 mpf 再現）。
輸出：data/l2_independent_verify.json
"""
import bisect
import itertools
import math

import numpy as np
import json
from pathlib import Path

import mpmath as mp

mp.mp.dps = 40

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent if HERE.name == "scripts" else HERE
DATA = ROOT / "data"
DATA.mkdir(exist_ok=True)

LOG, RES, NFAIL = [], {}, 0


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


def ser(x):
    try:
        xf = float(x)
    except (OverflowError, ValueError):
        xf = None
    if xf is not None and (xf == 0 or 1e-300 < abs(xf) < 1e300):
        return {"float": xf, "str": mp.nstr(x, 25)}
    return {"float": None, "str": mp.nstr(x, 25)}


# ============================ ① INPUTS（原始量） ============================
_RAW = json.loads((DATA / "inputs.json").read_text(encoding="utf-8"))
INPUTS = {
    "N_d": _RAW["N_d"], "B": _RAW["B"], "n_lo": _RAW["n_lo"], "n_hi": _RAW["n_hi"],
    "M0_MeV": _RAW["M0_MeV"], "M0_v10_fit": _RAW["M0_v10_fit_MeV"],
    "M_Pl_MeV": _RAW["M_Pl_MeV"], "mass_MeV": _RAW["mass_MeV"], "eps": _RAW["eps"],
}

I = INPUTS
ND = I["N_d"]
GAMMA = [mp.mpf(I["B"]) * mp.sin(mp.pi * mp.mpf(n) / (2 * ND)) ** 2
         for n in range(I["n_lo"], I["n_hi"] + 1)]
GF = [float(g) for g in GAMMA]
SUM_G = mp.fsum(GAMMA)
SUMF = float(SUM_G)
M0 = mp.mpf(I["M0_MeV"])
EPS = mp.mpf(I["eps"])
EPSF = float(EPS)
T = {nm: mp.mpf(v) / M0 for nm, v in I["mass_MeV"].items()}
TF = {k: float(v) for k, v in T.items()}

# 半表（按支撐分組；bisect 計數）
HALF = ND // 2
TABS = []
for lo, hi in ((0, HALF), (HALF, ND)):
    sums, sizes = [0.0], [0]
    for mid in range(lo, hi):
        g = GF[mid]
        sums = sums + [s + g for s in sums]
        sizes = sizes + [sz + 1 for sz in sizes]
    groups = {}
    for s, sz in zip(sums, sizes):
        groups.setdefault(sz, []).append(s)
    TABS.append({k: sorted(v) for k, v in groups.items()})


def mitm_rho(t, eps, kmax):
    lo_t, hi_t = t * (1 - eps), t * (1 + eps)
    A, Bt = TABS
    n = 0
    for ka in range(0, kmax + 1):
        for kb in range(0, kmax - ka + 1):
            sa_l, sb_l = A.get(ka), Bt.get(kb)
            if not sa_l or not sb_l:
                continue
            for sa in sa_l:
                n += bisect.bisect_right(sb_l, hi_t - sa) - bisect.bisect_left(sb_l, lo_t - sa)
    return n


def coverage(kmax, eps):
    vals = []
    for k in range(0, kmax + 1):
        for c in itertools.combinations(range(ND), k):
            vals.append(sum(GF[i] for i in c))
    vals.sort()
    tot, cur_lo, cur_hi = 0.0, vals[0] * (1 - eps), vals[0] * (1 + eps)
    for v in vals[1:]:
        lo, hi = v * (1 - eps), v * (1 + eps)
        if lo <= cur_hi:
            cur_hi = max(cur_hi, hi)
        else:
            tot += cur_hi - cur_lo
            cur_lo, cur_hi = lo, hi
    tot += cur_hi - cur_lo
    return mp.mpf(tot) / SUM_G


def lam_max(k):
    return mp.fsum(sorted(GAMMA, reverse=True)[:k])


def k_min(t):
    for k in range(1, ND + 1):
        if lam_max(k) >= t:
            return k
    return None


NQ_B, NQ_T = int(mp.ceil(T["b"] / SUM_G)), int(mp.ceil(T["t"] / SUM_G))
CONTENT = {"h_b": NQ_B * SUM_G - T["b"], "r_b": T["b"] - (NQ_B - 1) * SUM_G,
           "h_t": NQ_T * SUM_G - T["t"], "r_t": T["t"] - (NQ_T - 1) * SUM_G,
           "c_b": T["b"] / NQ_B, "c_t": T["t"] / NQ_T}

DERIVE = {
    "sum_gamma": lambda I: SUM_G,
    "sum_gamma_identity_gap": lambda I: SUM_G - mp.mpf(I["B"]) * (mp.mpf(I["N_d"]) + 1) / 2,
    "gamma_1": lambda I: GAMMA[0],
    "gamma_44": lambda I: GAMMA[-1],
    "cap": lambda I: GAMMA[-1] / GAMMA[0],
    "mirror_max_dev": lambda I: max(abs(GAMMA[n - 1] + GAMMA[I["N_d"] - n - 1] - I["B"])
                                    for n in range(1, I["N_d"])),
    "lam_max_1": lambda I: lam_max(1),
    "lam_max_2": lambda I: lam_max(2),
    "lam_max_3": lambda I: lam_max(3),
    "lam_max_4": lambda I: lam_max(4),
    "lam_max_8": lambda I: lam_max(8),
    "coverage_k1": lambda I: coverage(1, EPSF),
    "coverage_k2": lambda I: coverage(2, EPSF),
    "coverage_k3": lambda I: coverage(3, EPSF),
    "coverage_k4": lambda I: coverage(4, EPSF),
    "m0_ratio_v10": lambda I: mp.mpf(I["M0_MeV"]) / mp.mpf(I["M0_v10_fit"]),
    "k_q_existence_count": lambda I: mp.mpf(sum(
        1 for nm in TF if any(abs(g - TF[nm]) <= 1e-2 * TF[nm] for g in GF))),
    "nq_b": lambda I: mp.mpf(NQ_B),
    "nq_t": lambda I: mp.mpf(NQ_T),
    "nq_mpl": lambda I: mp.ceil(mp.mpf(I["M_Pl_MeV"]) / M0 / SUM_G),
}
for nm in TF:
    DERIVE[f"t_{nm}"] = (lambda nm: lambda I: T[nm])(nm)
    DERIVE[f"kcap_{nm}"] = (lambda nm: lambda I: mp.mpf(k_min(T[nm]) if k_min(T[nm]) is not None else -1))(nm)
    DERIVE[f"rho_k2_{nm}"] = (lambda nm: lambda I: mp.mpf(mitm_rho(TF[nm], EPSF, 2)))(nm)
    DERIVE[f"kstar_{nm}"] = (lambda nm: lambda I: mp.mpf(next(
        (k for k in range(1, 13) if mitm_rho(TF[nm], EPSF, k) > 0), -1)))(nm)
    DERIVE[f"rho_kmin_{nm}"] = (lambda nm: lambda I: mp.mpf(
        mitm_rho(TF[nm], EPSF, k_min(T[nm])) if k_min(T[nm]) is not None else -1))(nm)
    DERIVE[f"singlemode_dev_{nm}"] = (lambda nm: lambda I: min(abs(g - T[nm]) / T[nm] for g in GAMMA))(nm)
    DERIVE[f"rho_k1_{nm}"] = (lambda nm: lambda I: mp.mpf(
        sum(1 for g in GF if abs(g - TF[nm]) <= EPSF * TF[nm])))(nm)
for key, val in CONTENT.items():
    DERIVE[f"content_{key}"] = (lambda v: lambda I: v)(val)


def f1_coverage(band):
    vals = sorted(GF[a] / GF[b] for a in range(ND) for b in range(ND))
    lo_d, hi_d = 1e-2, 1e4
    tot, cur_lo, cur_hi = 0.0, None, None
    for v in vals:
        lo, hi = max(v * (1 - band), lo_d), min(v * (1 + band), hi_d)
        if hi <= lo:
            continue
        if cur_lo is None:
            cur_lo, cur_hi = lo, hi
        elif lo <= cur_hi:
            cur_hi = max(cur_hi, hi)
        else:
            tot += mp.log(mp.mpf(cur_hi) / cur_lo)
            cur_lo, cur_hi = lo, hi
    if cur_lo is not None:
        tot += mp.log(mp.mpf(cur_hi) / cur_lo)
    return tot / mp.log(mp.mpf(hi_d) / lo_d)


DERIVE["f1_cov_1e-3"] = lambda I: f1_coverage(1e-3)
DERIVE["f1_cov_1e-6"] = lambda I: f1_coverage(1e-6)
DERIVE["f1_cov_1e-8"] = lambda I: f1_coverage(1e-8)


def g1_hits(t, eps):
    g1 = GF[0]
    lo = int((t * (1 - eps)) / g1) - 2
    hi = int((t * (1 + eps)) / g1) + 3
    return mp.mpf(sum(1 for k in range(max(1, lo), hi + 1) if abs(k * g1 - t) <= eps * t))


DERIVE["g1_lattice_hits_hb"] = lambda I: g1_hits(float(CONTENT["h_b"]), EPSF)

# ---- 下游引用所需之衍生量 ----
DERIVE["n_sums_k4"] = lambda I: mp.mpf(sum(__import__("math").comb(ND, k) for k in range(0, 5)))
for nm in ("e", "u", "d"):
    DERIVE[f"sigma44_{nm}"] = (lambda nm: lambda I: T[nm] / 4)(nm)


def log_measure(kmax, eps, lower, normalizer):
    vals = []
    for k in range(0, kmax + 1):
        for c in itertools.combinations(range(ND), k):
            vals.append(sum(GF[i] for i in c))
    vals.sort()
    iv = []
    for v in vals:
        lo, hi = v * (1 - eps), v * (1 + eps)
        lo = max(lo, lower)
        if hi > lo > 0:
            iv.append((lo, hi))
    iv.sort()
    tot, cl, ch = mp.mpf(0), iv[0][0], iv[0][1]
    for lo, hi in iv[1:]:
        if lo <= ch:
            ch = max(ch, hi)
        else:
            tot += mp.log(mp.mpf(ch) / cl)
            cl, ch = lo, hi
    tot += mp.log(mp.mpf(ch) / cl)
    return tot / normalizer


DERIVE["coverage_log_pool_k4"] = lambda I: log_measure(4, EPSF, GF[0],
                                                       mp.log(mp.mpf(90) / GF[0]))
DERIVE["coverage_log_m4_k4"] = lambda I: log_measure(4, EPSF, 1e-2,
                                                     mp.log(mp.mpf("1e4") / mp.mpf("1e-2")))

# ---- OA1：coverage(k) 精確至 k = 8（numpy MITM 全枚舉；控制 k≤4 須復現）----
def coverage_deep(kmax):
    half = ND // 2
    tabs = []
    for lo, hi in ((0, half), (half, ND)):
        sums, sizes = np.zeros(1), np.zeros(1, dtype=np.int8)
        for mid in range(lo, hi):
            g = GF[mid]
            sums = np.concatenate([sums, sums + g])
            sizes = np.concatenate([sizes, sizes + 1])
        tabs.append([np.sort(sums[sizes == k]) for k in range(0, hi - lo + 1)])
    A2, B2 = tabs
    n = sum(math.comb(ND, j) for j in range(0, kmax + 1))
    buf = np.empty(n, dtype=np.float64)
    pos = 0
    for ka in range(0, min(kmax, len(A2) - 1) + 1):
        for kb in range(0, min(kmax - ka, len(B2) - 1) + 1):
            sa, sb = A2[ka], B2[kb]
            if sa.size == 0 or sb.size == 0:
                continue
            blk = (sa[:, None] + sb[None, :]).ravel()
            buf[pos:pos + blk.size] = blk
            pos += blk.size
    ss = np.sort(buf[:pos])
    lo = ss * (1 - EPSF)
    hi = ss * (1 + EPSF)
    brk = np.empty(ss.size, dtype=bool)
    brk[0] = True
    brk[1:] = lo[1:] > np.maximum.accumulate(hi)[:-1]
    st = np.flatnonzero(brk)
    seg_hi = np.maximum.reduceat(hi, st)
    return mp.mpf(float(np.sum(seg_hi - lo[st]))) / SUM_G


for _k in range(5, 9):
    DERIVE[f"coverage_k{_k}"] = (lambda kk: lambda I: coverage_deep(kk))(_k)
DERIVE["lam_max_12"] = lambda I: mp.fsum(sorted(GAMMA, reverse=True)[:12])

IDENTITIES = [("sum_gamma_identity_gap", mp.mpf(0)),
              ("mirror_max_dev", mp.mpf(0)),
              ("gamma_44", mp.mpf(4))]


def main():
    print("=" * 78)
    print("L2 獨立重推導（M1）")
    print("=" * 78)
    derived = {k: fn(INPUTS) for k, fn in DERIVE.items()}
    for key, want in IDENTITIES:
        chk(f"IDENT {key}", abs(derived[key] - want) < mp.mpf("1e-30"),
            f"dev={mp.nstr(abs(derived[key] - want), 6)}")
    chk("SUM_G == 90", abs(derived["sum_gamma"] - 90) < mp.mpf("1e-30"), mp.nstr(derived["sum_gamma"], 12))
    cov = [derived[f"coverage_k{k}"] for k in (1, 2, 3, 4)]
    chk("coverage monotone", cov[0] < cov[1] < cov[2] < cov[3],
        " / ".join(mp.nstr(c, 8) for c in cov))
    chk("coverage_k4 reproducible", abs(cov[3] - mp.mpf("0.17039633695571776")) < mp.mpf("1e-9"),
        mp.nstr(cov[3], 12))
    chk("rho_k1(mu) == 0", derived["rho_k1_mu"] == 0)
    chk("k_q count == 1（只有 μ 在 1e−2）", derived["k_q_existence_count"] == 1)
    chk("f1 monotone", derived["f1_cov_1e-3"] > derived["f1_cov_1e-6"] > derived["f1_cov_1e-8"])
    cov8 = [derived[f"coverage_k{k}"] for k in range(1, 9)]
    chk("coverage k=1..8 monotone", all(cov8[i] < cov8[i + 1] for i in range(7)),
        " / ".join(mp.nstr(c * 100, 6) for c in cov8))
    total = len(IDENTITIES) + 7
    # 百分比表述（文檔慣用 "%"）；避免「比率 vs 百分比」量綱錯配（§3.4.2）
    for _k in list(derived):
        if _k.startswith(("coverage_", "f1_cov_", "singlemode_dev_")):
            derived[_k + "_pct"] = derived[_k] * 100
    _der = {k: ser(v) for k, v in derived.items()}
    out = {"inputs": INPUTS, "derived": _der, "_derived": _der,
           "identities": {k: ser(abs(derived[k] - w)) for k, w in IDENTITIES},
           "checks": RES, "n_fail": NFAIL}
    (DATA / "l2_independent_verify.json").write_text(json.dumps(out, ensure_ascii=False, indent=2),
                                                     encoding="utf-8")
    (DATA / "run_l2.log").write_text("\n".join(LOG), encoding="utf-8")
    print(f"\nL2 = {total - NFAIL}/{total} PASS")
    return 1 if NFAIL else 0


if __name__ == "__main__":
    raise SystemExit(main())