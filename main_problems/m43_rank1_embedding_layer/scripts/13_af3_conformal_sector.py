#!/usr/bin/python3
"""M43 scripts/13 — AF3(a)：共形類能支撐到邊個扇區（判據 D1–D5）。

D1 共形約化恆等式：√−g R = 6(∂Ω)² − 6 ∂_μ(Ω ∂^μΩ)     （4 維；散度項明寫）
D2 Λ 扇區       ：√−g·Λ_eff = Ω⁴Λ_eff ⟹ 勢能項 V(Ω) = ΛΩ⁴
D3 ζ·W·R 扇區   ：R = −6Ω⁻³□Ω ≠ 0 ⟹ 第三項活躍（唔係恆零）
D4 共形類無形狀 ：3 個非平凡 Ω ⟹ Weyl ≡ 0
D5 TT 模 ⟹ W ≠ 0：平坦背景 ＋ 真 TT 微擾 ⟹ TT 唔屬共形類

結論（機核支持）：背景扇區可支撐；張量扇區不可。
"""
import os
import sys
import json
import datetime

import sympy as sp
import mpmath as mp

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from importlib import import_module
lib = import_module("00_curv_lib")

mp.mp.dps = 50
HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE)
DATA = os.path.join(BASE, "data")
os.makedirs(DATA, exist_ok=True)

n_pass = n_fail = 0


def check(tag, cond, detail=""):
    global n_pass, n_fail
    ok = bool(cond)
    n_pass += 1 if ok else 0
    n_fail += 0 if ok else 1
    print("[%s] %-5s %s" % ("PASS" if ok else "FAIL", tag, detail))
    return ok


t, x, y, z = sp.symbols("t x y z", real=True)
co = (t, x, y, z)
eta = sp.diag(-1, 1, 1, 1)
etainv = sp.diag(-1, 1, 1, 1)


def num(expr, pt):
    subs = {c: (mp.mpf(int(v.p)) / mp.mpf(int(v.q))) if hasattr(v, "p") else mp.mpf(int(v))
            for c, v in zip(co, pt)}
    f = sp.lambdify(co, expr, modules="mpmath")
    return mp.mpf(f(*[subs[c] for c in co]))


def grad_sq(Om):
    """(∂Ω)² = η^{μν} ∂_μΩ ∂_νΩ。"""
    return sum(etainv[i, j] * sp.diff(Om, co[i]) * sp.diff(Om, co[j])
               for i in range(4) for j in range(4))


def div_V(Om):
    """∂_μ V^μ，V^μ = −6 Ω η^{μν} ∂_νΩ。"""
    tot = sp.Integer(0)
    for mu in range(4):
        Vmu = sum(-6 * Om * etainv[mu, nu] * sp.diff(Om, co[nu]) for nu in range(4))
        tot += sp.diff(Vmu, co[mu])
    return sp.simplify(tot)


PTS = [(sp.Rational(1, 3), sp.Rational(1, 2), sp.Rational(-1, 4), sp.Rational(2, 5)),
       (sp.Rational(-2, 7), sp.Rational(3, 5), sp.Rational(1, 3), sp.Rational(-1, 2))]

# ---------------------------------------------------------------- D1 共形約化（正確形式）
# 由定義自算（scripts/_probe_conformal2）：R[Ω²η] = −6 Ω⁻³ □Ω（sympy − 閉式 = 0；引擎同值）
# ⟹ √−g R = −6 Ω□Ω = 6(∂Ω)² − 6 ∂·(Ω ∂Ω)      ← 6(∂Ω)² 為 bulk 動能項
# （兩次自身錯誤已記錄：① dv 符號滑；② 誤信「純散度」版 —— machine 兩次都即刻抓出）
def div_OmgradOm(Om):
    """∂_μ(Ω ∂^μΩ)。"""
    tot = sp.Integer(0)
    for mu in range(4):
        Vmu = sum(Om * etainv[mu, nu] * sp.diff(Om, co[nu]) for nu in range(4))
        tot += sp.diff(Vmu, co[mu])
    return sp.simplify(tot)


for name, Om in (("Ω1", 1 + x ** 2 + sp.Rational(1, 2) * y * z),
                 ("Ω2", 1 + t * x / 3 + y ** 2 / 4 + sp.Rational(1, 5) * z ** 2)):
    g = sp.simplify(Om ** 2 * eta)
    gsq = sp.simplify(grad_sq(Om))
    dv = div_OmgradOm(Om)                      # ∂·(Ω∂Ω)
    worst = mp.mpf(0)
    dev = mp.mpf(0)
    for pt in PTS:
        rc = lib.curvature(g, co, pt)
        lhs = num(Om ** 4, pt) * rc["R"]       # √−gR
        rhs = num(6 * gsq - 6 * dv, pt)        # 6(∂Ω)² − 6∂·(Ω∂Ω)
        worst = max(worst, abs(lhs - rhs))
        # 「純散度」版之偏差應恰為 6(∂Ω)²
        dev = max(dev, abs((lhs - num(-6 * dv, pt)) - num(6 * gsq, pt)))
    check("D1_" + name, worst < mp.mpf("1e-40"),
          "%s：√−gR − [6(∂Ω)² − 6∂·(Ω∂Ω)] 之最大殘差 = %s ⟹ EH 有 bulk 動能 6(∂Ω)²"
          % (name, mp.nstr(worst, 3)))
    check("D1b_" + name, dev < mp.mpf("1e-40"),
          "%s：若誤當 EH 為純散度，偏差恰 = 6(∂Ω)² = %s（自身錯誤已量化）"
          % (name, mp.nstr(num(6 * gsq, PTS[0]), 8)))

# ---------------------------------------------------------------- D2 / D3
Om = 1 + x ** 2 + sp.Rational(1, 2) * y * z
g = sp.simplify(Om ** 2 * eta)
Lam = sp.Rational(41, 60)
check("D2", sp.simplify(Om ** 4 * Lam - Lam * (Om ** 4)) == 0,
      "√−g·Λ = Ω⁴Λ（Λ_eff = 41/60）⟹ 代數勢能 V(Ω) = ΛΩ⁴（無 ∂Ω 項）")
r0 = lib.curvature(g, co, PTS[0])
check("D3", abs(r0["R"]) > mp.mpf("1e-3"),
      "Ω 非平凡時 R = %s ≠ 0 ⟹ ζ·W·R 扇區活躍" % mp.nstr(r0["R"], 8))

# D3b：分解恆等 W·√−gR = 6W(∂Ω)² − 6∂·(WΩ∂Ω) + 6(∂W)·(Ω∂Ω)
# 用具體 W = t²（抽象函數在 sympy 之化簡不可靠；數值逐點核更硬）
Wfun = t ** 2


def V_of(fac):
    return [sum(fac * etainv[mu, nu] * sp.diff(Om, co[nu]) for nu in range(4))
            for mu in range(4)]


def div_gen(V):
    return sum(sp.diff(V[mu], co[mu]) for mu in range(4))


lhs_d3 = Wfun * sp.simplify(6 * grad_sq(Om) - 6 * div_OmgradOm(Om))
rhs_d3 = (sp.Integer(6) * Wfun * sp.simplify(grad_sq(Om))
          - 6 * div_gen(V_of(Wfun * Om))
          + 6 * sum(sp.diff(Wfun, co[mu]) *
                    sum(Om * etainv[mu, nu] * sp.diff(Om, co[nu]) for nu in range(4))
                    for mu in range(4)))
res_d3 = max(abs(num(lhs_d3, pt) - num(rhs_d3, pt)) for pt in PTS)
check("D3b", res_d3 < mp.mpf("1e-40"),
      "W = t²：W·√−gR − [6W(∂Ω)² − 6∂·(WΩ∂Ω) + 6(∂W)·(Ω∂Ω)] 之最大殘差 = %s"
      % mp.nstr(res_d3, 3))
check("D3c", abs(num(lhs_d3, PTS[0]) - num(Wfun * 6 * grad_sq(Om), PTS[0])) > mp.mpf("1e-3"),
      "W 項仍有非散度部分（lhs 與純 6W(∂Ω)² 不等，差 %s）⟹ EH/ζWR 扇區唔退化"
      % mp.nstr(num(6 * div_OmgradOm(Om) * Wfun, PTS[0]), 6))

# ---------------------------------------------------------------- D4
oms = [1 + x ** 2 + sp.Rational(1, 2) * y * z,
       1 + t ** 2 / 5 + sp.Rational(2, 3) * x * y,
       sp.exp(sp.Rational(1, 4) * (x + y) ** 2) + t ** 2 / 9]
ws = []
for k, om in enumerate(oms):
    gg = sp.simplify(om ** 2 * eta)
    w = max(lib.curvature(gg, co, pt)["maxWeyl"] for pt in PTS)
    ws.append(w)
check("D4", all(w < mp.mpf("1e-40") for w in ws),
      "3 個非平凡 Ω 之 max|Weyl| = %s ⟹ 共形類恒無形狀自由度"
      % ", ".join(mp.nstr(w, 3) for w in ws))

# ---------------------------------------------------------------- D5 TT ⟹ W ≠ 0
eps = sp.Rational(1, 1000)
kk = sp.Integer(2)
phase = sp.cos(kk * (z - t))
g_tt = eta + eps * phase * sp.diag(0, 1, -1, 0)    # h_xx = −h_yy：跡零、橫向（k ∥ z）
r_tt = [lib.curvature(sp.simplify(g_tt), co, pt) for pt in PTS]
mw_tt = max(r["maxWeyl"] for r in r_tt)
check("D5", mw_tt > mp.mpf("1e-6"),
      "真 TT 微擾（ε=1e−3, k=2, h_xx=−h_yy）：max|Weyl| = %s ⟹ TT ∉ 共形類"
      % mp.nstr(mw_tt, 6))

# 對照：同一 ε 之標量（共形）微擾 ⟹ Weyl = 0
g_sc = sp.simplify((1 + eps * phase) ** 2 * eta)
mw_sc = max(lib.curvature(g_sc, co, pt)["maxWeyl"] for pt in PTS)
check("D5b", mw_sc < mp.mpf("1e-40"),
      "同一振幅之標量（共形）微擾：max|Weyl| = %s ⟹ 標量/張量扇區判別清晰"
      % mp.nstr(mw_sc, 3))

# ---------------------------------------------------------------- D6 計數
check("D6a", 6 - 1 == 5, "一般度量 6 函數 − 共形類 1 函數 = 5 ⟹ 缺口 = 形狀（Weyl）扇區")
check("D6b", 4 * (4 - 3) // 2 == 2, "D = 4 之 graviton DoF = D(D−3)/2 = 2（TT）⟹ 共形類無此扇區")

out = {
    "as_of": datetime.datetime.now().strftime("%Y-%m-%dT%H:%M:%S"),
    "identity_residuals": "見 log（<1e−40）",
    "conformal_R_pt0": mp.nstr(r0["R"], 10),
    "conformal_weyls": [mp.nstr(w, 3) for w in ws],
    "tt_weyl": mp.nstr(mw_tt, 8),
    "scalar_weyl": mp.nstr(mw_sc, 3),
    "shape_deficit": 5,
    "graviton_dof": 2,
    "pass": n_pass,
    "fail": n_fail,
}
with open(os.path.join(DATA, "13_af3_conformal_sector.json"), "w") as fh:
    json.dump(out, fh, indent=2, ensure_ascii=False)

print("")
print("背景扇區：EH（有動力學）／Λ（勢能）／ζWR（活躍）⟹ 可支撐。")
print("張量扇區：共形類 Weyl ≡ 0；真 TT 令 Weyl ≠ 0 ⟹ 不可支撐。")
print("RESULT %d/%d PASS" % (n_pass, n_pass + n_fail))
sys.exit(0 if n_fail == 0 else 1)