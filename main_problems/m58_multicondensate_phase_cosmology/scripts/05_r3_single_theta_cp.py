#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M58 R3 — 一個 θ 可否同時給 δ_CKM 與 δ_PMNS
凍結判準：docs/05_r3_prereg.md（C1–C7；P1–P5）
結構（M52 R8/R9）：M_X = S_X + e^{iθ}c_X Â（S 實對稱任意；Â 反對稱方向【共用】1 維）
執行：/usr/bin/python3 scripts/05_r3_single_theta_cp.py
"""
import json, os, sys, itertools
import numpy as np
import sympy as sp

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(HERE, "data"); LOGS = os.path.join(HERE, "logs")
os.makedirs(DATA, exist_ok=True); os.makedirs(LOGS, exist_ok=True)

CH = []
def chk(tag, cond, detail=""):
    CH.append({"tag": tag, "pass": bool(cond), "detail": detail})
    print(f"{tag:3s} {'PASS' if cond else 'FAIL'}  {detail}")

# ══════════════════════════════════════════════════════════
# C1–C4  符號：J(θ) 之結構
# ══════════════════════════════════════════════════════════
th = sp.symbols("theta", real=True)
s, c = sp.symbols("s c", real=True)

def sym_mat(tag, vals):
    M = sp.zeros(3, 3)
    k = 0
    for i in range(3):
        for j in range(i, 3):
            M[i, j] = M[j, i] = sp.Rational(vals[k]); k += 1
    return M

def anti_mat(vals):
    A = sp.zeros(3, 3)
    A[0, 1] = sp.Rational(vals[0]); A[1, 0] = -A[0, 1]
    A[0, 2] = sp.Rational(vals[1]); A[2, 0] = -A[0, 2]
    A[1, 2] = sp.Rational(vals[2]); A[2, 1] = -A[1, 2]
    return A

Ahat = anti_mat([1, 2, -1])                      # 共用反對稱方向（M52 R9：秩 1）
CASES = [((1, 2, 3, 4, 5, 6), (6, 5, 4, 3, 2, 1), 1, 3),
         ((2, -1, 3, 5, 1, 4), (1, 3, -2, 4, 6, 2), 2, 1),
         ((3, 1, -2, 2, 4, 5), (5, -1, 2, 1, 3, 6), 1, 1)]

def Jdet(Su, Sd, cu, cd):
    Mu = Su + sp.exp(sp.I*th)*cu*Ahat
    Md = Sd + sp.exp(sp.I*th)*cd*Ahat
    Hu = sp.simplify(Mu*Mu.H)
    Hd = sp.simplify(Md*Md.H)
    Cm = sp.simplify(Hu*Hd - Hd*Hu)
    return sp.simplify(sp.im(sp.expand(sp.det(Cm))))

maxdeg = 0; only_sin = True; results = []
def reduce_to_sin(expr, kmax=8):
    """把 cosθ 之偶冪換成 1−sin²θ（先驗：J 為 θ 之奇函數）"""
    e = sp.expand(sp.expand_trig(expr))
    for k in range(kmax, 1, -2):
        e = e.subs(sp.cos(th)**k, sp.cos(th)**(k-2)*(1 - sp.sin(th)**2))
    return sp.expand(e)

for (vu, vd, cu, cd) in CASES:
    J = Jdet(sym_mat("u", vu), sym_mat("d", vd), cu, cd)
    odd_th = sp.simplify(J.subs(th, -th) + J) == 0          # J(−θ) = −J(θ)
    inv_pi = sp.simplify(J.subs(th, sp.pi - th) - J) == 0   # J(π−θ) = J(θ) ⟹ 只經 sinθ
    only_sin &= bool(odd_th and inv_pi)
    Jr = reduce_to_sin(J)
    poly = sp.Poly(Jr, sp.sin(th))
    deg = poly.degree()
    odd = all(m[0] % 2 == 1 for m in poly.monoms())
    maxdeg = max(maxdeg, deg)
    only_sin &= bool(odd)
    results.append(Jr)
    print(f"CASE cu={cu},cd={cd}：奇={odd_th} 只經sin={inv_pi}｜deg_s={deg}｜奇次={odd}")
    print(f"          J = {sp.factor(Jr)}")

chk("C1", only_sin, "J 係 θ 之奇函數且對 θ→π−θ 不變 ⟹ 只經 sinθ（3 組有理樣本，精確）")
chk("C2", maxdeg <= 3, f"sinθ 之最高次 = {maxdeg}（預期 ≤ 3 ⟹ J = sinθ(a+b sin²θ)）")

J0 = [Jdet(sym_mat("u", v[0]), sym_mat("d", v[1]), v[2], v[3]).subs(th, 0) for v in CASES]
Jpi = [Jdet(sym_mat("u", v[0]), sym_mat("d", v[1]), v[2], v[3]).subs(th, sp.pi) for v in CASES]
Jh = [sp.simplify(Jdet(sym_mat("u", v[0]), sym_mat("d", v[1]), v[2], v[3]).subs(th, sp.pi/2))
      for v in CASES]
chk("C3", all(sp.simplify(x) == 0 for x in J0+Jpi),
    f"J(0)={J0}｜J(π)={Jpi} ⟹ 兩扇區同時歸零")
chk("C4", all(sp.simplify(x) != 0 for x in Jh),
    f"J(π/2)={[sp.nsimplify(x) for x in Jh]} ≠ 0（一般 S）")

# ══════════════════════════════════════════════════════════
# C5  自由度表
# ══════════════════════════════════════════════════════════
PAR = {"S_u": 6, "S_d": 6, "S_l": 6, "c_u": 1, "c_d": 1, "c_l": 1, "theta(共用)": 1}
OBS = {"夸克質量": 6, "CKM 角": 3, "δ_CKM": 1, "荷電輕子質量": 3, "PMNS 角": 3, "δ_PMNS": 1}
np_, no = sum(PAR.values()), sum(OBS.values())
chk("C5", np_-no == 5, f"參數 {np_} 對可觀測 {no} ⟹ 盈餘 {np_-no} ⟹ 一 θ 足以容納兩 δ")

# ══════════════════════════════════════════════════════════
# C6–C7  reachability（數值）
# ══════════════════════════════════════════════════════════
Ahat_n = np.array([[0, 1, 2], [-1, 0, -1], [-2, 1, 0]], dtype=float)

def rand_sym(rng):
    M = rng.normal(size=(3, 3)); return (M+M.T)/2
def rand_anti(rng):
    M = rng.normal(size=(3, 3)); return (M-M.T)/2

def delta_of(Su, Sd, cu, cd, theta):
    Mu = Su + np.exp(1j*theta)*cu*Ahat_n
    Md = Sd + np.exp(1j*theta)*cd*Ahat_n
    Uu, _, _ = np.linalg.svd(Mu); Ud, _, _ = np.linalg.svd(Md)
    V = Uu.conj().T @ Ud
    Z = V[0, 0]*V[1, 1]*np.conj(V[0, 1])*np.conj(V[1, 0])
    return float(np.angle(Z))          # δ（mod 2π），退化時無定義

rng = np.random.default_rng(20261215)
THS = np.linspace(0.4, 2*np.pi-0.4, 240)   # 避開 θ=0,π 之 δ 不連續（δ 於該處由 0 跳 π）

# （一）固定 S：曲線維度
Su, Sd, Sl, Sn = (rand_sym(rng) for _ in range(4))
cur_q = [delta_of(Su, Sd, 1.0, 1.0, t) for t in THS]
cur_l = [delta_of(Sl, Sn, 1.0, 1.0, t) for t in THS]
pairs = np.array(list(zip(np.unwrap(cur_q), np.unwrap(cur_l))))   # 去分支切割
# 1 維判據：PCA 之第二主成分 vs 第一
pc = np.linalg.svd(pairs - pairs.mean(0), compute_uv=False)
chk("C6", pc[1]/pc[0] < 0.05,
    f"固定 S 之 (δ_q,δ_l) 曲線（unwrap 後）奇異值比 = {pc[1]/pc[0]:.2e}（判據 <0.05）")
# 診斷（非預註冊）：1 維性之替代量 = 單一曲線在 8×8 箱之佔箱數
occ = np.zeros((BINS0 := 8, BINS0), dtype=int)
for (a_, b_) in zip(np.unwrap(cur_q), np.unwrap(cur_l)):
    i = min(BINS0-1, max(0, int((a_ % (2*np.pi))/(2*np.pi)*BINS0)))
    j = min(BINS0-1, max(0, int((b_ % (2*np.pi))/(2*np.pi)*BINS0)))
    occ[i, j] += 1
nz_curve = int((occ > 0).sum())
print(f"DIAG 單一 S 之曲線佔箱 = {nz_curve}/64（1 維曲線之上限 ~16；2 維區域會填滿）")

# （二）隨機 S 集：覆蓋
BINS = 8
cover = np.zeros((BINS, BINS), dtype=int)
samples = []
for k in range(200):
    Su, Sd, Sl, Sn = (rand_sym(rng) for _ in range(4))
    t = rng.uniform(0.05, 2*np.pi-0.05)
    dq = delta_of(Su, Sd, 1.0, 1.0, t); dl = delta_of(Sl, Sn, 1.0, 1.0, t)
    samples.append((dq, dl))
    iq = min(BINS-1, max(0, int((dq+np.pi)/(2*np.pi)*BINS)))
    il = min(BINS-1, max(0, int((dl+np.pi)/(2*np.pi)*BINS)))
    cover[iq, il] += 1
nz = int((cover > 0).sum())
chk("C7", nz >= 20, f"隨機 S（200 抽）在 (δ_q,δ_l) 之 8×8 箱覆蓋 = {nz}/64 箱 ⟹ 無參數無關之關係")

# θ→0,π 之連鎖（數值旁證）
dq0 = delta_of(Su, Sd, 1.0, 1.0, 1e-8); dl0 = delta_of(Sl, Sn, 1.0, 1.0, 1e-8)
print(f"DIAG θ→0：δ_q={dq0:.3e}、δ_l={dl0:.3e}（兩者同趨 0/π ⟹ 同生同滅）")

# ── 診斷（非預註冊）：[A,S] = 0 之特殊情形 ⟹ J = sinθ(a+b sin²θ) 成立
#    （前置：C1/C2 FAIL ⟹ P1 之形式只在 [A,S]=0 之下成立；此處機核該條件）
Sc = sp.diag(1, 3, 1)                  # S_00 = S_22 ⟹ 與 Ac = anti([0,1,0]) 可換
Ac = anti_mat([0, 1, 0])
Sd2 = sp.diag(2, 1, 2)
comm = sp.simplify(Ac*Sc - Sc*Ac)
H1 = sp.simplify((Sc + sp.exp(sp.I*th)*2*Ac)*(Sc + sp.exp(sp.I*th)*2*Ac).H)
H2 = sp.simplify((Sd2 + sp.exp(sp.I*th)*3*Ac)*(Sd2 + sp.exp(sp.I*th)*3*Ac).H)
Jc1 = sp.simplify(sp.im(sp.expand(sp.det(H1*H2 - H2*H1))))
odd_c = sp.simplify(Jc1.subs(th, -th) + Jc1) == 0
inv_c = sp.simplify(Jc1.subs(th, sp.pi - th) - Jc1) == 0
print(f"DIAG [A,S]=0：comm={comm}｜奇={odd_c}｜只經 sin={inv_c}｜J={sp.factor(reduce_to_sin(Jc1))}")

n_pass = sum(1 for x in CH if x["pass"])
print(f"\nRESULT {n_pass}/{len(CH)} PASS")
out = {"checks": CH, "params": PAR, "obs": OBS, "surplus": np_-no,
       "curve_sv_ratio": float(pc[1]/pc[0]), "cover_bins": nz,
       "J_at_pi2": [str(sp.nsimplify(x)) for x in Jh],
       "n_pass": n_pass, "n_total": len(CH)}
with open(os.path.join(DATA, "05_r3_single_theta_cp.json"), "w") as fo:
    json.dump(out, fo, indent=1, ensure_ascii=False)
sys.exit(0 if n_pass == len(CH) else 1)
