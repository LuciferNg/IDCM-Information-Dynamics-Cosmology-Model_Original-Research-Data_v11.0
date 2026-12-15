#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M61 — scripts/05_branch_invariance.py   （R2 / UX1）
====================================================
判準凍結於 docs/06_r2_prereg.md。本檔只執行，不得改判準。

做法（全數值、零外部常數）
  1. 由 a5_nodes 重建 A₅ 之 60 個置換（旋轉對稱群，容差 1e-5，見 scripts/02）
  2. 以**共軛**求 5 個共軛類；建類和 C_k
  3. ★ 用中心元 R = Σ α_k C_k 之 eigenspace 分解取 isotypic 分量
     （中心在每個 isotypic 分量上係標量 ⟹ 聯合 eigenspace = isotypic 分量）
     核：分量維度多重集 = {1,9,9,16,25}
  4. 求 m_ρ = dim(ρ^{V₄}) = (1/|V₄|) Σ_{h∈V₄} tr(P_ρ · h)（整數化）
     核：Σ m_ρ d_ρ = 15 = 60/|V₄|
  5. 判準 A（純不變性 42）vs 判準 B（減一 41）→ 以內部能量路線 41/60 裁決
輸出 data/05_branch.json；stdout → logs/05_branch.txt
"""

import itertools
import json
import os
import sys
from fractions import Fraction as F

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
V10 = "/home/wsl/Projects/IDCM-Original/IDCM-v10.0--It-From-Beat"
F_NODES = V10 + "/open_problems_fresh/cmb_cold_spot/data/a5_nodes.txt"
OUT = os.path.join(HERE, os.pardir, "data", "05_branch.json")
TOL = 1e-5
B = 4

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
    print("M61 / scripts 05 — R2：V₄ 分支不變性 → Tier-1 切點之必然性")
    print("=" * 78)

    # ---------- 1. A₅ 置換群 ----------
    rows = [l.split() for l in open(F_NODES) if l.strip() and not l.startswith("#")]
    ra = np.array([float(r[0]) for r in rows])
    dec = np.array([float(r[1]) for r in rows])
    n = len(rows)
    rr, dd = np.radians(ra), np.radians(dec)
    X = np.column_stack([np.cos(dd) * np.cos(rr), np.cos(dd) * np.sin(rr), np.sin(dd)])

    def frame(i, j):
        a = X[i]
        b = X[j] - X[j].dot(a) * a
        nb = np.linalg.norm(b)
        if nb < 1e-9:
            return None
        b = b / nb
        return np.column_stack([a, b, np.cross(a, b)])

    F0 = frame(0, 1)
    G, Gmat = [], {}
    for j in range(n):
        for k in range(n):
            Fk = frame(j, k)
            if Fk is None:
                continue
            Rm = Fk @ F0.T
            if np.linalg.det(Rm) < 0:
                continue
            Y = X @ Rm.T
            Dm = np.linalg.norm(Y[:, None, :] - X[None, :, :], axis=2)
            idx = np.argmin(Dm, axis=1)
            if Dm[np.arange(n), idx].max() < TOL and len(set(idx.tolist())) == n:
                p = tuple(int(v) for v in idx)
                Gmat[p] = Rm
    G = sorted(Gmat)
    ident = tuple(range(n))
    chk("K1", len(G) == 60, "A₅ 置換群 = %d 個（應 60）" % len(G))

    def mul(p, q):                     # (p∘q)(i) = p[q[i]]
        return tuple(p[q[i]] for i in range(n))

    def inv(p):
        r = [0] * n
        for i, v in enumerate(p):
            r[v] = i
        return tuple(r)

    Gset = set(G)

    # ---------- 2. 共軛類（中心之基底） ----------
    leftover = set(G)
    classes = []
    while leftover:
        g = next(iter(leftover))
        cl = {mul(mul(h, g), inv(h)) for h in G}
        classes.append(sorted(cl))
        leftover -= cl
    chk("K2", len(classes) == 5 and sum(len(c) for c in classes) == 60,
        "共軛類 = %d 個，size = %s" % (len(classes), sorted(len(c) for c in classes)))

    # ---------- 3. 中心元 → isotypic 分量 ----------
    alpha = np.array([0.6180339887, 1.4142135624, 2.2360679775, 3.1415926536, 4.4721359550])
    Rc = np.zeros((n, n))
    for a, cl in zip(alpha, classes):
        for g in cl:
            P = np.zeros((n, n))
            for i in range(n):
                P[g[i], i] = 1.0
            Rc += a * P
    w, V = np.linalg.eigh(Rc)
    clusters = []
    for k in range(n):
        if clusters and abs(w[k] - clusters[-1][0]) < 1e-6:
            clusters[-1][1].append(k)
        else:
            clusters.append([w[k], [k]])
    blocks = [(float(c[0]), c[1]) for c in clusters]
    dims = sorted(len(b[1]) for b in blocks)
    chk("K3", dims == [1, 9, 9, 16, 25],
        "中心元之 eigenspace 維度 = %s（應 = isotypic 維度 {1,9,9,16,25}）" % dims)
    degs = sorted(int(round(m ** 0.5)) for m in dims)
    chk("K3b", degs == [1, 3, 3, 4, 5],
        "對應 irrep 度數 = %s（應 {1,3,3,4,5}）" % degs)

    # ---------- 4. V₄ 子群 ----------
    invol = [g for g in G if g != ident and mul(g, g) == ident]
    chk("K4a", len(invol) == 15, "對合 = %d 個（應 15）" % len(invol))
    v4s = set()
    for a, b in itertools.combinations(invol, 2):
        if mul(a, b) == mul(b, a):
            v4 = frozenset([ident, a, b, mul(a, b)])
            if len(v4) == 4:
                v4s.add(v4)
    chk("K4b", len(v4s) == 5, "V₄ 子群 = %d 個（應 5，全部共軛）" % len(v4s))
    V4 = sorted(next(iter(v4s)))
    chk("K4c", len(V4) == 4 and all(mul(g, g) == ident for g in V4),
        "取定 V₄ = {id, a, b, ab}，階 4，全部對合 ✓")

    # ---------- 5. m_ρ = dim ρ^{V₄} ----------
    # ★ 維度記帳更正（跑後首輪之腳本 bug，見 logs/05_branch.txt 首跑）：
    #   tr(P_ρ · P_h) 求和 = dim(V_ρ ∩ Inv) = m_ρ · d_ρ（V_ρ = ρ ⊗ ℂ^{d_ρ} 有 d_ρ 個 copy）
    #   故 m_ρ = 該值 / d_ρ；Σ m_ρ d_ρ 應 = |G|/|H| = 15
    per_block = []
    for lam, idxs in blocks:
        Vs = V[:, idxs]                     # 該分量之正交基
        P = Vs @ Vs.T                       # 分量投影
        acc = 0.0
        for h in V4:
            Ph = np.zeros((n, n))
            for i in range(n):
                Ph[h[i], i] = 1.0
            acc += float(np.trace(P @ Ph))
        inv_dim = acc / len(V4)             # = m_ρ · d_ρ
        d = int(round(len(idxs) ** 0.5))
        per_block.append({"d": d, "dim": len(idxs), "inv_dim_raw": inv_dim,
                          "m_raw": inv_dim / d, "m": int(round(inv_dim / d))})
    per_block.sort(key=lambda r: (r["d"], r["m"]))
    print("\n[TABLE] isotypic 分量之 V₄-不變維度（m_ρ = dim ρ^{V₄}）")
    for r in per_block:
        print("   d = %d  (dim %2d)   dim(V_ρ∩Inv) = %.6f   m_ρ = %.6f → %d"
              % (r["d"], r["dim"], r["inv_dim_raw"], r["m_raw"], r["m"]))
    msum = sum(r["m"] * r["d"] for r in per_block)
    chk("K5", all(abs(r["m_raw"] - r["m"]) < 1e-6 for r in per_block) and msum == 15,
        "Σ m_ρ·d_ρ = %d（應 = |A₅|/|V₄| = 15，獨立一致性核）" % msum)
    mtable = sorted((r["d"], r["m"]) for r in per_block)
    chk("K6", [r["m"] for r in sorted(per_block, key=lambda z: z["d"])] == [1, 0, 0, 1, 2],
        "m 表（按 d = 1,3,3′,4,5）= %s（預註冊預測 [1,0,0,1,2]）"
        % [r["m"] for r in sorted(per_block, key=lambda z: z["d"])])

    # ---------- 6. 判準 A / B 之數字 ----------
    sumA = sum(r["dim"] for r in per_block if r["m"] >= 1)
    inv_degs = sorted(r["d"] for r in per_block if r["m"] >= 1)
    nontriv_inv = sorted(r["d"] for r in per_block if r["m"] >= 1 and r["d"] > 1)
    sumB = sumA - 1                                # 減去平凡 irrep 之 d² = 1
    chk("K7a", sumA == 42 and inv_degs == [1, 4, 5],
        "判準 A：含 V₄-不變向量之 irrep = %s ⟹ Λ 維度 = 1+16+25 = %d" % (inv_degs, sumA))
    chk("K7b", sumB == 41,
        "判準 B（M15 減一：扣平凡單態）：Λ 維度 = %d − 1 = %d ⟹ Ω_Λ = %d/60 = %s"
        % (sumA, sumB, sumB, F(sumB, 60)))
    eq = (nontriv_inv == sorted(d for d in degs if d >= B))
    chk("K8", eq,
        "★ 等價性：「d ≥ B」= %s  ⟺  「m_ρ ≥ 1 且非平凡」= %s  ⟹ 切點非跨域任意比較，"
        "而係 V₄-不變性 ＋ 減一" % (sorted(d for d in degs if d >= B), nontriv_inv))

    # ---------- 7. 主裁（內部能量路線）＋ 次裁（Planck） ----------
    Sigma_g, K_tree = 90, 33
    twoW2 = Sigma_g + K_tree
    OmegaL_energy = F(twoW2, 2) / F(Sigma_g)        # ⟨W⟩²/Σγ = 123/180
    chk("K9a", OmegaL_energy == F(41, 60),
        "主裁（內部）：Ω_Λ = ⟨W⟩²/Σγ = %s = %s" % (OmegaL_energy, F(41, 60)))
    omegaA, omegaB = F(42, 60), F(41, 60)
    print("\n[TABLE] 兩判準 vs 裁決器")
    print("   判準 A（純不變性）  Ω_Λ = %s = %.6f   vs 主裁 41/60 = %.6f  → %s"
          % (omegaA, float(omegaA), float(OmegaL_energy), "分歧 1/60" if omegaA != OmegaL_energy else "同"))
    print("   判準 B（減一）      Ω_Λ = %s = %.6f   vs 主裁 41/60 = %.6f  → %s"
          % (omegaB, float(omegaB), float(OmegaL_energy), "一致" if omegaB == OmegaL_energy else "分歧"))
    planck, sig = 0.6889, 0.0056
    zA = (float(omegaA) - planck) / sig
    zB = (float(omegaB) - planck) / sig
    info("K9b 次裁（只報告）", "Planck 2018 Ω_Λ = %.4f ± %.4f ⟹ z(A) = %+.2fσ、z(B) = %+.2fσ"
                               "（與主裁同向；若相反以主裁為準）" % (planck, sig, zA, zB))
    chk("K9", omegaB == OmegaL_energy and omegaA != OmegaL_energy,
        "主裁：判準 B 重現 41/60；判準 A 得 42/60（差 1/60 = 平凡單態）⟹ UX1 裁決支持 B")

    # ---------- 8. 42 之回聲（只記錄，不作主張） ----------
    info("K10 回聲", "M3 docs/13 之算子秩三分 (2,16,42) 之 42 與本輪判準 A 之 42 同值；"
                    "兩者皆係「未扣平凡／零模」之版本（該輪已判 42 含 γ₀ 索引 artifact）。"
                    "本輪不主張同構，只記錄同源之 off-by-one 行為。")

    ok = all(p for _, p, _ in RESULTS)
    verdict = "UX1 條件閉合" if ok else "UX1 未閉合"
    print("\n" + "=" * 78)
    print("判：%s —— 切點由 V₄-不變性給出；41 vs 42 之差 = 平凡單態（M15 減一）" % verdict)
    print("=" * 78)

    payload = {
        "group_order": len(G), "classes": [len(c) for c in classes],
        "isotypic_dims": dims, "irrep_degrees": degs,
        "v4_count": len(v4s), "m_table": mtable,
        "sum_m_d": msum, "LambdaA": sumA, "LambdaB": sumB,
        "invariant_degrees": inv_degs, "nontrivial_invariant_degrees": nontriv_inv,
        "equivalence_d_ge_B": bool(eq),
        "OmegaL_energy": str(OmegaL_energy), "OmegaL_A": str(omegaA), "OmegaL_B": str(omegaB),
        "z_planck_A": zA, "z_planck_B": zB,
        "verdict": verdict,
        "checks": [{"tag": t, "pass": p, "detail": d} for t, p, d in RESULTS],
        "info": [{"tag": t, "detail": d} for t, d in INFO],
        "n_pass": sum(1 for _, p, _ in RESULTS if p), "n_total": len(RESULTS),
    }
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    json.dump(payload, open(OUT, "w"), indent=2, ensure_ascii=False)
    print("\nRESULT %d/%d %s" % (payload["n_pass"], payload["n_total"],
                                 "ALL PASS" if ok else "HAS FAIL"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
