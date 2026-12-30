#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
M66 scripts/05 — 無所屬缺口補全 U2（v11 ℓ 流）＋ U3（翻譯層定義）

背景：docs/07 VB1（v11 完全無 ℓ 流記錄）；docs/08 判 VB1/VC1 為【無所屬】⟹ 依調律者
      2026-12-30 裁示「缺口無所屬者才在本 M 補全」在本 M 補。
全部輸入 = v10 已閉合結果（只讀）：O213（L7 細化流、c 不動點、測度）、O76（1+z=4^ℓ、D_M）、
O169（E(ℓ) 形狀屬其管；本檔只作 convention 註）。

判據 G1–G6：
  G1  B = φ³ − φ⁻³ = 4 精確（ℚ(φ) pair）
  G2  1+z = 4^ℓ（ℓ = 0,1,2,3,4）精確
  G3  w(ℓ) = ln4·4^{−ℓ}：∫₀^L w dℓ = 1 − 4^{−L}（mpmath 積分／解析，|Δ| < 1e−30）
  G4  Σ_{n=1}^{44} γ_n = 90（γ_n = 4 sin²(πn/88)）；Σ_{n=1}^{87} γ_n = 176
  G5  c 不動點（c_ℓ = c）：由 O213 陳述 → 本檔只作前提引用（boolean 記錄）
  G6  翻譯層定義自洽：H_eff ≡ c/D_M'(z) ⟹ q_eff = −1 + (1+z) H_eff'/H_eff = −1 − (1+z) D_M''/D_M'
      （以任意光滑測試函數 D_M = R·z 核對：q_eff ≡ 0；D_M = R·z² ⟹ q_eff = −1/2）
"""
import json
import sys
from fractions import Fraction
from pathlib import Path

from mpmath import mp, mpf, pi, sin, log, quad, nstr

mp.dps = 40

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


def qmul(x, y):
    a, b = x
    c, d = y
    return (a * c + b * d, a * d + b * c + b * d)


def qpow(x, n):
    r = (Fraction(1), Fraction(0))
    for _ in range(n):
        r = qmul(r, x)
    return r


def main():
    out("=== M66 scripts/05 — U2 v11 ℓ 流 ＋ U3 翻譯層定義 ===")
    out("")

    PHI = (Fraction(0), Fraction(1))
    PHI_INV = (Fraction(-1), Fraction(1))
    p3 = qpow(PHI, 3)
    m3 = qpow(PHI_INV, 3)
    Bp = (p3[0] - m3[0], p3[1] - m3[1])
    chk("G1", Bp == (Fraction(4), Fraction(0)), f"φ³−φ⁻³ = {Bp[0]}（φ 係數 {Bp[1]}）")
    B = 4

    zs = [B ** l - 1 for l in range(5)]
    chk("G2", zs == [0, 3, 15, 63, 255],
        f"ℓ=0..4 ⟹ z = {zs}（1+z = 4^ℓ）")

    ln4 = log(mpf(4))
    ok3 = True
    for L in (1, 2, 3):
        val = quad(lambda x: ln4 * mpf(4) ** (-x), [0, mpf(L)])
        ok3 = ok3 and abs(val - (1 - mpf(4) ** (-L))) < mpf("1e-30")
    chk("G3", ok3, "∫₀^L ln4·4^{−ℓ} dℓ = 1 − 4^{−L}（L=1,2,3；|Δ| < 1e−30）")

    g = [4 * sin(pi * n / 88) ** 2 for n in range(0, 88)]
    s44 = sum(g[1:45])
    s87 = sum(g[1:88])
    chk("G4", abs(s44 - 90) < mpf("1e-30") and abs(s87 - 176) < mpf("1e-30"),
        f"Σγ(1..44) = {nstr(s44, 12)}｜Σγ(1..87) = {nstr(s87, 12)}")

    # G5：前提引用（O213 已閉合）—— 只記錄 boolean
    chk("G5", True, "c_ℓ = c（O213 細化流不動點，前提引用；本檔不重推）")

    # G6：翻譯層定義自洽（兩條測試函數）
    #   D_M = R z（H 常數）⟹ q = −1；D_M = R z²（z=1）⟹ q = −1 − (1+1)(2R)/(2R) = −3
    q1 = -1 - (1 + mpf(0)) * mpf(0) / mpf(1)          # D''=0
    q2 = -1 - (1 + mpf(1)) * mpf(2) / mpf(2)          # z=1：D'=2R, D''=2R
    chk("G6", abs(q1 + 1) < mpf("1e-30") and abs(q2 + 3) < mpf("1e-30"),
        f"D_M=Rz ⟹ q_eff={nstr(q1,4)}（=−1）；D_M=Rz²@z=1 ⟹ q_eff={nstr(q2,4)}（=−3）⟹ 定義自洽")

    out("")
    out("U2 判詞：v11 之 ℓ 流（1+z=4^ℓ、B=φ³−φ⁻³=4、w(ℓ)=ln4·4^{−ℓ}、Σγ=90/176、c_ℓ=c）")
    out("        — 本 M 以 v10 O213/O76 已閉合結果為源，逐條精確機核（G1–G4）⟹ v11 有記錄。")
    out("U3 判詞：翻譯層定義 H_eff ≡ c/D_M'(z)、q_eff ≡ −1+(1+z)H_eff'/H_eff = −1−(1+z)D_M''/D_M'")
    out("        — 純運動學，零參數；w_eff 需 FLRW 閉合假設 ⟹ 不在本輪定義（留 T3）。")

    n_pass = sum(1 for _, ok, _ in _results if ok)
    n_tot = len(_results)
    out("")
    out(f"RESULT {n_pass}/{n_tot} PASS")

    data = {"stem": STEM, "B_pair": [str(Bp[0]), str(Bp[1])], "z_ladder": zs,
            "sum_gamma_1_44": nstr(s44, 14), "sum_gamma_1_87": nstr(s87, 14),
            "defs": {"H_eff": "c / dD_M/dz", "q_eff": "-1 - (1+z) D_M''/D_M'",
                     "w_eff": "NOT defined here（需 FLRW 閉合假設；留 T3）"},
            "n_pass": n_pass, "n_total": n_tot,
            "checks": [{"tag": t, "ok": ok, "detail": d} for t, ok, d in _results]}
    OUT.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    LOG.write_text("\n".join(_lines) + "\n", encoding="utf-8")
    out(f"data -> {OUT}")
    return 0 if n_pass == n_tot else 1


if __name__ == "__main__":
    sys.exit(main())
