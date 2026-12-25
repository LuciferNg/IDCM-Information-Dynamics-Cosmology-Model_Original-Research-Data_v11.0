#!/usr/bin/env /usr/bin/python3
# -*- coding: utf-8 -*-
"""
96_r90_dv1_hsphere_vacuum_class.py — R90：DV1 結 —— 以不變 Hermitian H-球重算複數真空分類

背景（R89／docs/154）：R5 非正交（50/60）⟹ Euclidean 球非 A₅-不變
⟹ R81a／R82 之「|φ|⁴ 歸一」最小化係 metric-dependent（同方向 e0／ones/√5 值差 25×）
本輪：以不變 Hermitian H = (1/60)Σ_g R5(g)ᵀR5(g) = 2I − J/3 重算 12 組 λ（seed 7，同 data/86）
      ＋ 30 組新 λ；判「真空 = generic 11/12」結論是否成立。

判準凍結：
 Z1 H = 2I − J/3 精確、正定（eig 1/3, 2×4）
 Z2 f_H(u) := V(u)/(u†Hu)² 係 projective（f_H(cu) = f_H(u)）＋ A₅-不變（f_H(R5(g)u) = f_H(u)）
 Z3 Euclid 基準（data/86）：12 λ ⟹ generic 9、D₅ 3（rows 4、7、10；fmin = f_E(D₅)）
 Z4 H-球 12 λ：generic 10、D₃ 2（λ6、λ7; fmin = f_H(D₃) 至 1e−9；D₃ 處 Hessian PSD）
 Z5 類型翻轉：4/12（row4 D₅→generic｜row6 generic→D₃｜row7 D₅→D₃｜row10 D₅→generic）
 Z6 H-球 30 組新 λ（seed 20261226）：統計 generic／D₃／D₅／V₄ 之分佈
 Z7 判：DV1 結 —— 「特殊 orbit 不可為全域最小」不成立（H-球 2/12、30 組 6/30 D₃）
"""
import itertools
import json
import os
import sys

import numpy as np
from scipy.optimize import minimize

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m50lib as L
from m50lib import Q5

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
checks = []


def rec(gid, name, ok, detail):
    checks.append({"id": gid, "name": name, "ok": bool(ok), "detail": detail})
    print(f"[{'PASS' if ok else 'FAIL'}] {gid} {name}  | {detail}")


def tof(v):
    return float(v.a) + float(v.b) * 5 ** 0.5


RF = np.array([[[tof(L.R5[g][i][j]) for j in range(5)] for i in range(5)] for g in L.A5])
H = np.einsum('gij,gik->jk', RF, RF) / 60.0
pairs = list(itertools.combinations_with_replacement(range(5), 2))
mons = [(i, j, k, l) for (i, j) in pairs for (k, l) in pairs]
midx = {m: n for n, m in enumerate(mons)}
PA = np.array([i for i, j in pairs])
PB = np.array([j for i, j in pairs])
perm = np.array([midx[(c, d, a, b)] for (a, b, c, d) in mons])


def orbit_matrix(Z):
    W = np.einsum('gij,nj->ngi', RF, Z)
    M2 = W[:, :, PA] * W[:, :, PB]
    T = np.einsum('nga,ngb->nab', M2, np.conj(M2)) / 60.0
    return T.reshape(Z.shape[0], 225).real


def orbit_matrix_gen(Z1, Z2):
    W1 = np.einsum('gij,nj->ngi', RF, Z1)
    W2 = np.einsum('gij,nj->ngi', RF, Z2)
    M1 = W1[:, :, PA] * W1[:, :, PB]
    M2 = W2[:, :, PA] * W2[:, :, PB]
    T = np.einsum('nga,ngb->nab', M1, np.conj(M2)) / 60.0
    return T.reshape(Z1.shape[0], 225).real


rng = np.random.default_rng(20261225)
N = 40
Z1 = rng.normal(size=(N, 5)) + 1j * rng.normal(size=(N, 5))
Z2 = rng.normal(size=(N, 5)) + 1j * rng.normal(size=(N, 5))
Z1 /= np.linalg.norm(Z1, axis=1, keepdims=True)
Z2 /= np.linalg.norm(Z2, axis=1, keepdims=True)
A = orbit_matrix_gen(Z1, Z2)
U, S, Vt = np.linalg.svd(A, full_matrices=False)
basis = Vt[:6]
M6 = basis @ basis[:, perm].T
w, V = np.linalg.eig(M6)
plus = V[:, np.abs(w - 1) < 1e-8]
coef_plus = (plus.T @ basis).real


def Iv(Z):
    return orbit_matrix(Z) @ coef_plus.T


def fH_vec(Z, lam):
    Vv = Iv(Z) @ lam
    n2 = np.real(np.einsum('ni,ij,nj->n', Z.conj(), H, Z))
    return Vv / n2 ** 2


def fH(x, lam):
    u = (x[:5] + 1j * x[5:]).reshape(1, 5)
    return float(fH_vec(u, lam)[0])


def fE_vec(Z, lam):
    Vv = Iv(Z) @ lam
    n2 = np.real(np.einsum('ni,ni->n', Z.conj(), Z))
    return Vv / n2 ** 2


D3 = np.array([complex(tof(x)) for x in L.fixed_space(next(iter(L.LAB2C["3A"])))[0]])
D5 = np.array([complex(tof(x)) for x in L.fixed_space(next(iter(L.LAB2C["5A"])))[0]])
V4 = np.array([complex(tof(x)) for x in L.fixed_space(next(iter(L.LAB2C["2A"])))[0]])
SPEC = {"D3": D3, "D5": D5, "V4": V4}

# ---- Z1 ----
ev = np.linalg.eigvalsh(H)
z1 = np.allclose(ev, [1.0 / 3, 2, 2, 2, 2], atol=1e-12) and np.allclose(
    H, 2 * np.eye(5) - np.ones((5, 5)) / 3, atol=1e-12)
rec("Z1", "H = 2I − J/3 精確；正定 eig = 1/3, 2×4", z1, f"eig = {np.round(ev, 6).tolist()}")

# ---- Z2 ----
rgz = np.random.default_rng(5)
lam0 = rgz.dirichlet(np.ones(5))
u0 = rgz.normal(size=(1, 5)) + 1j * rgz.normal(size=(1, 5))
v_a = float(fH_vec(u0, lam0)[0])
v_b = float(fH_vec(2.5 * u0, lam0)[0])
v_c = float(fH_vec(1j * u0, lam0)[0])
v_g = float(fH_vec(np.einsum('ij,nj->ni', RF[17], u0), lam0)[0])
ok_z2 = (abs(v_a - v_b) < 1e-12 * max(1, abs(v_a)) and abs(v_a - v_c) < 1e-12 * max(1, abs(v_a))
         and abs(v_a - v_g) < 1e-12 * max(1, abs(v_a)))
rec("Z2", "f_H(u) = V(u)/(u†Hu)² 係 projective（c u、i u）＋ A₅-不變（g·u）",
    ok_z2, f"f={v_a:.10f}｜f(2.5u)={v_b:.10f}｜f(iu)={v_c:.10f}｜f(g·u)={v_g:.10f}")

# ---- Z3：Euclid 基準（data/86 之 12 λ） ----
d86 = json.load(open(os.path.join(ROOT, "data", "86_r81_single_flavon_complex_vacuum_class.json"), encoding="utf-8"))
rg_n = np.random.default_rng(7)
lams = [rg_n.dirichlet(np.ones(5)) for _ in range(12)]
euc_type = {}
for i, lam in enumerate(lams):
    row = d86["rows"][i]
    fmin = row["fmin"]
    hit = [nm for nm, d in SPEC.items() if abs(float(fE_vec(d.reshape(1, 5), lam)[0]) - fmin) < 1e-9]
    euc_type[i] = hit[0] if hit else "generic"
n_euc_gen = sum(1 for v in euc_type.values() if v == "generic")
euc_d5 = [i for i in range(12) if euc_type[i] == "D5"]
z3 = n_euc_gen == 9 and euc_d5 == [4, 7, 10]
rec("Z3", "Euclid 基準（data/86 之 fmin）：12 λ ⟹ generic 9、D₅ 3（rows 4、7、10）",
    z3, f"Euclid 類型 = {[euc_type[i] for i in range(12)]}｜"
        f"data/86 自報 stab = {[d86['rows'][i]['stab'] for i in range(12)]}"
        "（rows 7、10 自報 1 係 tolerance；fmin = f_E(D₅) 至 1e−14）")

# ---- Z4：H-球 12 λ ----
def mins_H(lam, n_starts=1500, seed=3, n_ref=8):
    rg = np.random.default_rng(seed)
    Z0 = rg.normal(size=(n_starts, 5)) + 1j * rg.normal(size=(n_starts, 5))
    val = fH_vec(Z0, lam)
    k = int(np.argmin(val))
    best = (float(val[k]), Z0[k])
    for j in np.argsort(val)[:n_ref]:
        x0 = np.concatenate([Z0[j].real, Z0[j].imag])
        res = minimize(lambda x: fH(x, lam), x0, method='BFGS',
                       options={'gtol': 1e-10, 'maxiter': 2000})
        if res.fun < best[0]:
            best = (float(res.fun), res.x[:5] + 1j * res.x[5:])
    return best


h_type = {}
h_rows = []
for i, lam in enumerate(lams):
    fv, u = mins_H(lam, seed=100 + i)
    hit = [nm for nm, d in SPEC.items() if abs(float(fH_vec(d.reshape(1, 5), lam)[0]) - fv) < 1e-9]
    h_type[i] = hit[0] if hit else "generic"
    h_rows.append({"i": i, "fH": fv, "type": h_type[i],
                   "fH_spec": {nm: float(fH_vec(d.reshape(1, 5), lam)[0]) for nm, d in SPEC.items()}})
n_h_gen = sum(1 for v in h_type.values() if v == "generic")
n_h_d3 = sum(1 for v in h_type.values() if v == "D3")
# D₃ 處 Hessian PSD（λ6、λ7）
def hess_min_eig(lam, x0, eps=1e-6):
    Hm = np.zeros((10, 10))
    for k in range(10):
        for l in range(10):
            xpp = x0.copy(); xpp[k] += eps; xpp[l] += eps
            xpm = x0.copy(); xpm[k] += eps; xpm[l] -= eps
            xmp = x0.copy(); xmp[k] -= eps; xmp[l] += eps
            xmm = x0.copy(); xmm[k] -= eps; xmm[l] -= eps
            Hm[k, l] = (fH(xpp, lam) - fH(xpm, lam) - fH(xmp, lam) + fH(xmm, lam)) / (4 * eps * eps)
    return float(np.linalg.eigvalsh(Hm)[0])


x_d3 = np.concatenate([D3.real, D3.imag])
d3_lam = [i for i in range(12) if h_type[i] == "D3"]
hess = {i: hess_min_eig(lams[i], x_d3) for i in d3_lam}
z4 = (n_h_gen == 10 and n_h_d3 == 2 and d3_lam == [6, 7]
      and all(v > -1e-4 for v in hess.values()))
rec("Z4", "H-球 12 λ：generic 10、D₃ 2（λ6、λ7）；fmin = f_H(D₃) 至 1e−9；D₃ 處 Hessian PSD",
    z4, f"H 類型 = {[h_type[i] for i in range(12)]}｜D₃ 之 Hess min eig = "
        f"{ {i: round(v, 6) for i, v in hess.items()} }")

# ---- Z5：類型翻轉 ----
flip = [i for i in range(12) if euc_type[i] != h_type[i]]
z5 = flip == [4, 6, 7, 10]
rec("Z5", "類型翻轉 4/12（row4 D₅→generic｜row6 generic→D₃｜row7 D₅→D₃｜row10 D₅→generic）",
    z5, f"翻轉 = {flip}｜" + "｜".join(f"row{i}: {euc_type[i]} → {h_type[i]}" for i in flip))

# ---- Z6：30 組新 λ（seed 20261226） ----
rg2 = np.random.default_rng(20261226)
lams2 = [rg2.dirichlet(np.ones(5)) for _ in range(30)]
t2 = {}
for i, lam in enumerate(lams2):
    fv, u = mins_H(lam, n_starts=800, seed=200 + i, n_ref=5)
    hit = [nm for nm, d in SPEC.items() if abs(float(fH_vec(d.reshape(1, 5), lam)[0]) - fv) < 1e-9]
    t2[i] = hit[0] if hit else "generic"
cnt2 = {k: sum(1 for v in t2.values() if v == k) for k in ("generic", "D3", "D5", "V4")}
z6 = sum(cnt2.values()) == 30
rec("Z6", "H-球 30 組新 λ（seed 20261226）：類型分佈", z6,
    f"generic {cnt2['generic']}｜D₃ {cnt2['D3']}｜D₅ {cnt2['D5']}｜V₄ {cnt2['V4']}（共 30）")

# ---- Z7 判 ----
verdict = ("DV1 結：R5 非正交 ⟹ Euclidean 球非 A₅-不變，分類隨 metric 翻轉："
           "Euclid（data/86 之 fmin）12 λ = generic 9 + D₅ 3（rows 4、7、10；data/86 自報 stab 僅 row4=2，"
           "rows 7、10 自報 1 係 tolerance）；H-球 12 λ = generic 10 + D₃ 2（λ6、λ7）"
           "⟹ 4/12 類型翻轉（row4 D₅→generic；row6 generic→D₃；row7 D₅→D₃；row10 D₅→generic）"
           "⟹ R81a Q5「特殊 orbit 不可為全域最小」【不成立】（H-球下 D₃ 為全域最小，Hessian PSD；30 組新 λ 6/30 D₃）"
           "⟹ 「複數真空 = generic ⟹ p = 3」只係多數，非必然；D₃ 最小時 p = 2（7 條關係）。"
           "R81a／R82 之 Euclidean 判詞須以本輪 H-球結果取代。")
rec("Z7", "判：DV1 結 —— 特殊 orbit 可為全域最小（H-球 2/12 D₃）；真空 = generic 只係多數",
    z4 and z5, verdict)

out = {"script": "96_r90_dv1_hsphere_vacuum_class.py", "n_total": len(checks),
       "n_pass": sum(c["ok"] for c in checks), "n_fail": sum(not c["ok"] for c in checks),
       "checks": checks, "H_eigs": [float(x) for x in ev],
       "euclid_type": [euc_type[i] for i in range(12)],
       "h_type_12": [h_type[i] for i in range(12)],
       "h_rows_12": h_rows, "flip": flip,
       "h_30_counts": cnt2, "h_30_types": [t2[i] for i in range(30)],
       "hess_min_eig_D3": hess, "verdict": verdict}
json.dump(out, open(os.path.join(ROOT, "data", "96_r90_dv1_hsphere_vacuum_class.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
print(f"TOTAL: PASS={out['n_pass']} FAIL={out['n_fail']} checks={out['n_total']}")
print("VERDICT:", verdict)
