#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M58 R1 — θ 之駐點結構、ℤ₂ 分級、EOM 吸引子
凍結判準：docs/01_r1_prereg.md（A1–A16；P1–P6）
執行：/usr/bin/python3 scripts/01_r1_phase_attractor.py
精確：A1–A12 全 Fraction／整數；A13–A16 為明示數值 ODE（協定見 prereg §四）
"""
import itertools, json, math, os, sys
from fractions import Fraction as Fr

import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import minimize_scalar

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(HERE, "data"); LOGS = os.path.join(HERE, "logs")
os.makedirs(DATA, exist_ok=True); os.makedirs(LOGS, exist_ok=True)

CH = []
def chk(tag, cond, detail=""):
    CH.append({"tag": tag, "pass": bool(cond), "detail": detail})
    print(f"{tag:5s} {'PASS' if cond else 'FAIL'}  {detail}")

# ══════════════════════════════════════════════════════════
# B0  A₅ ≅ PSL(2,5) 作用於 P¹(F₅)（6 點）⟹ 置換表示 6 = 1 ⊕ 5
# ══════════════════════════════════════════════════════════
P = 5
INF = 5                                   # 5 當 ∞

def sl25():
    out = []
    for a, b, c, d in itertools.product(range(P), repeat=4):
        if (a*d - b*c) % P == 1:
            out.append((a, b, c, d))
    return out

def act(m, x):
    a, b, c, d = m
    if x == INF:
        if c % P == 0:
            return INF
        return a * pow(c, -1, P) % P
    den = (c*x + d) % P
    if den == 0:
        return INF
    return (a*x + b) * pow(den, -1, P) % P

def perm_of(m):
    return tuple(act(m, x) for x in range(6))

G = sorted({perm_of(m) for m in sl25()})
CH_order = len(G)

def cyc_type(p):
    seen = [False]*len(p); t = []
    for i in range(len(p)):
        if seen[i]:
            continue
        n = 0; j = i
        while not seen[j]:
            seen[j] = True; j = p[j]; n += 1
        t.append(n)
    return tuple(sorted(t, reverse=True))

from collections import Counter
CLASSES = Counter(cyc_type(p) for p in G)

def conj_classes():
    """A₅ 之共軛類（q⁻¹∘p∘q 之 orbit）"""
    gp = set(G); seen = set(); out = []
    def inv(q):
        r = [0]*len(q)
        for i, x in enumerate(q):
            r[x] = i
        return tuple(r)
    INV = {q: inv(q) for q in G}
    for p in G:
        if p in seen:
            continue
        orb = {tuple(INV[q][p[q[i]]] for i in range(6)) for q in G}
        orb &= gp
        seen |= orb; out.append(len(orb))
    return sorted(out, reverse=True)

CCL = conj_classes()

# 5-維表示：基 b_j = e_j − e_∞（j = 0..4）⟹ 整數矩陣
def rep5(sig):
    M = [[0]*5 for _ in range(5)]
    k = sig[5]
    for j in range(5):
        sj = sig[j]
        if sj != 5:
            M[sj][j] += 1
        if k != 5:
            M[k][j] -= 1
    return M

REPS = [rep5(p) for p in G]

def matmul(A, B):
    return [[sum(A[i][k]*B[k][j] for k in range(5)) for j in range(5)] for i in range(5)]

def tr(A):
    return sum(A[i][i] for i in range(5))

ID = [[1 if i == j else 0 for j in range(5)] for i in range(5)]

def mpow(A, n):
    R = ID
    for _ in range(n):
        R = matmul(R, A)
    return R

TR1 = [tr(M) for M in REPS]
TRACES = Counter(TR1)

# 不可約：⟨χ,χ⟩ = (1/|G|) Σ χ(g)²（實表示） = 1
irr = Fr(sum(t*t for t in TR1), CH_order)

chk("A1", CH_order == 60 and CCL == [20, 15, 12, 12, 1],
    f"|A₅|={CH_order} 共軛類大小={CCL}（預期 20,15,12,12,1）；循環型={dict(CLASSES)}")
chk("A2", irr == 1 and dict(TRACES) == {5: 1, 1: 15, -1: 20, 0: 24},
    f"χ 分佈={dict(TRACES)} ⟨χ,χ⟩={irr}")

# ══════════════════════════════════════════════════════════
# B1  Sym^p 特徵標（牛頓恆等式）⟹ 分級重數
# ══════════════════════════════════════════════════════════
NP_ = 4
def power_sums(M, n):
    return [tr(mpow(M, k)) for k in range(1, n+1)]

def sym_chars(M, n):
    """h_0..h_n（= χ_{Sym^p}）由 n h_n = Σ_{k=1..n} p_k h_{n−k}"""
    p = power_sums(M, n)
    h = [Fr(1)]
    for k in range(1, n+1):
        s = sum(Fr(p[i-1]) * h[k-i] for i in range(1, k+1))
        h.append(s / k)
    return h

SYM = []          # SYM[g][p]
for M in REPS:
    h = sym_chars(M, NP_)
    SYM.append(h)
    for v in h:
        assert v.denominator == 1, "Sym^p 特徵標非整數"
SYM = [[int(v) for v in h] for h in SYM]

def mult1(p, q):
    return Fr(sum(SYM[g][p]*SYM[g][q] for g in range(CH_order)), CH_order)

GRAD = {(p, q): mult1(p, q) for p in range(NP_+1) for q in range(NP_+1)}
for k, v in GRAD.items():
    assert v.denominator == 1
GRAD = {k: int(v) for k, v in GRAD.items()}

N5 = [int(mult1(p, 0)) for p in range(NP_+1)]
TOT = [sum(GRAD[(p, m-p)] for p in range(m+1)) for m in range(NP_+1)]

chk("A3", N5 == [1, 0, 1, 2, 2] and TOT == [1, 0, 3, 8, 16],
    f"n_p(單 5)={N5}｜mult₁ Sym^m(5⊕5)={TOT}")

QUAD = {"(2,0)": GRAD[(2, 0)], "(1,1)": GRAD[(1, 1)], "(0,2)": GRAD[(0, 2)]}
PURE = GRAD[(4, 0)] + GRAD[(0, 4)]
COS1 = GRAD[(3, 1)] + GRAD[(1, 3)]
COS2 = GRAD[(2, 2)]
chk("A4", PURE == 4 and COS1 == 6 and COS2 == 6 and PURE+COS1+COS2 == 16,
    f"純={PURE}｜cosθ={COS1}(={GRAD[(3,1)]}+{GRAD[(1,3)]})｜cos²θ={COS2}｜二次={QUAD}")

# ══════════════════════════════════════════════════════════
# B2  ℤ₂ 候選之倖存參數計數（按分級奇偶）
# ══════════════════════════════════════════════════════════
def keep(p, q, mode):
    if mode == "none":
        return True
    if mode == "diag":        # φ→−φ, χ→−χ ⟹ 符號 (−1)^(p+q)
        return (p + q) % 2 == 0
    if mode == "rel":         # φ→−φ, χ 不變 ⟹ 符號 (−1)^p
        return p % 2 == 0
    if mode == "Z4":          # φ→iφ ⟹ 符號 i^p；實不變量需 p≡0 mod 4
        return p % 4 == 0
    raise ValueError(mode)

def counts(mode):
    q = sum(GRAD[(p, 2-p)] for p in range(3) if keep(p, 2-p, mode))
    c = sum(GRAD[(p, 3-p)] for p in range(4) if keep(p, 3-p, mode))
    u = sum(GRAD[(p, 4-p)] for p in range(5) if keep(p, 4-p, mode))
    return {"quad": q, "cubic": c, "quartic": u, "total": q+c+u}

Z2 = {m: counts(m) for m in ("none", "diag", "rel", "Z4")}
chk("A11", Z2["none"]["total"] == 27 and Z2["diag"]["total"] == 18
    and Z2["rel"]["total"] == 16 and Z2["rel"]["quartic"] == 10,
    f"none={Z2['none']['total']} diag={Z2['diag']} rel={Z2['rel']}")
c_odd = (not keep(3, 1, "rel")) and keep(3, 1, "diag") and (not keep(1, 3, "rel"))
chk("A12", c_odd and GRAD[(3, 1)] == GRAD[(1, 3)] == 3,
    f"ℤ₂^rel 下 (3,1) 為奇（{(3,1)} 乘積 −1）⟹ B₁≡0；ℤ₂^diag 下 (3,1) 為偶")

# ══════════════════════════════════════════════════════════
# B3  V(θ) = B₀ + B₁cosθ + B₂cos²θ 之駐點／穩定性／全域極小（精確）
# ══════════════════════════════════════════════════════════
GRID1 = [Fr(-3), Fr(-2), Fr(-1), Fr(-1, 2), Fr(0), Fr(1, 2), Fr(1), Fr(2), Fr(3)]
GRID2 = [Fr(-4), Fr(-2), Fr(-1), Fr(-1, 2), Fr(1, 2), Fr(1), Fr(2), Fr(4)]

def V(th, b1, b2):
    c = math.cos(th); return b1*c + b2*c*c

def Vpp_th(th, b1, b2):      # d²V/dθ²
    c = math.cos(th); s = math.sin(th)
    return -b1*c - 2*b2*(2*c*c - 1)

def exact_stationary(b1, b2):
    """回 (分類, 極小之 cos 值集合或端點標記)"""
    cand = []
    # θ ∈ {0, π}
    for th in (0.0, math.pi):
        cand.append(("end", th, float(Vpp_th(th, b1, b2))))
    if b2 != 0:
        xs = -b1/(2*b2)                       # 精確 Fraction
        if -1 < xs < 1:
            c = float(xs); th = math.acos(c)
            cand.append(("int", th, float(Vpp_th(th, b1, b2))))
    return cand

def global_min_theta(b1, b2):
    """獨立數值全域極小（dense 掃描 + 局部精修），回 θ*"""
    N = 20001
    ths = np.linspace(0, 2*np.pi, N, endpoint=False)
    vals = np.array([V(t, b1, b2) for t in ths])
    i = int(np.argmin(vals))
    d = ths[1]-ths[0]
    lo, hi = ths[i]-1.5*d, ths[i]+1.5*d
    r = minimize_scalar(lambda t: V(float(t), b1, b2),
                       bounds=(lo, hi), method="bounded",
                       options={"xatol": 1e-13})
    return float(r.x), float(r.fun)

SCAN = []
a5_ok = True; a6_ok = True; r45_fp = []; a9_ok = True
for b1 in GRID1:
    for b2 in GRID2:
        cand = exact_stationary(b1, b2)
        ints = [c for c in cand if c[0] == "int"]
        # A5：內點駐點存在 ⟺ |B₁| < 2|B₂|
        exist = len(ints) == 1
        pred_exist = abs(b1) < 2*abs(b2)
        a5_ok &= (exist == pred_exist)
        # A6：內點為極小 ⟺ B₂ > 0
        if exist:
            is_min = ints[0][2] > 0
            a6_ok &= (is_min == (b2 > 0))
        # R45 判準（缺 B₂>0）之真值 vs 是否真極小
        r45 = abs(b1) < 2*abs(b2)
        true_cp = exist and ints[0][2] > 0
        if r45 and not true_cp:
            r45_fp.append((str(b1), str(b2)))
        # A9：P2 四 regime 預測 vs 獨立數值全域極小
        mn_th, mn_v = global_min_theta(b1, b2)
        if b2 > 0 and abs(b1) < 2*b2:
            pred_cos = float(-b1/(2*b2))
            got_cos = math.cos(mn_th)
            ok = abs(abs(got_cos) - abs(pred_cos)) < 1e-6
            reg = "CP(±θ₀)"
        elif b2 > 0 and b1 >= 2*b2:
            ok = abs(math.cos(mn_th) + 1) < 1e-6; reg = "θ=π"
        elif b2 > 0 and b1 <= -2*b2:
            ok = abs(math.cos(mn_th) - 1) < 1e-6; reg = "θ=0"
        elif b2 < 0:
            ok = min(abs(math.cos(mn_th)-1), abs(math.cos(mn_th)+1)) < 1e-6
            reg = "端點"
        else:
            ok = min(abs(math.cos(mn_th)-1), abs(math.cos(mn_th)+1)) < 1e-6
            reg = "端點"
        a9_ok &= ok
        SCAN.append({"b1": str(b1), "b2": str(b2), "interior": exist,
                     "r45_cp": bool(r45), "true_cp": bool(true_cp),
                     "regime": reg, "theta_min_num": mn_th,
                     "cos_min_num": math.cos(mn_th)})

chk("A5", a5_ok, f"內點駐點存在 ⟺ |B₁|<2|B₂|（掃 {len(SCAN)} 點，0 例外）")
chk("A6", a6_ok, "內點為極小 ⟺ B₂>0（掃全格，0 例外）")
chk("A7", len(r45_fp) > 0 and all(Fr(p[1]) < 0 for p in r45_fp),
    f"R45 判準 false positive = {len(r45_fp)} 個，全部 B₂<0：{r45_fp[:6]}{'…' if len(r45_fp)>6 else ''}")
b1c, b2c = Fr(1), Fr(-1)
cnd = exact_stationary(b1c, b2c)
intc = [c for c in cnd if c[0] == "int"][0]
chk("A8", abs(intc[1]-math.acos(0.5)) < 1e-12 and intc[2] < 0
    and abs(math.cos(global_min_theta(b1c, b2c)[0]) + 1) < 1e-6,
    f"(1,−1)：x*=1/2 ⟹ θ*={intc[1]:.6f}，V''_θ={intc[2]:.6f}<0（極大）；全域極小 θ=π")
chk("A9", a9_ok, f"P2 相圖四 regime 與獨立數值全域極小逐點相符（{len(SCAN)} 點）")

th0 = math.acos(0.0)
chk("A10", abs(th0 - math.pi/2) < 1e-15 and Vpp_th(th0, 0, 1) > 0
    and abs(math.sin(th0)) == 1.0,
    f"B₁=0,B₂=1 ⟹ θ₀=π/2 精確、V''_θ=+{Vpp_th(th0,0,1):.1f}>0、|sinθ₀|=1（最大 CP）")

# ══════════════════════════════════════════════════════════
# B4  EOM 吸引子（數值；ΛCDM 背景；無量綱化）
# ══════════════════════════════════════════════════════════
Om, OL, Or = 19/60, 41/60, 9.2e-5

def E2(x):
    return Or*math.exp(-4*x) + Om*math.exp(-3*x) + OL

def dlnH2(x):
    return (-4*Or*math.exp(-4*x) - 3*Om*math.exp(-3*x)) / E2(x)

def run_ode(b1, b2, rho, th_i, x_max=math.log(1e4), n_out=40000):
    """ρ = m_θ/H₀；單位：f=1、位能尺度 1。θ_xx+(3+½dlnH²/dx)θ_x+V'(θ)/H² = 0"""
    m2 = Vpp_th(math.acos(max(-1, min(1, -b1/(2*b2)))), b1, b2) if b2 != 0 else 1.0
    if m2 <= 0:
        m2 = 2.0
    m = math.sqrt(m2)
    H0 = m/rho
    def rhs(x, y):
        th, v = y
        H2 = (H0**2)*E2(x)
        dV = -b1*math.sin(th) - 2*b2*math.sin(th)*math.cos(th)
        return [v, -(3 + 0.5*dlnH2(x))*v - dV/H2]
    x0 = math.log(1e-10)
    sol = solve_ivp(rhs, (x0, x_max), [th_i, 0.0], method="LSODA",
                    rtol=1e-10, atol=1e-12, max_step=0.0044,
                    dense_output=True)
    xs = np.linspace(x0, x_max, n_out)
    ys = sol.sol(xs)
    return sol, xs, ys[0], ys[1], m, H0

def minima_set(b1, b2):
    """精確極小集合（θ ∈ [0,2π)）"""
    out = []
    for th in (0.0, math.pi):
        if Vpp_th(th, b1, b2) > 0:
            out.append(th)
    if b2 != 0:
        xs = -b1/(2*b2)
        if -1 < xs < 1:
            c = float(xs); th = math.acos(c)
            if Vpp_th(th, b1, b2) > 0:
                out += [th, 2*math.pi - th]
    return sorted({round(t, 12) for t in out})

def dist_min(th, mins):
    d = []
    for mm in mins:
        d.append(abs((th - mm + math.pi) % (2*math.pi) - math.pi))
    return min(d)

PARAMS = [(1, 1), (3, 1), (1/2, 2), (0, 1), (1, -1), (0, -1)]
THI = [0.3, 1.0, 2.0, 3.0, 4.0, 5.0]
RHOS = [0.5, 5.0, 20.0, 100.0]

ODE = []
# (i) 參數掃描 @ ρ=100
for (b1, b2) in PARAMS:
    mins = minima_set(b1, b2)
    for thi in THI:
        sol, xs, th, v, m, H0 = run_ode(b1, b2, 100.0, thi)
        th_end = float(th[-1]); th_pres = float(np.interp(0.0, xs, th))
        ODE.append({"b1": b1, "b2": b2, "rho": 100.0, "theta_i": thi,
                    "theta_end": th_end, "theta_at_a1": th_pres,
                    "dist_min_end": dist_min(th_end, mins),
                    "dist_min_a1": dist_min(th_pres, mins),
                    "mins": mins, "success": bool(sol.success)})
# (ii) ρ 掃描 @ (1,1)（θ₀ = 2π/3）
b1p, b2p = 1, 1
minsp = minima_set(b1p, b2p)
for rho in RHOS:
    for thi in THI:
        sol, xs, th, v, m, H0 = run_ode(b1p, b2p, float(rho), thi)
        ODE.append({"b1": b1p, "b2": b2p, "rho": float(rho), "theta_i": thi,
                    "theta_end": float(th[-1]),
                    "theta_at_a1": float(np.interp(0.0, xs, th)),
                    "dist_min_end": dist_min(float(th[-1]), minsp),
                    "dist_min_a1": dist_min(float(np.interp(0.0, xs, th)), minsp),
                    "mins": minsp, "success": bool(sol.success)})

allok = all(o["success"] for o in ODE)
# A13：ρ ∈ {5,20,100} 之 θ_f → 最近極小（a=1，|Δ|<0.02）
sel13 = [o for o in ODE if o["rho"] in (5.0, 20.0, 100.0) and o["b1"] == 1 and o["b2"] == 1]
n13 = sum(1 for o in sel13 if o["dist_min_a1"] < 0.02)
chk("A13", n13 == len(sel13),
    f"ρ∈{{5,20,100}}、a=1：{n13}/{len(sel13)} 落於最近極小（|Δ|<0.02 rad）；"
    f"最小殘差={min(o['dist_min_a1'] for o in sel13):.2e}｜最大={max(o['dist_min_a1'] for o in sel13):.2e}")

# A14：振幅包絡指數（物質期；窗口 = [max(a_osc,10⁻³), 10·a_osc]）
def envelope_exponent(b1, b2, rho):
    sol, xs, th, v, m, H0 = run_ode(b1, b2, rho, 2.0, x_max=math.log(20.0), n_out=200000)
    a_osc = (3*math.sqrt(Om)/rho)**(2/3)
    lo, hi = max(a_osc, 1e-3), min(10*a_osc, 1.0)
    msk = (np.exp(xs) >= lo) & (np.exp(xs) <= hi)
    xw, tw = xs[msk], th[msk]
    # 局部極大
    idx = [i for i in range(1, len(tw)-1) if tw[i] > tw[i-1] and tw[i] >= tw[i+1]]
    if len(idx) < 8:
        return None, (lo, hi, len(idx))
    ai = np.exp(xw[idx]); amp = np.array([tw[i] for i in idx]) - np.median(tw)
    A = np.abs(amp)
    A = A[A > 1e-12]
    slope, _ = np.polyfit(np.log(ai[:len(A)]), np.log(A), 1)
    return float(slope), (lo, hi, len(idx))

sl14, win14 = envelope_exponent(1, 1, 100.0)
chk("A14", sl14 is not None and abs(sl14 + 1.5) <= 0.10,
    f"包絡指數={sl14 if sl14 is None else round(sl14,4)}（凍結 −1.50±0.10）｜窗口={win14}")

# A15：初值無關性 ⟹ θ_f ∈ 極小集（ρ=100，a=10⁴）
oth = [o for o in ODE if o["rho"] == 100.0 and o["b1"] == 1 and o["b2"] == 1]
n15 = sum(1 for o in oth if o["dist_min_end"] < 0.02)
chk("A15", n15 == len(oth),
    f"(1,1)、ρ=100、a=10⁴：{n15}/{len(oth)} 落於極小集 {oth[0]['mins']}")

# A16：凍結區 ρ<1 ⟹ θ_f = θ_i（★ 取 a=1 之 θ：a=10⁴ 時 3H<m 已不成立、前提失效）
fr_ = [o for o in ODE if o["rho"] == 0.5]
n16 = sum(1 for o in fr_ if abs(o["theta_at_a1"] - o["theta_i"]) < 1e-3)
chk("A16", n16 == len(fr_),
    f"ρ=0.5：{n16}/{len(fr_)} 保持初值（|Δ|<10⁻³）；例 Δ={abs(fr_[0]['theta_at_a1']-fr_[0]['theta_i']):.2e}")

chk("A0", allok, f"全 {len(ODE)} 次 ODE 積分 success")

# ══════════════════════════════════════════════════════════
# B5  後驗診斷（★ 非預註冊；只作機制定位，不計入 checks）
#     相位因子分級：B₁ 之來源、ℤ₂^rel 之實際死刑範圍
# ══════════════════════════════════════════════════════════
PHASE = {(2, 0): "e^{2iα}", (1, 1): "e^{iθ}", (0, 2): "e^{−2iβ}",
         (3, 0): "e^{3iα}", (2, 1): "e^{i(2α+θ)}", (1, 2): "e^{i(−α+2θ)}", (0, 3): "e^{−3iβ}",
         (4, 0): "e^{4iα}", (3, 1): "e^{i(3α−β)}", (2, 2): "e^{2iθ}", (1, 3): "e^{i(α−3β)}", (0, 4): "e^{−4iβ}"}
PURE_TH = [k for k, v in PHASE.items() if ("θ" in v and "α" not in v and "β" not in v)]
REL_SURV = [k for k in PHASE if k[0] % 2 == 0]
REL_PURE = [k for k in REL_SURV if k in PURE_TH]
print("\nDIAG 相位因子分級（B₁ 之來源）：")
for k in sorted(PHASE, key=lambda z: (sum(z), z)):
    print(f"DIAG   ({k[0]},{k[1]})  mult₁={GRAD[k]:2d}  相位 {PHASE[k]:12s}"
          f"{'  ← 純 θ' if k in PURE_TH else ''}"
          f"{'  [ℤ₂^rel 殺]' if k[0] % 2 else ''}")
print(f"DIAG 純 θ 扇區 = {PURE_TH} ⟹ cosθ 有兩個來源：(1,1) 二次混合 ＋ (3,1)/(1,3) 四次")
print(f"DIAG ℤ₂^rel 倖存扇區 = {REL_SURV}；其中純 θ 者 = {REL_PURE} ⟹ V(θ)=B₀+B₂cos2θ ⟹ θ₀=π/2")

# 後驗診斷：今日殘差之標度律 residual ≈ C/ρ（由 a=1 之 dist_min_a1 擬）
rows = [(o["rho"], o["theta_i"], o["dist_min_a1"]) for o in ODE
        if o["b1"] == 1 and o["b2"] == 1 and o["rho"] >= 5.0]
Cs = [d*r for (r, t, d) in rows]
import statistics as st
print(f"DIAG 殘差標度：residual·ρ 之均值={st.mean(Cs):.3f} 標準差={st.pstdev(Cs):.3f} "
      f"⟹ residual ≈ {st.mean(Cs):.2f}/ρ；達到 0.02 rad 需 ρ=m_θ/H₀ ≳ {st.mean(Cs)/0.02:.0f}")


# ══════════════════════════════════════════════════════════
n_pass = sum(1 for x in CH if x["pass"])
print(f"\nRESULT {n_pass}/{len(CH)} PASS")
print(f"A13 細目（a=1）：" + "｜".join(
    f"ρ={o['rho']:.0f} θi={o['theta_i']} Δ={o['dist_min_a1']:.3f}" for o in sel13[:12]))

out = {"checks": CH, "graded": {f"({p},{q})": v for (p, q), v in GRAD.items()},
       "sym_single5": N5, "sym_pairs": TOT, "z2": Z2,
       "scan": SCAN, "ode": ODE,
       "n_pass": n_pass, "n_total": len(CH)}
with open(os.path.join(DATA, "01_r1_phase_attractor.json"), "w") as f:
    json.dump(out, f, indent=1, ensure_ascii=False)
sys.exit(0 if n_pass == len(CH) else 1)
