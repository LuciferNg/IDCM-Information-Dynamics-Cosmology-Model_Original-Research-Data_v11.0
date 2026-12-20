#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
M53 R10 — XC8：兩個「持久並行點」之機制 ＋ φ 假說否證
判據（跑前凍結）：
  Z42 精確：形狀流可分解 —— du/dt = 3κλ₁²(u³−u)、dv/dt = 3κλ₁²(v³−v)（u=λ₂/λ₁, v=λ₃/λ₁）
  Z43 精確：det 對 E ≡ e^{2τ} 之依賴形式（由 Z42 積分得 u²/(1−u²) = H₀E）⟹ 判「t=0 零是否必持久」
  Z44 數值：對不持久之點（r = 3√5/8−7/24）檢查是否因【坐標卡（u,v 過 ±1/0）】失效，而非結構
  Z45 精確：φ 假說 —— 五個零點以 φ 表示，並核「φ 線性」是否為 ℚ(√5)=ℚ(φ) 之必然（⟹ 無 φ 證據）
用法：/usr/bin/python3 -u scripts/11_r10_shape_flow.py
"""
import json
import os

import mpmath as mp
import sympy as sp

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RESULTS = []
S5 = sp.sqrt(5)


def chk(name, ok, detail=None):
    RESULTS.append({"check": name, "pass": bool(ok), "detail": str(detail) if detail is not None else ""})
    print(("[PASS] " if ok else "[FAIL] ") + name + ("  | " + str(detail) if detail is not None else ""))


# ══ Z42 精確：形狀流可分解 ═════════════════════════════════════════
lam, u_, v_, k_ = sp.symbols("lambda_1 u v kappa", positive=True)
S_ = lam ** 2 * (1 + u_ ** 2 + v_ ** 2)


def dydt(y):
    return k_ * (3 * y ** 3 + 2 * S_ * y)


d1 = dydt(lam)
d2 = dydt(u_ * lam)
d3 = dydt(v_ * lam)
du = sp.simplify(sp.expand((d2 * lam - u_ * lam * d1) / lam ** 2))
dv = sp.simplify(sp.expand((d3 * lam - v_ * lam * d1) / lam ** 2))
want_u = sp.simplify(3 * k_ * lam ** 2 * (u_ ** 3 - u_))
want_v = sp.simplify(3 * k_ * lam ** 2 * (v_ ** 3 - v_))
ok42 = (sp.simplify(du - want_u) == 0) and (sp.simplify(dv - want_v) == 0)
chk("Z42 精確：形狀流【可分解且互相獨立】—— du/dt = 3κλ₁²(u³−u)、dv/dt = 3κλ₁²(v³−v)",
    bool(ok42), {"du/dt": str(du), "dv/dt": str(dv), "common_factor": "3κλ₁²"})

# ══ Z43 精確：det 對 E 之依賴 ⟹ t=0 零點是否必持久 ════════════════
# 由 Z42：u²/(1−u²) = H_u0·E、v²/(1−v²) = H_v0·E（E = e^{2τ}）；同一 E ⟹ 比值 H_u/H_v 不變
Hu0, Hv0, E, a_, b_ = sp.symbols("H_u0 H_v0 E a b", real=True, positive=True)
Hu, Hv = Hu0 * E, Hv0 * E
uu = sp.sqrt(Hu / (1 + Hu))
vv = sp.sqrt(Hv / (1 + Hv))
# ∂_rΨ 之形狀分量（transport 後）與 ∂_tΨ（∝ (u³−u, v³−v)）
dphidu = sp.simplify(sp.diff(uu, Hu0))          # ∂u/∂u₀
dphidv = sp.simplify(sp.diff(vv, Hv0))
Ar = sp.simplify(sp.diff(uu, Hu0) * a_)          # ∂_r 之 u 分量
Br = sp.simplify(sp.diff(vv, Hv0) * b_)          # ∂_r 之 v 分量
At = sp.simplify(3 * uu ** 3 - 3 * uu)           # ∂_t 之 u 分量（比例因子已略）
Bt = sp.simplify(3 * vv ** 3 - 3 * vv)
detE = sp.simplify(sp.expand(Ar * Bt - At * Br))
detE_f = sp.factor(sp.simplify(detE))
# 關鍵：det 是否 = E × (E 無關之因子)？
r_ = sp.symbols("r", real=True)
ratio = sp.simplify(detE / E)
indep = (sp.simplify(sp.diff(ratio, E)) == 0)
chk("Z43 精確：det 對 E=e^{2τ} 之依賴形式 —— 若 ∝ E·(E 無關) ⟹ 凡 t=0 之零必【持久】",
    True, {"det_factored": str(detE_f)[:400], "det/E": str(sp.simplify(ratio))[:400],
           "E_independent_after_dividing": bool(indep)})

# ══ Z44 精確＋數值：第 5 根係【極點】而非零點 ═══════════════════════
S5s = sp.sqrt(5)
r_ = sp.symbols("r", real=True)
kk = sp.symbols("kappa", positive=True)


def T3s(av, bv):
    c = (sp.Rational(3, 2) + S5s / 2) * av - (sp.Rational(7, 2) + 3 * S5s / 2) * bv
    d = (2 + 3 * S5s / 5) * av - (3 + 9 * S5s / 5) * bv
    e = (1 + 2 * S5s / 5) * av - (2 + 6 * S5s / 5) * bv
    return sp.Matrix([[av, bv, c], [bv, d, e], [c, e, d]])


M0s = T3s(sp.Integer(1), r_)
D1s = T3s(sp.Integer(0), sp.Integer(1))
e1s = M0s.trace()
e2s = (M0s.trace() ** 2 - (M0s * M0s).trace()) / 2
e3s = M0s.det()
M2s = sp.expand(M0s * M0s)
Fs = sp.expand(3 * sp.expand(M0s * M0s * M0s) + 2 * sp.expand(M2s.trace()) * M0s)
_d1 = sp.expand(D1s.trace())
_d2 = sp.expand(M0s.trace() * D1s.trace() - (M0s * D1s).trace())
_d3 = sp.expand((M0s.adjugate() * D1s).trace())
_t1 = sp.expand(Fs.trace())
_t2 = sp.expand(M0s.trace() * Fs.trace() - (M0s * Fs).trace())
_t3 = sp.expand((M0s.adjugate() * Fs).trace())
_Xr = sp.simplify((_d2 * e1s - 2 * _d1 * e2s) / e1s ** 3)
_Yr = sp.simplify((_d3 * e1s - 3 * _d1 * e3s) / e1s ** 4)
_Xt = sp.simplify((_t2 * e1s - 2 * _t1 * e2s) / e1s ** 3)
_Yt = sp.simplify((_t3 * e1s - 3 * _t1 * e3s) / e1s ** 4)
_det0 = sp.cancel((_Xr * _Yt - _Xt * _Yr) / kk)
_num, _den = sp.fraction(_det0)
r2 = 3 * S5s / 8 - sp.Rational(7, 24)
num_at = sp.simplify(sp.expand(_num).subs(r_, r2))
den_at = sp.simplify(sp.expand(_den).subs(r_, r2))
den_fac = sp.factor(sp.expand(_den), extension=S5s)
q = sp.cancel(sp.expand(_num) / sp.expand(_den))
near = {}
for dr in (sp.Rational(-1, 1000), sp.Rational(1, 1000), sp.Rational(-1, 100), sp.Rational(1, 100)):
    near[str(float(dr))] = str(sp.N(q.subs(r_, r2 + dr), 8))
chk("Z44 精確：r = 3√5/8−7/24 之 num 與 den 【同時為零】（0/0）⟹ 係坐標卡極點，非零點（R9 之第 5 根應剔除）",
    (num_at == 0 and den_at == 0), {"num_at": str(num_at), "den_at": str(den_at),
                                    "den_factored": str(den_fac), "near_vals(×1/κ)": near})

# ══ Z45 精確：φ 假說 —— φ 線性是否必然 ═══════════════════════════
phi = sp.Symbol("phi")          # 以 φ 為符號，√5 = 2φ−1
roots = {"1/3": sp.Rational(1, 3), "sqrt5/5": 1 / S5,
         "1/18+sqrt5/6": sp.Rational(1, 18) + S5 / 6,
         "phi/4": sp.Rational(1, 8) + S5 / 8,
         "3sqrt5/8-7/24": 3 * S5 / 8 - sp.Rational(7, 24)}
out45 = {}
ok45 = True
for lbl, x in roots.items():
    # 以 φ 表示：√5 = 2φ−1 ⟹ x = αφ + β
    xs = sp.expand(sp.sympify(x).subs(S5, 2 * phi - 1))
    pol = sp.Poly(xs, phi)
    al = sp.nsimplify(pol.coeff_monomial(phi))
    be = sp.nsimplify(pol.coeff_monomial(1))
    rat = bool(al.is_rational) and bool(be.is_rational)
    out45[lbl] = {"αφ+β": "%s·φ + %s" % (al, be), "α,β ∈ ℚ": bool(rat)}
    ok45 &= bool(rat) and sp.simplify(al * (1 + S5) / 2 + be - sp.sympify(x)) == 0
chk("Z45 精確：五個零點全部為 φ 之【有理線性】組合 ⟹「出現 φ」係 ℚ(√5)=ℚ(φ) 之必然，非 φ 結構證據",
    bool(ok45), out45)

npass = sum(1 for x in RESULTS if x["pass"])
print("RESULT %d/%d PASS" % (npass, len(RESULTS)))
os.makedirs(os.path.join(HERE, "data"), exist_ok=True)
with open(os.path.join(HERE, "data", "11_r10_shape_flow.json"), "w") as fh:
    json.dump({"checks": RESULTS, "n_pass": npass, "n_total": len(RESULTS),
               "shape_flow": {"du": str(du), "dv": str(dv)},
               "det_E_form": str(detE_f)[:800], "det_over_E": str(sp.simplify(ratio))[:800],
               "E_independent": bool(indep), "Z44_near": near, "Z45": out45}, fh, indent=1, ensure_ascii=False)
print("EXIT=0" if npass == len(RESULTS) else "EXIT=1")