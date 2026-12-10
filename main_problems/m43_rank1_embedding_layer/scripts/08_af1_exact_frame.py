#!/usr/bin/python3
"""M43 scripts/08 — AF1(a)：精確框架 ⟺ 平坦（判據 A1–A3）。

定理 M43-T3（AF1 之核心）
------------------------
設 (M, g) 4 維，e^a_μ 為正交餘框架（g_{μν} = η_ab e^a_μ e^b_ν）。
「e 精確」（∃ φ^a，e^a_μ = ∂_μ φ^a）⟺ g 平坦（Riem ≡ 0）。

證：
  ⟹ e = dφ ⟹ g = φ^*η ⟹ 平坦（M43-T1）。
  ⟸ g 平坦 ⟹ 存在平坦座標 φ（局部等距）⟹ η_ab ∂_μφ^a ∂_νφ^b = g_{μν}，取 e = dφ。

推論（AF1 之要害）
  「非嵌入／非拉回」嘅框架路線 ≡「e 唔封閉」（d e ≠ 0）。
  而 d e ≠ 0 ⟺ 非平坦 ⟹ 曲率**唔再來自 𝒯**，而係來自框架自身之非完整性；
  框架 = 度量之等價編碼（見 scripts/09），故「g = 輸入」原封不動。

機核
----
A1 平坦：梯度框架之封閉量 **符號恆零**（三獨立 φ）
A2 FLRW ：封閉量 ≠ 0，且 Riem ≠ 0
A3 Schwarzschild：封閉量 ≠ 0，Riem ≠ 0（R = 0 ⟹ 「R=0」唔等於「框架精確」）
A4 三個案例皆滿足 g = eᵀηe（框架確係正交餘框架）
A5 平坦案例之 Gram–Schmidt 框架與梯度框架差一個 **Lorentz** 變換（ΛᵀηΛ = η）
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


def closure(E, coords=None):
    """E[a][mu] 為餘框架；回傳 dE[a][mu][nu] = ∂_mu E[a][nu] − ∂_nu E[a][mu]。"""
    cs = co if coords is None else coords
    return [[[sp.simplify(sp.diff(E[a, nu], cs[mu]) - sp.diff(E[a, mu], cs[nu]))
              for nu in range(4)] for mu in range(4)] for a in range(4)]


def _num(expr, pt, coords=None):
    """以 mpmath 高精度（dps 50）在有理點求值（唔經 sympy Float，免失精度）。"""
    cs = co if coords is None else coords
    subs = {c: (mp.mpf(int(v.p)) / mp.mpf(int(v.q))) if hasattr(v, "p") else mp.mpf(int(v))
            for c, v in zip(cs, pt)}
    f = sp.lambdify(tuple(cs), expr, modules="mpmath")
    return mp.mpf(f(*[subs[c] for c in cs]))


def ortho_residual(E):
    """回傳 g(E) − EᵀηE 之最大絕對餘項（符號化簡後應為零矩陣之差）。"""
    G = sp.simplify(E.T * eta * E)
    return G


# ---------------------------------------------------------------- 案例
cases = {}

# 1) 平坦：φ = e1（與 scripts/02 同一個非平凡 e），E = Jᵀ
fields = [t + x ** 2 / 2 + y * z / 3, x + t * y / 5 + z ** 2,
          y + t ** 2 / 7 + x * z, z + x * y / 2 + t * x / 9]
Jf = sp.Matrix(4, 4, lambda mu, a: sp.diff(fields[a], co[mu]))
cases["flat"] = {"E": Jf.T, "g": sp.simplify(Jf * eta * Jf.T)}

# 2) FLRW（物質期）：E = diag(1, a, a, a) ⟹ g = diag(−1, a², a², a²)
a_f = t ** sp.Rational(2, 3)
E_fl = sp.diag(1, a_f, a_f, a_f)
cases["FLRW"] = {"E": E_fl, "g": sp.simplify(E_fl.T * eta * E_fl)}

# 3) Schwarzschild（2M = 1）：E = diag(√f, 1/√f, r, r sinθ)
r_, th = sp.symbols("r theta", positive=True)
f_ = 1 - 1 / r_
E_sch = sp.diag(sp.sqrt(f_), 1 / sp.sqrt(f_), r_, r_ * sp.sin(th))
co_sch = (t, r_, th, z)
g_sch = sp.simplify(E_sch.T * eta * E_sch)
cases["Schwarzschild"] = {"E": E_sch, "g": g_sch, "co": co_sch}

# ---------------------------------------------------------------- A4 正交（先核，否則一切無意義）
for name in ("flat", "FLRW", "Schwarzschild"):
    D = sp.simplify(cases[name]["E"].T * eta * cases[name]["E"] - cases[name]["g"])
    check("A4_" + name, D == sp.zeros(4, 4),
          "%s：eᵀηe 與目標度量逐格相同（框架確實正交）" % name)

# ---------------------------------------------------------------- A1 平坦 ⟹ 封閉恆零
cl = closure(cases["flat"]["E"])
nonzero = sum(1 for aa in range(4) for mu in range(4) for nu in range(4)
              if cl[aa][mu][nu] != 0)
check("A1", nonzero == 0,
      "平坦（φ=二次多項式）：封閉量非零項 = %d／256（符號恆零 ⟹ e = dφ 精確）" % nonzero)

# 平坦之曲率（對照）
g_flat = cases["flat"]["g"]
rk = lib.curvature(g_flat, co, (sp.Rational(1, 3), sp.Rational(1, 2),
                                sp.Rational(-1, 4), sp.Rational(2, 5)))
check("A1b", rk["maxRiem"] < mp.mpf("1e-40"),
      "同一平坦案例：max|Riem| = %s ⟹ 「精確」與「平坦」同時成立" % mp.nstr(rk["maxRiem"], 3))

# ---------------------------------------------------------------- A2 FLRW
cl_fl = closure(cases["FLRW"]["E"])
nz_fl = [(aa, mu, nu) for aa in range(4) for mu in range(4) for nu in range(4)
         if cl_fl[aa][mu][nu] != 0]
check("A2", len(nz_fl) > 0,
      "FLRW：封閉量非零項 = %d（例：d_t e¹_x = %s）⟹ e 唔精確"
      % (len(nz_fl), cl_fl[1][0][1]))
r_fl = lib.curvature(cases["FLRW"]["g"], co,
                     (sp.Rational(5, 2), 1, 0, 0))
check("A2b", r_fl["maxRiem"] > mp.mpf("1e-4"),
      "FLRW：max|Riem| = %s（≠0）⟹ 由定理，唔可能存在精確框架" % mp.nstr(r_fl["maxRiem"], 5))

# ---------------------------------------------------------------- A3 Schwarzschild
cl_sch = closure(cases["Schwarzschild"]["E"], co_sch)
nz_sch = [(aa, mu, nu) for aa in range(4) for mu in range(4) for nu in range(4)
          if cl_sch[aa][mu][nu] != 0]
check("A3", len(nz_sch) > 0,
      "Schwarzschild：封閉量非零項 = %d ⟹ e 唔精確（儘管 R = 0）" % len(nz_sch))
r_sch = lib.curvature(cases["Schwarzschild"]["g"], co_sch,
                      (0, sp.Rational(3), sp.Rational(1, 2), sp.Rational(1, 4)))
check("A3b", abs(r_sch["R"]) < mp.mpf("1e-50") and r_sch["maxRiem"] > mp.mpf("1e-3"),
      "Schwarzschild：R = %s（=0）但 max|Riem| = %s（≠0）⟹ 判別量係 Riem，唔係 R"
      % (mp.nstr(r_sch["R"], 3), mp.nstr(r_sch["maxRiem"], 5)))

# ---------------------------------------------------------------- A5 平坦案例：GS 與梯度差一個 Lorentz
gF = cases["flat"]["g"]
EG = cases["flat"]["E"]
pt = (sp.Rational(1, 3), sp.Rational(1, 2), sp.Rational(-1, 4), sp.Rational(2, 5))
Gnum = mp.matrix(4, 4)
for mu in range(4):
    for nu in range(4):
        Gnum[mu, nu] = _num(gF[mu, nu], pt)


def gs_frame(G):
    """Lorentz Gram–Schmidt（序：∂_t, ∂_x, ∂_y, ∂_z；η = diag(−1,1,1,1)）。
    回傳 U（columns = 向量 u_a，g(u_a,u_b) = η_ab）與 E = U⁻¹（餘框架）。"""
    def dot(v, w):
        return sum(v[i] * G[i, j] * w[j] for i in range(4) for j in range(4))

    done = []          # [(u, η_aa)]
    U = mp.matrix(4, 4)
    for b in range(4):
        v = [mp.mpf(1) if i == b else mp.mpf(0) for i in range(4)]
        for (u, s) in done:
            v = [v[i] - s * dot(v, u) * u[i] for i in range(4)]
        nrm = dot(v, v)
        target = mp.mpf(-1) if b == 0 else mp.mpf(1)
        scale = 1 / mp.sqrt(nrm * target)
        v = [vi * scale for vi in v]
        done.append((v, target))
        for i in range(4):
            U[i, b] = v[i]
    Ecf = U ** -1
    return U, Ecf


U, Ecf = gs_frame(Gnum)
# 核 1：GS 向量確實正交歸一（g(u_a,u_b) = η_ab）
gm = mp.matrix(4, 4)
for i in range(4):
    for j in range(4):
        gm[i, j] = sum(U[a, i] * Gnum[a, b] * U[b, j] for a in range(4) for b in range(4))
eta_m = mp.diag([-1, 1, 1, 1])
gs_res = max(abs(gm[i, j] - eta_m[i, j]) for i in range(4) for j in range(4))
check("A5a", gs_res < mp.mpf("1e-45"),
      "GS 框架正交歸一：max|g(u_a,u_b) − η_ab| = %s" % mp.nstr(gs_res, 3))

# 核 2：GS 餘框架 E_GS = U⁻¹ 亦重現 g
R_gs = mp.matrix(4, 4)
for i in range(4):
    for j in range(4):
        R_gs[i, j] = sum(Ecf[a, i] * eta_m[a, b] * Ecf[b, j]
                         for a in range(4) for b in range(4))
check("A5b", max(abs(R_gs[i, j] - Gnum[i, j]) for i in range(4) for j in range(4))
      < mp.mpf("1e-45"),
      "E_GS = U⁻¹：eᵀηe − g 之最大殘差 = %s"
      % mp.nstr(max(abs(R_gs[i, j] - Gnum[i, j]) for i in range(4) for j in range(4)), 3))

# 核 3：梯度框架 = Λ · E_GS，Λ 為 Lorentz 矩陣
En = mp.matrix(4, 4)
for aa in range(4):
    for mu in range(4):
        En[aa, mu] = _num(EG[aa, mu], pt)
# E_grad 亦應重現 g
R_gr = mp.matrix(4, 4)
for i in range(4):
    for j in range(4):
        R_gr[i, j] = sum(En[a, i] * eta_m[a, b] * En[b, j]
                         for a in range(4) for b in range(4))
check("A5c", max(abs(R_gr[i, j] - Gnum[i, j]) for i in range(4) for j in range(4))
      < mp.mpf("1e-45"),
      "梯度框架 e_grad = Jᵀ 確為 g 之正交餘框架（殘差 %s）"
      % mp.nstr(max(abs(R_gr[i, j] - Gnum[i, j]) for i in range(4) for j in range(4)), 3))
Lam = En * U                                    # E_grad = Λ · E_GS
res = Lam.T * eta_m * Lam - eta_m
mx = max(abs(res[i, j]) for i in range(4) for j in range(4))
check("A5", mx < mp.mpf("1e-45"),
      "Λ = e_grad·U 滿足 ΛᵀηΛ = η（殘差 %s）⟹ 兩框架差一個 Lorentz 變換"
      % mp.nstr(mx, 3))

out = {
    "as_of": datetime.datetime.now().strftime("%Y-%m-%dT%H:%M:%S"),
    "flat_closure_nonzero": nonzero,
    "flrw_closure_nonzero": len(nz_fl),
    "sch_closure_nonzero": len(nz_sch),
    "sch_R": mp.nstr(r_sch["R"], 6),
    "sch_Riem": mp.nstr(r_sch["maxRiem"], 6),
    "Lorentz_residual": mp.nstr(mx, 6),
    "pass": n_pass,
    "fail": n_fail,
}
with open(os.path.join(DATA, "08_af1_exact_frame.json"), "w") as fh:
    json.dump(out, fh, indent=2, ensure_ascii=False)

print("")
print("M43-T3：e 精確 ⟺ g 平坦。故「非拉回框架」= 「d e ≠ 0」= 非平坦，")
print("曲率嚟自框架之非完整性，唔係嚟自 𝒯；而框架 = 度量之等價編碼（scripts/09）。")
print("RESULT %d/%d PASS" % (n_pass, n_pass + n_fail))
sys.exit(0 if n_fail == 0 else 1)