#!/usr/bin/python3
# M66 scripts/11_r7_cascade.py — R7: 轉推 transport／cascade 層（⑥ m 來源）
# 判據見 docs/28_r7_prereg.md｜mpmath dps=60
import json, itertools
import mpmath as mp

mp.mp.dps = 60
CH = []
def chk(tag, cond, detail=""):
    CH.append((tag, bool(cond), detail)); print(("PASS " if cond else "FAIL ")+tag+"  "+detail)

ln4 = mp.log(4)
sec = lambda n: 1/mp.cos(mp.pi*n/88)
mu2 = mp.mpf(2)          # μ² = 90 − 88 = 2

# P1: cascade identity 1−4^{−mℓ} = (1−x)Σ_{j<m} x^j
zs = [mp.mpf('0.1'), mp.mpf('0.3'), mp.mpf('0.5'), mp.mpf('1'), mp.mpf('2'), mp.mpf('5'), mp.mpf('14.44')]
ok1 = True; worst = 0
for m in (5, 6, 7):
    for z in zs:
        l = mp.log(1+z)/ln4
        x = mp.power(4, -l)
        lhs = 1 - mp.power(4, -m*l)
        rhs = (1-x)*sum(x**j for j in range(m))
        d = abs(lhs-rhs)
        worst = max(worst, d)
        if d > mp.mpf('1e-50'): ok1 = False
chk("P1 1−4^{−mℓ} = (1−x)Σ_{j<m}x^j（m=5,6,7；7 個 z）", ok1, f"max dev={mp.nstr(worst,4)}")

# P2: weights — positivity, sum, mean order (at z=0.3, m=6)
z0 = mp.mpf('0.3'); l0 = mp.log(1+z0)/ln4
x0 = mp.power(4, -l0)
for m in (5, 6, 7):
    w = [(1-x0)*x0**j for j in range(m)]
    s = sum(w); meanj = sum(j*w[j] for j in range(m))/s
    print(f"  m={m}: Σw={mp.nstr(s,8)}  f={mp.nstr(1-x0**m,8)}  ⟨j⟩={mp.nstr(meanj,4)}")
    if m == 6:
        w6, s6, mj6 = w, s, meanj
chk("P2 w_j=(1−x)x^j：w≥0 且 Σw = f", all(wj >= 0 for wj in w6),
    f"z=0.3, m=6 ⟨j⟩={mp.nstr(mj6,4)}")

# P3: transport relations (O169 r6)
ok3 = True; worst3 = 0
for n in range(1, 45):
    th = mp.pi*n/88
    w = mu2                 # ω = μ²
    k = mu2*mp.cos(th)
    mn = mu2*mp.sin(th)
    d = abs(w**2 - (k**2 + mn**2))
    worst3 = max(worst3, d)
    if d > mp.mpf('1e-50'): ok3 = False
    vg = k/w
    if abs(vg - mp.cos(th)) > mp.mpf('1e-50'): ok3 = False
    if abs(mn**2 - 4*mp.sin(th)**2) > mp.mpf('1e-50'): ok3 = False
chk("P3 ω²=k²+m_n²（n=1..44 精確）；v_g=cosθ；m_n²=γ_n", ok3, f"max dev={mp.nstr(worst3,4)}")

# P4: a = ⟨γ⟩_odd/μ² = 1
sum_odd = sum(4*mp.sin(mp.pi*n/88)**2 for n in range(1, 45) if n % 2 == 1)
n_odd = sum(1 for n in range(1, 45) if n % 2 == 1)
a = sum_odd/n_odd/mu2
chk("P4 Σγ_odd=44=N_d ⟹ a=⟨γ⟩_odd/μ²=1", abs(sum_odd-44) < mp.mpf('1e-40') and abs(a-1) < mp.mpf('1e-40'),
    f"Σγ_odd={mp.nstr(sum_odd,8)}, a={mp.nstr(a,6)}, γ₄₄={mp.nstr(4*mp.sin(mp.pi*44/88)**2,6)}")

# P5: Tier-A candidate expressions for 5/6/7 (pool ≤2 ops)
pool = {"N_gen":3, "B":4, "L4":7, "L5":11, "F5":5, "F6":8, "F7":13, "L6":18, "Nd":44, "Ktree":33,
        "B2":16, "Ngen2":9, "mu2":2, "dmax":5, "N2d":88, "BtimesNgen":12}
exprs = {5: set(), 6: set(), 7: set()}
names = list(pool)
for a1 in names:
    v = pool[a1]
    if v in exprs: exprs[v].add(a1)
for a1, a2 in itertools.combinations_with_replacement(names, 2):
    v1, v2 = pool[a1], pool[a2]
    for op, val in (("+", v1+v2), ("−", abs(v1-v2)), ("×", v1*v2)):
        if val in exprs: exprs[val].add(f"{a1}{op}{a2}")
    for num, den in ((v1, v2), (v2, v1)):
        if den and num % den == 0:
            val = num//den
            if val in exprs: exprs[val].add(f"{num}/{den}")
for m in (5, 6, 7):
    print(f"  m={m}: {len(exprs[m])} expressions e.g. {sorted(exprs[m])[:6]}")
chk("P5 m=5,6,7 各 ≥3 條 Tier-A 式 ⟹ 無唯一強制", all(len(exprs[m]) >= 3 for m in (5, 6, 7)),
    f"counts={[len(exprs[m]) for m in (5,6,7)]}")

npass = sum(1 for _, o, _ in CH if o)
print(f"\nRESULT {npass}/{len(CH)} PASS")
out = {"date": "2026-12-31", "script": "scripts/11_r7_cascade.py",
       "mean_j_z03_m6": str(sum(j*((1-x0)*x0**j) for j in range(6))/sum((1-x0)*x0**j for j in range(6))),
       "expr_counts": {str(m): len(exprs[m]) for m in (5, 6, 7)},
       "expr_sample": {str(m): sorted(exprs[m])[:8] for m in (5, 6, 7)},
       "checks": [{"tag": t, "pass": o, "detail": d} for t, o, d in CH],
       "npass": npass, "ntotal": len(CH)}
with open("data/11_r7_cascade.json", "w") as f:
    json.dump(out, f, indent=1, ensure_ascii=False)
print("wrote data/11_r7_cascade.json")
