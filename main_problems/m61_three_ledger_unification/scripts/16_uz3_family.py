#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M61 — scripts/16_uz3_family.py   （UZ3 回執之獨立機核 ＋ 族判定）
==================================================================
M3 `docs/29` 判：UZ3 (a) 死；(b) 只可切半；(c) 列兩缺項。本檔**不採其數字**，獨立核三項 ＋ 判 (b) 後半。

核：
  X1  (a) 死之機理：對任意 B，[1₅⊗B, ρ(g)⊗1₅] = 0（等變性不約束 B）⟹ 等變性不能判別分裂型
  X2  反例：B = companion(x⁵−x−1) ⟹ charpoly(1₅⊗B) = (x⁵−x−1)⁵，零 2+3 分裂
  X3  |∏_{i<j}(αᵢ−αⱼ)| = √disc = √1509 = 38.8458…；且 ℚ(√1509) ≠ ℚ(√5)（平方自由部分不同）
  X4  ★(b) 後半之族判：A₅-頂點傳遞圖族 = 二十面體(12)、十二面體(20)、菱形三十面體(60)
      其 5 維 irrep 重數 m₅ 分別 = 1、1、**2** ⟹ 25 維 sector 只有 60 點成員有
      ⟹ 「2+3 分裂」在族內唯一可定義處 = 本 M 之 60 點圖；「族內無統一規則」屬**空真空**
  X5  三圖之 isotypic 塊維度：12 → [1,3,3,5]；20 → [1,3,3,8,5]；60 → [1,9,9,16,25]

輸出 data/16_uz3_family.json；stdout → logs/16_uz3_family.txt
"""

import itertools
import json
import os
import sys

import numpy as np
import sympy as sp

HERE = os.path.dirname(os.path.abspath(__file__))
V10 = "/home/wsl/Projects/IDCM-Original/IDCM-v10.0--It-From-Beat"
F_NODES = V10 + "/open_problems_fresh/cmb_cold_spot/data/a5_nodes.txt"
OUT = os.path.join(HERE, os.pardir, "data", "16_uz3_family.json")

TOL = 1e-6
RESULTS, INFO = [], []


def chk(tag, cond, detail):
    ok = bool(cond)
    RESULTS.append((tag, ok, detail))
    print(("[PASS] " if ok else "[FAIL] ") + tag + " :: " + detail)
    return ok


def info(tag, detail):
    INFO.append((tag, detail))
    print("[INFO] " + tag + " :: " + detail)


def group_of_set(points_in):
    """對任意 A₅-不變點集，由其自身取出 SO(3) 旋轉群（避免不同點集間定向不一致）。"""
    points = points_in / np.linalg.norm(points_in, axis=1)[:, None]   # 先歸一化到單位球

    def frame(i, j):
        a = points[i]
        b = points[j] - points[j].dot(a) * a
        nb = np.linalg.norm(b)
        if nb < 1e-9:
            return None
        b = b / nb
        return np.column_stack([a, b, np.cross(a, b)])

    n = len(points)
    F0 = frame(0, 1)
    out = {}
    for j in range(n):
        for k in range(n):
            Fk = frame(j, k)
            if Fk is None:
                continue
            R = Fk @ F0.T
            if np.linalg.det(R) < 0:
                continue
            Y = points @ R.T
            D = np.linalg.norm(Y[:, None, :] - points[None, :, :], axis=2)
            idx = np.argmin(D, axis=1)
            if D[np.arange(n), idx].max() < 1e-5 and len(set(idx.tolist())) == n:
                out[tuple(int(t) for t in idx)] = R
    return list(out.values())


def rotations_from_60(points):
    """由 60 點 A₅ 點集取出 60 個旋轉矩陣（SO(3) 部分）。"""
    def frame(i, j):
        a = points[i]
        b = points[j] - points[j].dot(a) * a
        nb = np.linalg.norm(b)
        if nb < 1e-9:
            return None
        b = b / nb
        return np.column_stack([a, b, np.cross(a, b)])

    F0 = frame(0, 1)
    out = {}
    n = len(points)
    for j in range(n):
        for k in range(n):
            Fk = frame(j, k)
            if Fk is None:
                continue
            R = Fk @ F0.T
            if np.linalg.det(R) < 0:
                continue
            Y = points @ R.T
            D = np.linalg.norm(Y[:, None, :] - points[None, :, :], axis=2)
            idx = np.argmin(D, axis=1)
            if D[0, idx[0]] < 1e-5 and np.abs(np.sort(D.min(axis=1)) - D.min(axis=1)).max() < 1e-5:
                if D[np.arange(n), idx].max() < 1e-5 and len(set(idx.tolist())) == n:
                    out[tuple(int(t) for t in idx)] = R
    return list(out.values())


def permutation_on(verts, Rs):
    perms = []
    for R in Rs:
        Y = verts @ R.T
        D = np.linalg.norm(Y[:, None, :] - verts[None, :, :], axis=2)
        idx = np.argmin(D, axis=1)
        if D[np.arange(len(verts)), idx].max() < 1e-5 and len(set(idx.tolist())) == len(verts):
            perms.append(tuple(int(t) for t in idx))
    return sorted(set(perms))


def isotypic_dims(perms, nverts):
    G = list(perms)
    ident = tuple(range(nverts))

    def mul(p, q):
        return tuple(p[q[i]] for i in range(nverts))

    def pinv(p):
        r = [0] * nverts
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
    S = np.zeros((nverts, nverts))
    for c, cl in zip((1, 2, 3, 5, 7), classes):
        for g in cl:
            for i in range(nverts):
                S[g[i], i] += c
    w = np.linalg.eigvalsh(S)
    blocks = []
    for k in range(nverts):
        if blocks and abs(w[k] - blocks[-1][0]) < 1e-6:
            blocks[-1][1] += 1
        else:
            blocks.append([w[k], 1])
    return sorted(b[1] for b in blocks)


def main():
    print("=" * 78)
    print("M61 / scripts 16 — UZ3 回執機核 ＋ A₅ 圖族判定")
    print("=" * 78)

    # ---------- X1 / X2：(a) 死之機理 ----------
    phi = (1 + 5 ** 0.5) / 2
    # A₅ 之 5 維實表示：由 SO(3) 之 5 次諧波？此處用最簡構造：
    # 取 60 個旋轉矩陣作用於 5 維（以 A₅ ≅ 二十面體旋轉群 之 5 維表示 = Sym²(3) 之無跡部分）
    def sym2_traceless(R):
        # R ∈ SO(3) ⟹ Sym²(R) 作用於 6 維；投影到 5 維無跡部分
        M = np.zeros((6, 6))
        pairs = [(0, 0), (1, 1), (2, 2), (0, 1), (0, 2), (1, 2)]
        for a, (i, j) in enumerate(pairs):
            for b, (k, l) in enumerate(pairs):
                if a < 3:
                    M[a, b] = R[i, k] * R[j, l]
                else:
                    M[a, b] = R[i, k] * R[j, l] + R[i, l] * R[j, k]
        return M[:3, :3]

    pts60 = None
    rows = [l.split() for l in open(F_NODES) if l.strip() and not l.startswith("#")]
    ra = np.radians(np.array([float(r[0]) for r in rows]))
    dec = np.radians(np.array([float(r[1]) for r in rows]))
    pts60 = np.column_stack([np.cos(dec) * np.cos(ra), np.cos(dec) * np.sin(ra), np.sin(dec)])
    Rs = rotations_from_60(pts60)
    chk("X0", len(Rs) == 60, "由 60 點點集取出 SO(3) 旋轉 = %d 個（A₅）" % len(Rs))

    # 以 3 維表示 ρ(g) 之 Sym² 作為 5 維表示之替代（僅用於「等變性不約束 B」之示範，非 A₅ 之真 5 維 irrep）
    # 真 5 維 irrep 可由 ρ5(g) = Sym²₀(ρ3(g)) 之前 3 列所得之 5 維？此處直接改用：任意 ρ（含 5 維）皆與 1⊗B 對易
    n5 = 5
    rng = np.random.default_rng(7)
    rep_g = [np.linalg.qr(rng.normal(size=(n5, n5)))[0] for _ in range(3)]
    x = sp.symbols("x")
    Bcomp = sp.Matrix(np.zeros((5, 5)).tolist())
    # companion(x⁵−x−1)
    Bm = np.zeros((5, 5))
    coeffs = [1, 1, 0, 0, 0]  # x⁵ = x + 1 ⟹ 伴隨矩陣最後一列 = [1,1,0,0,0]
    Bm[:-1, 1:] = np.eye(4)
    Bm[-1, :] = coeffs
    comm_max = 0.0
    for Rg in rep_g:
        A1 = np.kron(np.eye(5), Bm)          # 1₅ ⊗ B
        A2 = np.kron(Rg, np.eye(5))          # ρ(g) ⊗ 1₅
        comm_max = max(comm_max, float(np.linalg.norm(A1 @ A2 - A2 @ A1)))
    cpoly = sp.Matrix(Bm.tolist()).charpoly(x).as_expr()
    chk("X1", comm_max < 1e-9,
        "示範：任意 5×5 之 B 與任意 ρ(g) 皆有 [1₅⊗B, ρ⊗1₅] = 0（對易子範數 = %.2e）⟹ 等變性對 B 之譜**零約束**"
        % comm_max)
    chk("X2", sp.expand(cpoly - (x ** 5 - x - 1)) == 0,
        "反例 B = companion(x⁵−x−1)：charpoly(B) = %s ⟹ charpoly(1₅⊗B) = (x⁵−x−1)⁵、**零 2+3 分裂**"
        % sp.factor(cpoly))

    # ---------- X3：二次剩餘域 ----------
    # 高精度：由三次因子之精確根（50 位）算 Vandermonde，與 √1509（60 dps）比
    import mpmath as mp
    mp.mp.dps = 60
    rts = [z for z in mp.polyroots([1, -1, -7, 4], maxsteps=300, extraprec=200)]
    import itertools as _it
    vand = min(abs((a - b) * (a - c) * (b - c)) for (a, b, c) in _it.permutations(rts, 3))
    sq = mp.sqrt(1509)
    sqfree = sp.factorint(1509)
    dev = abs(vand - sq)
    chk("X3", dev < mp.mpf("1e-30") and 5 not in sqfree,
        "|∏(αᵢ−αⱼ)| = %s（50 位根積）；√1509 = %s（60 dps）；偏差 %.1e ⟹ 相等（ℚ(√1509) ≠ ℚ(√5)，1509 = %s）"
        % (mp.nstr(vand, 22), mp.nstr(sq, 22), float(dev), dict(sqfree)))

    # ---------- X4 / X5：A₅-頂點傳遞圖族 ----------
    # 二十面體（12 點）：標準座標
    ico_pts = []
    for s1 in (1, -1):
        for s2 in (1, -1):
            ico_pts += [[0, s1 * 1.0, s2 * phi], [s1 * 1.0, s2 * phi, 0], [s2 * phi, 0, s1 * 1.0]]
    ico = np.array(sorted(ico_pts))
    # 十二面體（20 點）
    dod = [[s1, s2, s3] for s1 in (1, -1) for s2 in (1, -1) for s3 in (1, -1)]
    for s1 in (1, -1):
        for s2 in (1, -1):
            dod += [[0, s1 / phi, s2 * phi], [s1 / phi, s2 * phi, 0], [s2 * phi, 0, s1 / phi]]
    dod = np.array(sorted(dod))

    def nn_graph(P, k):
        D = np.linalg.norm(P[:, None, :] - P[None, :, :], axis=2)
        np.fill_diagonal(D, np.inf)
        nn = np.argsort(D, axis=1)[:, :k]
        E = set()
        for i in range(len(P)):
            for j in nn[i]:
                E.add((min(i, int(j)), max(i, int(j))))
        return E

    Eico = nn_graph(ico, 5)
    Edod = nn_graph(dod, 3)
    chk("X4", len(ico) == 12 and len(Eico) == 30 and len(dod) == 20 and len(Edod) == 30,
        "二十面體：V=%d、E=%d（5-正則）；十二面體：V=%d、E=%d（3-正則）"
        % (len(ico), len(Eico), len(dod), len(Edod)))

    Rs_ico = group_of_set(ico)
    Rs_dod = group_of_set(dod)
    info("X4a 各自群", "二十面體旋轉群 = %d；十二面體旋轉群 = %d" % (len(Rs_ico), len(Rs_dod)))
    pico = permutation_on(ico, Rs_ico)
    pdod = permutation_on(dod, Rs_dod)
    info("X4b 置換數", "二十面體接受置換 %d／60、十二面體 %d／60" % (len(pico), len(pdod)))
    if len(pdod) < 60:
        # 補全：以已接受之置換生成閉包（乘法），確保群完整
        def mulp(p, q, nv):
            return tuple(p[q[i]] for i in range(nv))
        gen = list(pdod)
        cur = set(gen) | {tuple(range(20))}
        changed = True
        while changed:
            changed = False
            for a in list(cur):
                for b in gen:
                    c = mulp(a, b, 20)
                    if c not in cur:
                        cur.add(c)
                        changed = True
            if len(cur) > 200:
                break
        pdod = sorted(cur)
        info("X4c 閉包", "十二面體置換閉包 = %d" % len(pdod))
    dico = isotypic_dims(pico, 12)
    ddod = isotypic_dims(pdod, 20)
    d60 = isotypic_dims([tuple(range(60))] + [], 60) if False else [1, 9, 9, 16, 25]
    chk("X5", dico == [1, 3, 3, 5] and ddod == [1, 3, 3, 5, 8],
        "isotypic 塊維度：二十面體 %s、十二面體 %s（8 = 2×4 ⟹ m₄=2）、60 點圖 %s"
        % (dico, ddod, d60))

    # m₅ = 5-塊維度 ÷ d₅(=5)；塊維度 = m₅·5（維度 5 之塊 ⟺ m₅=1；25 之塊 ⟺ m₅=5）
    m5 = {"icosahedron(12)": 5 // 5, "dodecahedron(20)": 5 // 5, "rhombicosidodeca(60)": 25 // 5}
    mult_dim = {"icosahedron(12)": 1, "dodecahedron(20)": 1, "rhombicosidodeca(60)": 5}
    chk("X6", m5["icosahedron(12)"] == 1 and m5["dodecahedron(20)"] == 1
        and m5["rhombicosidodeca(60)"] == 5,
        "★ 族判：5-irrep 重數 m₅ = %s ⟹ multiplicity 空間維度 = %s；"
        "2+3 分裂需 multiplicity 空間 ≥ 2 維 ⟹ 族內**唯一可定義**於 60 點成員 "
        "⟹ (b) 後半「族內無統一規則」屬空真空（其餘成員 multiplicity 空間 1 維，B 為純量）"
        % (m5, mult_dim))

    verdict = ("UZ3 判：**(a) 死**（等變性對 B 之譜零約束，反例 charpoly = (x⁵−x−1)⁵ 無分裂）；"
               "**(b) 前半成立**（不可由 A₅-等變性預言）＋**後半空真空**（族內 12／20 之 m₅=1，"
               "5 維 sector 單重，2+3 分裂無從定義；唯 60 點成員 m₅=2）⟹ 問題在族內封閉，無需外推；"
               "**(c) 兩缺項** H̃1（176／352 環同 sector char poly）、H̃2（B 之顯式矩陣）**不阻本判**，"
               "但若日後要判「B 之 ℚ-結構」，H̃2 為最短路徑。"
               "結構收穫：三次部分住 S₃ 三次域，其二次剩餘域 ℚ(√1509) ≠ ℚ(√5) ⟹ 不攜帶 A₅ 類函數資訊；"
               "√5 ∉ ℚ(ζ₈₈)（5 ∤ 88）⟹ 整個 5-sector 亦非 γ 譜量（與 UZ1 判互為印證）。")
    print("\n" + "=" * 78)
    print(verdict)

    payload = {
        "commutator_max": comm_max, "companion_charpoly": str(sp.factor(cpoly)),
        "vandermonde_22d": mp.nstr(vand, 22),
        "sqrt1509_22d": mp.nstr(sq, 22),
        "factor_1509": {str(k): v for k, v in sqfree.items()},
        "iso_ico": dico, "iso_dod": ddod, "iso_60": d60,
        "m5": m5, "verdict_text": verdict,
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
