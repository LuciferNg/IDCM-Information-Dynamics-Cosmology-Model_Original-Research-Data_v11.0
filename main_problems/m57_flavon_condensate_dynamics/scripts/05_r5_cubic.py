#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M57 R5 — Z2（含三次之完整位能）＋ Z3（無熱浴分支）
====================================================
預註冊 docs/09_r5_prereg.md（Z2-P1..P3 / Z3-P1 / D1..D3）

閘：
  Y1  三次不變量基底維數 = 2（對 R1 之 n₃ = 2）
  Y2  軸上 C_k 之精確值（判「不全為 0」）
  Y3  三次項之 ± 不對稱：軸上 t<0 與 t>0 之能量不同
  Y4  網格掃描：軸以外之型會否奪得全域極小 ⟹ R2「恰兩型」之穩健性
  Y5  Z3 陳述已寫入（不需機核）
"""

import json
import os
import itertools
from fractions import Fraction

import numpy as np

import m57lib as L

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")
LOGS = os.path.join(ROOT, "logs")

GATES, LOG = [], []


def log(*a):
    s = " ".join(str(x) for x in a)
    print(s)
    LOG.append(s)


def gate(name, ok, detail=""):
    GATES.append((name, bool(ok), detail))
    log(f"[{'PASS' if ok else 'FAIL'}] {name}" + (f" — {detail}" if detail else ""))
    return ok


DIM = L.DIM
R5 = L.R5

# ══════════════════════════════════════════════════════════════════
# 1. 三次不變量基底（Sym³ 之像）
# ══════════════════════════════════════════════════════════════════
tot = None
basis3 = None
for k in range(60):
    Mk, basis3 = L.sym_power_mat(R5[k], 3)
    if tot is None:
        tot = [[Fraction(0)] * len(basis3) for _ in range(len(basis3))]
    for i in range(len(basis3)):
        for j in range(len(basis3)):
            tot[i][j] += Mk[i][j]
totT = L.matT(tot)
r3, piv3, Ar3 = L.rref(L.matT(tot), len(basis3))
# 以列空間（= 像空間之對偶）取基底；改用 totT 之列空間 = 像空間
r3b, piv3b, Ar3b = L.rref(totT, len(basis3))
CB = [Ar3b[i][:] for i in range(r3b)]
gate("Y1 三次不變量基底維數 = 2", len(CB) == 2, f"{len(CB)}")
C1, C2 = CB[0], CB[1]


def cev(v, x):
    return L.poly_eval(v, basis3, x)


# 軸
def fixed_vec(k):
    R = R5[k]
    rows = [[R[i][j] - Fraction(int(i == j)) for j in range(DIM)] for i in range(DIM)]
    r, piv, bs = L.nullspace(rows, DIM)
    return bs[0]


by_order = {}
for k, p in enumerate(L.A5):
    by_order.setdefault(L.order(p), []).append(k)
V5 = fixed_vec(by_order[5][0])
V3 = fixed_vec(by_order[3][0])

vals = {}
for nm, v in (("v5", V5), ("v3", V3), ("-v5", [-x for x in V5]), ("-v3", [-x for x in V3])):
    vals[nm] = (cev(C1, v), cev(C2, v))
    log(f"  C₁({nm}) = {vals[nm][0]}；C₂({nm}) = {vals[nm][1]}")

all_zero = all(vals[nm][0] == 0 and vals[nm][1] == 0 for nm in ("v5", "v3"))
gate("Y2 軸上之 C_k【不全】為 0（三次項會移動軸能量）", not all_zero,
     "v₅: " + str(vals["v5"]) + "｜v₃: " + str(vals["v3"]))

gate("Y3 三次項破 φ→−φ：C_k(−v) = −C_k(v)（三次齊性）",
     all(vals["-v5"][i] == -vals["v5"][i] and vals["-v3"][i] == -vals["v3"][i] for i in (0, 1)),
     "")

# ══════════════════════════════════════════════════════════════════
# 2. 四次（等向／非等向）＋ 數值掃描
# ══════════════════════════════════════════════════════════════════
QB, QBASIS = L.quartic_basis()
I1, I2 = QB[0], QB[1]


def tensor4(vec, basis):
    T = np.zeros((DIM,) * 4)
    for c, mono in zip(vec, basis):
        if c == 0:
            continue
        cf = float(c)
        perms = set(itertools.permutations(range(4)))
        for pm in perms:
            T[tuple(mono[t] for t in pm)] += cf / len(perms)
    return T


def tensor3(vec, basis):
    T = np.zeros((DIM,) * 3)
    for c, mono in zip(vec, basis):
        if c == 0:
            continue
        cf = float(c)
        perms = set(itertools.permutations(range(3)))
        for pm in perms:
            T[tuple(mono[t] for t in pm)] += cf / len(perms)
    return T


T1 = tensor4(I1, QBASIS)
T2 = tensor4(I2, QBASIS)
TC1 = tensor3(C1, basis3)
TC2 = tensor3(C2, basis3)
MET = np.array([[float(x) for x in row] for row in L.MAT_ETA])


def evals(_ignored, u):
    """回傳 η, I₁, I₂, C₁, C₂ 對一批方向 u（N×5）。"""
    eta = np.einsum('ij,ni,nj->n', MET, u, u)
    Lq = np.einsum('ijkl,ni,nj,nk,nl->n', T1, u, u, u, u)
    Lq2 = np.einsum('ijkl,ni,nj,nk,nl->n', T2, u, u, u, u)
    Kq = np.einsum('ijk,ni,nj,nk->n', TC1, u, u, u)
    Kq2 = np.einsum('ijk,ni,nj,nk->n', TC2, u, u, u)
    return eta, Lq, Lq2, Kq, Kq2


def Vmin_t(K, Lq, mu2=1.0):
    """沿射線（η=1）對 t 求最小：V(t) = −μ²t² + K t³ + Lq t⁴。"""
    if Lq <= 0:
        return -np.inf
    disc = 9 * K * K + 32 * mu2 * Lq
    if disc < 0:
        return 0.0
    sq = disc ** 0.5
    best = 0.0
    for t in ((-3 * K + sq) / (8 * Lq), (-3 * K - sq) / (8 * Lq)):
        v = -mu2 * t * t + K * t ** 3 + Lq * t ** 4
        if v < best:
            best = v
    return best


rng = np.random.default_rng(57057)
NS = 4000
U = rng.normal(size=(NS, DIM))
eta, L1v, L2v, K1v, K2v = evals(None, U)
okmask = eta > 1e-9
U = U[okmask] / np.sqrt(eta[okmask])[:, None]
eta, L1v, L2v, K1v, K2v = evals(None, U)
L1n, L2n, K1n, K2n = L1v / eta ** 2, L2v / eta ** 2, K1v / eta ** 1.5, K2v / eta ** 1.5

# 軸（數值正規化）
def norm(u):
    e = float(np.array(u) @ MET @ np.array(u))
    return np.array(u) / (e ** 0.5)


ax = {"v5": norm([float(x) for x in V5]), "v3": norm([float(x) for x in V3])}


def axis_best(r, phi, kmag):
    """軸候選之全域最小值（含 t 之最佳化）。"""
    out = {}
    k1, k2 = kmag * np.cos(phi), kmag * np.sin(phi)
    for nm, u in ax.items():
        e, l1, l2, c1, c2 = evals(None, u.reshape(1, -1))
        K = k1 * c1[0] + k2 * c2[0]
        Lq = r * l1[0] + l2[0]
        out[nm] = Vmin_t(K, Lq)
    return out


def stab_num(x, tol=1e-5):
    R5f = [[[float(y) for y in row] for row in R] for R in R5]
    out = []
    for k in range(60):
        R = R5f[k]
        if all(abs(sum(R[i][j] * x[j] for j in range(DIM)) - x[i]) < tol for i in range(DIM)):
            out.append(k)
    return len(out)


scan = []
for phi_deg in [0, 30, 45, 60, 90, 120, 135, 150, 180]:
    for kmag in [0.3, 1.0, 3.0]:
        for r in [0.5, 1.0, 2.0, 5.0]:
            phi = np.deg2rad(phi_deg)
            k1, k2 = kmag * np.cos(phi), kmag * np.sin(phi)
            K = k1 * K1n + k2 * K2n
            Lq = r * L1n + L2n
            Vv = np.array([Vmin_t(K[i], Lq[i]) for i in range(len(U))])
            i0 = int(np.argmin(Vv))
            offv = float(Vv[i0])
            axb = axis_best(r, phi, kmag)
            best_axis = min(axb.values())
            win = "axis" if best_axis <= offv + 1e-12 else "off-axis"
            scan.append({"phi_deg": phi_deg, "kappa": kmag, "r": r,
                         "off_axis_min": offv, "axis_min": float(best_axis),
                         "axis_v5": float(axb["v5"]), "axis_v3": float(axb["v3"]),
                         "winner": win,
                         "winner_type": (stab_num(U[i0]) if win == "off-axis"
                                         else (10 if axb["v5"] <= axb["v3"] else 6))})

win_off = [s for s in scan if s["winner"] == "off-axis"]
log(f"  掃描組合數 = {len(scan)}；軸以外奪得全域極小之組合 = {len(win_off)}")
for s in scan[:6]:
    log(f"    φ={s['phi_deg']:5.1f}° κ={s['kappa']:.1f} r={s['r']:.1f}"
        f"｜off-axis min = {s['off_axis_min']:+.6f}｜axis min = {s['axis_min']:+.6f}"
        f"｜勝方 = {s['winner']}（型 {s['winner_type']}）")

gate("Y4a 含三次項下，軸以外之型【會】奪得全域極小 ⟹ 恰兩型失守",
     len(win_off) > 0, f"{len(win_off)}/{len(scan)} 組合")
gate("Y4b off-axis 勝出者之 Stab ∉ {10, 6}（真係新類型，非軸之數值誤判）",
     all(s["winner_type"] not in (10, 6) for s in win_off) if win_off else False,
     f"off-axis 勝出之型集合 = {sorted({s['winner_type'] for s in win_off})}")

# ══════════════════════════════════════════════════════════════════
# 3. Z3 陳述（無熱浴）
# ══════════════════════════════════════════════════════════════════
Z3 = ("熱平衡係假設。若無熱交換：T_c 無定義（無溫度）⟹ Q2 不可得。"
      "缺哪一環 = W-field 與輻射浴之耦合（熱化機制）；屬 M54『forcer 存在性』"
      "（判 negative）與 M55『rate layer』（判不可得）之已封範圍 ⟹ 發還，不重推。")
log("  Z3 陳述：" + Z3)
gate("Y5 Z3 已寫成可判死之結構陳述（非「唔知」）", "發還" in Z3 and "M54" in Z3, "")

# ══════════════════════════════════════════════════════════════════
res = {
    "round": "R5",
    "scope": "Z2 含三次之完整位能；Z3 無熱浴分支",
    "cubic_basis_dim": len(CB),
    "cubic_on_axes": {nm: [str(vals[nm][0]), str(vals[nm][1])] for nm in vals},
    "scan_n": len(scan),
    "off_axis_wins": len(win_off),
    "off_axis_types": sorted({s["winner_type"] for s in win_off}),
    "scan": scan,
    "Z3": Z3,
    "gates": [{"name": n, "ok": ok, "detail": d} for (n, ok, d) in GATES],
    "n_pass": sum(1 for _, ok, _ in GATES if ok),
    "n_total": len(GATES),
}
with open(os.path.join(DATA, "05_r5_cubic.json"), "w", encoding="utf-8") as f:
    json.dump(res, f, ensure_ascii=False, indent=2)
with open(os.path.join(LOGS, "05_r5_cubic.txt"), "w", encoding="utf-8") as f:
    f.write("\n".join(LOG) + "\n")

log("")
log("=" * 72)
log(f"R5 gates: {res['n_pass']}/{res['n_total']} PASS")
log(f"三次項令 off-axis 奪冠之組合：{len(win_off)}/{len(scan)}")
log("=" * 72)
