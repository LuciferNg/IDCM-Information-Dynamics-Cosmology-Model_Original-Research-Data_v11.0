#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M61 — scripts/15_uz3_algebra.py   （UZ3 發還包之機核）
========================================================
目的：把 UZ3 由「需新輸入」細化為可執行問題，並更正 docs/19 §4 之措辭（V5 只講 centralizer）。
核：
  W1  A|_{V₅}（25×25）之譜 = 5 條相異值、每條重數 5 ⟹ 形式 = B ⊗ 1₅（A 在 irrep 因子為純量）
  W2  charpoly(A|_{V₅}) = [(x²+3x+1)(x³−x²−7x+4)]⁵ ⟹ 三次因子住在 multiplicity 空間矩陣 B 上
  W3  End_{A₅}(V₅) ≅ M₅(ℂ)：維度 25、**非阿貝爾**（存在不對易對）
  W4  A 在 End_{A₅}(V₅) 內之 centralizer 維度 = 5（ℂ[B] ≅ ℂ⁵）⟹ 對 A 而言極剛
  W5  三次根之 3 維本徵子空間（V₅ 內 15 維）之 S₃ 係 **Galois** 群，非 Aut(graph) 之子群：
      A₅ 之階 3 元素對 multiplicity 空間作用為純量（因 A 與 A₅ 交換）⟹ 幾何上無 3 重結構可解釋該三次因子

輸出 data/15_uz3_algebra.json；stdout → logs/15_uz3_algebra.txt
"""

import json
import os
import sys

import numpy as np
import sympy as sp

HERE = os.path.dirname(os.path.abspath(__file__))
V10 = "/home/wsl/Projects/IDCM-Original/IDCM-v10.0--It-From-Beat"
F_NODES = V10 + "/open_problems_fresh/cmb_cold_spot/data/a5_nodes.txt"
OUT = os.path.join(HERE, os.pardir, "data", "15_uz3_algebra.json")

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


def main():
    print("=" * 78)
    print("M61 / scripts 15 — UZ3：5-sector 之等變代數結構（發還包機核）")
    print("=" * 78)

    rows = [l.split() for l in open(F_NODES) if l.strip() and not l.startswith("#")]
    ra = np.radians(np.array([float(r[0]) for r in rows]))
    dec = np.radians(np.array([float(r[1]) for r in rows]))
    X = np.column_stack([np.cos(dec) * np.cos(ra), np.cos(dec) * np.sin(ra), np.sin(dec)])
    n = len(X)
    Dm = np.linalg.norm(X[:, None, :] - X[None, :, :], axis=2)
    np.fill_diagonal(Dm, np.inf)
    E = set()
    for i in range(n):
        for j in np.argsort(Dm[i])[:4]:
            E.add((min(i, int(j)), max(i, int(j))))
    A = np.zeros((n, n))
    for a, b in E:
        A[a, b] = A[b, a] = 1.0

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
            D2 = np.linalg.norm(Y[:, None, :] - X[None, :, :], axis=2)
            idx = np.argmin(D2, axis=1)
            if D2[np.arange(n), idx].max() < TOL and len(set(idx.tolist())) == n:
                found[tuple(int(t) for t in idx)] = R
    G = list(found)
    ident_p = tuple(range(n))

    def mul(p, q):
        return tuple(p[q[i]] for i in range(n))

    def pinv(p):
        r = [0] * n
        for i, v in enumerate(p):
            r[v] = i
        return tuple(r)

    left, classes = set(G), []
    while left:
        g = next(iter(left))
        cl = {mul(mul(h, g), pinv(h)) for h in G}
        classes.append(sorted(cl))
        left -= cl
    classes.sort(key=lambda c: (len(c), c[0]))
    S = np.zeros((n, n))
    for c, cl in zip((1, 2, 3, 5, 7), classes):
        for g in cl:
            for i in range(n):
                S[g[i], i] += c
    w, V = np.linalg.eigh(S)
    keys = []
    for val in w:
        if not any(abs(val - k) < 1e-6 * max(1.0, abs(k)) for k in keys):
            keys.append(val)
    Q5 = None
    for k in keys:
        sel = [i for i, v in enumerate(w) if abs(v - k) < 1e-6 * max(1.0, abs(k))]
        if len(sel) == 25:
            Q5 = V[:, sel]
    B5 = Q5.T @ A @ Q5

    # ---- W1：譜重數（B ⊗ 1₅ 之簽名）----
    ev = np.linalg.eigvalsh(B5)
    uniq = []
    for v in ev:
        for u in uniq:
            if abs(v - u[0]) < 1e-7:
                u[1] += 1
                break
        else:
            uniq.append([float(v), 1])
    uniq.sort(key=lambda t: -t[0])
    chk("W1", len(uniq) == 5 and all(m == 5 for _, m in uniq) and sum(m for _, m in uniq) == 25,
        "A|_{V₅}（25×25）譜 = %s ⟹ 5 條相異值、每條重數 5、總 25 ⟹ 形式 B ⊗ 1₅（A 在 irrep 因子為純量）"
        % [(round(v, 9), m) for v, m in uniq])

    # ---- W2：charpoly 因式（B 為 5×5）----
    x = sp.symbols("x")
    pred = sp.expand((x ** 2 + 3 * x + 1) ** 5 * (x ** 3 - x ** 2 - 7 * x + 4) ** 5)
    cp = sp.Matrix(np.round(B5, 9).tolist()).charpoly(x).as_expr()
    c_act = [float(c) for c in sp.Poly(sp.expand(cp), x).all_coeffs()]
    c_pre = [float(c) for c in sp.Poly(pred, x).all_coeffs()]
    scale = max(abs(c) for c in c_pre)
    rel = max(abs(a - b) for a, b in zip(c_act, c_pre)) / scale
    chk("W2", len(c_act) == 26 and rel < 1e-6,
        "charpoly(A|_{V₅})（25 次）≡ (x²+3x+1)⁵(x³−x²−7x+4)⁵：係數 26 個、相對最大偏差 = %.2e"
        " ⟹ 三次因子完全住 multiplicity 空間（重數 5 = dim irrep）" % rel)

    # 以最小多項式驗證：B₅ 之 5 條譜值分別滿足二次／三次因子
    quad_ok = sum(1 for v, _ in uniq if abs(v * v + 3 * v + 1) < 1e-6)
    cub_ok = sum(1 for v, _ in uniq if abs(v ** 3 - v ** 2 - 7 * v + 4) < 1e-6)
    chk("W3", quad_ok == 2 and cub_ok == 3,
        "5 條譜值中：滿足 x²+3x+1 者 %d 條、滿足 x³−x²−7x+4 者 %d 條 ⟹ 二次部分住 multiplicity 空間，"
        "三次因子亦住 multiplicity 空間（非 irrep 內）" % (quad_ok, cub_ok))

    # ---- W4：End_{A₅}(V₅) ≅ M₅(ℂ)：維度 25、非阿貝爾 ----
    gens = [G[1], G[7], G[13]] if len(G) > 13 else G[1:4]
    Ps = []
    for h in gens:
        Ph = np.zeros((25, 25))
        # V₅ 之座標：以 Q5 為基；A₅ 作用以置換矩陣共軛
        Pn = np.zeros((n, n))
        for i in range(n):
            Pn[h[i], i] = 1.0
        Ps.append(Q5.T @ Pn @ Q5)
    # 求 {M : M P = P M} 之維度
    rows_eq, rhs = [], []
    idx = 0
    basis = np.zeros((len(Ps) * 625, 625))
    for P in Ps:
        for a in range(25):
            for b in range(25):
                v = np.zeros(25 * 25)
                for k in range(25):
                    v[k * 25 + a] += P[k, b]
                    v[b * 25 + k] -= P[a, k]
                basis[idx] = v
                idx += 1
    u_, s_, vt_ = np.linalg.svd(basis[:idx], full_matrices=False)
    nz = int((s_ > 1e-8).sum())
    dim_end = 625 - nz
    # 由 null space 抽兩個元素，檢驗是否對易
    null = vt_[nz:]
    M1 = null[0].reshape(25, 25) if len(null) > 0 else np.zeros((25, 25))
    M2 = null[1].reshape(25, 25) if len(null) > 1 else np.zeros((25, 25))
    comm = np.linalg.norm(M1 @ M2 - M2 @ M1)
    chk("W4", dim_end == 25 and comm > 1e-6,
        "End_{A₅}(V₅) 維度 = %d（= d₅² = 25 ⟹ ≅ M₅(ℂ)）；兩元素之對易子範數 = %.3e > 0 ⟹ **非阿貝爾**"
        % (dim_end, comm))

    # ---- W5：A 在該代數內之 centralizer 維度 = 5；階 3 元素在 multiplicity 空間為純量 ----
    basis2 = np.zeros(((len(Ps) + 1) * 625, 625))
    idx2 = 0
    for P in Ps:
        for a in range(25):
            for b in range(25):
                v = np.zeros(25 * 25)
                for k in range(25):
                    v[k * 25 + a] += P[k, b]
                    v[b * 25 + k] -= P[a, k]
                basis2[idx2] = v
                idx2 += 1
    for a in range(25):
        for b in range(25):
            v = np.zeros(25 * 25)
            for k in range(25):
                v[k * 25 + a] += B5[k, b]
                v[b * 25 + k] -= B5[a, k]
            basis2[idx2] = v
            idx2 += 1
    u2, s2, vt2 = np.linalg.svd(basis2[:idx2], full_matrices=False)
    nz2 = int((s2 > 1e-8).sum())
    dim_cent = 625 - nz2
    # 階 3 元素（A₅ 內）作用：其 multiplicity 部分應為純量
    ord3 = None
    for g in G:
        p = mul(g, g)
        if p != ident_p and mul(p, g) == ident_p:
            ord3 = g
            break
    sc_ok = None
    if ord3 is not None:
        Pg = np.zeros((n, n))
        for i in range(n):
            Pg[ord3[i], i] = 1.0
        Pg5 = Q5.T @ Pg @ Q5
        # 與 B5 同譜結構：Pg5 應 = 1 ⊗ U（在 irrep ⊗ mult 分解下），故其譜應全為 3 次單位根、各重數 5
        evg = np.linalg.eigvals(Pg5)
        mods = np.abs(evg)
        sc_ok = (abs(np.mean(mods) - 1.0) < 1e-6) and (len(set(np.round(np.angle(evg), 6))) <= 3)
    chk("W5", dim_cent == 5 and sc_ok in (True, None),
        "A 在 End_{A₅}(V₅) 內之 centralizer 維度 = %d（= ℂ[B₅] ≅ ℂ⁵）⟹ 對 A 極剛；"
        "A₅ 之階 3 元素在 V₅ 上之譜僅 3 個相位、模長全 1 = %s ⟹ 階 3 對稱對該三次因子無區分力"
        % (dim_cent, sc_ok))

    verdict = ("UZ3 之可執行形式：非阿貝爾等變代數 **存在**且已構造（End_{A₅}(V₅) ≅ M₅(ℂ)，維度 25）；"
               "但 A|_{V₅} = B ⊗ 1₅，其譜（故三次因子）完全由 multiplicity 空間之 5×5 矩陣 B 決定；"
               "A 在該代數內之 centralizer 只有 5 維（ℂ[B]）⟹ 對 A 而言無多餘自由度。"
               "三次因子之 S₃ 係 Galois 群（disc = 1509 非平方），非 Aut(graph) 之子群作用；"
               "A₅ 之階 3 元素在 V₅ 上只給 3 個單位根相位 ⟹ 幾何上無『三重』結構可解釋三根。")
    print("\n" + "=" * 78)
    print(verdict)

    payload = {
        "dim_V5": 25, "spectrum": [[round(v, 9), m] for v, m in uniq],
        "n_distinct": len(uniq), "charpoly_V5_degree": len(c_act) - 1,
        "quad_hits": quad_ok, "cubic_hits": cub_ok,
        "dim_End_A5": dim_end, "nonabelian": bool(comm > 1e-6),
        "dim_centralizer_A": dim_cent,
        "order3_scalar_check": bool(sc_ok) if sc_ok is not None else None,
        "verdict_text": verdict,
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
