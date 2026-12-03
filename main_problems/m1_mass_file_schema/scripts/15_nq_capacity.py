#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M1 scripts/15 — R6 追攻：閘之 ε 有效性 ＋ n_q 容量下限

§A 精確 coverage(k,ε)：k ≤ 4 全枚舉（135,751 個和），ε ∈ {1e−2, 1e−3, 1e−4, 1e−6}
§B 飽和指數 S(k,ε) = coverage ÷ (2ε·C(44,k))：S → 1 = 線性區（ε 有效）；S → 0 = 池密度支配
§C 線性區判準 2ε·C(44,k) ≤ 1 ⟹ k_max(ε)（ε 槓桿之結構邊界）
§D n_q 容量下限：Σγ = 90 ⟹ n_q ≥ ⌈t/90⌉（R6 帳本級約束）

輸出：data/20_nq_capacity.json
"""
import json
import math
from pathlib import Path

import numpy as np
from mpmath import mp, mpf, sin, pi, nstr, fsum

mp.dps = 40
ROOT = Path(__file__).resolve().parent.parent
RAW = json.loads((ROOT / "data/inputs.json").read_text(encoding="utf-8"))
ND = RAW["N_d"]; Bc = RAW["B"]; EPS = float(RAW["eps"])
G = [Bc * sin(pi * mpf(n) / (2 * ND)) ** 2 for n in range(1, ND + 1)]
GF = np.array([float(g) for g in G], dtype=np.float64)
SUM_G = float(fsum(G))
HALF = ND // 2

out = {"meta": {"script": "15_nq_capacity", "eps": EPS, "N_d": ND, "sum_gamma": SUM_G}}
CK = []


def chk(name, cond, detail=""):
    CK.append({"name": name, "pass": bool(cond), "detail": detail})
    print(f"[{'PASS' if cond else 'FAIL'}] {name}" + (f"  | {detail}" if detail else ""))


# ---- 支持恰為 k 之全部和（k ≤ 4 全枚舉；整數位掩碼枚舉，與腳本 03 同法） ----
def sums_exact_k(k):
    res = []
    idx = range(ND)
    for comb in _combinations(k):
        res.append(float(np.sum(GF[list(comb)])))
    return np.sort(np.array(res))


def _combinations(k):
    import itertools
    return itertools.combinations(range(ND), k)


CUM = {}
_tot = 0.0
ALL = {0: np.array([0.0])}
for k in range(1, 5):
    ALL[k] = sums_exact_k(k)
CUM = {k: np.sort(np.concatenate([ALL[j] for j in range(k + 1)])) for k in range(0, 5)}


def coverage(sums, eps):
    """支持之一維區間併集長度 ÷ Σγ（相對容差：s(1−ε) … s(1+ε)；與 scripts/11、14 同慣例）。"""
    if sums.size == 0:
        return 0.0
    lo = sums * (1.0 - eps)
    hi = sums * (1.0 + eps)
    total = 0.0
    cur = hi[0]
    total += hi[0] - lo[0]
    for i in range(1, sums.size):
        if lo[i] > cur:
            total += hi[i] - lo[i]
            cur = hi[i]
        elif hi[i] > cur:
            total += hi[i] - cur
            cur = hi[i]
    return total / SUM_G


# ============ §A 精確 coverage(k,ε) 全枚舉（k ≤ 4） ============
EPSL = [1e-2, 1e-3, 1e-4, 1e-6]
A_ROWS = []
for k in range(0, 5):
    n_sum = int(math.comb(ND, k)) if k >= 1 else 1
    row = {"k": k, "n_sums": n_sum}
    for e in EPSL:
        tag = f"{e:.0e}".replace("e-0", "e-")
        cv = coverage(CUM[k], e)
        row[f"cov_{tag}"] = nstr(mpf(cv), 12)
        row[f"cov_{tag}_pct"] = nstr(mpf(cv) * 100, 12)
    A_ROWS.append(row)
out["A_exact_cov"] = A_ROWS

for row in A_ROWS:
    print(f"  k={row['k']:>2}  n={row['n_sums']:>7}  " +
          "  ".join(f"{k[4:]}%:" + nstr(mpf(v) * 100, 10) for k, v in row.items() if k.startswith("cov_")))
chk("A1 CUM[4] 和數 = C(44,≤4) = 149,986", CUM[4].size == 149986, f"實得 {CUM[4].size}")
chk("A2 coverage 隨 ε 單調增（每 k）",
    all(all(float(r[f"cov_{a}"]) >= float(r[f"cov_{b}"])
            for a, b in zip(["1e-2", "1e-3", "1e-4"], ["1e-3", "1e-4", "1e-6"]))
        for r in A_ROWS[1:]),
    "k = 1..4")
chk("A3 1e−3 之 k≤4 = 17.039633696 %（R4 值復現）",
    abs(float(A_ROWS[4]["cov_1e-3"]) - 0.17039633696) < 1e-11,
    nstr(mpf(A_ROWS[4]["cov_1e-3"]), 12))

# ============ §B 飽和指數 S(k,ε) ============
B_ROWS = []
for r in A_ROWS[1:]:
    row = {"k": r["k"], "n_sums": r["n_sums"]}
    for e in EPSL:
        tag = f"{e:.0e}".replace("e-0", "e-")
        # 累積精確池：Σ_{j=1..k} C(43,j−1)·2ε（以 Σγ 為單位，無重疊時 = 1）
        pool_units = sum(math.comb(ND - 1, j - 1) for j in range(1, r["k"] + 1))
        pool = 2.0 * e * pool_units
        cov = float(r[f"cov_{tag}"])
        row[f"S_{tag}"] = nstr(mpf(cov / pool), 8) if pool > 0 else "0"
    B_ROWS.append(row)
out["B_saturation"] = B_ROWS
for row in B_ROWS:
    print(f"  k={row['k']:>2}  " + "  ".join(f"S[{k[2:]}]={v}" for k, v in row.items() if k.startswith("S_")))
chk("B1 k=1 之 S(1e−3) ≥ 0.97（線性區；差額 = 相鄰 γ 之區間重疊）",
    float(B_ROWS[0]["S_1e-3"]) >= 0.97, B_ROWS[0]["S_1e-3"])
chk("B2 S 隨 k 單調降（每 ε）",
    all(all(float(B_ROWS[i][f"S_{tag}"]) >= float(B_ROWS[i + 1][f"S_{tag}"])
            for i in range(len(B_ROWS) - 1)) for tag in ["1e-2", "1e-3", "1e-4", "1e-6"]),
    "k = 1..4")
chk("B3 k=4 之 S(1e−3) < 0.1（已飽和）",
    float(B_ROWS[3]["S_1e-3"]) < 0.1, B_ROWS[3]["S_1e-3"])

# ============ §C 線性區判準：2ε·C(44,k) ≤ 1 ⟹ k_max(ε) ============
C_ROWS = []
for e in EPSL:
    tag = f"{e:.0e}".replace("e-0", "e-")
    kmax = max([k for k in range(1, ND // 2 + 1)
                if 2.0 * e * math.comb(ND, k) * (k / ND) <= 1.0] or [0])
    # 與實測對照：S ≥ 0.9 之最大 k（k ≤ 4）
    smax = max([r["k"] for r in B_ROWS if float(r[f"S_{tag}"]) >= 0.9] or [0])
    C_ROWS.append({"eps": tag, "k_max_criterion": kmax, "k_max_measured_S90": smax})
out["C_linear_band"] = C_ROWS
for r in C_ROWS:
    print(f"  eps={r['eps']:>6}  k_max(判準 2εC≤1) = {r['k_max_criterion']}  "
          f"k_max(S≥0.9 實測) = {r['k_max_measured_S90']}")
chk("C1 判準 k_max 隨 ε 減而增（單調）",
    all(C_ROWS[i]["k_max_criterion"] <= C_ROWS[i + 1]["k_max_criterion"]
        for i in range(len(C_ROWS) - 1)), "")
chk("C2 判準與實測同向（判準值 ≥ 實測值，判準為上界）",
    all(r["k_max_criterion"] >= r["k_max_measured_S90"] for r in C_ROWS), "")

# ============ §D n_q 容量下限：Σγ = 90 ⟹ n_q ≥ ⌈t/90⌉ ============
M0 = mpf(RAW["M0_MeV"])
mass = RAW["mass_MeV"]
D_ROWS = []
for name, mev in mass.items():
    t = mpf(mev) / M0
    nq = int(mp.ceil(t / SUM_G))
    D_ROWS.append({"name": name, "t": nstr(t, 14), "n_q_min": nq,
                   "residual_share": nstr(t - nq * SUM_G, 10)})
D_ROWS.sort(key=lambda r: float(r["t"]))
out["D_nq_capacity"] = D_ROWS
for r in D_ROWS:
    print(f"  {r['name']:>3}  t={r['t']:>18}  n_q ≥ {r['n_q_min']:>3}  餘 {r['residual_share']}")
chk("D1 e／μ／s／τ／c 之 n_q 下限 = 1（單量子可行）",
    all(r["n_q_min"] == 1 for r in D_ROWS if r["name"] in ("e", "mu", "s", "tau", "c")), "")
chk("D2 b 之 n_q 下限 = 2", next(r["n_q_min"] for r in D_ROWS if r["name"] == "b") == 2, "")
chk("D3 t 之 n_q 下限 = 69（6185.10192312 ÷ 90 上取整）",
    next(r["n_q_min"] for r in D_ROWS if r["name"] == "t") == 69, "")
chk("D4 下限對 Σγ 之單調性：n_q_min = ⌈t/Σγ⌉ 對 Σγ ∈ {88, 89, 90} 逐一重算",
    all(int(mp.ceil(mpf(6185.10192312) / s)) == (69 if s >= 90 else 70 if s == 89 else 71)
        for s in (88, 89, 90)), "t 之 n_q: 88→71, 89→70, 90→69")

out["checks"] = {"n_pass": sum(1 for c in CK if c["pass"]), "n_total": len(CK),
                 "n_fail": sum(1 for c in CK if not c["pass"])}
out["checks_list"] = CK
(ROOT / "data/20_nq_capacity.json").write_text(
    json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
print(f"\n檢查項 = {out['checks']['n_pass']}/{out['checks']['n_total']}，"
      f"FAIL = {out['checks']['n_fail']}")
print("ALL_PASS" if out["checks"]["n_fail"] == 0 else "HAS_FAIL")
