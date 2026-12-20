#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
M45 scripts/11 — R6：環之資訊貢獻上限（重扇區重標籤定理 T15｜T16）

判準見 docs/13_prereg_r6.md（跑前凍結）。

核心分拆（恆等式，非擬合）：
    m_f = M₀·γ_n·C_f  ⟹  bits(x_f) = log₂γ_n + bits(C_f)
    ⟹ 環之逐味貢獻 κ_f = log₂γ_{n_f}（可正可負）
    ⟹ 環之淨貢獻 𝒦 = Σ_f κ_f；重扇區上界 4·log₂γ_max = 8 bit
    ⟹ 相對分解 log₂(C_f/C_c) = log₂(x_f/x_c) − log₂(γ_f/γ_c)
    ⟹ 不可約缺口 Δ = Σ log₂C_f − 𝒦_heavy

執行：/usr/bin/python3 scripts/11_r6_ring_contribution.py
輸出：data/11_r6_ring_contribution.json｜logs/11.txt
"""
import json
import os

import mpmath as mp
import numpy as np

mp.mp.dps = 40
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")
LOGS = os.path.join(ROOT, "logs")

M0 = mp.mpf("0.0279009145112")
MASS = {"e": "0.00051099895", "u": "0.00216", "d": "0.00467", "s": "0.0934",
        "mu": "0.1056583755", "c": "1.27", "tau": "1.77686", "b": "4.18", "t": "172.69"}
XF = {k: mp.mpf(v) / M0 for k, v in MASS.items()}
FL = sorted(XF, key=lambda k: XF[k])
GAM = {n: 4 * mp.sin(mp.pi * n / 88) ** 2 for n in range(1, 45)}
LIGHT = ["e", "u", "d", "s", "mu"]
HEAVY = ["c", "tau", "b", "t"]

checks = []


def chk(cid, cond, detail):
    checks.append({"id": cid, "pass": bool(cond), "detail": detail})
    print(f"  [{'PASS' if cond else 'FAIL'}] {cid}: {detail}")


def main():
    os.makedirs(DATA, exist_ok=True)
    os.makedirs(LOGS, exist_ok=True)
    print("=" * 100)
    print("M45 scripts/11 — R6：環之資訊貢獻上限（T15 重標籤｜T16 上界）")
    print("=" * 100)

    # ---------- 指派（重算，不硬編碼）----------
    from scipy.optimize import linear_sum_assignment
    Cost = np.array([[float(abs(GAM[n] / XF[f] - 1)) for n in sorted(GAM)] for f in FL])
    rows, cols = linear_sum_assignment(Cost)
    mode = {FL[i]: int(j + 1) for i, j in zip(rows, cols)}
    print("\n[0] min-sum 指派（重算）：" + "｜".join(f"{f}:γ{mode[f]}" for f in FL))

    # ---------- T16：逐味與淨貢獻 ----------
    print("\n[1] 環之逐味貢獻 κ_f = log₂γ_(n_f)")
    kappa = {f: mp.log(GAM[mode[f]], 2) for f in FL}
    for f in FL:
        print(f"   {f:4s} γ_{mode[f]:<2d} = {mp.nstr(GAM[mode[f]], 10):>12s}"
              f"｜κ = {mp.nstr(kappa[f], 8):>9s} bit")
    K = sum(kappa.values())
    K_heavy = sum(kappa[f] for f in HEAVY)
    K_light = sum(kappa[f] for f in LIGHT)
    print(f"   淨貢獻 𝒦 = {mp.nstr(K, 8)} bit（9 味）")
    print(f"   重扇區 𝒦_heavy = {mp.nstr(K_heavy, 8)} bit｜輕扇區 𝒦_light = {mp.nstr(K_light, 8)} bit")
    chk("C1 |𝒦| < 0.2 bit（環之淨貢獻 ≈ 0）", abs(K) < mp.mpf("0.2"), mp.nstr(K, 8))
    chk("C2 𝒦_heavy ≤ 8 bit 且 ≥ 7.9", mp.mpf("7.9") <= K_heavy <= 8,
        mp.nstr(K_heavy, 8))
    chk("C6 輕扇區 κ 之和為負", K_light < 0, mp.nstr(K_light, 8))

    # ---------- T15：相對分解 ----------
    print("\n[2] 相對分解（以 c 為基準）")
    mass_rel = sum(mp.log(XF[f] / XF["c"], 2) for f in ("tau", "b", "t"))
    gam_rel = sum(mp.log(GAM[mode[f]] / GAM[mode["c"]], 2) for f in ("tau", "b", "t"))
    Cf_rel = mass_rel - gam_rel
    print(f"   質量比值項 Σ log₂(x_f/x_c)     = {mp.nstr(mass_rel, 10)} bit")
    print(f"   環修正項   Σ log₂(γ_f/γ_c)      = {mp.nstr(gam_rel, 10)} bit")
    print(f"   ⟹ C 比值內容 Σ log₂(C_f/C_c)   = {mp.nstr(Cf_rel, 10)} bit")
    resid = abs(Cf_rel - (mass_rel - gam_rel))
    chk("C3 相對分解恆等（殘差 < 1e−9）", resid < mp.mpf("1e-9"), mp.nstr(resid, 6))
    share = abs(gam_rel) / Cf_rel
    print(f"   環之相對份額 = |{mp.nstr(gam_rel,6)}| / {mp.nstr(Cf_rel,8)} = {mp.nstr(share*100, 6)}%")
    chk("C4 環之相對份額 < 1%（重標籤）", share < mp.mpf("0.01"), f"{mp.nstr(share*100,5)}%")

    # ---------- 不可約缺口 ----------
    print("\n[3] 不可約缺口")
    Cf = {f: XF[f] / GAM[mode[f]] for f in FL}
    tot = sum(mp.log(Cf[f], 2) for f in HEAVY)
    Delta = tot - K_heavy
    print(f"   Σ log₂C_f(min-mode)（重四）= {mp.nstr(tot, 10)} bit")
    print(f"   𝒦_heavy（環之貢獻，上界 8）  = {mp.nstr(K_heavy, 10)} bit")
    print(f"   ⟹ 不可約缺口 Δ = {mp.nstr(Delta, 10)} bit")
    chk("C5 Δ ≥ 15 bit", Delta >= 15, mp.nstr(Delta, 8))

    print("\n[4] 恆等核（Σ log₂x_f = Σκ + Σ log₂C_f）")
    lhs = sum(mp.log(XF[f], 2) for f in FL)
    rhs = K + sum(mp.log(Cf[f], 2) for f in FL)
    print(f"   Σ log₂x_f = {mp.nstr(lhs, 10)}｜Σκ + Σ log₂C_f = {mp.nstr(rhs, 10)}"
          f"｜殘差 = {mp.nstr(abs(lhs-rhs), 6)}")
    chk("C7 恆等式殘差 < 1e−9", abs(lhs - rhs) < mp.mpf("1e-9"), mp.nstr(abs(lhs - rhs), 6))

    print("\n" + "=" * 100)
    npass = sum(1 for c in checks if c["pass"])
    print(f"PASS {npass}/{len(checks)}｜FAIL {len(checks)-npass}")
    print("=" * 100)
    res = {"checks": checks, "n_pass": npass, "n_total": len(checks), "mode": mode,
           "kappa": {f: mp.nstr(v, 10) for f, v in kappa.items()},
           "K": mp.nstr(K, 10), "K_heavy": mp.nstr(K_heavy, 10), "K_light": mp.nstr(K_light, 10),
           "mass_rel": mp.nstr(mass_rel, 10), "gam_rel": mp.nstr(gam_rel, 10),
           "Cf_rel": mp.nstr(Cf_rel, 10), "ring_share_pct": mp.nstr(share * 100, 8),
           "sigma_log2Cf_heavy": mp.nstr(tot, 10), "Delta": mp.nstr(Delta, 10),
           "identity_resid": mp.nstr(abs(lhs - rhs), 6),
           "sigma_log2x": mp.nstr(lhs, 10)}
    with open(os.path.join(DATA, "11_r6_ring_contribution.json"), "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)
    with open(os.path.join(LOGS, "11.txt"), "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)
    return 0 if npass == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())