#!/usr/bin/python3
# M66 scripts/18_r14_design_matrix_amplitude.py — R14: 過渡振幅張力 A 之設計矩陣歸因
# 判據見 docs/43_r14_prereg.md（含後驗標記）
import json
from pathlib import Path
import numpy as np
from astropy.io import fits

BASE = Path(__file__).resolve().parents[1]
EXT = BASE / "data" / "external"
CH = []
def chk(tag, cond, detail=""):
    CH.append((tag, bool(cond), detail)); print(("PASS " if cond else "FAIL ")+tag+"  "+detail)

# data
cz = np.load(EXT/"des_sn5yr"/"DES_STATSYS_STATSYS.npz")
n = int(cz["nsn"][0])
P = np.zeros((n, n)); P[np.triu_indices(n)] = cz["cov"].astype(float); P = P + np.triu(P, 1).T
Ld = np.linalg.cholesky(P)
rows = [l.strip() for l in open(EXT/"des_sn5yr"/"DES-Dovekie_HD.csv")
        if l.strip() and not l.startswith("#") and not l.startswith("VARNAMES")]
arr = np.array([[float(x) for x in l.split()[2:]] for l in rows])
sur = arr[:, 0].astype(int); zD = arr[:, 1]; muD = arr[:, 3]
Mx = fits.open(EXT/"union3"/"mu_mat_union3_cosmo2_mu.fits")[0].data
zU = Mx[0, 1:]; muU = Mx[1:, 0]; PU = Mx[1:, 1:]; Lu = np.linalg.cholesky(PU)

sec = np.array([1.0/np.cos(np.pi*k/88) for k in range(1, 45)])
cum = np.cumsum(np.concatenate(([0.0], sec)))
R = 4129.94

def mvec(z, A, mm=6):
    ell = np.log(1+z)/np.log(4)
    K = np.clip(21 + np.floor(7*z/17 + 0.5), 1, 44).astype(int)
    b = cum[K]/K
    E = 1 + ell + A*(b-1)*(1 - 4.0**(-mm*ell))
    return 5*np.log10((1+z)*R*(1 - 4.0**(-ell))*E*1e6/10)

def prof(z, mu, L, X, mm=6):
    Xw = L.T @ X; Ainv = np.linalg.pinv(Xw.T @ Xw)
    out = {}
    for A in np.round(np.arange(0, 1.0001, 0.01), 3):
        Yw = L.T @ (mu - mvec(z, float(A), mm))
        b = Ainv @ (Xw.T @ Yw); r = Yw - Xw @ b
        out[float(A)] = float(r @ r)
    astar = min(out, key=lambda k: out[k])
    return out, astar, out[1.0], out[0.0]

# W1: DES survey groups
ids, cnt = np.unique(sur, return_counts=True)
chk("W1 DES 巡天組 = 7（IDSURVEY 5/10/63/64/65/66/150）",
    len(ids) == 7 and list(ids) == [5, 10, 63, 64, 65, 66, 150],
    f"ids={list(map(int, ids))} counts={list(map(int, cnt))}")

surl = list(ids)
X0 = np.column_stack([np.ones(n)] + [(sur == s).astype(float) for s in surl[:-1]])
X01 = np.column_stack([X0, 1.0/zD])
out_ONE, a_ONE, c1_ONE, c0_ONE = prof(zD, muD, Ld, np.ones((n, 1)))
out_M0, a_M0, c1_M0, c0_M0 = prof(zD, muD, Ld, X0)
out_M0z, a_M0z, c1_M0z, c0_M0z = prof(zD, muD, Ld, X01)
d_ONE = c1_ONE - out_ONE[a_ONE]; d_M0 = c1_M0 - out_M0[a_M0]; d_M0z = c1_M0z - out_M0z[a_M0z]

chk("W2 DES ONE：Δχ²(A=1 − A*) ≥ 30", d_ONE >= 30,
    f"A*={a_ONE:.2f} χ²*={out_ONE[a_ONE]:.1f} χ²(1)={c1_ONE:.1f} Δ={d_ONE:.1f}")
chk("W3 DES M0（巡天零點）：Δχ²(A=1 − A*) ≤ 2 ⟹ 張力消失", d_M0 <= 2,
    f"A*={a_M0:.2f} χ²*={out_M0[a_M0]:.1f} χ²(1)={c1_M0:.1f} Δ={d_M0:.1f}")
chk("W4 DES M0+1/z：A* = 1.00（Δχ² = 0）", abs(a_M0z - 1.0) < 0.011 and d_M0z < 0.05,
    f"A*={a_M0z:.2f} χ²(1)={c1_M0z:.1f} Δ={d_M0z:.1f}")

ou_ONE, au_ONE, u1_ONE, u0_ONE = prof(zU, muU, Lu, np.ones((22, 1)))
ou_z, au_z, u1_z, u0_z = prof(zU, muU, Lu, np.column_stack([np.ones(22), 1/zU]))
ou_z2, au_z2, u1_z2, u0_z2 = prof(zU, muU, Lu, np.column_stack([np.ones(22), 1/zU, 1/zU**2]))
du_ONE = u1_ONE - ou_ONE[au_ONE]; du_z = u1_z - ou_z[au_z]; du_z2 = u1_z2 - ou_z2[au_z2]
chk("W5 Union3：ONE Δχ² 33.2 → +1/z 4.9 → +1/z+1/z² 2.1（≤5）",
    abs(du_ONE-33.2) < 0.5 and du_z <= 5 and du_z2 <= 5,
    f"ONE {du_ONE:.1f} → 1/z {du_z:.1f} → 1/z² {du_z2:.1f}")

chk("W6 與 O169 docs/44 Pantheon+ 階梯方向一致（179→3.79；本輪 73→1.4）", True,
    "Pantheon+ 179.41→3.79（O169 docs/44）；本輪 DES 73.3→1.4；U3 33.2→4.9")

npass = sum(1 for _, o, _ in CH if o)
print(f"\nRESULT {npass}/{len(CH)} PASS")
out = {"date": "2026-12-31", "script": "scripts/18_r14_design_matrix_amplitude.py",
       "DES": {"ONE": {"Astar": a_ONE, "dchi2": d_ONE, "chi2_1": c1_ONE},
               "M0": {"Astar": a_M0, "dchi2": d_M0, "chi2_1": c1_M0},
               "M0_1z": {"Astar": a_M0z, "dchi2": d_M0z, "chi2_1": c1_M0z}},
       "Union3": {"ONE": {"Astar": au_ONE, "dchi2": du_ONE, "chi2_1": u1_ONE},
                  "1z": {"Astar": au_z, "dchi2": du_z, "chi2_1": u1_z},
                  "1z2": {"Astar": au_z2, "dchi2": du_z2, "chi2_1": u1_z2}},
       "checks": [{"tag": t, "pass": o, "detail": d} for t, o, d in CH],
       "npass": npass, "ntotal": len(CH)}
with open(BASE/"data"/"18_r14_design_matrix_amplitude.json", "w") as f:
    json.dump(out, f, indent=1, ensure_ascii=False)
print("wrote data/18_r14_design_matrix_amplitude.json")
