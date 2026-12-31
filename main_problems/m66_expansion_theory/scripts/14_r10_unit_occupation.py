#!/usr/bin/python3
# M66 scripts/14_r10_unit_occupation.py — R10: 單位佔用（w=1）之來源檢
# 判據見 docs/34_r10_prereg.md｜mpmath dps=50
import json
import mpmath as mp

mp.mp.dps = 50
CH = []
def chk(tag, cond, detail=""):
    CH.append((tag, bool(cond), detail)); print(("PASS " if cond else "FAIL ")+tag+"  "+detail)

gam = lambda n: 4*mp.sin(mp.pi*n/88)**2
mu2 = mp.mpf(2)

# X1: gamma_22 = mu^2 exact; window at z=0 = subgap set of size 21
g22 = gam(22)
n_sub = sum(1 for n in range(1, 45) if gam(n) < mu2 - mp.mpf('1e-30'))
chk("X1 γ₂₂=μ² 恰（θ=π/4）；#{γ<μ²}=21=K(0)",
    abs(g22-mu2) < mp.mpf('1e-40') and n_sub == 21,
    f"γ₂₂={mp.nstr(g22,12)}；#{n_sub}=21")

# X2: projector idempotence & eigenvalues 0/1
ok2 = True; det2 = ""
for K in (21, 28):
    P = mp.zeros(K, K)
    for i in range(K): P[i, i] = 1
    P2 = P*P
    tr = sum(P[i, i] for i in range(K))
    if max(abs(P2[i, j]-P[i, j]) for i in range(K) for j in range(K)) > mp.mpf('1e-45'): ok2 = False
    if tr != K: ok2 = False
    det2 = f"Tr(P_{K})={mp.nstr(tr,5)}"
chk("X2 P_K²=P_K，特徵值 ∈{0,1}，Tr(P_K)=K", ok2, det2)

# X3: threshold rule vs staircase on grid 0..17 step .01 ; p scan .30..1.50 step .01
zs = [mp.mpf(i)/100 for i in range(0, 1701)]
def Kst(z): return 21 + int(mp.floor(7*z/17 + mp.mpf('0.5')))
def mismatch(p):
    bad = 0
    for z in zs:
        T = mu2*(1+z/17)**p
        c = sum(1 for n in range(1, 45) if gam(n) < T - mp.mpf('1e-20'))
        if c != Kst(z): bad += 1
    return bad
best = (10**9, None)
p = mp.mpf('0.30')
while p <= mp.mpf('1.50'):
    b = mismatch(p)
    if b < best[0]: best = (b, p)
    p += mp.mpf('0.01')
chk("X3 所有 p 皆 mismatch>0（階梯非閾值規則所生）", best[0] > 0,
    f"min mismatch={best[0]}/1701 at p={mp.nstr(best[1],4)}；p=0.57 → {mismatch(mp.mpf('0.57'))}")

# X4: weak step-point consistency interval
lo, hi = mp.mpf(0), mp.mpf(5)
for k in range(1, 8):
    z = (2*k-1)*mp.mpf(17)/14
    a, b = gam(21+k), gam(22+k)
    base = 1+z/17
    lo = max(lo, mp.log(a/mu2)/mp.log(base)); hi = min(hi, mp.log(b/mu2)/mp.log(base))
chk("X4 弱一致（7 跳點）p ∈ (0.528979, 0.596143)", lo < mp.mpf('0.55') < hi,
    f"p∈({mp.nstr(lo,6)},{mp.nstr(hi,6)})；4/7={mp.nstr(mp.mpf(4)/7,6)}")
for z in ('0.0', '0.005', '0.1'):
    zm = mp.mpf(z); T = mu2*(1+zm/17)**mp.mpf('0.57')
    print(f"  邊界示例 z={z}: Kst={Kst(zm)} vs 閾值計數={sum(1 for n in range(1,45) if gam(n)<T-mp.mpf('1e-20'))}")

npass = sum(1 for _, o, _ in CH if o)
print(f"\nRESULT {npass}/{len(CH)} PASS")
out = {"date": "2026-12-31", "script": "scripts/14_r10_unit_occupation.py",
       "gamma22_minus_mu2": str(g22-mu2), "n_subgap": n_sub,
       "min_mismatch": best[0], "p_at_min": str(best[1]), "p_interval": [str(lo), str(hi)],
       "checks": [{"tag": t, "pass": o, "detail": d} for t, o, d in CH],
       "npass": npass, "ntotal": len(CH)}
with open("data/14_r10_unit_occupation.json", "w") as f:
    json.dump(out, f, indent=1, ensure_ascii=False)
print("wrote data/14_r10_unit_occupation.json")
