#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M1 scripts/13 — 殘留攻堅第二輪（R4）

§A 重粒子之最小支撐 k* 與 ρ(k*)：c、τ（原判「k≤12 無編碼」之後續 — 有冇唯一編碼？）
§B M₀ 掃描：判別力梯度之 M₀ 依賴（M19 之加嚴由單模推廣至梯度）
§C coverage(k, ε) 之 ε 依賴（ε = 1e−3 / 1e−4 / 1e−6；k ≤ 8）

輸出：data/18_residual_push2.json
"""
import bisect
import json
import math
from pathlib import Path

import numpy as np
from mpmath import mp, mpf, sin, pi, nstr, fsum

mp.dps = 40
ROOT = Path(__file__).resolve().parent.parent
RAW = json.loads((ROOT / "data/inputs.json").read_text(encoding="utf-8"))
ND = RAW["N_d"]
Bc = RAW["B"]
M0 = mpf(RAW["M0_MeV"])
EPS = mpf(RAW["eps"])
EPSF = float(EPS)
G = [Bc * sin(pi * mpf(n) / (2 * ND)) ** 2 for n in range(1, ND + 1)]
GF = [float(g) for g in G]
SUM_G = float(fsum(G))
MASS = {k: mpf(v) for k, v in RAW["mass_MeV"].items()}

# 半表：按支撐大小分組（浮點，供 bisect 計數）
HALF = ND // 2
TAB = []
for lo, hi in ((0, HALF), (HALF, ND)):
    sums, sizes = np.zeros(1), np.zeros(1, dtype=np.int8)
    for mid in range(lo, hi):
        g = GF[mid]
        sums = np.concatenate([sums, sums + g])
        sizes = np.concatenate([sizes, sizes + 1])
    TAB.append([np.sort(sums[sizes == k]) for k in range(0, hi - lo + 1)])
A, B = TAB

out = {"meta": {"script": "13_residual_push2", "eps": str(EPS), "N_d": ND}}
CK = []


def chk(name, cond, detail=""):
    CK.append({"name": name, "pass": bool(cond), "detail": detail})
    print(f"[{'PASS' if cond else 'FAIL'}] {name}" + (f"  | {detail}" if detail else ""))


def rho_mitm(t, eps, kmax):
    lo_t, hi_t = t * (1 - eps), t * (1 + eps)
    n = 0
    for ka in range(0, min(kmax, len(A) - 1) + 1):
        sa = A[ka]
        for kb in range(0, min(kmax - ka, len(B) - 1) + 1):
            sb = B[kb]
            if sa.size == 0 or sb.size == 0:
                continue
            n += int(np.sum(np.searchsorted(sb, hi_t - sa, side="right") -
                            np.searchsorted(sb, lo_t - sa, side="left")))
    return n


def kstar(t, eps, kmax=25):
    for k in range(1, kmax + 1):
        if rho_mitm(t, eps, k) > 0:
            return k
    return -1


# ===================== §A 重粒子 k* 與 ρ(k*) =====================
SEC_A = {}
for nm in ("c", "tau", "b", "t"):
    t = float(MASS[nm] / M0)
    if t > SUM_G:
        # 多量子：本層無有意義之 k*（需 n_q 次乘性作用，見 docs/06）
        SEC_A[nm] = {"t": repr(t), "t_units": nstr(mpf(repr(t)), 12),
                     "regime": "多量子（t > Σγ = 90）", "kstar": None, "rho": None}
        print(f"  §A {nm}: t={t:.6g} > Σγ ⟹ 多量子，無 k*")
        continue
    ks = kstar(t, EPSF, kmax=25)
    r = rho_mitm(t, EPSF, ks) if ks > 0 else 0
    SEC_A[nm] = {"t": repr(t), "t_units": nstr(mpf(repr(t)), 12), "regime": "單量子",
                 "kstar": ks, "rho": int(r), "unique": r == 1,
                 "lam_max_kstar": nstr(4 * ks - fsum(G[:ks - 1]), 12)}
    print(f"  §A {nm}: t={t:.10g}  k*={ks}  ρ(k*)={r}  λ_max(k*)={nstr(4*ks - fsum(G[:ks-1]), 10)}")
chk("§A c 之 k* = 13（與容量式預言一致）", SEC_A["c"]["kstar"] == 13, f"k*={SEC_A['c']['kstar']}")
chk("§A τ 之 k* = 19", SEC_A["tau"]["kstar"] == 19, f"k*={SEC_A['tau']['kstar']}")
chk("§A c 之 ρ(k*=13) 與判別力梯度值 4285 一致", SEC_A["c"]["rho"] == 4285, f"ρ={SEC_A['c']['rho']}")
chk("§A τ 之 ρ(k*=19) 與梯度值 513 一致", SEC_A["tau"]["rho"] == 513, f"ρ={SEC_A['tau']['rho']}")
chk("§A c、τ 之編碼皆高度退化（ρ ≫ 1 ⟹ 非唯一）",
    SEC_A["c"]["rho"] > 1 and SEC_A["tau"]["rho"] > 1,
    f"c ρ={SEC_A['c']['rho']}, τ ρ={SEC_A['tau']['rho']}")
out["A_heavy"] = SEC_A

# ===================== §B M₀ 掃描（判別力梯度之 M₀ 依賴） =====================
SCAN = [0.80 + 0.45 * i / 199 for i in range(200)]
SEC_B = {}
for nm in ("mu", "s", "e", "u", "d"):
    rows = []
    for fac in SCAN:
        t = float(MASS[nm] / (M0 * mpf(repr(fac))))
        ks = kstar(t, EPSF, kmax=6)
        rows.append((fac, ks, rho_mitm(t, EPSF, ks) if ks > 0 else 0))
    ok = [(f, k) for f, k, r in rows if k > 0]
    SEC_B[nm] = {
        "n_points": len(SCAN),
        "n_coded": len(ok),
        "kstar_values": sorted({k for _, k in ok}),
        "fac_min": (min(f for f, _ in ok) if ok else None),
        "fac_max": (max(f for f, _ in ok) if ok else None),
        "nominal_kstar": SEC_B.get(nm, {}).get("nominal_kstar"),
    }
    print(f"  §B {nm}: 有解點數 {len(ok)}/{len(SCAN)}  k*∈{SEC_B[nm]['kstar_values']}  "
          f"fac∈[{SEC_B[nm]['fac_min']}, {SEC_B[nm]['fac_max']}]")
chk("§B μ 之編碼在 M₀ ±20 % 內穩（有解點 ≥ 半數）",
    SEC_B["mu"]["n_coded"] >= 100, f"{SEC_B['mu']['n_coded']}/200")
chk("§B μ、s 之「存否」在 M₀ ±20 % 內穩定（皆 200/200）",
    SEC_B["mu"]["n_coded"] == 200 and SEC_B["s"]["n_coded"] == 200,
    f"μ {SEC_B['mu']['n_coded']}/200, s {SEC_B['s']['n_coded']}/200")
chk("§B 但 k* 非 M₀-free（μ 取 ≥2 值、s 取 ≥2 值）",
    len(SEC_B["mu"]["kstar_values"]) >= 2 and len(SEC_B["s"]["kstar_values"]) >= 2,
    f"μ k*∈{SEC_B['mu']['kstar_values']}, s k*∈{SEC_B['s']['kstar_values']}")
chk("§B 退化粒子（e/u/d）之命中點稀疏（< 10 %）",
    all(SEC_B[nm]["n_coded"] < 20 for nm in ("e", "u", "d")),
    f"e {SEC_B['e']['n_coded']}, u {SEC_B['u']['n_coded']}, d {SEC_B['d']['n_coded']}")
out["B_M0_scan"] = {"scan_range": [SCAN[0], SCAN[-1]], "rows": SEC_B}

# ===================== §C coverage(k, ε) 之 ε 依賴 =====================
def all_sums(kmax):
    n = sum(math.comb(ND, j) for j in range(0, kmax + 1))
    buf = np.empty(n, dtype=np.float64)
    pos = 0
    for ka in range(0, min(kmax, len(A) - 1) + 1):
        for kb in range(0, min(kmax - ka, len(B) - 1) + 1):
            sa, sb = A[ka], B[kb]
            if sa.size == 0 or sb.size == 0:
                continue
            blk = (sa[:, None] + sb[None, :]).ravel()
            buf[pos:pos + blk.size] = blk
            pos += blk.size
    return np.sort(buf[:pos])


SEC_C = {}
for k in range(1, 9):
    s = all_sums(k)
    row = {}
    for eps in (1e-3, 1e-4, 1e-6):
        lo = s * (1 - eps)
        hi = s * (1 + eps)
        brk = np.empty(s.size, dtype=bool)
        brk[0] = True
        brk[1:] = lo[1:] > np.maximum.accumulate(hi)[:-1]
        st = np.flatnonzero(brk)
        seg_hi = np.maximum.reduceat(hi, st)
        _cov = float(np.sum(seg_hi - lo[st])) / SUM_G
        row[f"{eps:.0e}"] = _cov
        row[f"{eps:.0e}_pct"] = nstr(mpf(repr(_cov)) * 100, 9)
    SEC_C[k] = row
    print(f"  §C k={k}: " + "  ".join(f"ε={e}: {v*100:.4f}%" for e, v in row.items() if not e.endswith("_pct")))
chk("§C ε 越小 coverage 越窄（單調）",
    all(SEC_C[k]["1e-03"] > SEC_C[k]["1e-04"] > SEC_C[k]["1e-06"] for k in range(1, 9)))
chk("§C 閘位置：uniform ε=1e−3 仍只到 k=2", SEC_C[2]["1e-03"] <= 0.1 < SEC_C[3]["1e-03"])
chk("§C ε=1e−6 把閘位置由 k=2 推至 k=4（2.13 %）",
    SEC_C[4]["1e-06"] <= 0.05 and SEC_C[5]["1e-06"] > 0.05,
    f"k=4 {SEC_C[4]['1e-06']*100:.4f}% ／ k=5 {SEC_C[5]['1e-06']*100:.4f}%")
chk("§C 但對高支撐無效：ε=1e−6 時 k=8 仍 28.72 %（k 與 ε 非可互換）",
    SEC_C[8]["1e-06"] > 0.25, f"{SEC_C[8]['1e-06']*100:.4f}%")
out["C_eps_dependence"] = {str(k): v for k, v in SEC_C.items()}

out["checks"] = CK
out["summary"] = {"total": len(CK), "pass": sum(1 for c in CK if c["pass"])}
(ROOT / "data/18_residual_push2.json").write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
print("\nsummary:", out["summary"])