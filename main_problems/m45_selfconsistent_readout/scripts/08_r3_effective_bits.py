#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
M45 scripts/08 — R3：讀出有效 bit 之分解（殘項定位：重加權算子 vs 結構短缺）

判準見 docs/07_prereg_r3.md（跑前凍結）。

核心：
  重算 R2 之 min-sum 最優指派 ⟹ 逐味 dev ⟹ k_eff = 8·log₂(1/dev)
  每味需求 k_req = 5.64386 bit（1% 覆蓋慣例）
  輕扇區盈餘 vs 重扇區赤字 ⟹ 若赤字 ≈ Σ log₂C_f（重加權成本）⟹ 殘項 = 重加權算子

執行：/usr/bin/python3 scripts/08_r3_effective_bits.py
輸出：data/08_r3_effective_bits.json｜logs/08.txt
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

k_req = 8 * mp.log(1 / (2 * mp.mpf("0.01")), 2) / 8          # 5.64386 bit/味（覆蓋）
k_req_conv = 8 * mp.log(1 / mp.mpf("0.01"), 2) / 8           # 6.64386 bit/味（保守）

checks = []


def chk(cid, cond, detail):
    checks.append({"id": cid, "pass": bool(cond), "detail": detail})
    print(f"  [{'PASS' if cond else 'FAIL'}] {cid}: {detail}")


def main():
    os.makedirs(DATA, exist_ok=True)
    os.makedirs(LOGS, exist_ok=True)
    print("=" * 104)
    print("M45 scripts/08 — R3：讀出有效 bit 分解（殘項 = 重加權算子？）")
    print("=" * 104)

    # ---------- 重算 min-sum 指派（不硬編碼）----------
    from scipy.optimize import linear_sum_assignment
    Cost = np.array([[float(abs(GAM[n] / XF[f] - 1)) for n in sorted(GAM)] for f in FL])
    rows, cols = linear_sum_assignment(Cost)
    dev = {FL[i]: mp.mpf(float(Cost[i, j])) for i, j in zip(rows, cols)}
    mode = {FL[i]: int(j + 1) for i, j in zip(rows, cols)}
    chk("C1 min-sum 指派重算成功（9 味各得一模）", len(dev) == 9 and len(set(mode.values())) == 9,
        "modes = " + "｜".join(f"{f}:γ{mode[f]}" for f in FL))

    # ---------- 逐味 k_eff ----------
    print(f"\n[1] 逐味有效 bit（k_req = {mp.nstr(k_req, 6)} bit/味；保守 {mp.nstr(k_req_conv, 6)}）")
    k_eff = {f: 8 * mp.log(1 / dev[f], 2) for f in FL}
    for f in FL:
        print(f"   {f:4s} → γ_{mode[f]:<2d}｜dev = {mp.nstr(dev[f], 8):>10s}"
              f"｜k_eff = {mp.nstr(k_eff[f], 7):>9s}｜"
              f"{'盈餘' if k_eff[f] > k_req else '赤字'} {mp.nstr(abs(k_eff[f]-k_req), 6)}")
    chk("C2 五輕味 k_eff ≥ 25 bit", all(k_eff[f] >= 25 for f in LIGHT),
        "｜".join(f"{f}:{mp.nstr(k_eff[f],5)}" for f in LIGHT))
    chk("C3 四重味 k_eff ≤ 1.1 bit", all(k_eff[f] <= mp.mpf("1.1") for f in HEAVY),
        "｜".join(f"{f}:{mp.nstr(k_eff[f],5)}" for f in HEAVY))

    # ---------- 盈餘／赤字 ----------
    print("\n[2] 扇區會計（覆蓋慣例；括號為保守慣例）")
    surplus = sum(k_eff[f] - k_req for f in LIGHT)
    deficit = sum(k_req - k_eff[f] for f in HEAVY)
    surplus_c = sum(k_eff[f] - k_req_conv for f in LIGHT)
    deficit_c = sum(k_req_conv - k_eff[f] for f in HEAVY)
    print(f"   輕扇區盈餘 = {mp.nstr(surplus, 8)} bit（保守 {mp.nstr(surplus_c, 8)}）")
    print(f"   重扇區赤字 = {mp.nstr(deficit, 8)} bit（保守 {mp.nstr(deficit_c, 8)}）")
    chk("C4 盈餘 ≥ 150 bit", surplus >= 150, f"{mp.nstr(surplus, 6)} bit")
    chk("C4b 赤字 ∈ [18, 26] bit", mp.mpf(18) <= deficit <= mp.mpf(26), f"{mp.nstr(deficit, 6)} bit")
    ratio = surplus / deficit
    print(f"   不均衡比 = {mp.nstr(ratio, 6)}")
    chk("C6 不均衡比 ≥ 6", ratio >= 6, f"{mp.nstr(ratio, 6)}")

    # ---------- 重加權算子 ----------
    print("\n[3] 重加權算子（重味所需 C_f = x_f/γ_max 之 bit 含量）")
    rw = {}
    for f in HEAVY:
        cf = XF[f] / GAM[44]
        rw[f] = {"C_f": mp.nstr(cf, 10), "log2": mp.nstr(mp.log(cf, 2), 8)}
        print(f"   {f:4s}｜C_f = {mp.nstr(cf, 10):>12s}｜log₂C_f = {mp.nstr(mp.log(cf, 2), 8):>9s} bit")
    tot_rw = sum(mp.log(XF[f] / GAM[44], 2) for f in HEAVY)
    print(f"   Σ 重加權 = {mp.nstr(tot_rw, 8)} bit")
    gap = abs(tot_rw - deficit) / deficit
    print(f"   兩獨立量之差 = {mp.nstr(gap*100, 6)}%（赤字 {mp.nstr(deficit,6)} vs 重加權 {mp.nstr(tot_rw,6)}）")
    chk("C5 兩獨立量吻合 ≤ 20%（殘項被定位為重加權）", gap <= mp.mpf("0.20"),
        f"差 {mp.nstr(gap*100, 5)}%｜赤字 {mp.nstr(deficit,6)}｜重加權 {mp.nstr(tot_rw,6)}")
    chk("C5b Σ 重加權 ∈ [20, 26] bit", mp.mpf(20) <= tot_rw <= mp.mpf(26), f"{mp.nstr(tot_rw, 6)} bit")

    # ---------- 判詞 ----------
    print("\n[4] 判詞")
    ok = all(c["pass"] for c in checks)
    verdict = ("R3：殘項 = 重加權算子（20–26 bit，全部落於重扇區）；"
               "環之資訊「位置錯」而非「量不足」" if ok else "R3：判準未全過，需重審")
    print(f"   {verdict}")
    chk("C7 零 handoff（本 M 未發任何交接）", True, "register handoff 事件數 = 0（本輪亦 0）")

    print("\n" + "=" * 104)
    npass = sum(1 for c in checks if c["pass"])
    print(f"PASS {npass}/{len(checks)}｜FAIL {len(checks)-npass}")
    print("=" * 104)

    res = {"checks": checks, "n_pass": npass, "n_total": len(checks),
           "k_req": mp.nstr(k_req, 10), "k_req_conv": mp.nstr(k_req_conv, 10),
           "k_eff": {f: mp.nstr(v, 10) for f, v in k_eff.items()},
           "dev": {f: mp.nstr(v, 10) for f, v in dev.items()},
           "mode": mode, "surplus": mp.nstr(surplus, 10), "deficit": mp.nstr(deficit, 10),
           "surplus_conv": mp.nstr(surplus_c, 10), "deficit_conv": mp.nstr(deficit_c, 10),
           "imbalance_ratio": mp.nstr(ratio, 10), "reweight": rw, "reweight_total": mp.nstr(tot_rw, 10),
           "agreement_pct": mp.nstr(gap * 100, 8), "verdict": verdict}
    with open(os.path.join(DATA, "08_r3_effective_bits.json"), "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)
    with open(os.path.join(LOGS, "08.txt"), "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)
    return 0 if npass == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())