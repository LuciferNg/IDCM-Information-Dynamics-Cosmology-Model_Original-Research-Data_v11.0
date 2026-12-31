#!/usr/bin/python3
# M66 scripts/17_r13_sn_probes.py — R13: DES-SN5YR + Union3 兩個獨立 SN 編譯
# 判據見 docs/41_r13_prereg.md（後驗標記在該檔首）
import json
from pathlib import Path
import numpy as np
import mpmath as mp
from astropy.io import fits

mp.mp.dps = 40
BASE = Path(__file__).resolve().parents[1]
EXT = BASE / "data" / "external"
CH = []
def chk(tag, cond, detail=""):
    CH.append((tag, bool(cond), detail)); print(("PASS " if cond else "FAIL ")+tag+"  "+detail)

# ---------- data ----------
rows = [l.strip() for l in open(EXT/"des_sn5yr"/"DES-Dovekie_HD.csv")
        if l.strip() and not l.startswith("#") and not l.startswith("VARNAMES")]
arr = np.array([[float(x) for x in l.split()[2:]] for l in rows])
zD = arr[:, 1]; muD = arr[:, 3]          # zHD, MU
cz = np.load(EXT/"des_sn5yr"/"DES_STATSYS_STATSYS.npz")
n = int(cz["nsn"][0])
P = np.zeros((n, n)); P[np.triu_indices(n)] = cz["cov"].astype(float); P = P + np.triu(P, 1).T
Mx = fits.open(EXT/"union3"/"mu_mat_union3_cosmo2_mu.fits")[0].data
zU = Mx[0, 1:]; muU = Mx[1:, 0]; PU = Mx[1:, 1:]

chk("Y1 數據完整性：DES 1820 行=nsn；cov 長度 n(n+1)/2；U3 22 bin、z 遞增",
    len(zD) == n and cz["cov"].shape[0] == n*(n+1)//2 and len(zU) == 22 and np.all(np.diff(zU) > 0),
    f"DES n={len(zD)} covlen={cz['cov'].shape[0]} U3 bins={len(zU)} sig∈[{1/np.sqrt(PU.diagonal().max()):.3f},{1/np.sqrt(PU.diagonal().min()):.3f}]")

# ---------- model ----------
sec = lambda k: 1.0/np.cos(np.pi*k/88)
cum = np.cumsum([0.0] + [sec(k) for k in range(1, 45)])
R = 4129.94
def mu_model(z, m, A):
    z = np.asarray(z, float)
    ell = np.log(1+z)/np.log(4)
    K = np.clip((21 + np.floor(7*z/17 + 0.5)).astype(int), 1, 44)
    b = cum[K]/K
    E = 1 + ell + A*(b-1)*(1 - 4.0**(-m*ell))
    DL = (1+z)*R*(1 - 4.0**(-ell))*E
    return 5*np.log10(DL) + 25

def chi2_shift(z, mu, PP, m, A):
    r = mu - mu_model(z, m, A)
    o = np.ones(len(z)); Pr = PP @ r
    dM = (o @ Pr)/(o @ PP @ o)
    return float(r @ Pr - dM*(o @ Pr)), float(dM)

# Y2: DES at A=1
cd = {m: chi2_shift(zD, muD, P, m, 1.0)[0] for m in (5, 6, 7)}
dofD = len(zD) - 1
print("  DES χ²:", {m: round(v, 2) for m, v in cd.items()})
chk("Y2 DES（A=1）χ²/dof < 1（dof=1818）", all(v/dofD < 1 for v in cd.values()),
    "/".join(f"{v:.1f}" for v in cd.values()) + f"  χ²/dof={cd[5]/dofD:.3f}")

# Y3: Union3 at A=1
cu = {m: chi2_shift(zU, muU, PU, m, 1.0)[0] for m in (5, 6, 7)}
dofU = len(zU) - 1
pu = mp.gammainc(dofU/2, cu[6]/2)/mp.gamma(dofU/2)
print("  U3 χ²:", {m: round(v, 2) for m, v in cu.items()}, " p(m=6)=", mp.nstr(pu, 4))
chk("Y3 Union3（A=1）p < 0.01 ⟹ 張力成立", pu < 0.01,
    f"χ²={cu[6]:.2f}/{dofU} p={mp.nstr(pu,4)}")

# Y4: amplitude scan (m=6)
As = [0.0, 0.2, 0.4, 0.6, 0.8, 1.0]
scan = []
for A in As:
    d_, _ = chi2_shift(zD, muD, P, 6, A); u_, _ = chi2_shift(zU, muU, PU, 6, A)
    scan.append((A, d_, u_)); print(f"  A={A}: DES {d_:.1f}  U3 {u_:.1f}")
dD = scan[-1][1] - scan[0][1]; dU = scan[-1][2] - scan[0][2]
mono = all(scan[i][1] < scan[i+1][1] for i in range(len(scan)-1)) and all(scan[i][2] < scan[i+1][2] for i in range(len(scan)-1))
chk("Y4 振幅掃：χ² 隨 A 單調升，Δχ²(A=1−A=0) ≥ 30", mono and dD >= 30 and dU >= 30,
    f"DES Δχ²={dD:.1f}; U3 Δχ²={dU:.1f}")

# Y5: LCDM diagnostic (reference only)
def chi_lcdm(z, mu, PP, Om):
    zg = np.linspace(0, 2.5, 5001)
    E = np.sqrt(Om*(1+zg)**3 + (1-Om))
    DC = np.concatenate([[0], np.cumsum((1/E[:-1]+1/E[1:])/2*np.diff(zg))])*299792.458/70.0
    Dc = np.interp(z, zg, DC); DL = (1+z)*Dc
    r = mu - (5*np.log10(DL)+25); o = np.ones(len(z)); Pr = PP @ r
    dM = (o @ Pr)/(o @ PP @ o); return float(r @ Pr - dM*(o @ Pr))
lcdmD = min((chi_lcdm(zD, muD, P, om), om) for om in np.arange(0.20, 0.451, 0.05))
lcdmU = min((chi_lcdm(zU, muU, PU, om), om) for om in np.arange(0.20, 0.451, 0.05))
chk("Y5 ΛCDM 診斷（只參照）：DES/U3 最佳 χ² 均低於 A=1 之值",
    lcdmD[0] < cd[6] and lcdmU[0] < cu[6],
    f"DES {lcdmD[0]:.1f}(Om={lcdmD[1]:.2f}) vs {cd[6]:.1f}；U3 {lcdmU[0]:.1f}(Om={lcdmU[1]:.2f}) vs {cu[6]:.1f}")

# Y6: m discrimination
chk("Y6 m 判別：DES 與 U3 之 Δχ²(m=5↔7) ≤ 10 ⟹ m 仍不可判",
    abs(cd[5]-cd[7]) <= 10 and abs(cu[5]-cu[7]) <= 10,
    f"DES Δ={cd[5]-cd[7]:.1f}; U3 Δ={cu[5]-cu[7]:.1f}")

npass = sum(1 for _, o, _ in CH if o)
print(f"\nRESULT {npass}/{len(CH)} PASS")
out = {"date": "2026-12-31", "script": "scripts/17_r13_sn_probes.py",
       "DES": {"n": int(n), "chi2": {str(m): cd[m] for m in cd}, "dof": dofD},
       "Union3": {"nbins": int(len(zU)), "chi2": {str(m): cu[m] for m in cu}, "dof": dofU, "p_m6": str(pu)},
       "A_scan": [{"A": a, "DES": d_, "U3": u_} for a, d_, u_ in scan],
       "delta_chi2_A1_A0": {"DES": dD, "U3": dU},
       "lcdm_diag": {"DES": [lcdmD[0], float(lcdmD[1])], "U3": [lcdmU[0], float(lcdmU[1])]},
       "checks": [{"tag": t, "pass": o, "detail": d} for t, o, d in CH],
       "npass": npass, "ntotal": len(CH)}
with open(BASE/"data"/"17_r13_sn_probes.json", "w") as f:
    json.dump(out, f, indent=1, ensure_ascii=False)
print("wrote data/17_r13_sn_probes.json")
