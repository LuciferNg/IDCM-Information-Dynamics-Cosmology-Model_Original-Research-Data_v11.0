#!/usr/bin/python3
"""M43 scripts/00 — 曲率引擎 + 自校準（本輪所有 C2／C3／C6／C7 判據之基礎）。

設計原則
--------
* 符號層只做「微分」（sympy），數值層做「張量代數」（mpmath dps=60）。
  如此避免 4x4 符號矩陣求逆爆量，同時在有理點上無 float 取消。
* 引擎必須先自校準（M43 docs/01 §七 P2）：Minkowski、dS、FLRW、Schwarzschild。
  校準唔過 ⟹ 停，唔准拿引擎去判任何嘢。

本檔自校準即為 script（有 RESULT 行），可獨立運行；其他腳本 import 其函數。
"""
import sys
import os

import sympy as sp
import mpmath as mp

mp.mp.dps = 60
HERE = os.path.dirname(os.path.abspath(__file__))


def _ev(expr, subs):
    """以 mpmath 高精度在有理點求值（subs: sym -> mpf/Fraction/int）。"""
    f = sp.lambdify(tuple(subs.keys()), expr, modules="mpmath")
    return mp.mpf(f(*[mp.mpf(str(v)) if not isinstance(v, mp.mpf) else v
                      for v in subs.values()]))


def curvature(g_sym, coords, pt):
    """回傳 dict: Riem (4^4 張量, R_{ρσμν}), Ricci, Rscalar, Weyl, g, ginv。

    g_sym : sympy 4x4 Matrix（座標符號之表達式）
    coords: 4 個 sympy 符號
    pt    : 四元有理點（Fraction / int / mpf）
    """
    n = 4
    subs = {c: pt[k] for k, c in enumerate(coords)}

    # 1) 符號微分（不代數，只微分）
    dg = [[[[sp.diff(g_sym[a, b], c) for b in range(n)] for a in range(n)]
           for c in coords]]
    dg = dg[0]  # dg[s][a][b] = d_s g_ab
    ddg = [[[[[sp.diff(dg[s][a][b], c) for b in range(n)] for a in range(n)]
             for s in range(n)] for c in coords]]
    ddg = ddg[0]  # ddg[c][s][a][b] = d_c d_s g_ab

    # 2) 數值化
    G = [[_ev(g_sym[a, b], subs) for b in range(n)] for a in range(n)]
    Ginv = mp.matrix(G) ** -1
    Ginv = [[Ginv[a, b] for b in range(n)] for a in range(n)]
    DG = [[[_ev(dg[s][a][b], subs) for b in range(n)] for a in range(n)]
          for s in range(n)]
    DDG = [[[[_ev(ddg[c][s][a][b], subs) for b in range(n)] for a in range(n)]
            for s in range(n)] for c in range(n)]

    # 3) Christoffel
    Gam = [[[mp.mpf(0) for _ in range(n)] for _ in range(n)] for _ in range(n)]
    for lam in range(n):
        for mu in range(n):
            for nu in range(n):
                acc = mp.mpf(0)
                for s in range(n):
                    acc += Ginv[lam][s] * (DG[mu][nu][s] + DG[nu][mu][s]
                                           - DG[s][mu][nu])
                Gam[lam][mu][nu] = acc / 2

    # 4) d(Gam)：用 d(ginv) = -ginv (dg) ginv
    DGinv = [[[mp.mpf(0) for _ in range(n)] for _ in range(n)] for _ in range(n)]
    for c in range(n):
        for a in range(n):
            for b in range(n):
                acc = mp.mpf(0)
                for p in range(n):
                    for q in range(n):
                        acc += -Ginv[a][p] * DG[c][p][q] * Ginv[q][b]
                DGinv[c][a][b] = acc

    dGam = [[[[mp.mpf(0) for _ in range(n)] for _ in range(n)]
             for _ in range(n)] for _ in range(n)]
    # dGam[c][lam][mu][nu] = d_c Gam^lam_{mu nu}
    for c in range(n):
        for lam in range(n):
            for mu in range(n):
                for nu in range(n):
                    acc = mp.mpf(0)
                    for s in range(n):
                        acc += DGinv[c][lam][s] * (DG[mu][nu][s] + DG[nu][mu][s]
                                                   - DG[s][mu][nu])
                        acc += Ginv[lam][s] * (DDG[c][mu][nu][s]
                                               + DDG[c][nu][mu][s]
                                               - DDG[c][s][mu][nu])
                    dGam[c][lam][mu][nu] = acc / 2

    # 5) Riemann R^lam_{sigma mu nu}
    Rup = [[[[mp.mpf(0) for _ in range(n)] for _ in range(n)]
            for _ in range(n)] for _ in range(n)]
    for lam in range(n):
        for sig in range(n):
            for mu in range(n):
                for nu in range(n):
                    acc = dGam[mu][lam][nu][sig] - dGam[nu][lam][mu][sig]
                    for k in range(n):
                        acc += Gam[lam][mu][k] * Gam[k][nu][sig]
                        acc -= Gam[lam][nu][k] * Gam[k][mu][sig]
                    Rup[lam][sig][mu][nu] = acc

    # 6) 降指標 / Ricci / 標量曲率
    Riem = [[[[mp.mpf(0) for _ in range(n)] for _ in range(n)]
             for _ in range(n)] for _ in range(n)]
    for rho in range(n):
        for sig in range(n):
            for mu in range(n):
                for nu in range(n):
                    acc = mp.mpf(0)
                    for lam in range(n):
                        acc += G[rho][lam] * Rup[lam][sig][mu][nu]
                    Riem[rho][sig][mu][nu] = acc

    Ric = [[mp.mpf(0) for _ in range(n)] for _ in range(n)]
    for mu in range(n):
        for nu in range(n):
            acc = mp.mpf(0)
            for lam in range(n):
                acc += Rup[lam][mu][lam][nu]
            Ric[mu][nu] = acc

    Rsc = mp.mpf(0)
    for mu in range(n):
        for nu in range(n):
            Rsc += Ginv[mu][nu] * Ric[mu][nu]

    # 7) Weyl（n=4：1/2, 1/6 係數）
    Weyl = [[[[mp.mpf(0) for _ in range(n)] for _ in range(n)]
             for _ in range(n)] for _ in range(n)]
    for mu in range(n):
        for nu in range(n):
            for rho in range(n):
                for sig in range(n):
                    t = Riem[mu][nu][rho][sig]
                    t -= (Ric[mu][rho] * G[nu][sig] - Ric[mu][sig] * G[nu][rho]
                          + Ric[nu][sig] * G[mu][rho] - Ric[nu][rho] * G[mu][sig]) / 2
                    t += (Rsc / 6) * (G[mu][rho] * G[nu][sig]
                                      - G[mu][sig] * G[nu][rho])
                    Weyl[mu][nu][rho][sig] = t

    def mx(T):
        m = mp.mpf(0)
        for a in T:
            for b in (a if isinstance(a, list) else [a]):
                for c in (b if isinstance(b, list) else [b]):
                    for d in (c if isinstance(c, list) else [c]):
                        m = max(m, abs(d))
        return m

    return {"g": G, "ginv": Ginv, "Riem": Riem, "Ricci": Ric,
            "R": Rsc, "Weyl": Weyl,
            "maxRiem": mx(Riem), "maxRicci": mx(Ric), "maxWeyl": mx(Weyl),
            "maxG": mx(G)}


# ---------------------------------------------------------------- 自校準
n_pass = n_fail = 0


def check(tag, cond, detail=""):
    global n_pass, n_fail
    ok = bool(cond)
    n_pass += 1 if ok else 0
    n_fail += 0 if ok else 1
    print("[%s] %-5s %s" % ("PASS" if ok else "FAIL", tag, detail))
    return ok


def selftest(verbose=True):
    global n_pass, n_fail
    n_pass = n_fail = 0
    TOL = mp.mpf("1e-40")

    # A. Minkowski
    t, x, y, z = sp.symbols("t x y z", real=True)
    co = (t, x, y, z)
    eta = sp.diag(-1, 1, 1, 1)
    r = curvature(eta, co, (0, 1, 2, 3))
    check("A1", r["maxRiem"] < TOL, "Minkowski: max|Riem| = %s" % mp.nstr(r["maxRiem"], 3))
    check("A2", r["maxWeyl"] < TOL, "Minkowski: max|Weyl| = %s" % mp.nstr(r["maxWeyl"], 3))
    check("A3", abs(r["R"]) < TOL, "Minkowski: R = %s" % mp.nstr(r["R"], 3))

    # B. de Sitter（共形座標）：g = (Hτ)^-2 (-dτ² + dx² + dy² + dz²)，R = 12H² = 4Λ（Λ=3H²）
    tau = sp.Symbol("tau", positive=True)
    H = sp.Rational(3, 5)          # 取有理 H 令輸入精確
    co2 = (tau, x, y, z)
    Om = 1 / (H * tau) ** 2
    g_ds = sp.diag(-Om, Om, Om, Om)
    r2 = curvature(g_ds, co2, (sp.Rational(7, 3), sp.Rational(1, 2), 0, 0))
    R_ds = 12 * H ** 2
    check("B1", abs(r2["R"] - R_ds) < mp.mpf("1e-45"),
          "dS: R = %s vs 12H² = %s" % (mp.nstr(r2["R"], 20), mp.nstr(R_ds, 20)))
    check("B2", r2["maxWeyl"] < TOL, "dS: max|Weyl| = %s" % mp.nstr(r2["maxWeyl"], 3))
    check("B3", r2["maxRiem"] > mp.mpf("1e-3"), "dS: max|Riem| = %s (須非零)" % mp.nstr(r2["maxRiem"], 6))

    # C. FLRW 物質期 a = t^{2/3}，R = 4/(3t²)，Weyl = 0
    a = t ** sp.Rational(2, 3)
    g_flrw = sp.diag(-1, a ** 2, a ** 2, a ** 2)
    t0 = sp.Rational(5, 2)
    r3 = curvature(g_flrw, co, (t0, 1, 0, 0))
    R_flrw = 4 / (3 * mp.mpf(t0) ** 2)
    check("C1", abs(r3["R"] - R_flrw) < mp.mpf("1e-45"),
          "FLRW(a=t^2/3): R = %s vs 4/(3t²) = %s" % (mp.nstr(r3["R"], 20), mp.nstr(R_flrw, 20)))
    check("C2", r3["maxWeyl"] < TOL, "FLRW: max|Weyl| = %s" % mp.nstr(r3["maxWeyl"], 3))
    check("C3", r3["maxRiem"] > mp.mpf("1e-4"), "FLRW: max|Riem| = %s (須非零)" % mp.nstr(r3["maxRiem"], 6))

    # D. Schwarzschild（M = 1/2 令 2M = 1 有理；度規 R = 0 但 Riem ≠ 0）
    r_ = sp.Symbol("r", positive=True)
    th = sp.Symbol("theta", positive=True)
    ph = sp.Symbol("phi", real=True)
    co4 = (t, r_, th, ph)
    f = 1 - 1 / r_
    g_sch = sp.diag(-f, 1 / f, r_ ** 2, r_ ** 2 * sp.sin(th) ** 2)
    r4 = curvature(g_sch, co4, (0, sp.Rational(3), sp.Rational(1, 2), sp.Rational(1, 4)))
    check("D1", abs(r4["R"]) < TOL, "Schwarzschild: R = %s (=0)" % mp.nstr(r4["R"], 3))
    check("D2", r4["maxRicci"] < mp.mpf("1e-35"),
          "Schwarzschild: max|Ricci| = %s (=0)" % mp.nstr(r4["maxRicci"], 3))
    check("D3", r4["maxWeyl"] > mp.mpf("1e-3"),
          "Schwarzschild: max|Weyl| = %s (≠0)" % mp.nstr(r4["maxWeyl"], 6))
    check("D4", r4["maxRiem"] > mp.mpf("1e-3"),
          "Schwarzschild: max|Riem| = %s (≠0)" % mp.nstr(r4["maxRiem"], 6))

    # E. 非對角平坦：g = e^*η，e = (t, x + t y, y, z)（Minkowski 之微分同胚像，必有交叉項）
    fields = [t, x + t * y, y, z]
    J = sp.Matrix(4, 4, lambda mu, a: sp.diff(fields[a], co[mu]))
    g_sh = sp.simplify(J * eta * J.T)
    r5 = curvature(g_sh, co, (sp.Rational(1, 3), sp.Rational(1, 2),
                              5, sp.Rational(-2, 3)))
    check("E1", r5["maxRiem"] < TOL,
          "shear diffeo of Minkowski: max|Riem| = %s（交叉項 g_tx = y）" % mp.nstr(r5["maxRiem"], 3))
    check("E2", abs(r5["g"][0][1] - mp.mpf(5)) < mp.mpf("1e-50"),
          "該度量確有交叉項 g_tx = %s（= y = 5）" % mp.nstr(r5["g"][0][1], 5))

    # F. 非平坦 + 交叉項：FLRW(a=t^{2/3}) 之 shear 拉回，R 不變 = 4/(3t²)
    a = t ** sp.Rational(2, 3)
    g_fl = sp.diag(-1, a ** 2, a ** 2, a ** 2)
    g_fl_sh = sp.simplify(J * g_fl * J.T)
    r6 = curvature(g_fl_sh, co, (t0, 1, 0, 0))
    check("F1", abs(r6["R"] - R_flrw) < mp.mpf("1e-45"),
          "FLRW ∘ shear：R = %s vs %s（標量曲率坐標不變）"
          % (mp.nstr(r6["R"], 20), mp.nstr(R_flrw, 20)))
    check("F2", r6["maxWeyl"] < TOL,
          "FLRW ∘ shear：max|Weyl| = %s（仍共形平坦）" % mp.nstr(r6["maxWeyl"], 3))

    sum_form = sp.Matrix(4, 4, lambda mu, nu: sum(
        eta[a, a] * sp.diff(fields[a], co[mu]) * sp.diff(fields[a], co[nu])
        for a in range(4)))
    check("E3", sp.simplify(g_sh - sum_form) == sp.zeros(4, 4),
          "矩陣式 J η Jᵀ 與逐項式 Σ_a η_aa ∂_μe^a ∂_νe^a 逐格相同（拉回公式自核）")

    if verbose:
        print("")
        print("engine calibration: R=0 唔等於 Riem=0（Schwarzschild）；"
              "Weyl=0 唔等於 Riem=0（FLRW／dS）—— 三態可分")
        print("RESULT %d/%d PASS" % (n_pass, n_pass + n_fail))
    return n_pass, n_fail


if __name__ == "__main__":
    p, f = selftest()
    sys.exit(0 if f == 0 else 1)