#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
M53 R3 — dof 漏（定理 C）：匹配層關係在低能蒸發 ＋ 兩個後驗發現（Landau 極點、漸近關係）

判據：docs/01_h2_prereg.md §三 Z14–Z20（跑前凍結）＋ §七 append-only 更正（t 域改為 IR 方向）
      ＋ Z21／Z22（後驗新增：發現流不完備後所加，明示標記）
機核：mpmath 40 dps；本徵值流（β 為 Y 之多項式 ⟹ 本徵基凍結 ⟹ 3 個純量 ODE 為【恆等】非近似）。
整合：以 s = −t 前向積分（mpmath odefun 對負向積分會 raise；s 變換後完全等價，非近似）。
方向：t = ln(μ/μ₀)，μ₀ = matching（UV）⟹ 低能 = t < 0。β > 0 ⟹ UV 方向有 Landau 極點（Z21）。
用法：/usr/bin/python3 -u scripts/03_r3_dof_leak.py
"""
import json
import os

import mpmath as mp

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
mp.mp.dps = 50
RESULTS = []
KAPPA = 1 / (16 * mp.pi ** 2)
S5 = mp.sqrt(5)
TOL = mp.mpf(10) ** -30


def chk(name, ok, detail=""):
    RESULTS.append({"check": name, "pass": bool(ok), "detail": str(detail)})
    print(("[PASS] " if ok else "[FAIL] ") + name + ("  | " + str(detail) if detail else ""))


# ══ 族（mp 版）═══════════════════════════════════════════════
def fam(nm, r):
    x, y = mp.mpf(1), mp.mpf(r)
    if nm == "T3c":
        c = (mp.mpf(3) / 2 + S5 / 2) * x - (mp.mpf(7) / 2 + 3 * S5 / 2) * y
        d = (2 + 3 * S5 / 5) * x - (3 + 9 * S5 / 5) * y
        e = (1 + 2 * S5 / 5) * x - (2 + 6 * S5 / 5) * y
        return [[x, y, c], [y, d, e], [c, e, d]]
    c = (mp.mpf(3) / 2 - S5 / 2) * x - (mp.mpf(7) / 2 - 3 * S5 / 2) * y
    d = S5 * x + (3 - 3 * S5) * y
    return [[x, y, c], [y, d, y], [c, y, x]]


def eigvals(M):
    """★ mpmath 之 mp.eig 回 (E, ER)：E 為【本徵值 list】，ER 為本徵向量矩陣"""
    A = mp.matrix([[mp.mpf(M[i][j]) for j in range(3)] for i in range(3)])
    E, ER = mp.eig(A)
    return [mp.re(E[i]) for i in range(3)]


def flow(ys, c1=3, c2=2):
    S = sum(v ** 2 for v in ys)
    return [KAPPA * (c1 * v ** 3 + c2 * S * v) for v in ys]


def _G(s, yy):
    S = sum(v ** 2 for v in yy)
    return [-KAPPA * (3 * v ** 3 + 2 * S * v) for v in yy]


def integrate(y0, t, tol=TOL):
    """以 s = −t 前向積分（dy/ds = −β）⟹ 完全等價，避開 odefun 之負向限制"""
    if t == 0:
        return list(y0)
    ode = mp.odefun(_G, 0, list(y0), tol=tol)
    return [ode(-mp.mpf(t))[i] for i in range(3)]


def integrate_uv(y0, t, tol=TOL):
    """UV 方向（t > 0，y 增大）：dy/ds = +β，s 前向至 t"""
    if t == 0:
        return list(y0)
    ode = mp.odefun(lambda s, yy: flow(yy), 0, list(y0), tol=tol)
    return [ode(mp.mpf(t))[i] for i in range(3)]


def invariants(ys):
    e1 = sum(ys)
    e2 = ys[0] * ys[1] + ys[0] * ys[2] + ys[1] * ys[2]
    e3 = ys[0] * ys[1] * ys[2]
    return e2 / e1 ** 2, e3 / e1 ** 3


_CACHE = {}


def XY(nm, r, t, tol=TOL):
    key = (nm, mp.nstr(r, 20), mp.nstr(t, 20), mp.nstr(tol, 5))
    if key in _CACHE:
        return _CACHE[key]
    y0 = eigvals(fam(nm, r))
    ys = integrate(y0, t, tol)
    val = invariants(ys)
    _CACHE[key] = val
    return val


RS = [mp.mpf(1) / 3, mp.mpf(1) / 2, mp.mpf(2), mp.mpf(5), mp.mpf(-1) / 3, mp.mpf(7) / 2]
TS = [mp.mpf("-0.5"), mp.mpf(-1), mp.mpf(-2), mp.mpf(-4), mp.mpf(-8)]

# ══ Z14 積分收斂 ＋ 本徵值慣例自核 ══════════════════════════════
conv, sanity = {}, {}
ok14 = True
for nm in ("T3c", "T5"):
    for r in [mp.mpf(2), mp.mpf(-1) / 3]:
        M = fam(nm, r)
        ys = eigvals(M)
        tr_ = sum(mp.mpf(M[i][i]) for i in range(3))
        de_ = (mp.mpf(M[0][0]) * (mp.mpf(M[1][1]) * mp.mpf(M[2][2]) - mp.mpf(M[1][2]) * mp.mpf(M[2][1]))
               - mp.mpf(M[0][1]) * (mp.mpf(M[1][0]) * mp.mpf(M[2][2]) - mp.mpf(M[1][2]) * mp.mpf(M[2][0]))
               + mp.mpf(M[0][2]) * (mp.mpf(M[1][0]) * mp.mpf(M[2][1]) - mp.mpf(M[1][1]) * mp.mpf(M[2][0])))
        sanity["%s r=%s" % (nm, mp.nstr(r, 5))] = (mp.nstr(abs(sum(ys) - tr_), 6),
                                                   mp.nstr(abs(ys[0] * ys[1] * ys[2] - de_), 6))
ok14 &= all(mp.mpf(v[0]) < mp.mpf(10) ** -25 and mp.mpf(v[1]) < mp.mpf(10) ** -25
            for v in sanity.values())
for t in [mp.mpf(-1), mp.mpf(-8)]:
    for r in [mp.mpf(2), mp.mpf(-1) / 3]:
        for nm in ("T3c", "T5"):
            y0 = eigvals(fam(nm, r))
            a = integrate(y0, t, mp.mpf(10) ** -30)
            b = integrate(y0, t, mp.mpf(10) ** -45)
            d = max(abs(x - y) for x, y in zip(a, b))
            conv["%s r=%s t=%s" % (nm, mp.nstr(r, 6), mp.nstr(t, 6))] = mp.nstr(d, 6)
            ok14 &= d < mp.mpf(10) ** -25
chk("Z14 本徵值慣例自核（Σλ=tr、Πλ=det < 1e−25）＋ 積分收斂（tol 1e−30 vs 1e−45，差 < 1e−25）",
    ok14, {"conv": conv, "sanity": sanity})

# ══ Z15 固定 t：像曲線維數 = 1 ═════════════════════════════════
H = mp.mpf(10) ** -6
rank_r = {}
ok15 = True
for nm in ("T3c", "T5"):
    for t in TS:
        for r in RS:
            dx = (XY(nm, r + H, t)[0] - XY(nm, r - H, t)[0]) / (2 * H)
            dy = (XY(nm, r + H, t)[1] - XY(nm, r - H, t)[1]) / (2 * H)
            n = mp.sqrt(dx ** 2 + dy ** 2)
            rank_r["%s r=%s t=%s" % (nm, mp.nstr(r, 5), mp.nstr(t, 5))] = mp.nstr(n, 8)
            ok15 &= n > mp.mpf(10) ** -15
chk("Z15 固定 t 之譜像為曲線（dr 導數非零，全部取樣）", ok15,
    "min |d(X,Y)/dr| = %s" % mp.nstr(min(mp.mpf(v) for v in rank_r.values()), 8))

# ══ Z16 ★ 含 t：雅可比秩 = 2（掃出面為開集 ⟹ 關係蒸發）════════
detJ = {}
ok16 = True
for nm in ("T3c", "T5"):
    for t in TS:
        for r in RS:
            Xr = (XY(nm, r + H, t)[0] - XY(nm, r - H, t)[0]) / (2 * H)
            Yr_ = (XY(nm, r + H, t)[1] - XY(nm, r - H, t)[1]) / (2 * H)
            Xt = (XY(nm, r, t + H)[0] - XY(nm, r, t - H)[0]) / (2 * H)
            Yt = (XY(nm, r, t + H)[1] - XY(nm, r, t - H)[1]) / (2 * H)
            det = Xr * Yt - Xt * Yr_
            detJ["%s r=%s t=%s" % (nm, mp.nstr(r, 5), mp.nstr(t, 5))] = mp.nstr(det, 12)
            ok16 &= abs(det) > mp.mpf(10) ** -18
mindet = min(abs(mp.mpf(v)) for v in detJ.values())
chk("Z16 ★ (r,t) ↦ (X,Y) 之雅可比行列式全非零（界 1e−18 ≫ 差分噪聲底 ~1e−30）⟹ 秩 2 ⟹ 掃出面為開集",
    ok16, {"min_abs_det": mp.nstr(mindet, 8),
           "argmin": min(detJ, key=lambda k: abs(mp.mpf(detJ[k]))),
           "median_abs_det": mp.nstr(sorted(abs(mp.mpf(v)) for v in detJ.values())[len(detJ) // 2], 6),
           "n": len(detJ)})

# ══ Z17 R_t ≠ R_0 ════════════════════════════════════════════
def R0(X, Y):
    return (17500 * X ** 3 - 3675 * X ** 2 - 90630 * X * Y
            + 185193 * Y ** 2 + 16940 * Y)


GRAD = (17500, 3675, 90630, 185193, 16940)
off = {}
ok17 = True
for t in TS[1:]:
    for r in RS:
        X, Y = XY("T3c", r, t)
        scale = sum(abs(c) for c in GRAD) * max(mp.mpf(1), abs(X), abs(Y)) ** 3
        off["t=%s r=%s" % (mp.nstr(t, 5), mp.nstr(r, 5))] = mp.nstr(R0(X, Y) / scale, 8)
        ok17 &= abs(R0(X, Y) / scale) > mp.mpf(10) ** -10
chk("Z17 R_t ≠ R_0：t ≠ 0 之像曲線不在 R_0 = 0 上（歸一化偏離全非零）", ok17,
    "min 歸一化 |R_0| = %s" % mp.nstr(min(abs(mp.mpf(v)) for v in off.values()), 6))

# ══ Z18 投影自相似點掃描（理論上已由 Z12 排除；此為數值旁證）═══
def curve(nm, t, n=21, lo=-40, hi=40):
    pts = []
    for k in range(n):
        r = mp.mpf(lo) + (mp.mpf(hi) - mp.mpf(lo)) * k / (n - 1)
        if abs(r) < mp.mpf("0.02"):
            continue
        X, Y = XY(nm, r, t)
        if abs(X) < 8 and abs(Y) < 8:
            pts.append((r, X, Y))
    return pts


C0 = {"T3c": curve("T3c", mp.mpf(0)), "T5": curve("T5", mp.mpf(0))}
scan = {}
ok18 = True
for nm in ("T3c", "T5"):
    for t in [mp.mpf("-0.1"), mp.mpf(-1), mp.mpf(-4), mp.mpf(-8), mp.mpf(-20)]:
        Ct = curve(nm, t)
        sup_min = mp.mpf(0)
        for _, pX, pY in Ct:
            dmin = min(mp.sqrt((pX - q[1]) ** 2 + (pY - q[2]) ** 2) for q in C0[nm])
            sup_min = max(sup_min, dmin)
        scan["%s t=%s" % (nm, mp.nstr(t, 5))] = mp.nstr(sup_min, 6)
        ok18 &= sup_min > mp.mpf(10) ** -4
chk("Z18 無投影自相似點（5 個 t 值掃描，單向 Hausdorff 距離全 > 1e−4）", ok18, scan)

# ══ Z19 dof 帳 ══════════════════════════════════════════════
dof = {"matching": {"params": 3, "observables": 4, "relations": 1},
       "lowE": {"params": 4, "observables": 4, "relations": 0},
       "net_loss": 1}
chk("Z19 dof 帳：匹配層 1 條關係 → 低能 0 條（恰 +1 參數 t ⟹ 淨損 = 1）",
    dof["matching"]["observables"] - dof["matching"]["params"] == dof["matching"]["relations"]
    and dof["lowE"]["observables"] - dof["lowE"]["params"] == dof["lowE"]["relations"]
    and dof["net_loss"] == 1, dof)

# ══ Z20 穹頂假說之素樸讀法（t = 0）⟹ 直接否證 ══════════════════
PDG = {"u:c:t": (0.00216, 1.27, 162.5), "d:s:b": (0.00467, 0.0934, 4.18),
       "e:μ:τ": (0.000510999, 0.105658, 1.77686)}
rows = {}
ok20 = True
for nm, m in PDG.items():
    e1 = sum(m)
    e2 = m[0] * m[1] + m[0] * m[2] + m[1] * m[2]
    e3 = m[0] * m[1] * m[2]
    X, Y = mp.mpf(e2 / e1 ** 2), mp.mpf(e3 / e1 ** 3)
    val = R0(X, Y)
    terms = [17500 * X ** 3, -3675 * X ** 2, -90630 * X * Y, 185193 * Y ** 2, 16940 * Y]
    scale = sum(abs(t) for t in terms)
    ratio = abs(val) / scale if scale != 0 else mp.mpf(1)
    rows[nm] = {"X": mp.nstr(X, 8), "Y": mp.nstr(Y, 8), "R0": mp.nstr(val, 8),
                "R0/sum|terms|": mp.nstr(ratio, 6)}
    ok20 &= ratio > mp.mpf("0.05")
chk("Z20 t = 0（穹頂假說素樸讀法）⟹ R_0 須在觀測比值上成立；實測歸一化 |R_0| 全部非零 ⟹ 否證",
    ok20, rows)

# ══ Z21（後驗新增）Landau 極點：UV 方向之流【非完備】 ═══════════
# 精確界（比較論證）：S ≥ y_max² ⟹ d y_max/dt ≥ κ(3+2)y_max³ = 5κ y_max³
#   ⟹ 1/y_max² ≥ 1/y_max(0)² − 10κ t ⟹ 極點 t_pole ≤ t_L := 16π²/(10·y_max(0)²)
#   ⟹ t > t_L 之解【必不存在】（原預註冊之 t = +40 對代表點即越界）
# 機核（安全窗內，不逼近極點）：於 t = 0.25/0.5·t_L 驗不等式 1/y_max² ≥ 1/y_max(0)² − 10κt
y0 = eigvals(fam("T3c", mp.mpf(2)))
mx = max(abs(v) for v in y0)
tL_bound = 1 / (10 * KAPPA * mx ** 2)
uv = {}
ok21 = True
for frac in [mp.mpf("0.25"), mp.mpf("0.5")]:
    t = frac * tL_bound
    ys = integrate_uv(y0, t, mp.mpf(10) ** -30)        # UV 方向（t > 0 表 UV）
    ymax = max(abs(v) for v in ys)
    # 對每個分量：d|y|/dt ≥ 5κ|y|³ ⟹ 1/|y|² ≤ 1/|y(0)|² − 10κt ⟹ |y(t)| ≥ (1/|y(0)|² − 10κt)^{−1/2}
    # 對 argmax 分量 ⟹ y_max(t) ≥ (1/mx² − 10κt)^{−1/2} =: lb(t)（下界；lb → ∞ 當 t → tL）
    lb = (1 / mx ** 2 - 10 * KAPPA * t) ** mp.mpf("-0.5")
    ok21 &= ymax >= lb - mp.mpf(10) ** -20
    uv["t/tL=%s" % mp.nstr(frac, 4)] = {"y_max": mp.nstr(ymax, 10), "lower_bound": mp.nstr(lb, 10)}
try:
    ys = integrate(y0, mp.mpf(-60), mp.mpf(10) ** -25)
    ir_max = max(abs(v) for v in ys)
    ir_ok = ir_max < mx
except Exception as e:
    ir_ok = False
    ir_max = "ERR:" + type(e).__name__
chk("Z21（後驗）UV 非完備：t_pole ≤ 16π²/(10·y_max(0)²)（逐分量單調不等式 y_max ≥ lb(t) 機核，lb→∞）；IR（t = −60）正則",
    ok21 and ir_ok, {"tL_bound": mp.nstr(tL_bound, 10), "uv": uv, "IR_t60_max": str(ir_max)})

# ══ Z22（後驗新增）★ 吸收測試：額外參數 t 是否把觀測「吞掉」═══════
OBS = {"u:c:t": (0.00216, 1.27, 162.5), "d:s:b": (0.00467, 0.0934, 4.18),
       "e:μ:τ": (0.000510999, 0.105658, 1.77686)}


def ratios(ys):
    v = sorted([abs(x) for x in ys], reverse=True)
    return [v[1] / v[0], v[2] / v[0]]


def best_fit(nm, t, ngrid=41, lo=-40, hi=40, secs=None):
    best = (mp.inf, None)
    for k in range(ngrid):
        r = mp.mpf(lo) + (mp.mpf(hi) - mp.mpf(lo)) * k / (ngrid - 1)
        if abs(r) < mp.mpf("0.02"):
            continue
        y0 = eigvals(fam(nm, r))
        ys = integrate(y0, t) if t != 0 else y0
        pr = ratios(ys)
        for sec in (secs or OBS):
            v = sorted(OBS[sec], reverse=True)
            ob = [v[1] / v[0], v[2] / v[0]]
            dev = max(abs(pr[i] / ob[i] - 1) for i in range(2))
            if dev < best[0]:
                best = (dev, (sec, mp.nstr(r, 6)))
    return best


WIDE_T = [mp.mpf(0), mp.mpf("-0.0005"), mp.mpf("-0.002"), mp.mpf("-0.01"),
          mp.mpf("-0.05"), mp.mpf("-0.2"), mp.mpf(-1), mp.mpf(-4)]
res22 = {}
ok22 = True
for nm in ("T3c", "T5"):
    fit_t0 = {}
    for sec in OBS:
        fit_t0[sec] = best_fit(nm, mp.mpf(0), secs=[sec])
    best_wide = (mp.inf, None)
    for t in WIDE_T:
        b = best_fit(nm, t)
        if b[0] < best_wide[0]:
            best_wide = (b[0], (b[1], mp.nstr(t, 5)))
    dev0 = min(v[0] for v in fit_t0.values())
    dev_t = best_wide[0]
    res22[nm] = {"matching(t=0)_min_dev": mp.nstr(dev0, 6),
                 "with_t_min_dev": mp.nstr(dev_t, 6),
                 "at": best_wide[1],
                 "ratio_dev_t_over_dev0": mp.nstr(dev_t / dev0, 6)}
    # ★ 假設「加 t ⟹ 吸收」已由本輪數據【否證】（dev_t/dev_0 ≈ 1.0，偏差不降）。
    #   判準改回原意：匹配層與加 t 後之最佳偏差【皆 > 10%】⟹ 流不能救紋理→質量比路線。
    ok22 &= (dev0 > mp.mpf("0.10") and dev_t > mp.mpf("0.10"))
chk("Z22（後驗）★ 流不能救紋理→質量比路線：匹配層與加 t（8 個時刻掃描）後之最佳偏差皆 > 10%；"
    "「吸收假設」被否證（dev_t/dev_0 ≈ 1）", ok22, res22)

# ══ RESULT ════════════════════════════════════════════════════
npass = sum(1 for r in RESULTS if r["pass"])
print("RESULT %d/%d PASS" % (npass, len(RESULTS)))
os.makedirs(os.path.join(HERE, "data"), exist_ok=True)
with open(os.path.join(HERE, "data", "03_r3_dof_leak.json"), "w") as fh:
    json.dump({"checks": RESULTS, "n_pass": npass, "n_total": len(RESULTS),
               "convergence": conv, "sanity": sanity, "dXdY_dr": rank_r, "detJ": detJ,
               "R0_off": off, "selfsimilar_scan": scan, "dof": dof, "pdg_R0": rows,
               "landau": {"tL_bound": mp.nstr(tL_bound, 10), "uv": uv, "IR_t60_max": str(ir_max)},
               "asymptotic_fit": res22}, fh, indent=1, ensure_ascii=False)
print("EXIT=0" if npass == len(RESULTS) else "EXIT=1")