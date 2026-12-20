#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M61 — scripts/11_ux7_sensitivity.py   （R6 / UX7）
===================================================
判準凍結於 docs/15_prereg_r6.md §1 RZ3。本檔只執行，不得改判準。

把 Tier-1（`Ω_m : Ω_Λ = 19 : 41`）之「刀鋒性」寫成可機檢指標：
  · 刀鋒寬度 W = #{B ∈ 1..30 : E(B) = M(B) = H(B)}
  · 切點靈敏度：B 跨過相鄰 irrep 度數時 19:41 之跳幅（對 Ω_Λ 觀測值之偏差）
  · 上游擾動：N_d ± 1、Σγ ± 2 之下哪一路先斷（重檢觸發條款）
公式沿用 scripts/06（E = 60(Σγ+K_tree(B))/(2Σγ)、K_tree(B) = N_gen·N_d/B、M = Σ_{d≥B}d²、H = N_d−(B−1)）。

輸出 data/11_ux7.json；stdout → logs/11_ux7.txt
"""

import json
import os
import sys
from fractions import Fraction as F

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, os.pardir, "data", "11_ux7.json")

DEGS = [1, 3, 3, 4, 5]
RESULTS, INFO = [], []


def chk(tag, cond, detail):
    ok = bool(cond)
    RESULTS.append((tag, ok, detail))
    print(("[PASS] " if ok else "[FAIL] ") + tag + " :: " + detail)
    return ok


def info(tag, detail):
    INFO.append((tag, detail))
    print("[INFO] " + tag + " :: " + detail)


def main():
    print("=" * 78)
    print("M61 / scripts 11 — R6：UX7 Tier-1 刀鋒性之靈敏度指標")
    print("=" * 78)

    sumd = sum(DEGS)
    sumd2 = sum(d * d for d in DEGS)
    N_d = sum(d * (d - 1) for d in DEGS)
    K_tree = sum((d - 1) ** 2 for d in DEGS)
    Sigma_g = 2 * N_d + 2
    N_gen = 3
    B = 4
    chk("T1", (sumd, sumd2, N_d, K_tree, Sigma_g) == (16, 60, 44, 33, 90),
        "Σd=%d、Σd²=%d、N_d=%d、K_tree=%d、Σγ=%d" % (sumd, sumd2, N_d, K_tree, Sigma_g))

    # ---------- 三路（沿用 06 之定義） ----------
    def M_of(b):
        return sum(d * d for d in DEGS if d >= b)

    def H_of(b, Nd=N_d):
        return Nd - (b - 1)

    def E_of(b, Nd=N_d, Sg=Sigma_g):
        K = F(N_gen * Nd, b)
        return F(60) * (F(Sg) + K) / F(2 * Sg)

    rows = []
    for b in range(1, 31):
        e, m, h = E_of(b), M_of(b), H_of(b)
        rows.append({"B": b, "E": str(e), "M": m, "H": h, "agree": bool(F(m) == F(h) == e)})
    W = [r["B"] for r in rows if r["agree"]]
    chk("T2", W == [4],
        "刀鋒寬度 W = #{B ∈ 1..30 : 三路同值} = %d ⟹ 同值集 = %s（預測 W = 1、{4}）" % (len(W), W))

    # ---------- 切點靈敏度：19:41 只在切點跨於 3 與 4 之間 ----------
    def ratio(b):
        lo = sum(d * d for d in DEGS if d < b)
        hi = sum(d * d for d in DEGS if d >= b)
        return lo, hi

    cuts = {}
    for b in (2, 3, 4, 5, 6):
        cuts[b] = ratio(b)
    ok_cut = (cuts[4] == (19, 41) and cuts[5] == (35, 25) and cuts[3] == (1, 59))
    chk("T3", ok_cut,
        "比值 (Σ_{d<B}d², Σ_{d≥B}d²)：B=3 → %s、B=4 → %s、B=5 → %s ⟹ 只有 B=4 得 19:41"
        % (cuts[3], cuts[4], cuts[5]))

    # ---------- 對 Ω_Λ 觀測之跳幅（Planck 2018：0.6889 ± 0.0056） ----------
    OL, OS = 0.6889, 0.0056
    jump = {}
    for b in (3, 4, 5):
        lo, hi = cuts[b]
        val = hi / F(lo + hi)
        jump[b] = {"ratio": "%d:%d" % (lo, hi), "Omega_L": float(val),
                   "z": (float(val) - OL) / OS}
    chk("T4", abs(jump[4]["z"]) < 1.5 and abs(jump[3]["z"]) > 5 and abs(jump[5]["z"]) > 5,
        "Ω_Λ 值與 z：B=3 → %.5f (z=%+.2fσ)、B=4 → %.5f (z=%+.2fσ)、B=5 → %.5f (z=%+.2fσ) "
        "⟹ 切點移動一格即偏 15–27 個百分點（不可調參）"
        % (jump[3]["Omega_L"], jump[3]["z"], jump[4]["Omega_L"], jump[4]["z"],
           jump[5]["Omega_L"], jump[5]["z"]))

    # ---------- 上游擾動：N_d ± 1 ----------
    pert = {}
    for dN in (-1, 0, 1):
        Nd2 = N_d + dN
        Sg2 = 2 * Nd2 + 2
        agg = [b for b in range(1, 31)
               if F(M_of(b)) == F(H_of(b, Nd=Nd2)) == E_of(b, Nd=Nd2, Sg=Sg2)]
        pert["N_d%+d" % dN] = {"N_d": Nd2, "Sigma_g": Sg2, "agree": agg,
                               "E_at_4": str(E_of(4, Nd=Nd2, Sg=Sg2)),
                               "M_at_4": M_of(4), "H_at_4": H_of(4, Nd=Nd2)}
    ok_pert = (pert["N_d+0"]["agree"] == [4] and pert["N_d-1"]["agree"] == []
               and pert["N_d+1"]["agree"] == [])
    chk("T5", ok_pert,
        "N_d 擾動：44 → 同值 {4}；43 → %s；45 → %s ⟹ 三路剛性先於比值失效"
        % (pert["N_d-1"]["agree"], pert["N_d+1"]["agree"]))

    # ---------- 比值對 N_d 不敏感（Tier-1 只依 irrep 度數） ----------
    chk("T6", ratio(4) == (19, 41),
        "Tier-1 比值只依 irrep 度數（Σ_{d<B}d² : Σ_{d≥B}d² = 19 : 41），與 N_d／Σγ 無關 "
        "⟹ 上游改動只影響三路一致性，不改 Tier-1 之比")

    # ---------- 靈敏度指標定義（可機檢） ----------
    # S_cut := max_{b 相鄰切點} |Ω_Λ(b) − Ω_Λ(4)| ；S_Nd := |E(4;N_d±1) − 41|
    S_cut = max(abs(jump[3]["Omega_L"] - jump[4]["Omega_L"]),
                abs(jump[5]["Omega_L"] - jump[4]["Omega_L"]))
    S_Nd = max(abs(float(F(E_of(4, Nd=N_d + dN, Sg=2 * (N_d + dN) + 2))) - 41.0)
               for dN in (-1, 1))
    chk("T7", S_cut > 0.1 and S_Nd < 0.1,
        "S_cut = %.5f（切點移動一格之 Ω_Λ 跳幅，> 0.1 ⟹ 刀鋒）；"
        "S_Nd = %.5f（N_d±1 對 E 之偏移，< 0.1 ⟹ 比值穩、剛性不穩）" % (S_cut, S_Nd))

    payload = {
        "W": len(W), "agree_set": W,
        "cut_ratios": {str(k): list(v) for k, v in cuts.items()},
        "omega_jumps": {str(k): v for k, v in jump.items()},
        "perturbations": pert,
        "S_cut": S_cut, "S_Nd": S_Nd,
        "rigidity_rows": rows,
        "checks": [{"tag": t, "pass": p, "detail": d} for t, p, d in RESULTS],
        "info": [{"tag": t, "detail": d} for t, d in INFO],
        "n_pass": sum(1 for _, p, _ in RESULTS if p), "n_total": len(RESULTS),
    }
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    json.dump(payload, open(OUT, "w"), indent=2, ensure_ascii=False)
    print("\nRESULT %d/%d %s" % (payload["n_pass"], payload["n_total"],
                                 "ALL PASS" if payload["n_pass"] == payload["n_total"] else "HAS FAIL"))
    return 0 if payload["n_pass"] == payload["n_total"] else 1


if __name__ == "__main__":
    sys.exit(main())
