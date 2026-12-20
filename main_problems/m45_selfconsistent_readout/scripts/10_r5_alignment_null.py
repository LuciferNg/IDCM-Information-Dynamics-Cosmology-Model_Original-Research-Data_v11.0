#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
M45 scripts/10 — R5：對「輕扇區對齊」作 look-elsewhere 核（自我否證輪）

判準見 docs/11_prereg_r5.md（跑前凍結）。

問題：R4 §5 講「輕扇區 C_f ≡ 1 至 10% ⟹ 環讀出在輕扇區係結構性」。
      但 44 個模擠在 2.9 個十倍頻之內 ⟹ 任何 x < 4 都必然貼近某模 ⟹ 要先核 null。

三件事：
  N-a 逐味 null 機率（三種先驗：全窗 log-uniform／條件 x<4 log-uniform／x 均勻）
  N-b 聯合機率 × look-elsewhere（533 族 × 9 味）⟹ 有效顯著性
  N-c 決定性統計量：輕扇區平均 k_eff vs null 期望 k_eff

執行：/usr/bin/python3 scripts/10_r5_alignment_null.py
輸出：data/10_r5_alignment_null.json｜logs/10.txt
"""
import json
import os

import mpmath as mp

mp.mp.dps = 40
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")
LOGS = os.path.join(ROOT, "logs")

M0 = mp.mpf("0.0279009145112")
MASS = {"e": "0.00051099895", "u": "0.00216", "d": "0.00467", "s": "0.0934",
        "mu": "0.1056583755", "c": "1.27", "tau": "1.77686", "b": "4.18", "t": "172.69"}
XF = {k: mp.mpf(v) / M0 for k, v in MASS.items()}
GAM = {n: 4 * mp.sin(mp.pi * n / 88) ** 2 for n in range(1, 45)}
LIGHT = ["e", "u", "d", "s", "mu"]
DEV = {"e": "0.11151336", "u": "0.046465815", "d": "0.079807269", "s": "0.011303472",
       "mu": "0.008333022", "c": "0.9121231", "tau": "0.93727053", "b": "0.97343644",
       "t": "0.99936112"}
XE, XT = XF["e"], XF["t"]
LN_WIN = mp.log(XT / XE)
LN_SPEC = mp.log(mp.mpf(4) / GAM[1])
SUM_G = sum(GAM.values())
N_MODE = 44

checks = []


def chk(cid, cond, detail):
    checks.append({"id": cid, "pass": bool(cond), "detail": detail})
    print(f"  [{'PASS' if cond else 'FAIL'}] {cid}: {detail}")


def P_log(eps, L):
    """log-uniform 抽樣下，|x/γ−1| ≤ eps 對某模之機率（模均勻分佈，無重疊近似）"""
    return min(mp.mpf(1), N_MODE * mp.log((1 + eps) / (1 - eps)) / L)


def P_lin(eps):
    """x 均勻（線性）抽樣下之前者"""
    return min(mp.mpf(1), 2 * eps * SUM_G / (XT - XE))


def main():
    os.makedirs(DATA, exist_ok=True)
    os.makedirs(LOGS, exist_ok=True)
    print("=" * 102)
    print("M45 scripts/10 — R5：輕扇區對齊之 look-elsewhere 核（自我否證）")
    print("=" * 102)
    print(f"\n譜之對數長度 ln(γ_max/γ_1) = {mp.nstr(LN_SPEC, 8)}｜窗之對數長度 = {mp.nstr(LN_WIN, 8)}")
    print(f"44 模之對數密度 = {mp.nstr(N_MODE/LN_SPEC, 6)} 個/ln（= {mp.nstr(N_MODE/LN_SPEC*mp.log(10), 6)} 個/十倍頻）")

    print("\n[Na] 逐味 null 機率（三先驗）")
    rows = {}
    for f in LIGHT + ["c", "tau", "b", "t"]:
        eps = mp.mpf(DEV[f])
        pf, pc, pl = P_log(eps, LN_WIN), P_log(eps, LN_SPEC), P_lin(eps)
        rows[f] = {"eps": mp.nstr(eps, 8), "P_fullwin": mp.nstr(pf, 6),
                   "P_cond": mp.nstr(pc, 6), "P_uniform_x": mp.nstr(pl, 6)}
        print(f"   {f:4s} ε={mp.nstr(eps,8):>9s}｜P(全窗 log)={mp.nstr(pf,5):>7s}"
              f"｜P(條件 x<4)={mp.nstr(pc,5):>7s}｜P(x 均勻)={mp.nstr(pl,5):>8s}")
    chk("C1 e（ε=11.15%）在條件先驗下機率 = 1（必然）", mp.mpf(rows["e"]["P_cond"]) == 1,
        f"P = {rows['e']['P_cond']}")

    print("\n[Nb] 輕扇區五味之聯合機率（三先驗）")
    joints = {}
    for key in ("P_fullwin", "P_cond", "P_uniform_x"):
        j = mp.mpf(1)
        for f in LIGHT:
            j *= mp.mpf(rows[f][key])
        joints[key] = j
        print(f"   {key:12s} 聯合 = {mp.nstr(j, 6)}")
    span = mp.log10(joints["P_cond"] / joints["P_uniform_x"])
    print(f"   三先驗之結果相差 {mp.nstr(span, 4)} 個數量級 ⟹ 推論由先驗主導")
    chk("C2 三先驗結果相差 ≥ 6 個數量級（先驗主導 ⟹ 不可作證據）", span >= 6,
        f"{mp.nstr(span, 4)} 級")

    print("\n[Nb2] look-elsewhere 校正")
    n_search = 533
    eff = joints["P_cond"] * n_search
    print(f"   條件先驗聯合 {mp.nstr(joints['P_cond'], 4)} × 533 族 = {mp.nstr(eff, 6)}")
    chk("C3 校後有效 P ≥ 1（無證據）", eff >= 1, f"有效 P = {mp.nstr(eff, 6)}")

    print("\n[Nc] 決定性統計量：輕扇區平均 k_eff vs null 期望")
    k_eff = {f: 8 * mp.log(1 / mp.mpf(DEV[f]), 2) for f in LIGHT}
    obs_mean = sum(k_eff.values()) / 5
    D_log = N_MODE / LN_SPEC                       # 模之對數密度
    a = 1 / (2 * D_log)                            # 最近模距離之上界（均勻 ⇒ 均值 a/2, 中位 a/2）
    k_null_mean = 8 * (mp.log(1 / a, 2) + 1 / mp.log(2))   # E[log2(1/d)], d~U[0,a]
    k_null_med = 8 * mp.log(2 / a, 2)                      # 中位 d = a/2
    print(f"   觀測 k_eff：" + "｜".join(f"{f}:{mp.nstr(k_eff[f],5)}" for f in LIGHT))
    print(f"   觀測平均 = {mp.nstr(obs_mean, 6)} bit")
    print(f"   null 期望（均勻最近模距離）：mean = {mp.nstr(k_null_mean, 6)}｜median = {mp.nstr(k_null_med, 6)}")
    dev_r = abs(obs_mean - k_null_mean) / k_null_mean
    print(f"   相對差 = {mp.nstr(dev_r*100, 5)}%（觀測 vs null mean）")
    chk("C4 觀測平均 k_eff 與 null 期望差 ≤ 10%（零超額）", dev_r <= mp.mpf("0.10"),
        f"{mp.nstr(obs_mean,6)} vs {mp.nstr(k_null_mean,6)}（差 {mp.nstr(dev_r*100,4)}%）")

    print("\n[Nd] 「9 味中有 5 味喺 x<4」之顯著性")
    p_below = mp.log(mp.mpf(4) / XE) / LN_WIN
    p_exact5 = mp.binomial(9, 5) * p_below ** 5 * (1 - p_below) ** 4
    print(f"   P(單味 x<4) = {mp.nstr(p_below, 6)}｜P(恰 5/9) = {mp.nstr(p_exact5, 6)}")
    chk("C5 P(恰 5/9 在 x<4) ≥ 0.1（不顯著）", p_exact5 >= mp.mpf("0.1"),
        f"{mp.nstr(p_exact5, 6)}")

    print("\n[Ne] 保留項之 null-獨立性（重算恆等式，不涉擬合）")
    xmin = XT / 4
    C_or = mp.log(mp.factorial(44) / mp.factorial(35), 2)
    rw = sum(mp.log(XF[f] / 4, 2) for f in ("c", "tau", "b", "t"))
    print(f"   X_min = x_t/4 = {mp.nstr(xmin, 10)}｜𝒞_or = {mp.nstr(C_or, 10)}"
          f"｜Σ log₂C_f = {mp.nstr(rw, 10)}")
    chk("C6 保留項全為恆等式／界（不依賴擬合或先驗）",
        abs(C_or - mp.mpf("47.870202")) < mp.mpf("1e-5") and abs(rw - mp.mpf("23.323877")) < mp.mpf("1e-5"),
        "值域界、容量、重加權分解皆由 γ 譜與質量值直接算出，無先驗")

    print("\n" + "=" * 102)
    npass = sum(1 for c in checks if c["pass"])
    print(f"PASS {npass}/{len(checks)}｜FAIL {len(checks)-npass}")
    print("=" * 102)
    res = {"checks": checks, "n_pass": npass, "n_total": len(checks),
           "ln_window": mp.nstr(LN_WIN, 10), "ln_spectrum": mp.nstr(LN_SPEC, 10),
           "modes_per_decade": mp.nstr(N_MODE / LN_SPEC * mp.log(10), 10),
           "per_flavour": rows,
           "joints": {k: mp.nstr(v, 8) for k, v in joints.items()},
           "joint_span_decades": mp.nstr(span, 6), "n_search": n_search,
           "effective_P": mp.nstr(eff, 8),
           "k_eff_light": {f: mp.nstr(v, 8) for f, v in k_eff.items()},
           "obs_mean": mp.nstr(obs_mean, 8), "null_mean": mp.nstr(k_null_mean, 8),
           "null_median": mp.nstr(k_null_med, 8), "obs_vs_null_pct": mp.nstr(dev_r * 100, 6),
           "p_below_4": mp.nstr(p_below, 8), "p_exact5": mp.nstr(p_exact5, 8),
           "survivors": {"X_min": mp.nstr(xmin, 10), "C_or": mp.nstr(C_or, 10),
                         "reweight": mp.nstr(rw, 10)}}
    with open(os.path.join(DATA, "10_r5_alignment_null.json"), "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)
    with open(os.path.join(LOGS, "10.txt"), "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)
    return 0 if npass == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())