#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M61 — scripts/12_ux1_augmentation.py   （R7 / UX1）
====================================================
判準凍結於 docs/17_prereg_r7.md §1 RZ4。本檔只執行，不得改判準。

問題：`UX1` 之「減一」（42 → 41）係約定，抑或由本 M 自身常數迫出？
路線：⟨W⟩² = (Σγ+K_tree)/2 且 Ω_Λ = ⟨W⟩²/Σγ  ⟹  Λ = (Σγ+K_tree)/3。
      候選 42 ⟺ K_tree = 36 ≠ 33 = Σ(d−1)² ⟹ 被本 M 自身常數排除。

輸出 data/12_ux1_augment.json；stdout → logs/12_ux1_augment.txt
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
OUT = os.path.join(HERE, os.pardir, "data", "12_ux1_augment.json")

TOL = 1e-5
RESULTS, INFO = [], []


def chk(tag, cond, detail):
    ok = bool(cond)
    RESULTS.append((tag, ok, detail))
    print(("[PASS] " if ok else "[FAIL] ") + tag + " :: " + detail)
    return ok


def info(tag, detail):
    INFO.append((tag, detail))
    print("[INFO] " + tag + " :: " + detail)


def load_nodes():
    rows = [l.split() for l in open(F_NODES) if l.strip() and not l.startswith("#")]
    ra = np.radians(np.array([float(r[0]) for r in rows]))
    dec = np.radians(np.array([float(r[1]) for r in rows]))
    return np.column_stack([np.cos(dec) * np.cos(ra), np.cos(dec) * np.sin(ra), np.sin(dec)])


def main():
    print("=" * 78)
    print("M61 / scripts 12 — R7：UX1『減一』之結構判別（RZ4）")
    print("=" * 78)

    X = load_nodes()
    n = len(X)
    Dm = np.linalg.norm(X[:, None, :] - X[None, :, :], axis=2)
    np.fill_diagonal(Dm, np.inf)
    E = set()
    for i in range(n):
        for j in np.argsort(Dm[i])[:4]:
            E.add((min(i, int(j)), max(i, int(j))))

    # ---------- 對稱群 ＋ V₄ ----------
    def frame(i, j):
        a = X[i]
        b = X[j] - X[j].dot(a) * a
        nb = np.linalg.norm(b)
        if nb < 1e-9:
            return None
        b = b / nb
        return np.column_stack([a, b, np.cross(a, b)])

    F0 = frame(0, 1)
    found = {}
    for j in range(n):
        for k in range(n):
            Fk = frame(j, k)
            if Fk is None:
                continue
            R = Fk @ F0.T
            if np.linalg.det(R) < 0:
                continue
            Y = X @ R.T
            Dm2 = np.linalg.norm(Y[:, None, :] - X[None, :, :], axis=2)
            idx = np.argmin(Dm2, axis=1)
            if Dm2[np.arange(n), idx].max() < TOL and len(set(idx.tolist())) == n:
                found[tuple(int(t) for t in idx)] = R
    G = [p for p in found]
    ident_p = tuple(range(n))

    def mul(p, q):
        return tuple(p[q[i]] for i in range(n))

    invol = [p for p in G if p != ident_p and mul(p, p) == ident_p]
    v4s = set()
    for a, b in itertools.combinations(invol, 2):
        if mul(a, b) == mul(b, a):
            s4 = frozenset([ident_p, a, b, mul(a, b)])
            if len(s4) == 4:
                v4s.add(s4)
    V4 = sorted(max(v4s, key=lambda s: sorted(s)[0]))
    chk("U1", len(G) == 60 and len(V4) == 4,
        "|G| = %d、V₄ 子群（階 4 初等交換）= %d 個元素" % (len(G), len(V4)))

    # ---------- 固定子空間維度（＝軌道數） ----------
    def n_orbits(H):
        seen, k = set(), 0
        for s in range(n):
            if s in seen:
                continue
            k += 1
            st = [s]
            seen.add(s)
            while st:
                u = st.pop()
                for h in H:
                    v = h[u]
                    if v not in seen:
                        seen.add(v)
                        st.append(v)
        return k

    dA5 = n_orbits(G)
    dV4 = n_orbits(V4)
    chk("U2", dA5 == 1 and dV4 == 15,
        "dim(Inv_{A₅}) = %d（A₅ 傳遞 ⟹ 常數唯一）、dim(Inv_{V₄}) = %d（軌道數；注意此非 42）"
        % (dA5, dV4))
    info("U2b 名詞", "『42』係 isotypic 維度和（含 V₄-不變向量之扇區），非固定子空間維度；"
                     "固定子空間只有 %d 維 —— 本輪沿用 R2 之 isotypic 定義，不混用。" % dV4)

    # ---------- isotypic 扇區（中心元分塊） ----------
    def class_sums():
        left, classes = set(G), []
        while left:
            g = next(iter(left))
            cl = {mul(mul(h, g), pinv(h)) for h in G}
            classes.append(sorted(cl))
            left -= cl
        classes.sort(key=lambda c: (len(c), c[0]))
        return classes

    def pinv(p):
        r = [0] * n
        for i, v in enumerate(p):
            r[v] = i
        return tuple(r)

    classes = class_sums()
    Ms = []
    for cl in classes:
        M = np.zeros((n, n), dtype=np.int64)
        for g in cl:
            for i in range(n):
                M[g[i], i] += 1
        Ms.append(M)
    S = np.zeros((n, n), dtype=np.int64)
    for c, M in zip((1, 2, 3, 5, 7), Ms):
        S += c * (M + M.T)
    w, V = np.linalg.eigh(S.astype(float))
    keys = []
    for x in w:
        for k in keys:
            if abs(x - k) < 1e-6 * max(1.0, abs(k)):
                break
        else:
            keys.append(x)
    blocks = []
    for k in keys:
        sel = [i for i, x in enumerate(w) if abs(x - k) < 1e-6 * max(1.0, abs(k))]
        blocks.append((len(sel), V[:, sel]))
    dims = sorted(b[0] for b in blocks)
    chk("U3", dims == [1, 9, 9, 16, 25], "isotypic 扇區維度 = %s" % dims)

    # ---------- 各扇區是否含 V₄-不變向量 ----------
    # 判法：V_ρ 上 V₄ 平均算子之秩 > 0（等價：ρ|_{V₄} 有平凡分量 ⟹ (1/|V₄|)Σ P_h 在 V_ρ 上有非零跡）
    inv_flags = []
    for dim, Q in blocks:
        acc = np.zeros((n, n))
        for h in V4:
            Ph = np.zeros((n, n))
            for i in range(n):
                Ph[h[i], i] = 1.0
            acc += Ph
        Pv = Q.T @ (acc / len(V4)) @ Q
        tr = float(np.trace(Pv))
        inv_flags.append((dim, tr))
    d = [x[0] for x in inv_flags]
    inv_sum = sum(dim for dim, tr in inv_flags if tr > 1e-6)
    inv_list = sorted(dim for dim, tr in inv_flags if tr > 1e-6)
    chk("U4", inv_sum == 42 and inv_list == [1, 16, 25],
        "含 V₄-不變向量之扇區 = %s、維度和 = %d（預測 42 = 1+16+25）" % (inv_list, inv_sum))

    # ---------- 帳本量（全部由度數表出） ----------
    degs = sorted(x[0] ** 0.5 for x in inv_flags)
    degs = [int(round(v)) for v in degs]
    sumd = sum(degs)
    sumd2 = sum(v * v for v in degs)
    sumdd1 = sum(v * (v - 1) for v in degs)
    sumdm1sq = sum((v - 1) ** 2 for v in degs)
    B = 4
    N_d = sumdd1
    K_tree = sumdm1sq
    Sigma_g = 2 * N_d + 2
    chk("U5", (sumd, sumd2, sumdm1sq, N_d, Sigma_g) == (16, 60, 33, 44, 90),
        "Σd=%d、Σd²=%d、K_tree=Σ(d−1)²=%d、N_d=%d、Σγ=%d" % (sumd, sumd2, sumdm1sq, N_d, Sigma_g))

    # ---------- RZ4 P4：Λ = (Σγ + K_tree)/3 ----------
    lam_forced = F(Sigma_g + K_tree, 3)
    lam_41 = inv_sum - 1
    chk("U6", lam_forced == 41 and lam_41 == 41 and lam_forced == lam_41,
        "Λ = (Σγ+K_tree)/3 = %s（EXACT）；Λ = 42 − 1 = %d ⟹ 兩路同值 41" % (lam_forced, lam_41))

    # 候選 42 之等價 K_tree
    kt_for_42 = 3 * 42 - Sigma_g
    chk("U7", kt_for_42 == 36 and kt_for_42 != K_tree,
        "候選 Λ = 42 ⟺ K_tree = 3·42 − Σγ = %d ≠ %d = Σ(d−1)² ⟹ 被本 M 自身常數排除"
        % (kt_for_42, K_tree))

    # ---------- 兩分候選之窮盡（只取「不變扇區 ⊆ Λ」且單態歸物質側之合規分割）----------
    # 依 R2 之定義：Λ 由「含 V₄-不變向量之扇區」組成；單態若歸物質側則 Λ ⊆ {16, 25}
    atoms = [v * v for v in degs]              # [1, 9, 9, 16, 25]
    # 旗標須與 dim 對齊（inv_flags 為分塊原序，未排序）
    pairs = sorted([(dim, tr > 1e-6) for dim, tr in inv_flags], key=lambda x: (x[0], not x[1]))
    inv_atoms = [dim for dim, f in pairs if f]          # 應為 [1, 16, 25]
    noninv = 60 - inv_sum                                                  # 18
    cand = []
    for mask in range(1 << len(inv_atoms)):
        pick = [inv_atoms[i] for i in range(len(inv_atoms)) if mask >> i & 1]
        if 1 in pick:                       # 單態歸物質側 ⟹ 不入 Λ
            continue
        lam = sum(pick)
        mat = noninv + 1 + (inv_sum - 1 - lam)   # 非不變 18 ＋ 單態 1 ＋ 其餘不變扇區
        if lam + mat == 60 and lam > 0:
            cand.append((lam, mat))
    cand = sorted(set(cand))
    # 判別：Λ = (Σγ+K_tree)/3 ⟹ 只有 Λ = 41 滿足，且另兩候選之 K_tree = 3Λ − Σγ < 0（不可容）
    ok8 = (cand == [(16, 44), (25, 35), (41, 19)]
           and [lam for lam, _ in cand if 3 * lam - Sigma_g == K_tree] == [41])
    chk("U8", ok8,
        "合規兩分候選（單態歸物質側、無重複計）= %s；以 K_tree = 3Λ − Σγ 判別：Λ=16 ⟹ %d、"
        "Λ=25 ⟹ %d（皆 < 0 不可容）、Λ=41 ⟹ %d = Σ(d−1)² ⟹ **唯一** 41"
        % (cand, 3 * 16 - Sigma_g, 3 * 25 - Sigma_g, 3 * 41 - Sigma_g))

    # ---------- 42 版之觀測代價（只記錄，不作選據）----------
    OL, OS = 0.6889, 0.0056
    for lam in (41, 42):
        val = lam / 60.0
        info("U9 觀測對照", "Λ = %d ⟹ Ω_Λ = %.5f、z = %+.2fσ（只記錄；本輪不以觀測選據）"
                            % (lam, val, (val - OL) / OS))

    payload = {
        "n": n, "edges": len(E), "group_order": len(G), "v4_order": len(V4),
        "dim_inv_A5": dA5, "dim_inv_V4": dV4,
        "isotypic_dims": dims, "invariant_sectors": inv_list, "invariant_sum": inv_sum,
        "identities": {"sum_d": sumd, "sum_d2": sumd2, "N_d": N_d,
                       "K_tree": K_tree, "Sigma_g": Sigma_g},
        "lambda_forced": str(lam_forced), "lambda_from_42_minus_1": lam_41,
        "k_tree_if_42": kt_for_42,
        "two_way_candidates": [list(t) for t in cand],
        "checks": [{"tag": t, "pass": p, "detail": dd} for t, p, dd in RESULTS],
        "info": [{"tag": t, "detail": dd} for t, dd in INFO],
        "n_pass": sum(1 for _, p, _ in RESULTS if p), "n_total": len(RESULTS),
    }
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    json.dump(payload, open(OUT, "w"), indent=2, ensure_ascii=False)
    print("\nRESULT %d/%d %s" % (payload["n_pass"], payload["n_total"],
                                 "ALL PASS" if payload["n_pass"] == payload["n_total"] else "HAS FAIL"))
    return 0 if payload["n_pass"] == payload["n_total"] else 1


if __name__ == "__main__":
    sys.exit(main())
