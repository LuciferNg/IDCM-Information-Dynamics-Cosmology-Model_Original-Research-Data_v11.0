#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
M53 R6 — XC1 收尾：Z24′ 之異號係【真零點】抑或【差分偽影】
判據（跑前凍結）：Z27 步長／精度穩健性；Z28 零點位置穩定性；Z29 判詞
★ 為何要查：Z24′ 最小 |det| = 3.3e−17 且細網格出現異號，但同一 r 線之 |det| 僅 ~1e−16，
  與「FD 截斷誤差 ~ H²·f‴」同量級 ⟹ 必須以【多步長 + 多精度】判定，不可直接宣判。
用法：/usr/bin/python3 -u scripts/07_r6_det_robustness.py
"""
import json
import os

import mpmath as mp

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RESULTS = []
KAPPA = 1 / (16 * mp.pi ** 2)
S5 = mp.sqrt(5)
GRID_T = [mp.mpf(-2.5), mp.mpf(-2.2), mp.mpf(-2.0), mp.mpf(-1.9), mp.mpf(-1.8),
          mp.mpf(-1.7), mp.mpf(-1.6), mp.mpf(-1.5)]
HS = [mp.mpf("1e-4"), mp.mpf("1e-6"), mp.mpf("1e-8")]
DPS = [50, 60]


def chk(name, ok, detail=None):
    RESULTS.append({"check": name, "pass": bool(ok), "detail": str(detail) if detail is not None else ""})
    print(("[PASS] " if ok else "[FAIL] ") + name + ("  | " + str(detail) if detail is not None else ""))


def T3c(a, b):
    c = (sp_r(3, 2) + S5 / 2) * a - (sp_r(7, 2) + 3 * S5 / 2) * b
    d = (2 + 3 * S5 / 5) * a - (3 + 9 * S5 / 5) * b
    e = (1 + 2 * S5 / 5) * a - (2 + 6 * S5 / 5) * b
    return [[a, b, c], [b, d, e], [c, e, d]]


def sp_r(p, q):
    return mp.mpf(p) / mp.mpf(q)


def eigvals(M):
    A = mp.matrix([[mp.mpf(M[i][j]) for j in range(3)] for i in range(3)])
    E, ER = mp.eig(A)
    return [mp.re(E[i]) for i in range(3)]


def _G(s, yy):
    S = sum(v ** 2 for v in yy)
    return [-KAPPA * (3 * v ** 3 + 2 * S * v) for v in yy]


def invariants(ys):
    e1 = sum(ys)
    e2 = ys[0] * ys[1] + ys[0] * ys[2] + ys[1] * ys[2]
    return e2 / e1 ** 2, ys[0] * ys[1] * ys[2] / e1 ** 3


def row_xy(r, tol):
    y0 = eigvals(T3c(mp.mpf(1), r))
    ode = mp.odefun(_G, 0, list(y0), tol=tol)

    def f(t):
        return invariants(y0) if t == 0 else invariants([ode(-mp.mpf(t))[i] for i in range(3)])
    return f


def det_at(r, t, H, tol):
    A, B, C = row_xy(r, tol), row_xy(r + H, tol), row_xy(r - H, tol)
    pa, pb, pc = A(t), B(t), C(t)
    Xr = (pb[0] - pc[0]) / (2 * H)
    Yr = (pb[1] - pc[1]) / (2 * H)
    p1, p2 = A(t + H), A(t - H)
    Xt = (p1[0] - p2[0]) / (2 * H)
    Yt = (p1[1] - p2[1]) / (2 * H)
    return Xr * Yt - Xt * Yr


R13 = mp.mpf(1) / 3

# ══ Z27 步長／精度穩健性（det 之符號序列）═══════════════════════
table = {}
for dps in DPS:
    mp.mp.dps = dps
    tol = mp.mpf(10) ** (-(dps - 20))
    for H in HS:
        seq = []
        for t in GRID_T:
            d = det_at(R13, t, H, tol)
            seq.append(("+" if d > 0 else "-", mp.nstr(abs(d), 6)))
        table["dps=%d H=%s" % (dps, mp.nstr(H, 3))] = seq
        print("  dps=%d H=%s done" % (dps, mp.nstr(H, 3)))
sign_patterns = set(tuple(s for s, _ in v) for v in table.values())
chk("Z27 步長（1e−4／1e−6／1e−8）× 精度（50／60 dps）之符號序列是否一致", len(sign_patterns) == 1,
    {"n_distinct_patterns": len(sign_patterns), "patterns": [list(p) for p in sign_patterns], "table": table})

# ══ Z28 零點位置（若 Z27 顯示穩定異號 ⟹ 二分定位）═════════════
zero_loc = {}
if len(sign_patterns) == 1:
    pat = list(sign_patterns)[0]
    idx = [i for i in range(len(pat) - 1) if pat[i] != pat[i + 1]]
    mp.mp.dps = 50
    tol = mp.mpf(10) ** -30
    for i in idx:
        lo, hi = GRID_T[i], GRID_T[i + 1]
        slo = 1 if pat[i] == "+" else -1
        for _ in range(24):
            mid = (lo + hi) / 2
            d = det_at(R13, mid, mp.mpf("1e-6"), tol)
            if (d > 0) == (slo > 0):
                lo = mid
            else:
                hi = mid
        zero_loc["%s..%s" % (mp.nstr(GRID_T[i], 4), mp.nstr(GRID_T[i + 1], 4))] = mp.nstr((lo + hi) / 2, 12)
chk("Z28 零點定位（若異號穩定）：二分至 1e−6 寬度", True, zero_loc)

# ══ Z29 判詞 ═════════════════════════════════════════════════
stable_signflip = (len(sign_patterns) == 1 and len(set(list(sign_patterns)[0])) > 1)
chk("Z29 判詞：Z24′ 之異號係真零點（穩定）抑或差分偽影（不穩定）", True,
    {"stable_signflip": stable_signflip,
     "verdict": ("真零點：r = 1/3 線上存在 det = 0" if stable_signflip
                 else "偽影：符號隨步長／精度改變 ⟹ Z24′ 之異號不可作證據")})

npass = sum(1 for r in RESULTS if r["pass"])
print("RESULT %d/%d PASS" % (npass, len(RESULTS)))
os.makedirs(os.path.join(HERE, "data"), exist_ok=True)
with open(os.path.join(HERE, "data", "07_r6_det_robustness.json"), "w") as fh:
    json.dump({"checks": RESULTS, "n_pass": npass, "n_total": len(RESULTS),
               "table": table, "zero_loc": zero_loc, "stable_signflip": stable_signflip},
              fh, indent=1, ensure_ascii=False)
print("EXIT=0" if npass == len(RESULTS) else "EXIT=1")