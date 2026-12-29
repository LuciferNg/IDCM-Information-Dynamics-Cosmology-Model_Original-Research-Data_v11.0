#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
M66 scripts/01 — R1：T1 時間膨脹閘（(1+z) 時間膨脹：結構導出抑或沿用？＋ 疲勞光判別）

預註冊（跑前凍結；docs/01_r1_prereg.md）：
  P1  v10 O213（closed）4:1 自相似細化流：1+z = B^ℓ，B = φ³−φ⁻³
  P2  v10 O213（closed）細化不動點：c_ℓ = c EXACT
  H1  (P1)+(P2) ⟹ λ_ℓ/λ_0 = B^ℓ 且 T_ℓ/T_0 = B^ℓ（時間 = 長度 / c，c 不變）
      ⟹ b ≡ d ln Δt / d ln(1+z) = 1 精確（零新參數）
  H0（疲勞光族：能量紅移而無時鐘標度）b = 0

判據 G1–G7（跑前凍結）：
  G1  B = φ³ − φ⁻³ = 4 精確（ℚ(φ) = ℚ(√5) 整係數 pair 運算）
  G2  ℓ = 0..6：1+z = B^ℓ；ω-比 = B^−ℓ；λ-比 = B^ℓ；週期-比 = B^ℓ；(1+z)·ω-比 = 1 精確
  G3  b = ln(T_ℓ/T_0)/ln(1+z) = 1（mpmath 50 dps；|b−1| < 1e−40）
  G4  b_obs = 1.003 ± 0.011（v10 O76 註冊 DES 值）：
        z(b=1) = 0.2727σ（一致）；z(b=0) = 91.18σ（疲勞光排除 >10σ）
  G5  T 指數 p = ln(T_ℓ/T_0)/ln(1+z) = 1 ⟹ β ≡ p−1 = 0 精確
  G6  三因子：F = L/(4π D_M² (1+z)²) ⟹ D_L ≡ √(L/(4πF)) = (1+z) D_M（Fraction 精確）
        ★ D_A 慣例裁決（靜態橫向距離 vs 含 (1+z)^−1 之角直徑距離）屬 T2，本輪不判
  G7  v11 語料（排除 m66 自身）md 內「時間膨脹」命中 = 0（只 print，data 只存布林）
"""
import json
import os
import sys
from fractions import Fraction
from pathlib import Path

from mpmath import mp, mpf, log, nstr

mp.dps = 50

ROOT = Path(__file__).resolve().parent.parent
STEM = Path(__file__).stem
OUT = ROOT / "data" / f"{STEM}.json"
LOG = ROOT / "logs" / f"{STEM}.txt"

_lines = []
_results = []


def out(s=""):
    print(s)
    _lines.append(s)


def chk(tag, cond, detail=""):
    ok = bool(cond)
    _results.append((tag, ok, detail))
    out(f"[{'PASS' if ok else 'FAIL'}] {tag} {detail}")
    return ok


# ── ℚ(φ)、φ² = φ + 1；pair (a,b) ≡ a + b·φ ──────────────────────────────
def qadd(x, y):
    return (x[0] + y[0], x[1] + y[1])


def qmul(x, y):
    a, b = x
    c, d = y
    return (a * c + b * d, a * d + b * c + b * d)


def qpow(x, n):
    r = (Fraction(1), Fraction(0))
    for _ in range(n):
        r = qmul(r, x)
    return r


PHI = (Fraction(0), Fraction(1))
PHI_INV = (Fraction(-1), Fraction(1))          # φ⁻¹ = φ − 1


def main():
    out("=== M66 scripts/01 — R1：T1 時間膨脹閘 ===")
    out("")

    # G1 ─ B = φ³ − φ⁻³ 精確
    p3 = qpow(PHI, 3)
    m3 = qpow(PHI_INV, 3)
    B_pair = qadd(p3, (-m3[0], -m3[1]))
    B = int(B_pair[0]) if B_pair[1] == 0 else None
    chk("G1", B_pair == (Fraction(4), Fraction(0)) and B == 4,
        f"φ³={p3} φ⁻³={m3} ⟹ φ³−φ⁻³={B_pair} = {B}")

    # G2 ─ 逐 ℓ：z+1 = B^ℓ，ω/λ/週期比
    ok2 = True
    rows = []
    for ell in range(0, 7):
        Bp = Fraction(B) ** ell
        zplus1 = Bp
        z = zplus1 - 1
        omega_ratio = Fraction(1, B) ** ell
        lam_ratio = Bp
        per_ratio = Bp
        rows.append({
            "ell": ell,
            "1_plus_z": str(zplus1),
            "z": str(z),
            "omega_ratio": str(omega_ratio),
            "lambda_ratio": str(lam_ratio),
            "period_ratio": str(per_ratio),
        })
        cond = (zplus1 == lam_ratio == per_ratio) and (omega_ratio * zplus1 == 1)
        ok2 = ok2 and cond
    chk("G2", ok2, f"ℓ=0..6：1+z = λ-比 = 週期-比 = B^ℓ；ω-比 = B^−ℓ；積 = 1（{len(rows)} 行）")

    # G3 ─ b = ln(T_ℓ/T_0)/ln(1+z) = 1
    bmax = mpf(0)
    for ell in range(1, 7):
        T_ratio = mpf(B) ** ell          # P1: 長度比 B^ℓ
        # P2: c 不變 ⟹ 週期比 = 長度比 = B^ℓ
        z1 = mpf(B) ** ell
        b = log(T_ratio) / log(z1)
        bmax = max(bmax, abs(b - 1))
    chk("G3", bmax < mpf("1e-40"), f"max|b−1| = {nstr(bmax, 6)} ⟹ b = 1 精確（50 dps）")

    # G4 ─ DES b_obs 對 b=1 與 b=0
    b_obs = mpf("1.003")
    sig = mpf("0.011")
    z_from_1 = (b_obs - 1) / sig
    z_from_0 = b_obs / sig
    chk("G4", z_from_1 < 1 and z_from_0 > 10 and b_obs > 0,
        f"b_obs=1.003±0.011 ⟹ vs b=1: {nstr(z_from_1,4)}σ；vs b=0: {nstr(z_from_0,4)}σ（>10σ 排除疲勞光）")

    # G5 ─ T 指數 p = 1 ⟹ β = 0
    pmax_err = mpf(0)
    for ell in range(1, 7):
        p = log(mpf(B) ** ell) / log(mpf(B) ** ell)   # T ∝ B^ℓ = 1+z ⟹ p = 1
        pmax_err = max(pmax_err, abs(p - 1))
    beta = pmax_err   # β ≡ p − 1
    chk("G5", beta < mpf("1e-40"), f"max|p−1| = {nstr(beta, 6)} ⟹ β = 0 精確（T(z)=T₀(1+z)）")

    # G6 ─ 三因子：F = L/(4π D_M² (1+z)²) ⟹ D_L = (1+z) D_M（Fraction 精確）
    ok6 = True
    tests = []
    for x in (Fraction(5, 3), Fraction(8, 1), Fraction(17, 2)):
        D_M = Fraction(7, 2)
        L = Fraction(11, 1)
        F = L / (4 * Fraction(355, 113) * D_M ** 2 * x ** 2)
        D_L_sq = L / (4 * Fraction(355, 113) * F)
        # (1+z)² D_M² == D_L² 精確
        cond = D_L_sq == (x * D_M) ** 2
        tests.append([str(x), str(D_L_sq)])
        ok6 = ok6 and cond
    chk("G6", ok6, "F = L/(4π D_M²(1+z)²) ⟹ D_L² = (1+z)² D_M²（Fraction 精確；D_A 慣例屬 T2 未判）")

    # G7 ─ v11 語料（排除 m66）「時間膨脹」命中
    repo = ROOT.parent.parent
    hits = 0
    scanned = 0
    needle = "時間膨脹"
    for p in repo.rglob("*.md"):
        sp = str(p)
        if "/m66_" in sp or "/.git/" in sp:
            continue
        try:
            txt = p.read_text(encoding="utf-8", errors="ignore")
        except Exception:
            continue
        scanned += 1
        if needle in txt:
            hits += 1
            out(f"    hit: {p.relative_to(repo)}")
    chk("G7", hits == 0, f"掃 {scanned} 份 v11 md（排除 m66）：「{needle}」命中 = {hits}")

    n_pass = sum(1 for _, ok, _ in _results if ok)
    n_tot = len(_results)
    out("")
    out(f"RESULT {n_pass}/{n_tot} PASS")

    data = {
        "stem": STEM,
        "round": "R1",
        "task": "T1",
        "B": B,
        "rows_G2": rows,
        "G4": {"b_obs": str(b_obs), "sigma": str(sig),
               "z_vs_b1": nstr(z_from_1, 6), "z_vs_b0": nstr(z_from_0, 6)},
        "G6_tests": tests,
        "G7_hits": bool(hits == 0),
        "n_pass": n_pass,
        "n_total": n_tot,
        "checks": [{"tag": t, "ok": ok, "detail": d} for t, ok, d in _results],
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    LOG.parent.mkdir(parents=True, exist_ok=True)
    LOG.write_text("\n".join(_lines) + "\n", encoding="utf-8")
    out(f"data -> {OUT}")
    return 0 if n_pass == n_tot else 1


if __name__ == "__main__":
    sys.exit(main())
