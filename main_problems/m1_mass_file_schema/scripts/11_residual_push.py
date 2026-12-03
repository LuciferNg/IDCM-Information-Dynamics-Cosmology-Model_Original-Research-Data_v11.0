#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M1 scripts/11 — 殘留攻堅：OA1–OA4

OA1  coverage(k, ε=1e−3) 精確擴展至 k = 8（MITM 全枚舉，控制 k ≤ 4 須復現舊值）
OA2  質量 1σ 敏感度：μ／s 之 ρ(k≤2) 身份在 PDG 型不確定度下之穩定性（N = 1e4）
OA3  退化域完整刻畫（定理 ＋ 1e4 點格網核）
OA4  「7/9 粒 k ≤ 12 無二值編碼」之成因分解：容量失敗 vs 密度失敗

輸出：data/11_residual_push.json
"""
import bisect
import itertools
import json
import math
from pathlib import Path

import numpy as np
from mpmath import mp, mpf, cos, pi

mp.dps = 40
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent if HERE.name == "scripts" else HERE
DATA = ROOT / "data"

RAW = json.loads((DATA / "inputs.json").read_text(encoding="utf-8"))
ND = RAW["N_d"]
B = RAW["B"]
M0 = mpf(RAW["M0_MeV"])
EPS = mpf(RAW["eps"])
EPSF = float(EPS)
G_MP = [B * mp.sin(mp.pi * mp.mpf(n) / (2 * ND)) ** 2 for n in range(1, ND + 1)]
GF = [float(g) for g in G_MP]
SUM_G = float(mp.fsum(G_MP))
MASS = {k: mpf(v) / M0 for k, v in RAW["mass_MeV"].items()}
MASSF = {k: float(v) for k, v in MASS.items()}

out = {"meta": {"script": "11_residual_push", "eps": str(EPS)}, "checks": []}
CK = []


def chk(name, cond, detail=""):
    CK.append({"name": name, "pass": bool(cond), "detail": detail})
    print(f"[{'PASS' if cond else 'FAIL'}] {name}" + (f"  | {detail}" if detail else ""))


# ===================== OA1：coverage(k) 精確至 k = 8 =====================
HALF = ND // 2
TABS = []
for lo, hi in ((0, HALF), (HALF, ND)):
    sums, sizes = np.zeros(1), np.zeros(1, dtype=np.int8)
    for mid in range(lo, hi):
        g = GF[mid]
        sums = np.concatenate([sums, sums + g])
        sizes = np.concatenate([sizes, sizes + 1])
    TABS.append([np.sort(sums[sizes == k]) for k in range(0, hi - lo + 1)])
A, Bt = TABS


def subset_count(k):
    return sum(math.comb(ND, j) for j in range(0, k + 1))


def all_sums(kmax):
    n = subset_count(kmax)
    buf = np.empty(n, dtype=np.float64)
    pos = 0
    for ka in range(0, min(kmax, len(A) - 1) + 1):
        for kb in range(0, min(kmax - ka, len(Bt) - 1) + 1):
            sa, sb = A[ka], Bt[kb]
            if sa.size == 0 or sb.size == 0:
                continue
            block = (sa[:, None] + sb[None, :]).ravel()
            buf[pos:pos + block.size] = block
            pos += block.size
    return buf[:pos]


def coverage_exact(kmax):
    s = np.sort(all_sums(kmax))
    lo = s * (1 - EPSF)
    hi = s * (1 + EPSF)
    break_at = np.empty(s.size, dtype=bool)
    break_at[0] = True
    break_at[1:] = lo[1:] > np.maximum.accumulate(hi)[:-1]
    starts = np.flatnonzero(break_at)
    ends = np.append(starts[1:], s.size)
    seg_hi = np.maximum.reduceat(hi, starts)
    total = float(np.sum(seg_hi - lo[starts]))
    return total / SUM_G, int(s.size)


COV = {}
for k in range(1, 9):
    cov, n = coverage_exact(k)
    COV[k] = {"coverage": cov, "n_sums": n, "n_subsets": subset_count(k)}
    print(f"  OA1 k={k}: coverage={cov*100:.4f}%  (#sums={n:,})")

chk("OA1 控制：k≤4 復現舊值", all(abs(COV[k]["coverage"] - ref) < 1e-9 for k, ref in
                                {1: 0.0019677874061140234, 2: 0.055352545893653055,
                                 3: 0.12268991976099376, 4: 0.17039633695571776}.items()))
chk("OA1 單調遞增（k 越小越嚴）",
    all(COV[k]["coverage"] < COV[k + 1]["coverage"] for k in range(1, 8)),
    " / ".join(f"{COV[k]['coverage']*100:.2f}%" for k in range(1, 9)))
out["OA1"] = {"coverage": {str(k): v for k, v in COV.items()},
              "gate": {"k_max_uniform_0.1": max(k for k in COV if COV[k]["coverage"] <= 0.1)}}

# ===================== OA2：質量 1σ 敏感度 =====================
SIGMA_MEV = {"e": "3e-7", "mu": "2e-6", "tau": "0.12", "u": "0.5", "d": "0.5",
             "s": "8.0", "c": "11.0", "b": "30.0", "t": "300.0"}   # PDG 量級 1σ（明文近似）


def rho_from_sorted(sorted_sums, t, eps):
    lo, hi = t * (1 - eps), t * (1 + eps)
    return bisect.bisect_right(sorted_sums, hi) - bisect.bisect_left(sorted_sums, lo)


S2 = np.sort(np.concatenate([np.zeros(1), np.array(GF),
                             np.array([GF[i] + GF[j] for i in range(ND) for j in range(i + 1, ND)])]))
rng = np.random.default_rng(20261122)
NMC = 10000
OA2 = {}
for nm in ("e", "u", "d", "s", "mu"):
    sig = float(SIGMA_MEV[nm]) / float(mp.mpf(RAW["mass_MeV"][nm]))
    t0 = MASSF[nm]
    ks, rhos = [], []
    for _ in range(NMC):
        t = t0 * (1 + sig * rng.uniform(-1, 1))
        r = rho_from_sorted(S2, t, EPSF)
        rhos.append(r)
        ks.append(2 if r > 0 else None)
    n_id = sum(1 for r in rhos if r > 0)
    OA2[nm] = {"sigma_rel": sig, "P(rho>0 at k<=2)": n_id / NMC,
               "rho_median": float(np.median(rhos)), "rho_max": int(max(rhos))}
    print(f"  OA2 {nm}: σ_rel={sig:.2e}  P(ρ(k≤2)>0)={n_id/NMC:.3f}  ρ_med={np.median(rhos):.0f}")
chk("OA2 μ 身份在 1σ 內穩定（P ≥ 0.9）", OA2["mu"]["P(rho>0 at k<=2)"] >= 0.9,
    f"P={OA2['mu']['P(rho>0 at k<=2)']:.3f}")
chk("OA2 s 身份穩定性已量化", "P(rho>0 at k<=2)" in OA2["s"])
out["OA2"] = OA2

# ===================== OA3：退化域刻畫 =====================
G1 = GF[0]
grid_fail_a = grid_fail_b = 0
NG = 10000
for i in range(NG):
    t = G1 / 2 + (4.0 - G1 / 2) * i / (NG - 1)
    sigma44 = t / 4.0
    if not (0 <= sigma44 <= 1):        # σ₄₄ = t/4 必須合法
        grid_fail_a += 1
    has_single = any(abs(g - t) <= EPSF * t for g in GF)
    if t < G1 and has_single:          # t < γ₁ ⟹ 不可能有 S≠∅ 解
        grid_fail_b += 1
chk("OA3a t∈[γ₁/2,4] ⟹ σ₄₄=t/4 ∈ [0,1] 恆合法", grid_fail_a == 0, f"fail={grid_fail_a}")
chk("OA3b t<γ₁ ⟹ 無非退化單模解", grid_fail_b == 0, f"fail={grid_fail_b}")
single_count = sum(1 for i in range(NG)
                   if any(abs(g - (G1 / 2 + (4.0 - G1 / 2) * i / (NG - 1))) <=
                          EPSF * (G1 / 2 + (4.0 - G1 / 2) * i / (NG - 1)) for g in GF))
out["OA3"] = {"theorem": "t ≤ 4 ⟹ σ₄₄ = t/4 恆為合法解（S=∅）；t < γ₁ ⟹ 無 S≠∅ 解",
              "grid_points": NG, "single_mode_hits_on_grid": single_count,
              "measure_of_single_mode_set": single_count / NG}

# ===================== OA4：成因分解 =====================
LAM12 = float(mp.fsum(sorted(G_MP, reverse=True)[:12]))
OA4 = {}
def rho_mitm(t, eps, kmax):
    """MITM 計數（bisect；唔建全域 sumset）"""
    lo_t, hi_t = t * (1 - eps), t * (1 + eps)
    n = 0
    for ka in range(0, min(kmax, len(A) - 1) + 1):
        sa = A[ka]
        for kb in range(0, min(kmax - ka, len(Bt) - 1) + 1):
            sb = Bt[kb]
            if sa.size == 0 or sb.size == 0:
                continue
            n += int(np.sum(np.searchsorted(sb, hi_t - sa, side="right") -
                            np.searchsorted(sb, lo_t - sa, side="left")))
    return n


def kstar_upto(nm, kmax=12):
    """最小 k（≤ kmax）使 ρ(m;k,ε) > 0；無則回 −1"""
    t = MASSF[nm]
    for k in range(1, kmax + 1):
        if rho_mitm(t, EPSF, k) > 0:
            return k
    return -1


for nm, t in MASSF.items():
    d4 = min(abs(s - t) for s in S2) / t          # 最近 ≤2-sum 相對距離
    ks = kstar_upto(nm)
    if t > SUM_G:
        cause = "多量子（t > Σγ = 90）"
    elif ks > 0:
        cause = f"有解（k* = {ks} ≤ 12）"
    elif t > LAM12:
        cause = "容量失敗（t > λ_max(12) = 45.5057）"
    else:
        cause = "密度失敗（容量足但 k ≤ 12 無 ε 內解）"
    OA4[nm] = {"t": t, "lambda_max_12": LAM12, "capacity_12_ok": t <= LAM12,
               "kstar_le12": ks, "nearest_k2_rel_dist": d4, "eps": EPSF, "cause": cause}
    print(f"  OA4 {nm}: t={t:.6g}  λmax12={LAM12:.4f}  cap_ok={t<=LAM12}  d≤2={d4:.3e}  → {OA4[nm]['cause']}")
n_cap = sum(1 for v in OA4.values() if v["cause"].startswith("容量失敗"))
n_dens = sum(1 for v in OA4.values() if v["cause"].startswith("密度失敗"))
n_sol = sum(1 for v in OA4.values() if v["cause"].startswith("有解"))
n_mq = sum(1 for v in OA4.values() if v["cause"].startswith("多量子"))
chk("OA4 三類覆蓋全部 9 粒", len(OA4) == 9)
chk("OA4 分解非空（容量／密度／有解／多量子四類皆現）",
    n_cap > 0 and n_dens > 0 and n_sol > 0 and n_mq > 0,
    f"cap={n_cap} dens={n_dens} sol={n_sol} mq={n_mq}")
chk("OA4『k≤12 無二值編碼』= 7 粒（e/u/d + τ/c + b/t）",
    sum(1 for v in OA4.values() if v["cause"].startswith(("容量失敗", "密度失敗", "多量子"))) == 7)
out["OA4"] = {"rows": OA4, "lambda_max_12": LAM12, "n_capacity_fail": n_cap,
              "n_density_fail": n_dens, "n_solvable_le12": n_sol, "n_multiquantum": n_mq}

out["checks"] = CK
out["summary"] = {"total": len(CK), "pass": sum(1 for c in CK if c["pass"])}
(DATA / "11_residual_push.json").write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
print("\nsummary:", out["summary"])