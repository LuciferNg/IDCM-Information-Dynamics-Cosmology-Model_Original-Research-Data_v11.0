#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M67 R1 — 獨立審計（不 import 01／02 之任何代碼；換算法）
==========================================================
A1  模 p 精確秩（p ≡ 3 mod 4 ⟹ ℤ[i]/(p) 為域）重算五背景 ＋ B5 之 rank（同 01／02 比）
A2  R D₊ R = −D₊ 之逐元素精確恆等（B5；獨立建 R）
A3  wind 獨立重算（float atan2 求和；與 01 之 Fraction 值比）
A4  重數 logs/01、logs/02 之 [PASS]/[FAIL]/[HIT]/[MISS] 行
A5  data/*.json 自報 n_pass/n_fail/hit/miss 與 log 重數一致
"""
import sys
import os
import json
import re
import math
from fractions import Fraction as Fr

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")
LOGS = os.path.join(ROOT, "logs")

N = 88
P = 1000003  # ≡ 3 (mod 4)

LOG, CHK = [], []


def lg(*a):
    s = " ".join(str(x) for x in a)
    print(s, flush=True)
    LOG.append(s)


def chk(tag, cond, detail=""):
    CHK.append((tag, bool(cond), detail))
    lg(f"[{'PASS' if cond else 'FAIL'}] {tag}" + (f" — {detail}" if detail else ""))
    return bool(cond)


# ---------- ℤ[i] mod p 域運算 ----------
def fadd(x, y):
    return ((x[0] + y[0]) % P, (x[1] + y[1]) % P)


def fsub(x, y):
    return ((x[0] - y[0]) % P, (x[1] - y[1]) % P)


def fmul(x, y):
    return ((x[0] * y[0] - x[1] * y[1]) % P, (x[0] * y[1] + x[1] * y[0]) % P)


def finv(x):
    a, b = x
    n = (a * a + b * b) % P
    if n == 0:
        raise ZeroDivisionError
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


# ---------- 獨立建 D₊（用 (a,b) 有理對，不用 00_lib） ----------
def build_Dp_pairs(masses):
    """masses: list of (a,b) Fractions. D₊ = (S − S⁻¹) + M（週期中心差分）"""
    D = [[(Fr(0), Fr(0)) for _ in range(N)] for _ in range(N)]
    for j in range(N):
        D[j][(j + 1) % N] = (D[j][(j + 1) % N][0] + 1, D[j][(j + 1) % N][1])
        D[j][(j - 1) % N] = (D[j][(j - 1) % N][0] - 1, D[j][(j - 1) % N][1])
        D[j][j] = (D[j][j][0] + masses[j][0], D[j][j][1] + masses[j][1])
    return D


def to_modp(D):
    return [[(frac_mod(a), frac_mod(b)) for (a, b) in row] for row in D]


def adjoint_pairs(D):
    return [[(D[j][i][0], -D[j][i][1]) for j in range(N)] for i in range(N)]


def main():
    m = Fr(1, 2)
    cases = {}
    cases["B1_uniform"] = [(m, Fr(0))] * N
    cases["B2_kink_antikink"] = [(m, Fr(0)) if j < 44 else (-m, Fr(0)) for j in range(N)]
    pl4 = [(Fr(1), Fr(0)), (Fr(0), Fr(1)), (Fr(-1), Fr(0)), (Fr(0), Fr(-1))]
    cases["B3_winding1"] = [(pl4[(j // 22) % 4][0] * m, pl4[(j // 22) % 4][1] * m)
                            for j in range(N)]
    pl8 = pl4 * 2
    cases["B3b_winding2"] = [(pl8[(j // 11) % 8][0] * m, pl8[(j // 11) % 8][1] * m)
                             for j in range(N)]
    cases["B4_open_kink"] = [(m, Fr(0)) if j < 44 else (-m, Fr(0)) for j in range(N)]
    B5 = []
    for j in range(N):
        if j == 0 or j == 44:
            B5.append((Fr(0), Fr(0)))
        elif 1 <= j <= 43:
            B5.append((m, Fr(0)))
        else:
            B5.append((-m, Fr(0)))
    cases["B5_reflect_odd"] = B5

    # load 01 data for comparison
    with open(os.path.join(DATA, "01_r01_fermion_zero_modes.json"), encoding="utf-8") as f:
        d01 = json.load(f)
    with open(os.path.join(DATA, "02_r01_branch_ledger.json"), encoding="utf-8") as f:
        d02 = json.load(f)

    lg("== A1 模 p 秩重算（p = %d ≡ 3 mod 4）==" % P)
    ok_rank = True
    for name, masses in cases.items():
        # B4 係開放鏈：須用開放版（無 wrap）—— 獨立檢查用 B4 特判
        if name == "B4_open_kink":
            D = [[(Fr(0), Fr(0)) for _ in range(N)] for _ in range(N)]
            for j in range(N):
                if j + 1 < N:
                    D[j][j + 1] = (D[j][j + 1][0] + 1, D[j][j + 1][1])
                if j - 1 >= 0:
                    D[j][j - 1] = (D[j][j - 1][0] - 1, D[j][j - 1][1])
                D[j][j] = (D[j][j][0] + masses[j][0], D[j][j][1] + masses[j][1])
        else:
            D = build_Dp_pairs(masses)
        rp = rank_modp(to_modp(D), N)
        rm = rank_modp(to_modp(adjoint_pairs(D)), N)
        if name in d01["cases"]:
            ref_rp = d01["cases"][name]["rank_Dp"]
            ref_rm = d01["cases"][name]["rank_Dm"]
        else:
            L = d02["ledger"][name]
            ref_rp = N - L["null_Dp"]
            ref_rm = N - L["null_Dm"]
        same = (rp == ref_rp and rm == ref_rm)
        ok_rank &= same
        lg(f"  {name:18s}｜mod p rank D₊={rp}、D₋={rm}"
           f"｜data: {ref_rp}、{ref_rm}｜{'一致' if same else '❌ 不一致'}")
    chk("A1 模 p 秩與 01 之 ℚ(i) 精確秩逐背景一致（B1/B2/B3/B3b/B4/B5）", ok_rank)

    # ---- A2：B5 之 R D₊ R = −D₊ ----
    D = build_Dp_pairs(B5)
    ok_anti = True
    for i in range(N):
        for j in range(N):
            # (R D R)_{ij} = D_{−i, −j}
            a = D[(-i) % N][(-j) % N]
            b = D[i][j]
            if (a[0] + b[0]) != 0 or (a[1] + b[1]) != 0:
                ok_anti = False
                break
        if not ok_anti:
            break
    chk("A2 B5 之 R D₊ R = −D₊ 逐元素精確（R: j ↦ −j）", ok_anti)

    # ---- A3：wind（float atan2 獨立）----
    lg("")
    lg("== A3 wind 獨立重算（float atan2）==")
    def windf(masses, periodic=True):
        tot = 0.0
        rng = range(N) if periodic else range(N - 1)
        for j in rng:
            zj = complex(float(masses[j][0]), float(masses[j][1]))
            zk = complex(float(masses[(j + 1) % N][0]), float(masses[(j + 1) % N][1]))
            tot += math.atan2((zk / zj).imag, (zk / zj).real)
        return tot / (2 * math.pi)

    expect = {"B1_uniform": 0.0, "B3_winding1": 1.0, "B3b_winding2": 2.0,
              "B4_open_kink": 0.5}
    ok_w = True
    for name, ev in expect.items():
        per = name != "B4_open_kink"
        wv = windf(cases[name], periodic=per)
        good = abs(wv - ev) < 1e-12
        ok_w &= good
        lg(f"  {name:18s}｜float wind={wv:.6f}｜期望 {ev}｜{'OK' if good else '❌'}")
    chk("A3 wind 獨立（atan2）與 Fraction 值一致（B1=0、B3=1、B3b=2、B4=1/2）", ok_w)

    # ---- A4：log 重數 ----
    lg("")
    lg("== A4 logs 機械重數 ==")
    counts = {}
    for fn in ("01_r01_fermion_zero_modes.txt", "02_r01_branch_ledger.txt"):
        p = os.path.join(LOGS, fn)
        txt = open(p, encoding="utf-8").read().splitlines()
        np_ = sum(1 for ln in txt if ln.startswith("[PASS]"))
        nf_ = sum(1 for ln in txt if ln.startswith("[FAIL]"))
        nh_ = sum(1 for ln in txt if ln.startswith("[HIT]"))
        nm_ = sum(1 for ln in txt if ln.startswith("[MISS]"))
        counts[fn] = dict(pass_=np_, fail_=nf_, hit=nh_, miss=nm_)
        lg(f"  {fn}｜PASS={np_} FAIL={nf_} HIT={nh_} MISS={nm_}")
    chk("A4 logs 重數：01 PASS=5 FAIL=0｜02 PASS=6 FAIL=0",
        counts["01_r01_fermion_zero_modes.txt"]["pass_"] == 5
        and counts["01_r01_fermion_zero_modes.txt"]["fail_"] == 0
        and counts["02_r01_branch_ledger.txt"]["pass_"] == 6
        and counts["02_r01_branch_ledger.txt"]["fail_"] == 0)

    # ---- A5：data 自報 vs log 重數 ----
    lg("")
    lg("== A5 data 自報 vs log 重數 ==")
    c01 = counts["01_r01_fermion_zero_modes.txt"]
    c02 = counts["02_r01_branch_ledger.txt"]
    ok_d = (d01["n_pass"] == c01["pass_"] and d01["n_fail"] == c01["fail_"]
            and d01["n_hit"] == c01["hit"] and d01["n_miss"] == c01["miss"]
            and d02["n_pass"] == c02["pass_"] and d02["n_fail"] == c02["fail_"]
            and d02["n_hit"] == c02["hit"] and d02["n_miss"] == c02["miss"])
    lg(f"  01 json: pass={d01['n_pass']} fail={d01['n_fail']} hit={d01['n_hit']} miss={d01['n_miss']}")
    lg(f"  02 json: pass={d02['n_pass']} fail={d02['n_fail']} hit={d02['n_hit']} miss={d02['n_miss']}")
    chk("A5 data json 自報計數 = log 機械重數", ok_d)

    n_pass = sum(1 for _, ok, _ in CHK if ok)
    n_fail = sum(1 for _, ok, _ in CHK if not ok)
    lg("")
    lg(f"PASS={n_pass} FAIL={n_fail}")

    out = {"round": "R1", "script": "03_r01_audit_independent.py",
           "modp": P, "log_counts": counts,
           "checks": [{"name": t, "ok": ok, "detail": d} for t, ok, d in CHK],
           "n_pass": n_pass, "n_fail": n_fail}
    with open(os.path.join(DATA, "03_r01_audit_independent.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
    with open(os.path.join(LOGS, "03_r01_audit_independent.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(LOG) + "\n")
    return 0 if n_fail == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
