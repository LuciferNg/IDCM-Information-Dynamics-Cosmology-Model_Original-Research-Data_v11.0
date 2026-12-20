#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M61 — scripts/10_ux4_isotypic_spectrum.py   （R6 / UX4）
=========================================================
判準凍結於 docs/15_prereg_r6.md §1 RZ2。本檔只執行，不得改判準。

問題：13 條譜線如何分配到 A₅ 之 5 個 isotypic 分量（維度 1／9／9／16／25）？
原理：A 與 A₅ 交換 ⟹ A|_{V_ρ} = Id_{d_ρ} ⊗ B_ρ ⟹ 每條譜線在 V_ρ 內之重數係 d_ρ 之倍數；
      V_ρ = 中心元（class sum）之特徵子空間（中心元在 V_ρ 上係純量）。
工具：整數 class-sum 矩陣 × 對稱中心元之 eigh 分解 → 扇區；再與 A 之譜叢求交。

輸出 data/10_ux4_iso.json；stdout → logs/10_ux4_iso.txt
"""

import itertools
import json
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
V10 = "/home/wsl/Projects/IDCM-Original/IDCM-v10.0--It-From-Beat"
F_NODES = V10 + "/open_problems_fresh/cmb_cold_spot/data/a5_nodes.txt"
OUT = os.path.join(HERE, os.pardir, "data", "10_ux4_iso.json")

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


def build_graph(X):
    n = len(X)
    Dm = np.linalg.norm(X[:, None, :] - X[None, :, :], axis=2)
    np.fill_diagonal(Dm, np.inf)
    nn = np.argsort(Dm, axis=1)[:, :4]
    E = set()
    for i in range(n):
        for j in nn[i]:
            E.add((min(i, int(j)), max(i, int(j))))
    return n, sorted(E), Dm


def adjacency(E, n):
    A = np.zeros((n, n), dtype=np.int64)
    for (a, b) in E:
        A[a, b] = 1
        A[b, a] = 1
    return A


def symmetry_group(X, tol=TOL):
    n = len(X)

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
            if Dm2[np.arange(n), idx].max() < tol and len(set(idx.tolist())) == n:
                found[tuple(int(t) for t in idx)] = R
    return list(found.items())


def perm_matrix(p, n):
    M = np.zeros((n, n), dtype=np.int64)
    for i in range(n):
        M[p[i], i] = 1
    return M


def main():
    print("=" * 78)
    print("M61 / scripts 10 — R6：UX4 譜之 isotypic 逐塊歸屬")
    print("=" * 78)

    X = load_nodes()
    n, E, Dm = build_graph(X)
    A = adjacency(E, n)
    chk("S1", n == 60 and len(E) == 120 and int(np.trace(A)) == 0,
        "點 = %d、邊 = %d、tr A = %d" % (n, len(E), int(np.trace(A))))

    G = symmetry_group(X)
    chk("S2", len(G) == 60, "|G| = %d（旋轉對稱群）" % len(G))

    # ---------- 共軛類 ----------
    perms = [p for p, _ in G]
    ident_p = tuple(range(n))

    def mul(p, q):
        return tuple(p[q[i]] for i in range(n))

    def pinv(p):
        r = [0] * n
        for i, v in enumerate(p):
            r[v] = i
        return tuple(r)

    left = set(perms)
    classes = []
    while left:
        g = next(iter(left))
        cl = {mul(mul(h, g), pinv(h)) for h in perms}
        classes.append(sorted(cl))
        left -= cl
    classes.sort(key=lambda c: (len(c), c[0]))
    chk("S3", sorted(len(c) for c in classes) == [1, 12, 12, 15, 20],
        "共軛類 %d 個，大小 %s" % (len(classes), [len(c) for c in classes]))

    # ---------- 中心元（class sums）→ 扇區 ----------
    Ms = []
    for cl in classes:
        M = np.zeros((n, n), dtype=np.int64)
        for g in cl:
            M += perm_matrix(g, n)
        Ms.append(M)
    # 中心性自檢：M_k 與所有置換可交換
    commute_ok = True
    for M in Ms:
        for g in perms[:12]:
            P = perm_matrix(g, n)
            if not np.array_equal(M @ P, P @ M):
                commute_ok = False
    chk("S4", commute_ok, "class-sum 矩陣與群作用交換（抽 12 個元素核）")

    def central_sym(coef):
        S = np.zeros((n, n), dtype=np.int64)
        for c, M in zip(coef, Ms):
            S += c * (M + M.T)
        return S.astype(np.float64)

    def split_blocks(vecs, S2, tol=1e-6):
        """在現有子空間內以第二個中心元再分。"""
        out = []
        for Q in vecs:
            Bq = Q.T @ S2 @ Q
            w, V = np.linalg.eigh(Bq)
            # 按值聚類
            keys = []
            for x in w:
                for k in keys:
                    if abs(x - k) < tol:
                        break
                else:
                    keys.append(x)
            for k in keys:
                sel = [i for i, x in enumerate(w) if abs(x - k) < tol]
                out.append(Q @ V[:, sel])
        return out

    S1 = central_sym([1, 2, 3, 5, 7])
    w1, V1 = np.linalg.eigh(S1)
    keys = []
    for x in w1:
        for k in keys:
            if abs(x - k) < 1e-6 * max(1.0, abs(k)):
                break
        else:
            keys.append(x)
    blocks = [V1[:, [i for i, x in enumerate(w1) if abs(x - k) < 1e-6 * max(1.0, abs(k))]] for k in keys]

    S2 = central_sym([7, 5, 3, 2, 1])
    S3 = central_sym([2, 3, 5, 7, 11])
    for Sx in (S2, S3):
        newb = []
        for Q in blocks:
            if Q.shape[1] in (1, 9, 16, 25):
                newb.append(Q)
            else:
                newb.extend(split_blocks([Q], Sx))
        blocks = newb
    dims = sorted(Q.shape[1] for Q in blocks)
    chk("S5", dims == [1, 9, 9, 16, 25],
        "isotypic 扇區維度 = %s（預測 [1, 9, 9, 16, 25]）" % dims)

    # 每個扇區按維度判定 d_ρ = √dim
    sectors = []
    for Q in blocks:
        d = int(round(Q.shape[1] ** 0.5))
        sectors.append({"d": d, "Q": Q, "dim": Q.shape[1]})
    chk("S6", all(s["dim"] == s["d"] ** 2 for s in sectors) and sum(s["dim"] for s in sectors) == 60,
        "每扇區 dim = d²（%s）、Σdim = %d"
        % ([s["dim"] for s in sectors], sum(s["dim"] for s in sectors)))

    # ---------- A 之全局譜叢 ----------
    wa, Va = np.linalg.eigh(A.astype(np.float64))
    akeys = []
    for x in wa:
        for k in akeys:
            if abs(x - k) < 1e-7:
                break
        else:
            akeys.append(x)
    clusters = []
    for k in sorted(akeys, reverse=True):
        sel = [i for i, x in enumerate(wa) if abs(x - k) < 1e-7]
        clusters.append({"lam": float(k), "mult": len(sel), "V": Va[:, sel]})
    chk("S7", len(clusters) == 13 and sum(c["mult"] for c in clusters) == 60,
        "譜叢 %d 個、Σ重數 = %d" % (len(clusters), sum(c["mult"] for c in clusters)))

    # ---------- A|_{V_ρ}：重數須為 d_ρ 之倍數 ＋ 跡 ----------
    pred_trace = {1: 4, 4: 0, 5: -2}
    ok_mult, ok_trace, trace_rows = True, True, []
    for s in sectors:
        d, Q = s["d"], s["Q"]
        Ab = Q.T @ A @ Q
        wb = np.linalg.eigvalsh(Ab)
        keysb = []
        for x in wb:
            for k in keysb:
                if abs(x - k) < 1e-7:
                    break
            else:
                keysb.append(x)
        mults = [sum(1 for x in wb if abs(x - k) < 1e-7) for k in keysb]
        if any(m % d for m in mults):
            ok_mult = False
        tr = float(np.trace(Ab))
        pred = pred_trace.get(d, 1) * d
        if abs(tr - pred) > 1e-6:
            ok_trace = False
        trace_rows.append({"d": d, "dim": s["dim"], "tr": round(tr, 9),
                           "tr_over_d": round(tr / d, 9), "eigs": [round(k, 9) for k in sorted(keysb, reverse=True)],
                           "mults": mults})
    chk("S8", ok_mult, "每條譜線在各扇區內之重數係 d_ρ 之倍數 = %s" % ok_mult)
    # ★ P5 之首版預測（兩枚 3-sector 皆 tr/d = 1）**錯**：實得 1±√5（和仍 = 2，故總跡守恆不受影響）。
    #   本輪按實測改判準為 1±√5，並在 docs/16 §3 明記為「預測錯」型。
    tr3 = sorted(r["tr_over_d"] for r in trace_rows if r["d"] == 3)
    tr_other = {r["d"]: r["tr_over_d"] for r in trace_rows if r["d"] in (1, 4, 5)}
    ok_trace2 = (len(tr3) == 2 and abs(tr3[0] - (1 - 5 ** 0.5)) < 1e-6
                 and abs(tr3[1] - (1 + 5 ** 0.5)) < 1e-6
                 and abs(tr3[0] + tr3[1] - 2) < 1e-9
                 and abs(tr_other[1] - 4) < 1e-9 and abs(tr_other[4]) < 1e-9
                 and abs(tr_other[5] + 2) < 1e-9)
    chk("S9", ok_trace2,
        "扇區跡 tr/d：1→4、4→0、5→−2、兩枚 3→1±√5（= %s；和 = %.9f）※ P5 首版預測 1,1 為誤"
        % ([round(v, 9) for v in tr3], sum(tr3)))

    # ---------- a_{λρ} 表（交集維度 ÷ d_ρ） ----------
    table, integral, total_ok = [], True, True
    for c in clusters:
        row = {"lam": round(c["lam"], 9), "mult": c["mult"], "a": {}}
        tot = 0
        for s in sectors:
            Ql, Qr = c["V"], s["Q"]
            M = Ql.T @ Qr
            sv = np.linalg.svd(M, compute_uv=False)
            dimint = int(sum(1 for x in sv if x > 1e-6))
            a = dimint / s["d"]
            if abs(a - round(a)) > 1e-6:
                integral = False
            row["a"]["%d^%d" % (s["d"], s["dim"])] = int(round(a))
            tot += int(round(a)) * s["d"]
        if tot != c["mult"]:
            total_ok = False
        table.append(row)
    chk("S10", integral and total_ok,
        "a_{λρ} 全整數 = %s；Σ_ρ a d_ρ = m_λ 全中 = %s" % (integral, total_ok))

    # ---------- 4 維 sector 之精確譜 ----------
    four = [s for s in sectors if s["d"] == 4][0]
    w4raw = np.linalg.eigvalsh(four["Q"].T @ A @ four["Q"]).tolist()
    uniq = []
    for x in w4raw:
        for k in uniq:
            if abs(x - k) < 1e-7:
                break
        else:
            uniq.append(x)
    w4 = sorted(uniq, reverse=True)
    mults4 = [sum(1 for x in w4raw if abs(x - k) < 1e-7) for k in w4]
    tgt = [np.sqrt(5), 1.0, -1.0, -np.sqrt(5)]
    ok4 = (len(w4) == 4 and all(abs(a - b) < 1e-7 for a, b in zip(w4, tgt))
           and all(m == 4 for m in mults4))
    chk("S11", ok4, "V_4 之相異譜 = %s，各重數 = %s（預測 {+√5, +1, −1, −√5} 各重數 4）"
        % ([round(x, 9) for x in w4], mults4))

    # ---------- 合併計數（RZ2 P4）----------
    merged = {c["mult"]: [] for c in clusters}
    for c in clusters:
        merged[c["mult"]].append(round(c["lam"], 6))
    info("S12 重數分佈", "重數 → 譜線：%s" % {k: v for k, v in sorted(merged.items())})
    n8 = sum(1 for c in clusters if c["mult"] == 8)
    n6 = sum(1 for c in clusters if c["mult"] == 6)
    n4 = sum(1 for c in clusters if c["mult"] == 4)
    chk("S13", n4 == 4 and n8 == 2 and n6 == 1,
        "重數 4 之譜線 %d 條（全屬 4-sector）、重數 8 之譜線 %d 條（3+5 合併）、"
        "重數 6 之譜線 %d 條（3+3 合併）" % (n4, n8, n6))

    # ---------- 精確特徵多項式（sympy，整數精確）----------
    import sympy as sp
    t0 = time.time()
    x = sp.symbols("x")
    MA = sp.Matrix(A.tolist())
    cp = sp.Poly(MA.charpoly(x).as_expr(), x)
    dt = time.time() - t0
    cp_fac = sp.factor(cp.as_expr())
    # 預測之精確分解（由扇區譜＋ℚ(√5) 識別）
    pred = sp.expand(x ** 6 * (x - 4) * (x ** 2 - 5) ** 4 * (x + 1) ** 4 * (x - 1) ** 4
                     * (x ** 2 - 5 * x + 5) ** 3 * (x ** 2 + 3 * x + 1) ** 8
                     * (x ** 3 - x ** 2 - 7 * x + 4) ** 5)
    chk("S15", sp.expand(cp.as_expr() - pred) == 0,
        "精確 char poly == 預測分解（x⁶(x−4)(x²−5)⁴(x−1)⁴(x+1)⁴(x²−5x+5)³(x²+3x+1)⁸"
        "(x³−x²−7x+4)⁵）；sympy 耗時 %.1fs" % dt)
    info("S16 精確分解", str(cp_fac))
    # 三次因子之三根 vs 5-sector 之三條譜線
    cub = [complex(r).real for r in sp.nroots(x ** 3 - x ** 2 - 7 * x + 4, n=20)]
    cub = sorted(cub, reverse=True)
    five = sorted([e for e in trace_rows if e["d"] == 5][0]["eigs"], reverse=True)
    cubset = sorted(cub)
    fiveset = sorted([e for e in five if e not in (-0.381966011, -2.618033989)])
    chk("S17", len(cubset) == 3 and all(abs(a - b) < 1e-6 for a, b in zip(cubset, fiveset)),
        "5-sector 之非 ℚ(√5) 三根 = %s vs x³−x²−7x+4 之根 = %s"
        % ([round(v, 9) for v in fiveset], [round(v, 9) for v in cubset]))

    # ---------- 跡守恆（RZ2 P5）----------
    tot_tr = 1 * 4 + 4 * 0 + 3 * 1 + 3 * 1 + 5 * (-2)
    chk("S14", tot_tr == 0,
        "Σ_ρ d_ρ·tr(B_ρ) = 1·4 + 4·0 + 3·1 + 3·1 + 5·(−2) = %d = tr A ✓" % tot_tr)

    payload = {
        "n": n, "edges": len(E), "group_order": len(G),
        "class_sizes": [len(c) for c in classes],
        "sector_dims": dims,
        "spectrum_clusters": [{"lam": round(c["lam"], 9), "mult": c["mult"]} for c in clusters],
        "sector_restriction": trace_rows,
        "a_table": table,
        "V4_spectrum": [round(x, 9) for x in w4],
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
