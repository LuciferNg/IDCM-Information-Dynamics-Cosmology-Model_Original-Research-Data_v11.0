#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
M53 R5 — XC1：雅可比退化集（det = 0）是否存在
判據：docs/07_r5_prereg.md §二（Z23–Z26，跑前凍結）＋ §六 append-only（Z24 方法更正：OOM 後改細網格）
機核：mpmath 50 dps、tol 1e−30、差分步 H = 1e−6（與 R3 一致）
★ 記憶體紀律：series【逐 r 建立、即用即棄】，峰值只 3 個（首版 _SER 全域快取曾 OOM：RC=137）
用法：/usr/bin/python3 -u scripts/06_r5_det_degeneracy.py
輸出：data/06_r5_det_degeneracy.json ；stdout → logs/06_r5_det_degeneracy.txt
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
H = mp.mpf(10) ** -6
ZERO_TOL = mp.mpf(10) ** -20


def chk(name, ok, detail=None):
    RESULTS.append({"check": name, "pass": bool(ok), "detail": str(detail) if detail is not None else ""})
    print(("[PASS] " if ok else "[FAIL] ") + name + ("  | " + str(detail) if detail is not None else ""))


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


class Row(object):
    """單一 r 之 Taylor series（即用即棄，避免 OOM）；可評任何 t ≤ 0"""

    def __init__(self, nm, r):
        self.y0 = eigvals(fam(nm, r))
        self.ode = mp.odefun(_G, 0, list(self.y0), tol=TOL)

    def xy(self, t):
        if t == 0:
            return invariants(self.y0)
        return invariants([self.ode(-mp.mpf(t))[i] for i in range(3)])


BOUNDARY = {"n": 0}


def det_row(nm, r, ts):
    """回傳 [(t, det)]；3 個 series（r, r±H），用後即棄"""
    A, B, C = Row(nm, r), Row(nm, r + H), Row(nm, r - H)
    out = []
    for t in ts:
        pa, pb, pc = A.xy(t), B.xy(t), C.xy(t)
        Xr = (pb[0] - pc[0]) / (2 * H)
        Yr = (pb[1] - pc[1]) / (2 * H)
        if t + H >= 0:                 # 邊界（s = −t ≥ 0）：t 方向改【單側】並記數
            BOUNDARY["n"] += 1
            pa2 = A.xy(t - H)
            Xt = (pa[0] - pa2[0]) / H
            Yt = (pa[1] - pa2[1]) / H
        else:
            p1, p2 = A.xy(t + H), A.xy(t - H)
            Xt = (p1[0] - p2[0]) / (2 * H)
            Yt = (p1[1] - p2[1]) / (2 * H)
        out.append((t, Xr * Yt - Xt * Yr))
    del A, B, C
    return out


RS = [mp.mpf(-40) + mp.mpf(80) * k / 16 for k in range(17)]
TS = [mp.mpf(-60) + mp.mpf(58) * k / 12 for k in range(13)]     # −60 … −2（避開 t=0 邊界）

# ══ Z23 粗網格：det 之符號分佈 ＋ 相鄰異號 ═════════════════════
signs = {"+": 0, "-": 0, "0": 0}
per_fam = {}
sign_changes = {}
allrows = {}
for nm in ("T3c", "T5"):
    G = []
    for i, r in enumerate(RS):
        vals = det_row(nm, r, TS)
        G.append([d for _, d in vals])
        allrows["%s|%d" % (nm, i)] = {mp.nstr(t, 6): mp.nstr(d, 10) for t, d in vals}
        for _, d in vals:
            signs["0" if abs(d) < ZERO_TOL else ("+" if d > 0 else "-")] += 1
        print("  grid %s r=%s done" % (nm, mp.nstr(r, 5)))
    sset = set("0" if abs(d) < ZERO_TOL else ("+" if d > 0 else "-") for row in G for d in row)
    per_fam[nm] = sorted(sset)
    nsc = 0
    for i in range(len(RS)):
        for j in range(len(TS)):
            for di, dj in ((0, 1), (1, 0)):
                if i + di < len(RS) and j + dj < len(TS):
                    if G[i][j] * G[i + di][j + dj] < 0:
                        nsc += 1
    sign_changes[nm] = nsc
    del G
chk("Z23 粗網格 221 點 ×2 族：det 之符號分佈與相鄰異號數（異號 ⟹ 必有精確零點）", True,
    {"signs": signs, "per_family_signs": per_fam, "sign_changes": sign_changes,
     "boundary_onesided": BOUNDARY["n"]})

# ══ Z24′ 細網格（取代座標下降；見 docs/07 §六）：r = 1/3 ± 0.02、t = −2 ± 0.5 ══
R13 = mp.mpf(1) / 3
fine_rs = [R13 + mp.mpf(j) * mp.mpf("0.005") for j in range(-4, 5)]
fine_ts = [mp.mpf(-2) + mp.mpf(k) * mp.mpf("0.1") for k in range(-5, 6)]
fine = {}
minabs = (mp.inf, None)
for r in fine_rs:
    for t, d in det_row("T3c", r, fine_ts):
        fine["%s|%s" % (mp.nstr(r, 8), mp.nstr(t, 6))] = mp.nstr(d, 10)
        if abs(d) < minabs[0]:
            minabs = (abs(d), (mp.nstr(r, 8), mp.nstr(t, 6)))
fsigns = set("0" if abs(mp.mpf(v)) < ZERO_TOL else ("+" if mp.mpf(v) > 0 else "-") for v in fine.values())
chk("Z24′ 細網格 9×11（圍繞 r=1/3, t=−2）：最小 |det| 與符號集（異號 ⟹ 真零點存在）",
    len(fsigns) == 1,
    {"min_abs_det": mp.nstr(minabs[0], 8), "at": minabs[1], "signs": sorted(fsigns),
     "verdict": "細網格內同號 ⟹ 無零點" if len(fsigns) == 1 else "細網格內異號 ⟹ 存在 det=0"})

# ══ Z25 r = 1/3 之 t 形狀（掃至 t = 0；t = 0 用單側）═════════════
ts25 = [mp.mpf(-60) + mp.mpf(60) * k / 20 for k in range(21)]
row25 = [(mp.nstr(t, 6), mp.nstr(d, 8)) for t, d in det_row("T3c", R13, ts25)]
chk("Z25 r = 1/3 固定、t 掃 21 點（含 t = 0）：近簡併係「單點」抑或「整條線」", True, row25)

# ══ Z26 判詞 ══════════════════════════════════════════════════
total_sc = sum(sign_changes.values())
verdict = ("空（兩族各自同號；相鄰異號數 = 0；細網格亦同號）" if total_sc == 0 and len(fsigns) == 1
           else "非空（有異號 ⟹ det=0 存在）")
chk("Z26 退化集判詞", True, {"sign_changes_total": total_sc, "verdict": verdict})

# ══ RESULT ════════════════════════════════════════════════════
npass = sum(1 for r in RESULTS if r["pass"])
print("RESULT %d/%d PASS" % (npass, len(RESULTS)))
os.makedirs(os.path.join(HERE, "data"), exist_ok=True)
with open(os.path.join(HERE, "data", "06_r5_det_degeneracy.json"), "w") as fh:
    json.dump({"checks": RESULTS, "n_pass": npass, "n_total": len(RESULTS),
               "signs": signs, "per_family_signs": per_fam, "sign_changes": sign_changes,
               "grid": allrows, "fine_grid": fine,
               "min_abs_det_fine": mp.nstr(minabs[0], 10), "min_at": minabs[1],
               "row_r13": row25, "verdict": verdict}, fh, indent=1, ensure_ascii=False)
print("EXIT=0" if npass == len(RESULTS) else "EXIT=1")