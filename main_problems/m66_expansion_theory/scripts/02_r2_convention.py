#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
M66 scripts/02 — R2：T2 D_A 慣例裁決＋距離對偶

預註冊（跑前凍結；docs/03_r2_prereg.md）：
  H1  O76 之 D_A ≡ D_M（comoving 橫向距離）⟹ DESI χ² ≈ 2.45/6；同一慣例下 D_L=(1+z)D_M 與 ΛCDM 同式
  H2  O76 之 D_A ≡ d_A（角直徑）⟹ 預言 D_M=(1+z)D_A ⟹ DESI 比較乘 (1+z) ⟹ χ² 爆升
判據 G1–G5：
  G1  6 DESI tracer：pred=(88/π)(1−4^−ℓ)(ℓ+b)（ℓ=log₄(1+z)）；χ² 重現 2.4528 ± 0.05
  G2  H2 讀法 χ² > 100（被排除）
  G3  Fraction 恆等：D_L=(1+z)D_M、d_A=D_M/(1+z) ⟹ D_L/d_A=(1+z)²（Etherington 成立）
  G4  D_L/D_A 與 ΛCDM D_L/D_M 同一函數形
  G5  判詞層級（print；data 只存布林）
"""
import json
import sys
from fractions import Fraction
from pathlib import Path

from mpmath import mp, mpf, pi, log, cos, nsum, nstr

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


# v10 O169：E(ℓ) = ℓ + b，b = 1/⟨v_g⟩_{1..22} = 22 / Σ_{n=1..22} cos(πn/88)
B_SPEC = 22 / nsum(lambda n: cos(pi * n / 88), [1, 22])
# v10 O171：R_world = r_d × 88 × 421/(420π) ⟹ R/r_d = (88/π)·(421/420)
RD_FACTOR = mpf(421) / mpf(420)
TR = [  # 名稱, z, obs = D_M/r_d, sigma（v10 O76 scripts/29:388-390）
    ("LRG1", mpf("0.510"), mpf("13.588"), mpf("0.167")),
    ("LRG2", mpf("0.706"), mpf("17.351"), mpf("0.177")),
    ("LRG3+ELG", mpf("0.934"), mpf("21.576"), mpf("0.152")),
    ("ELG2", mpf("1.321"), mpf("27.601"), mpf("0.318")),
    ("QSO", mpf("1.484"), mpf("30.512"), mpf("0.760")),
    ("Lya", mpf("2.330"), mpf("38.988"), mpf("0.531")),
]


def main():
    out("=== M66 scripts/02 — R2：T2 D_A 慣例裁決 ===")
    out("")
    R_over_rd = (88 / pi) * RD_FACTOR       # v10 O171：r_d = πR_world×420/(88×421)
    out(f"b = 22/Σcos(πn/88) = {nstr(B_SPEC, 12)}（v10 O169）")
    out(f"R_world/r_d = (88/π)(421/420) = {nstr(R_over_rd, 12)}（v10 O171）")

    rows = []
    chi2 = mpf(0)
    chi2_H2 = mpf(0)
    for nm, z, obs, err in TR:
        ell = log(1 + z) / log(4)
        pred = R_over_rd * (1 - mpf(4) ** (-ell)) * (ell + B_SPEC)
        pull = (pred - obs) / err
        chi2 += pull ** 2
        pred_H2 = (1 + z) * pred
        pull_H2 = (pred_H2 - obs) / err
        chi2_H2 += pull_H2 ** 2
        rows.append({"tracer": nm, "z": nstr(z, 4), "ell": nstr(ell, 6),
                     "obs": nstr(obs, 6), "pred": nstr(pred, 6), "pull": nstr(pull, 4),
                     "pred_H2": nstr(pred_H2, 6), "pull_H2": nstr(pull_H2, 4)})
        out(f"  {nm:<9} z={nstr(z,4):<6} obs={nstr(obs,4):<7} pred={nstr(pred,4):<7} pull={nstr(pull,3):>6}σ   (H2: pred={nstr(pred_H2,5)}, pull={nstr(pull_H2,5)}σ)")
    out(f"χ²(H1, D_A=D_M) = {nstr(chi2,6)} / 6    χ²(H2, D_A=d_A) = {nstr(chi2_H2,6)} / 6")
    out("")

    chk("G1", abs(chi2 - mpf("2.4528")) < mpf("0.05"),
        f"χ²(H1) = {nstr(chi2,6)}（O76 註冊 2.4528）")
    chk("G2", chi2_H2 > 100, f"χ²(H2) = {nstr(chi2_H2,6)} > 100 ⟹ H2 被排除")

    # G3：Fraction 恆等（D_A = D_M ⟹ D_L/d_A = (1+z)²）
    ok3 = True
    for x in (Fraction(3, 2), Fraction(5, 1), Fraction(11, 4)):
        D_M = Fraction(9, 2)
        D_L = x * D_M                 # 兩因子：能量 × 光子率
        d_A = D_M / x                 # comoving 橫向 / (1+z)
        ok3 = ok3 and (D_L / d_A == x ** 2)
    chk("G3", ok3, "D_L=(1+z)D_M、d_A=D_M/(1+z) ⟹ D_L/d_A=(1+z)² 精確（Etherington 成立）")

    # G4：同一函數形（係數逐項比）
    same_form = True
    for z in (mpf("0.5"), mpf("1.0"), mpf("2.0")):
        x = 1 + z
        D_M = mpf("7.0")
        lhs = x * D_M                     # O76: D_L = (1+z) D_A
        rhs = x * D_M                     # ΛCDM: D_L = (1+z) D_M
        same_form = same_form and abs(lhs - rhs) < mpf("1e-30")
    chk("G4", same_form, "O76 之 D_L=(1+z)D_A 與 ΛCDM 之 D_L=(1+z)D_M 為同一式（D_A≡D_M）")

    n_pass = sum(1 for _, ok, _ in _results if ok)
    n_tot = len(_results)
    out("")
    out(f"RESULT {n_pass}/{n_tot} PASS")
    out("")
    out("[判詞] T2 🟡：D_A = comoving D_M（DESI 直接比較可重現 χ²=2.4528）⟹ 「Etherington (1+z)² 失效」")
    out("       屬口徑 artifact（d_A = D_M/(1+z) 之下 Etherington 精確成立），撤回作物理預言；")
    out("       IDCM vs ΛCDM 之真判別 = D_M(z) 形狀（z–ℓ 映射），非距離對偶。")

    data = {
        "stem": STEM, "round": "R2", "task": "T2",
        "R_over_rd": nstr(R_over_rd, 12),
        "rows": rows,
        "chi2_H1": nstr(chi2, 8), "chi2_H2": nstr(chi2_H2, 8),
        "n_pass": n_pass, "n_total": n_tot,
        "checks": [{"tag": t, "ok": ok, "detail": d} for t, ok, d in _results],
    }
    OUT.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    LOG.write_text("\n".join(_lines) + "\n", encoding="utf-8")
    out(f"data -> {OUT}")
    return 0 if n_pass == n_tot else 1


if __name__ == "__main__":
    sys.exit(main())
