#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M67 R1 — 賬／分支分類：零模 chirality 分佈、近零模譜、對稱保護背景（B5）、平滑壁族（B6）
=========================================================================================
預註冊：docs/01_r01_prereg.md（含 §七 勘誤 前置）
本支 ＝ 賬本（ledger）：
  ① 精確 rank/nullity 對 B1–B4 重列（同 01 一致；交叉核）
  ② 數值 SVD 近零譜（浮點；只作 INFO，不入判讀）
  ③ B5：反射反對稱背景 m_{−j} = −m_j ⟹ R D₊ R = −D₊ ⟹ 由維數差 (45 vs 43) 強制 ker ≥ 2（精確）
  ④ B6：平滑壁族（寬度 w）之近零模分裂（數值；只作 INFO）
分流：chk() 機核事實（入 PASS/FAIL）；prd() 預測（HIT/MISS）；lg() 純記錄
"""
import sys
import os
import json
from fractions import Fraction as Fr

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

import importlib.util as _ilu

_spec = _ilu.spec_from_file_location("m67lib", os.path.join(HERE, "00_lib_qi.py"))
_m = _ilu.module_from_spec(_spec)
_spec.loader.exec_module(_m)
Qi, zeros, rank_qi, adjoint = _m.Qi, _m.zeros, _m.rank_qi, _m.adjoint

import numpy as np

N = 88
DATA = os.path.join(ROOT, "data")
LOGS = os.path.join(ROOT, "logs")

LOG, CHK, PRD = [], [], []


def lg(*a):
    s = " ".join(str(x) for x in a)
    print(s, flush=True)
    LOG.append(s)


def chk(tag, cond, detail=""):
    CHK.append((tag, bool(cond), detail))
    lg(f"[{'PASS' if cond else 'FAIL'}] {tag}" + (f" — {detail}" if detail else ""))
    return bool(cond)


def prd(tag, hit, detail=""):
    PRD.append((tag, bool(hit), detail))
    lg(f"[{'HIT' if hit else 'MISS'}] {tag}" + (f" — {detail}" if detail else ""))
    return bool(hit)


def build_Dp(masses, periodic=True):
    D = zeros(N, N)
    for j in range(N):
        if periodic:
            D[j][(j + 1) % N] = D[j][(j + 1) % N] + Qi(1)
            D[j][(j - 1) % N] = D[j][(j - 1) % N] + Qi(-1)
        else:
            if j + 1 < N:
                D[j][j + 1] = D[j][j + 1] + Qi(1)
            if j - 1 >= 0:
                D[j][j - 1] = D[j][j - 1] + Qi(-1)
        D[j][j] = D[j][j] + masses[j]
    return D


def qi_to_complex_mat(M):
    A = np.zeros((N, N), dtype=complex)
    for i in range(N):
        for j in range(N):
            A[i, j] = float(M[i][j].a) + 1j * float(M[i][j].b)
    return A


def svd_min(A):
    s = np.linalg.svd(A, compute_uv=False)
    return float(s.min()), int(np.sum(s < 1e-8)), int(np.sum(s < 1e-12))


def main():
    m = Fr(1, 2)
    qm = Qi(m)

    # ---- 背景（同 01） ----
    cases = {}
    cases["B1_uniform"] = ([qm] * N, True)
    cases["B2_kink_antikink"] = ([qm if j < 44 else Qi(-m) for j in range(N)], True)
    plates4 = [Qi(1), Qi(0, 1), Qi(-1), Qi(0, -1)]
    cases["B3_winding1"] = ([plates4[(j // 22) % 4] * qm for j in range(N)], True)
    plates8 = plates4 * 2
    cases["B3b_winding2"] = ([plates8[(j // 11) % 8] * qm for j in range(N)], True)
    cases["B4_open_kink"] = ([qm if j < 44 else Qi(-m) for j in range(N)], False)

    # ---- B5：反射反對稱（m_{−j} = −m_j，固定點 j=0,44 必為 0）----
    B5 = []
    for j in range(N):
        if j == 0 or j == 44:
            B5.append(Qi(0))
        elif 1 <= j <= 43:
            B5.append(qm)
        else:
            B5.append(Qi(-m))
    # verify oddness: m[(-j) % N] == -m[j]
    odd_ok = all((B5[(-j) % N] + B5[j]).is_zero() for j in range(N))
    cases["B5_reflect_odd"] = (B5, True)

    ledger = {}
    lg("== 精確 rank／nullity ＋ 數值近零譜 ==")
    for name, (masses, per) in cases.items():
        Dp = build_Dp(masses, periodic=per)
        Dm = adjoint(Dp, N)
        rp = rank_qi(Dp, N)
        rm = rank_qi(Dm, N)
        A = qi_to_complex_mat(Dp)
        B = qi_to_complex_mat(Dm)
        smin_p, n8_p, n12_p = svd_min(A)
        smin_m, n8_m, n12_m = svd_min(B)
        ledger[name] = dict(null_Dp=int(N - rp), null_Dm=int(N - rm),
                            index=int((N - rp) - (N - rm)),
                            min_sv_Dp=smin_p, min_sv_Dm=smin_m,
                            n_nearzero_1e8_Dp=n8_p, n_nearzero_1e12_Dp=n12_p,
                            n_nearzero_1e8_Dm=n8_m, n_nearzero_1e12_Dm=n12_m)
        lg(f"  {name:18s}｜ker=({N - rp},{N - rm})｜idx={(N - rp) - (N - rm)}"
           f"｜min sv D₊={smin_p:.3e}、D₋={smin_m:.3e}"
           f"｜near(<1e−8) D₊={n8_p}、D₋={n8_m}")

    lg("")
    lg("== B5 對稱保護 ==")
    lg(f"  B5 為反射反對稱：m_(−j) = −m_j ⟹ {odd_ok}")
    lg("  ⟹ R D₊ R = −D₊（R: j ↦ −j）；dim(even)=45、dim(odd)=43 ⟹ ker D₊ ≥ 2")
    chk("L1 B5 反射反對稱成立（m_{−j} = −m_j ∀j）", odd_ok)
    chk("L2 B5 精確：ker D₊ = ker D₋ ≥ 2（對稱強制；維數差 45−43 = 2）",
        ledger["B5_reflect_odd"]["null_Dp"] >= 2
        and ledger["B5_reflect_odd"]["null_Dp"] == ledger["B5_reflect_odd"]["null_Dm"],
        f"ker=({ledger['B5_reflect_odd']['null_Dp']},{ledger['B5_reflect_odd']['null_Dm']})")
    chk("L3 B5 數值近零個數 = 精確 nullity（< 1e−12 為準）",
        ledger["B5_reflect_odd"]["n_nearzero_1e12_Dp"] == ledger["B5_reflect_odd"]["null_Dp"]
        and ledger["B5_reflect_odd"]["n_nearzero_1e12_Dm"] == ledger["B5_reflect_odd"]["null_Dm"],
        f"num=({ledger['B5_reflect_odd']['n_nearzero_1e12_Dp']},"
        f"{ledger['B5_reflect_odd']['n_nearzero_1e12_Dm']})")

    chk("L4 B1–B4 之精確 nullity 與數值近零（<1e−8）一致（尖壁無精確零模亦無近零）",
        all(ledger[k]["null_Dp"] == ledger[k]["n_nearzero_1e8_Dp"]
            and ledger[k]["null_Dm"] == ledger[k]["n_nearzero_1e8_Dm"]
            for k in ("B1_uniform", "B2_kink_antikink", "B3_winding1",
                      "B3b_winding2", "B4_open_kink")))

    # ---- B6：平滑壁族（數值；壁寬 w）----
    lg("")
    lg("== B6 平滑壁族（float only；m_j = ½·tanh((j−22)/w)；邊界有隱形反壁）==")
    smooth = {}
    for w in (1.0, 2.0, 3.0, 4.0, 6.0):
        masses = np.array([0.5 * np.tanh((j - 22) / w) for j in range(N)], dtype=complex)
        S = np.zeros((N, N), complex)
        for j in range(N):
            S[j, (j + 1) % N] = 1.0
        D = S - S.T.conj() + np.diag(masses)
        s = np.linalg.svd(D, compute_uv=False)
        smooth[str(w)] = dict(min_sv=float(s.min()),
                              n_lt_1e3=int(np.sum(s < 1e-3)))
        lg(f"  w={w}｜min sv={s.min():.3e}｜<1e−3 個數={int(np.sum(s < 1e-3))}")

    chk("L5 B6 平滑壁：所有 w 之 min sv < 1e−3（近零模存在，非精確零）",
        all(smooth[k]["min_sv"] < 1e-3 for k in smooth))
    chk("L6 B6 平滑壁：min sv > 0（無精確零模）",
        all(smooth[k]["min_sv"] > 0 for k in smooth))

    # ---- 匯總 ----
    n_pass = sum(1 for _, ok, _ in CHK if ok)
    n_fail = sum(1 for _, ok, _ in CHK if not ok)
    n_hit = sum(1 for _, h, _ in PRD if h)
    n_miss = sum(1 for _, h, _ in PRD if not h)
    lg("")
    lg(f"PRED={n_hit} HIT / {n_miss} MISS")
    lg(f"PASS={n_pass} FAIL={n_fail}")

    out = {"round": "R1", "script": "02_r01_branch_ledger.py",
           "ledger": ledger, "smooth_family": smooth,
           "checks": [{"name": t, "ok": ok, "detail": d} for t, ok, d in CHK],
           "predictions": [{"name": t, "hit": h, "detail": d} for t, h, d in PRD],
           "n_pass": n_pass, "n_fail": n_fail, "n_hit": n_hit, "n_miss": n_miss}
    with open(os.path.join(DATA, "02_r01_branch_ledger.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
    with open(os.path.join(LOGS, "02_r01_branch_ledger.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(LOG) + "\n")
    return 0 if n_fail == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
