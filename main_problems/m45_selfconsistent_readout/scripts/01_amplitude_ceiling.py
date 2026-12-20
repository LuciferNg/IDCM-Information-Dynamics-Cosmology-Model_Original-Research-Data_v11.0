#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
M45 scripts/01 — 振幅天花板（T1）＋ 精確譜和

判準見 docs/01_prereg.md §2（跑前凍結）。

命題 T1：
    F(x) = x − A·h(x)，|h| ≤ 1 於 W 上，A ≤ A_max(線性) = Σ_{n=1}^{87} csc²(πn/88) = 2581
    ⟹ 任何根 r = A·h(r) ≤ A ≤ 2581 < x_t = 6189.40285741
    ⟹ t 無根 ⟹ dev_t ≥ 1 − 2581/x_t = 58.2997%

本腳本只做：精確譜和（dps 60）＋ 天花板算術 ＋ 各 A 之缺口。無枚舉。

執行：/usr/bin/python3 scripts/01_amplitude_ceiling.py
輸出：data/01_amplitude_ceiling.json｜logs/01.txt
"""
import json
import os

import mpmath as mp

mp.mp.dps = 60
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")
LOGS = os.path.join(ROOT, "logs")

N = 88
M0 = mp.mpf("0.0279009145112")
MASS = {"u": "0.00216", "d": "0.00467", "s": "0.0934", "c": "1.27", "b": "4.18",
        "t": "172.69", "e": "0.00051099895", "mu": "0.1056583755", "tau": "1.77686"}
x = {k: mp.mpf(v) / M0 for k, v in MASS.items()}
xe, xt = x["e"], x["t"]

checks = []
rows = []


def chk(cid, cond, detail):
    checks.append({"id": cid, "pass": bool(cond), "detail": detail})
    print(f"  [{'PASS' if cond else 'FAIL'}] {cid}: {detail}")


def close(a, b, tol=mp.mpf("1e-50")):
    return abs(a - b) <= tol * max(abs(b), 1)


def main():
    os.makedirs(DATA, exist_ok=True)
    os.makedirs(LOGS, exist_ok=True)
    print("=" * 96)
    print("M45 scripts/01 — 振幅天花板 T1 ＋ 精確譜和")
    print("=" * 96)

    g = [4 * mp.sin(mp.pi * n / N) ** 2 for n in range(1, N)]      # n=1..87
    csc2 = [1 / mp.sin(mp.pi * n / N) ** 2 for n in range(1, N)]
    invg = [1 / v for v in g]

    print("\n[1] 精確譜和（dps 60，閉式對核）")
    s = {
        "g_max": g[43],   # γ_44 = 4sin²(π·44/88) = 4（g 表 index n−1）
        "sum_g_43": sum(g[:43]),
        "sum_g_44": sum(g[:44]),
        "sum_g_87": sum(g),
        "sum_csc2_43": sum(csc2[:43]),
        "sum_csc2_44": sum(csc2[:44]),
        "sum_csc2_87": sum(csc2),
        "sum_invg_43": sum(invg[:43]),
        "sum_invg_44": sum(invg[:44]),
        "sum_invg_87": sum(invg),
        "inv_g1": invg[0],
        "csc2_1": csc2[0],
        "inv_g1_sq": invg[0] ** 2,
    }
    chk("S1 γ_max = γ_44 = 4（精確）", close(s["g_max"], 4), f"γ_44 = {mp.nstr(s['g_max'], 20)}")
    chk("S2 Σ_{n=1}^{43} γ_n = 86", close(s["sum_g_43"], 86), f"{mp.nstr(s['sum_g_43'], 20)}")
    chk("S3 Σ_{n=1}^{44} γ_n = 90（半環約定，M40 用）", close(s["sum_g_44"], 90),
        f"{mp.nstr(s['sum_g_44'], 20)}")
    chk("S4 Σ_{n=1}^{87} γ_n = 176（全環）", close(s["sum_g_87"], 176), f"{mp.nstr(s['sum_g_87'], 20)}")
    chk("S5 Σ_{n=1}^{43} csc² = 1290", close(s["sum_csc2_43"], 1290), f"{mp.nstr(s['sum_csc2_43'], 20)}")
    chk("S6 Σ_{n=1}^{44} csc² = 1291", close(s["sum_csc2_44"], 1291), f"{mp.nstr(s['sum_csc2_44'], 20)}")
    chk("S7 Σ_{n=1}^{87} csc² = (N²−1)/3 = 2581", close(s["sum_csc2_87"], mp.mpf(N * N - 1) / 3),
        f"{mp.nstr(s['sum_csc2_87'], 20)} vs {(N*N-1)/3}")
    chk("S8 Σ_{n=1}^{43} 1/γ_n = 322.5", close(s["sum_invg_43"], mp.mpf("322.5")),
        f"{mp.nstr(s['sum_invg_43'], 20)}")
    chk("S9 Σ_{n=1}^{44} 1/γ_n = 322.75", close(s["sum_invg_44"], mp.mpf("322.75")),
        f"{mp.nstr(s['sum_invg_44'], 20)}")
    chk("S10 Σ_{n=1}^{87} 1/γ_n = 645.25", close(s["sum_invg_87"], mp.mpf("645.25")),
        f"{mp.nstr(s['sum_invg_87'], 20)}")
    print(f"   （報告）1/γ_1 = {mp.nstr(s['inv_g1'], 16)}｜(1/γ_1)² = {mp.nstr(s['inv_g1_sq'], 16)}")

    print("\n[2] 振幅階梯 vs x_t = 6189.40285741")
    ladder = [
        ("A1 = B", mp.mpf(4)),
        ("A2 = Σγ(1..44)", s["sum_g_44"]),
        ("A3 = Σγ(full)", s["sum_g_87"]),
        ("A4 = 1/γ_1", s["inv_g1"]),
        ("A5 = Σ1/γ(1..44)", s["sum_invg_44"]),
        ("A6 = Σ1/γ(full)", s["sum_invg_87"]),
        ("A7 = csc²(π/88)", s["csc2_1"]),
        ("A8 = Σcsc²(1..43)", s["sum_csc2_43"]),
        ("A9 = Σcsc²(full)", s["sum_csc2_87"]),
        ("A10 = (1/γ_1)²", s["inv_g1_sq"]),
    ]
    for name, A in ladder:
        ratio = A / xt
        rows.append({"name": name, "A": mp.nstr(A, 20), "A_over_xt": mp.nstr(ratio, 12),
                     "reaches_xt": bool(A >= xt), "shortfall_factor": mp.nstr(xt / A, 12)})
        print(f"   {name:22s} A = {mp.nstr(A, 16):>20s}   A/x_t = {mp.nstr(ratio, 10):>10s}"
              f"   {'≥ x_t ⟹ 可達' if A >= xt else '× 缺口 ' + mp.nstr(xt / A, 8)}")

    print("\n[3] T1：線性和天花板")
    Amax = s["sum_csc2_87"]
    chk("T1a 全環 csc² 和為線性和之極大（項數單調；A10 屬嵌套不計）",
        all(v <= Amax for name, v in ladder if not name.startswith("A10")),
        "所有階梯值 ≤ 2581（A10 屬嵌套，另計）")
    chk("T1b A_max = 2581 < x_t", Amax < xt, f"2581 < {mp.nstr(xt, 12)}")
    dev_t = 1 - Amax / xt
    chk("T1c dev_t ≥ 1 − 2581/x_t = 0.58299693", close(dev_t, mp.mpf("0.58299693"), mp.mpf("1e-8")),
        f"dev_t(下界) = {mp.nstr(dev_t, 12)}")
    chk("T1d 缺口倍數 x_t/A_max = 2.398075", close(xt / Amax, mp.mpf("2.3981"), mp.mpf("1e-4")),
        f"x_t/A_max = {mp.nstr(xt / Amax, 12)}")

    print("\n[4] 逃逸成本（誰能越過 2581）")
    print(f"   嵌套 (1/γ_1)² = 38510.6 > x_t ⟹ 深度 2 可越 ⟹ T1 只管線性和（T1 範圍已明示）")
    print(f"   需係數 ≥ ceil(x_t/A_max) = {int(mp.ceil(xt / Amax))}")
    chk("T1e 係數逃逸需 ≥ 3（3×2581 = 7743 > x_t）", 3 * Amax > xt,
        f"3×2581 = {mp.nstr(3*Amax, 10)} > {mp.nstr(xt, 10)}")

    print("\n" + "=" * 96)
    npass = sum(1 for c in checks if c["pass"])
    print(f"PASS {npass}/{len(checks)}｜FAIL {len(checks)-npass}")
    print("=" * 96)

    out = {"checks": checks, "n_pass": npass, "n_total": len(checks),
           "constants": {"M0": "0.0279009145112", "xt": mp.nstr(xt, 20), "xe": mp.nstr(xe, 20),
                         "A_max_linear": "2581", "dev_t_lower": mp.nstr(dev_t, 20),
                         "xt_over_Amax": mp.nstr(xt / Amax, 20)},
           "sums": {k: mp.nstr(v, 30) for k, v in s.items()}, "ladder": rows}
    with open(os.path.join(DATA, "01_amplitude_ceiling.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    with open(os.path.join(LOGS, "01.txt"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    return 0 if npass == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())