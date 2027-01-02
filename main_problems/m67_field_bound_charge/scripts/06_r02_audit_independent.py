#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M67 R2 — 獨立審計（不 import 04／05 之代碼；換算法）
====================================================
S1  mod p = 1000003（≡ 3 mod 4）重算 2D 各背景之 rank（與 04 比）
S2  重數 logs/04、logs/05 之 [PASS]/[FAIL]/[HIT]/[MISS]
S3  data json 自報計數 = log 重數
S4  flux 算符檢核：04 之 seam gauge Uₓ(3,y) = i^y 之總 flux = −1（獨立以 plaquette 乘積計）
"""
import sys
import os
import json
from fractions import Fraction as Fr

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")
LOGS = os.path.join(ROOT, "logs")

P = 1000003

LOG, CHK = [], []


def lg(*a):
    s = " ".join(str(x) for x in a)
    print(s, flush=True)
    LOG.append(s)


def chk(tag, cond, detail=""):
    CHK.append((tag, bool(cond), detail))
    lg(f"[{'PASS' if cond else 'FAIL'}] {tag}" + (f" — {detail}" if detail else ""))
    return bool(cond)


def fadd(x, y):
    return ((x[0] + y[0]) % P, (x[1] + y[1]) % P)


def fsub(x, y):
    return ((x[0] - y[0]) % P, (x[1] - y[1]) % P)


def fmul(x, y):
    return ((x[0] * y[0] - x[1] * y[1]) % P, (x[0] * y[1] + x[1] * y[0]) % P)


def finv(x):
    a, b = x
    n = (a * a + b * b) % P
    ni = pow(n, P - 2, P)
    return ((a * ni) % P, (-b * ni) % P)


def fdiv(x, y):
    return fmul(x, finv(y))


def frac_mod(fr):
    fr = Fr(fr)
    return (fr.numerator % P) * pow(fr.denominator % P, P - 2, P) % P


def rank_modp(M, n):
    A = [row[:] for row in M]
    r = 0
    for c in range(n):
        piv = None
        for i in range(r, n):
            if A[i][c] != (0, 0):
                piv = i
                break
        if piv is None:
            continue
        if piv != r:
            A[r], A[piv] = A[piv], A[r]
        pv = A[r][c]
        for i in range(r + 1, n):
            if A[i][c] != (0, 0):
                f = fdiv(A[i][c], pv)
                rowi, rowr = A[i], A[r]
                for j in range(c, n):
                    if rowr[j] != (0, 0):
                        rowi[j] = fsub(rowi[j], fmul(f, rowr[j]))
        r += 1
    return r


def build2d_modp(Lx, Ly, mfun, nflux=0):
    """mfun(x,y) -> (a,b) Fraction pair"""
    N = Lx * Ly
    I = (0, 1)

    def ux(x, y):
        if nflux and x % Lx == Lx - 1:
            q = (nflux * y) % 4
            tab = [(1, 0), (0, 1), (-1, 0), (0, -1)]
            return tab[q]
        return (1, 0)

    D = [[(0, 0) for _ in range(N)] for _ in range(N)]
    idx = lambda x, y: (x % Lx) * Ly + (y % Ly)
    for x in range(Lx):
        for y in range(Ly):
            i = idx(x, y)
            u = ux(x, y)
            um = ux(x - 1, y)
            D[i][idx(x + 1, y)] = fadd(D[i][idx(x + 1, y)], u)
            D[i][idx(x - 1, y)] = fadd(D[i][idx(x - 1, y)],
                                       ((-um[0]) % P, (-um[1]) % P))
            D[i][idx(x, y + 1)] = fadd(D[i][idx(x, y + 1)], fmul(I, (1, 0)))
            D[i][idx(x, y - 1)] = fsub(D[i][idx(x, y - 1)], I)
            m = mfun(x, y)
            D[i][i] = fadd(D[i][i], (frac_mod(m[0]), frac_mod(m[1])))
    return D


def adjoint_modp(M, n):
    return [[(M[j][i][0], (-M[j][i][1]) % P) for j in range(n)] for i in range(n)]


def main():
    half = (Fr(1, 2), Fr(0))
    neg_half = (Fr(-1, 2), Fr(0))
    zero = (Fr(0), Fr(0))
    i2 = (Fr(0), Fr(1, 2))

    def c3(x, y):
        q = x % 4
        return [half, i2, neg_half, (Fr(0), Fr(-1, 2))][q]

    bgs = {
        "C1_uniform": lambda x, y: half,
        "C2_step": lambda x, y: half if x < 2 else neg_half,
        "C3_phase_winding": c3,
        "C4_massless": lambda x, y: zero,
    }

    with open(os.path.join(DATA, "04_r02_2d_index.json"), encoding="utf-8") as f:
        d04 = json.load(f)

    lg("== S1 模 p 秩重算（2D，L=4）==")
    ok = True
    for name, f in bgs.items():
        D = build2d_modp(4, 4, f, nflux=0)
        rp = rank_modp(D, 16)
        rm = rank_modp(adjoint_modp(D, 16), 16)
        ref = d04["cases"][name]
        same = (rp == ref["rank_Dp"] and rm == ref["rank_Dm"])
        ok &= same
        lg(f"  {name:18s}｜modp rank=({rp},{rm})｜04=({ref['rank_Dp']},{ref['rank_Dm']})｜{'一致' if same else '❌'}")
    for name in ("C1_uniform", "C4_massless"):
        D = build2d_modp(6, 6, bgs[name], nflux=0)
        rp = rank_modp(D, 36)
        rm = rank_modp(adjoint_modp(D, 36), 36)
        ref = d04["cases"][name + "_L6"]
        same = (rp == ref["rank_Dp"] and rm == ref["rank_Dm"])
        ok &= same
        lg(f"  {name:18s} L6｜modp=({rp},{rm})｜04=({ref['rank_Dp']},{ref['rank_Dm']})｜{'一致' if same else '❌'}")
    # flux
    for tag, f in (("F_flux1", bgs["C1_uniform"]), ("F_flux1_massless", bgs["C4_massless"])):
        D = build2d_modp(4, 4, f, nflux=1)
        rp = rank_modp(D, 16)
        rm = rank_modp(adjoint_modp(D, 16), 16)
        ref = d04["cases"][tag]
        same = (rp == ref["rank_Dp"] and rm == ref["rank_Dm"])
        ok &= same
        lg(f"  {tag:18s}｜modp=({rp},{rm})｜04=({ref['rank_Dp']},{ref['rank_Dm']})｜{'一致' if same else '❌'}")
    chk("S1 模 p 秩與 04 之 ℚ(i) 精確秩逐背景一致（C1–C4、L6、flux）", ok)

    # S4: flux 檢核（plaquette）
    lg("")
    lg("== S4 seam gauge 之總 flux（plaquette 乘積）==")
    def ux_val(x, y):
        if x == 3:
            return [1, 1j, -1, -1j][y % 4]
        return 1.0
    tot = 0.0
    for x in range(4):
        for y in range(4):
            p = ux_val(x, y) * ux_val(x, (y + 1) % 4).conjugate()
            tot += __import__("cmath").phase(p)
    fl = tot / (2 * 3.141592653589793)
    lg(f"  總 flux（單位 2π） = {fl:.3f}")
    chk("S4 seam gauge 之總 flux = −1（一 flux 量子）", abs(fl + 1.0) < 1e-9, f"{fl:.3f}")

    # S2/S3 logs recount
    lg("")
    lg("== S2 logs 重數 ==")
    counts = {}
    for fn in ("04_r02_2d_index.txt", "05_r02_corpus_flux_audit.txt"):
        p = os.path.join(LOGS, fn)
        txt = open(p, encoding="utf-8").read().splitlines()
        np_ = sum(1 for ln in txt if ln.startswith("[PASS]"))
        nf_ = sum(1 for ln in txt if ln.startswith("[FAIL]"))
        nh_ = sum(1 for ln in txt if ln.startswith("[HIT]"))
        nm_ = sum(1 for ln in txt if ln.startswith("[MISS]"))
        counts[fn] = (np_, nf_, nh_, nm_)
        lg(f"  {fn}｜PASS={np_} FAIL={nf_} HIT={nh_} MISS={nm_}")
    chk("S2 logs 重數：04 3/0/2/0；05 5/0/0/0",
        counts["04_r02_2d_index.txt"] == (3, 0, 2, 0)
        and counts["05_r02_corpus_flux_audit.txt"] == (5, 0, 0, 0))

    with open(os.path.join(DATA, "05_r02_corpus_flux_audit.json"), encoding="utf-8") as f:
        d05 = json.load(f)
    c04 = counts["04_r02_2d_index.txt"]
    c05 = counts["05_r02_corpus_flux_audit.txt"]
    S3ok = (d04["n_pass"] == c04[0] and d04["n_fail"] == c04[1]
            and d04["n_hit"] == c04[2] and d04["n_miss"] == c04[3]
            and d05["n_pass"] == c05[0] and d05["n_fail"] == c05[1])
    lg("")
    lg(f"  04 json: pass={d04['n_pass']} fail={d04['n_fail']} hit={d04['n_hit']} miss={d04['n_miss']}")
    lg(f"  05 json: pass={d05['n_pass']} fail={d05['n_fail']}")
    chk("S3 data json 自報計數 = log 重數（04、05）", S3ok)

    n_pass = sum(1 for _, okk, _ in CHK if okk)
    n_fail = sum(1 for _, okk, _ in CHK if not okk)
    lg("")
    lg(f"PASS={n_pass} FAIL={n_fail}")
    out = {"round": "R2", "script": "06_r02_audit_independent.py",
           "modp": P, "log_counts": {k: list(v) for k, v in counts.items()},
           "checks": [{"name": t, "ok": okk, "detail": d} for t, okk, d in CHK],
           "n_pass": n_pass, "n_fail": n_fail}
    with open(os.path.join(DATA, "06_r02_audit_independent.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
    with open(os.path.join(LOGS, "06_r02_audit_independent.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(LOG) + "\n")
    return 0 if n_fail == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
