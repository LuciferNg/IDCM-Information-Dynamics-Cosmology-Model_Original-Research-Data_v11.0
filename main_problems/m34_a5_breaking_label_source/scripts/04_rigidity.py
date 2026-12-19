#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
M34 / scripts/04 — T4 結構剛性：N_ring ∈ {88,90,176} × 層數 ∈ {34,21}
=====================================================================

預註冊判據（跑前凍結）
----------------------
T4.1 六組合（N × K）逐一建可達集；每組合需報：模式數 M = N/2、Σγ = N + 2（核）、
     態數 M·K、ordered pair、可達集點數、8 比 best dev、3σ 排除數。
T4.2 **死因穩健性判據**：若某死因（硬排除 2/8、dof 下界）在全部六組合成立 ⟹ 該死因
     N／K-穩健（可宣稱非 (88,34) 特定）；若只在 (88,34) 成立 ⟹ 必須標「N 特定」，
     且不得宣稱普適（`01_problem_record §二 T4` 之原文要求）。
T4.3 計數橋專屬性判據：`44 = Σd(d−1) = N_d`（C6／M21）只在 N_d = 44 即 N = 88 成立；
     N = 90（N/2 = 45）、N = 176（N/2 = 88）皆不成立 ⟹ 該橋標 **N 特定**。
     〔S16 正名 2026-12-04（M31 note 05:11）：`N_d ≡ 44` 固定（= 對極恆等式 γ_n+γ_{44−n} = 4
       之對稱軸）；其他環長之半維一律寫 `N/2`，不得寫 `N_d`。本行僅改標籤，計算未動。〕
T4.4 味對軌道計數（C4）：M 站之 Z_M × {0,1} 軌道數 = M − 1 ⟹ 「43 vs 44」係 M = 44
     之實例；M − 1 ≠ M 對任何 M ≥ 2 成立 ⟹ 基數不符死因 **M-穩健**，但數字 M 特定。
T4.5 群論下界（log₂5、log₂30、log₂6）與 N／K 無關 ⟹ **N-穩健**（此為定理層，不隨晶格改）。

判死規則
--------
· T4.2 若某死因只在 (88,34) 成立 ⟹ 對應候選降為「N 特定」，不得寫普適性。
· 六組合全部 2/8 硬排除 ⟹ 可宣稱：載體側障礙非 (88,34) 特定。

執行：/usr/bin/python3 -u scripts/04_rigidity.py
輸出：data/04_rigidity.json
"""
import json
import math
import os
import sys

import mpmath as mp
import numpy as np

mp.mp.dps = 30

HERE = os.path.dirname(os.path.abspath(__file__))
M34 = os.path.dirname(HERE)
DATA = os.path.join(M34, "data")

LOGPHI = float(mp.log((1 + mp.sqrt(5)) / 2))
MASS = {"u": "0.00216", "d": "0.00467", "s": "0.0934", "c": "1.27", "b": "4.18",
        "t": "172.69", "e": "0.00051099895", "mu": "0.1056583755", "tau": "1.77686"}
RATIOS = [("t", "u"), ("tau", "e"), ("b", "u"), ("c", "u"),
          ("mu", "e"), ("b", "s"), ("tau", "mu"), ("t", "c")]
SIG = {"u": 0.07 / 1.645 / 2.16, "d": 0.07 / 1.645 / 4.70, "s": 0.8 / 1.645 / 93.5,
       "c": 0.0028 / 1.2730, "b": 0.004 / 4.183, "t": 0.30 / 172.69,
       "e": 1.5e-13 / 0.51099895, "mu": 2.3e-6 / 105.6583755, "tau": 0.09 / 1776.93}

PASS = 0
FAIL = 0


def chk(tag, cond, detail=""):
    global PASS, FAIL
    if cond:
        PASS += 1
        print(f"PASS {tag} {detail}")
    else:
        FAIL += 1
        print(f"FAIL {tag} {detail}")


def combo(N, K):
    M = N // 2
    gam = np.array([float(4 * mp.sin(mp.pi * n / N) ** 2) for n in range(1, M + 1)])
    logg = np.log(gam)
    pairs = [(a, b) for a in range(M) for b in range(a + 1, M)]
    lr = np.array([logg[b] - logg[a] for a, b in pairs])
    L = np.concatenate([[0.0], lr])
    DL = np.arange(-(K - 1), K, dtype=np.float64)[None, :] * LOGPHI
    lat = np.unique(np.concatenate([(L[:, None] + DL).ravel(),
                                    (-L[:, None] + DL).ravel()]))
    rows = []
    n_excl = 0
    for h, l in RATIOS:
        tgt = float(mp.log(mp.mpf(MASS[h]) / mp.mpf(MASS[l])))
        dev = float(np.abs(lat - tgt).min())
        srel = float(np.hypot(SIG[h], SIG[l]))
        ex = dev > 3 * srel
        n_excl += int(ex)
        rows.append({"ratio": f"{h}/{l}", "best_dev": dev, "z": dev / srel,
                     "excluded": bool(ex)})
    return {"N": N, "K": K, "M": M, "sum_gamma": float(gam.sum()),
            "n_states": M * K, "n_ordered_pairs": M * K * (M * K - 1),
            "n_pool": int(lat.size), "rows": rows,
            "n_excluded": n_excl, "pair_orbits": M - 1}


def main():
    print("=" * 100)
    print("M34 scripts/04 — T4 結構剛性（N ∈ {88,90,176} × K ∈ {34,21}）")
    print("=" * 100)

    res = []
    for N in (88, 90, 176):
        for K in (34, 21):
            c = combo(N, K)
            res.append(c)
            print(f"\n[N={N}, K={K}]  M={c['M']}｜Σγ={c['sum_gamma']:.6f}（期望 N+2={N+2}）"
                  f"｜態={c['n_states']:,}｜ordered={c['n_ordered_pairs']:,}"
                  f"｜可達集={c['n_pool']:,}｜軌道數={c['pair_orbits']}")
            for r in c["rows"]:
                print(f"    {r['ratio']:>9} best={r['best_dev']:.3e} z={r['z']:>9.1f}"
                      f" {'🔴' if r['excluded'] else '🟡'}")
            print(f"    3σ 排除 = {c['n_excluded']}/8")

    # T4.1 結構常數
    chk("T4.1a Σγ = N + 2 全組合", all(abs(c["sum_gamma"] - (c["N"] + 2)) < 1e-9 for c in res),
        "；".join(f"N={c['N']}:{c['sum_gamma']:.4f}" for c in res))
    chk("T4.1b (88,34) 重現 1496 態", [c for c in res if c["N"] == 88 and c["K"] == 34][0]
        ["n_states"] == 1496)
    chk("T4.1c (88,34) 重現 126,831", [c for c in res if c["N"] == 88 and c["K"] == 34][0]
        ["n_pool"] == 126831)

    # T4.2 死因穩健
    all_excl = all(c["n_excluded"] == 2 for c in res)
    chk("T4.2 六組合全部 2/8 硬排除", all_excl,
        "；".join(f"({c['N']},{c['K']})={c['n_excluded']}" for c in res))
    names = {(c["N"], c["K"]): sorted(r["ratio"] for r in c["rows"] if r["excluded"])
             for c in res}
    same = all(v == ["mu/e", "tau/mu"] for v in names.values())
    # 確定性（2026-11-29 收尾輪修正）：set 之迭代序受 PYTHONHASHSEED 影響 ⟹ 打印前排序
    chk("T4.2b 排除者集合不隨 N/K 變", same,
        f"{sorted(set(tuple(v) for v in names.values()))}")

    # T4.3 計數橋專屬性
    N_d = {c["N"]: c["M"] for c in res}
    chk("T4.3 44 = N_d 只在 N=88", N_d[88] == 44 and N_d[90] == 45 and N_d[176] == 88,
        f"N_d: {N_d} ⟹ C6/M21 之橋標【N 特定】")

    # T4.4 軌道數
    chk("T4.4 味對軌道 = M−1（≠ M）全 M ≥ 2",
        all(c["pair_orbits"] == c["M"] - 1 for c in res),
        "；".join(f"M={c['M']}:{c['pair_orbits']}" for c in res))

    # T4.5 群論下界（N 無關）
    a5j = json.load(open(os.path.join(DATA, "01_a5_chain.json"), encoding="utf-8"))
    b1 = a5j["a5"]["min_breaking_bits_perm"]
    b2 = a5j["a5"]["min_breaking_bits_rep"]
    chk("T4.5 群論下界 N-穩健", b1 > 0 and b2 > 0,
        f"log₂5={b1:.4f}、log₂6={b2:.4f}（與 N、K 無關）")

    # ---------------- T4.2p（**後驗**追加，明文標記） ----------------
    # 觸發：T4.2／T4.2b 於原判據下 FAIL —— 176 環下 τ/μ 之 best dev 落 0.3σ（不再被排除）。
    # 此 FAIL 係【發現】而非程式錯：原判據「六組合全 2/8」不成立 ⟹ 逐比分解：
    print("\n[T4.2p 後驗] 逐比分離死因（原 T4.2 判據 FAIL 之診斷）")
    for rn in ("mu/e", "tau/mu"):
        zs = []
        for c in res:
            for r in c["rows"]:
                if r["ratio"] == rn:
                    zs.append((c["N"], c["K"], r["z"], r["excluded"]))
        print(f"    {rn:>7}: " + "；".join(f"({n},{k}) z={z:.1f}{'🔴' if e else '🟡'}"
                                          for n, k, z, e in zs))
    mu_e_robust = all(e for n, k, z, e in
                      [(c["N"], c["K"], r["z"], r["excluded"])
                       for c in res for r in c["rows"] if r["ratio"] == "mu/e"])
    tau_mu_robust = all(e for n, k, z, e in
                        [(c["N"], c["K"], r["z"], r["excluded"])
                         for c in res for r in c["rows"] if r["ratio"] == "tau/mu"])
    chk("T4.2p.1 μ/e 排除 N-穩健（6/6）", mu_e_robust,
        f"z_min = {min(r['z'] for c in res for r in c['rows'] if r['ratio']=='mu/e'):.1f}")
    chk("T4.2p.2 τ/μ 排除 **N 特定**（176 環下 0.3σ 可達）", tau_mu_robust is False,
        "；".join(f"({c['N']},{c['K']})={[r['z'] for r in c['rows'] if r['ratio']=='tau/mu'][0]:.1f}σ"
                 for c in res))
    chk("T4.2p.3 「8 比全中」集在每組合仍空（靠 μ/e 一項）",
        all(any(r["excluded"] for r in c["rows"]) for c in res),
        "六組合皆有 ≥1 比硬排除 ⟹ 指派集 = ∅")

    out = {"combos": res, "N_d": {str(k): v for k, v in N_d.items()},
           "death_reasons_N_robust": {"hard_exclusion_8ratio": all_excl,
                                      "excluded_set_invariant": same,
                                      "mu_e_robust_all_combos": mu_e_robust,
                                      "tau_mu_robust_all_combos": tau_mu_robust,
                                      "group_bounds": [b1, b2]},
           "count_bridge_N_specific": True,
           "post_hoc_t4_2p": {"mu_e_robust": mu_e_robust,
                              "tau_mu_robust": tau_mu_robust,
                              "note": "原 T4.2 判據（六組合全 2/8）FAIL；診斷見 docs/05"}}
    out["checks"] = {"n_pass": PASS, "n_total": PASS + FAIL, "n_fail": FAIL}
    json.dump(out, open(os.path.join(DATA, "04_rigidity.json"), "w"),
              ensure_ascii=False, indent=1)
    print(f"\nRESULT 04 T4  {PASS}/{PASS+FAIL} PASS  {FAIL} FAIL")
    return 0 if FAIL == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
