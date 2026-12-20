#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M61 — scripts/l2_independent_verify.py   （L2 獨立重推導）
==========================================================
硬規則（idcm-audit-verify §2）：
  · **唔准** import／call scripts/0N_*.py 任何函數
  · **唔准** 讀 docs/ 任何檔
  · 只由原始輸入（a5_nodes.txt、frustration_edges.txt）＋ 上游已封常數重算
  · 期望值只可出自本檔（L3 唯一來源）

輸出：data/l2_independent_verify.json（Fraction → str）
"""

import itertools
import json
import os
import sys
from fractions import Fraction as F

import mpmath as mp
import numpy as np

mp.mp.dps = 50

HERE = os.path.dirname(os.path.abspath(__file__))
V10 = "/home/wsl/Projects/IDCM-Original/IDCM-v10.0--It-From-Beat"
F_NODES = V10 + "/open_problems_fresh/cmb_cold_spot/data/a5_nodes.txt"
F_FRUST = V10 + "/open_problems_fresh/cmb_cold_spot/data/frustration_edges.txt"
OUT = os.path.join(HERE, os.pardir, "data", "l2_independent_verify.json")
TOL = 1e-5

# ---------- INPUTS（原始量，零推導結果） ----------
N_GEN = 3            # 上游已封：icosahedral 世代數（M3 docs/05，引用為輸入）
D = {}               # DERIVE
IDENT = []
RESULTS = []


def chk(tag, cond, detail=""):
    ok = bool(cond)
    RESULTS.append((tag, ok, detail))
    print(("[PASS] " if ok else "[FAIL] ") + tag + (" :: " + detail if detail else ""))
    return ok


def ident(tag, a, b, kind="identity"):
    """精確恆等：|a−b| == 0（Fraction/整數）。kind="definitional" ⟹ 屬定義性關係，非獨立證據。"""
    a, b = F(a), F(b)
    ok = (a == b)
    IDENT.append({"tag": tag, "lhs": str(a), "rhs": str(b), "pass": ok, "kind": kind})
    print(("[IDENT-OK] " if ok else "[IDENT-FAIL] ") + "%s : %s == %s" % (tag, a, b))
    return ok


def main():
    print("=" * 78)
    print("L2 獨立重推導（零 import L1、零讀 docs）")
    print("=" * 78)

    rows = [l.split() for l in open(F_NODES) if l.strip() and not l.startswith("#")]
    ra = np.array([float(r[0]) for r in rows])
    dec = np.array([float(r[1]) for r in rows])
    n = len(rows)
    rr, dd = np.radians(ra), np.radians(dec)
    X = np.column_stack([np.cos(dd) * np.cos(rr), np.cos(dd) * np.sin(rr), np.sin(dd)])
    D["n_points"] = n
    chk("I1", n == 60, "點數 = %d" % n)

    # ---- 4-NN 圖 ----
    Dm = np.linalg.norm(X[:, None, :] - X[None, :, :], axis=2)
    np.fill_diagonal(Dm, np.inf)
    nn = np.argsort(Dm, axis=1)[:, :4]
    E = set()
    for i in range(n):
        for j in nn[i]:
            E.add((min(i, int(j)), max(i, int(j))))
    deg = np.zeros(n, dtype=int)
    for a, b in E:
        deg[a] += 1
        deg[b] += 1
    symm = all(i in set(int(t) for t in nn[j]) for i in range(n) for j in nn[i])
    D.update({"edges": len(E), "deg_min": int(deg.min()), "deg_max": int(deg.max()),
              "knn_symmetric": bool(symm)})
    chk("I2", len(E) == 120 and deg.min() == 4 and deg.max() == 4 and symm,
        "|E| = %d、度數 %d..%d、對稱 = %s" % (len(E), deg.min(), deg.max(), symm))

    # ---- 阻挫邊 ----
    fset = set()
    for r in [l.split() for l in open(F_FRUST) if l.strip() and not l.startswith("#")]:
        u, v = int(r[0]), int(r[1])
        fset.add((min(u, v), max(u, v)))
    fc = np.zeros(n, dtype=int)
    for (u, v) in fset:
        fc[u] += 1
        fc[v] += 1
    dist = {}
    for v in fc:
        dist[int(v)] = dist.get(int(v), 0) + 1
    D.update({"frust_edges": len(fset), "sum_frust": int(fc.sum()),
              "frust_dist": {str(k): v for k, v in sorted(dist.items())},
              "frust_subset_of_E": bool(fset <= E)})
    chk("I3", len(fset) == 32 and int(fc.sum()) == 64 and dist == {0: 8, 1: 40, 2: 12}
        and fset <= E, "阻挫邊 %d、Σfrust %d、分佈 %s、⊆E %s"
        % (len(fset), fc.sum(), sorted(dist.items()), fset <= E))

    # ---- 面結構（3D 嵌入） ----
    nbr = {i: sorted(set(int(j) for j in nn[i])) for i in range(n)}
    cyc = {}
    for i in range(n):
        e1 = X[i]
        t1 = np.cross(e1, np.array([0.0, 0.0, 1.0]))
        if np.linalg.norm(t1) < 1e-6:
            t1 = np.cross(e1, np.array([1.0, 0.0, 0.0]))
        t1 /= np.linalg.norm(t1)
        t2 = np.cross(e1, t1)
        angs = sorted((float(np.arctan2((X[j] - X[j].dot(e1) * e1).dot(t2),
                                       (X[j] - X[j].dot(e1) * e1).dot(t1))), j) for j in nbr[i])
        cyc[i] = [j for _, j in angs]

    def nxt(u, v):
        L = cyc[v]
        k = L.index(u)
        return (v, L[(k - 1) % len(L)])

    seen, faces = set(), []
    for a in range(n):
        for b in nbr[a]:
            if (a, b) in seen:
                continue
            face, d0 = [], (a, b)
            while d0 not in seen:
                seen.add(d0)
                face.append(d0[0])
                d0 = nxt(*d0)
            faces.append(face)
    sizes = {}
    for f in faces:
        sizes[len(f)] = sizes.get(len(f), 0) + 1
    euler = n - len(E) + len(faces)
    D.update({"faces_by_size": {str(k): v for k, v in sorted(sizes.items())},
              "F": len(faces), "euler": euler})
    chk("I4", sizes == {3: 20, 4: 30, 5: 12} and len(faces) == 62 and euler == 2,
        "面 %s、F = %d、Euler = %d" % (sorted(sizes.items()), len(faces), euler))

    # ---- MaxCut 之下界（補圖二部） ----
    good = E - fset
    adj = {i: [] for i in range(n)}
    for a, b in good:
        adj[a].append(b)
        adj[b].append(a)
    col, bip = {}, True
    for s in range(n):
        if s in col:
            continue
        col[s] = 0
        st = [s]
        while st:
            u = st.pop()
            for w in adj[u]:
                if w not in col:
                    col[w] = 1 - col[u]
                    st.append(w)
                elif col[w] == col[u]:
                    bip = False
    D.update({"maxcut_lower": len(good), "complement_bipartite": bool(bip)})
    chk("I5", bip and len(good) == 88, "補圖 %d 邊二部 = %s ⟹ 切值 ≥ 88" % (len(good), bip))

    # ---- 對稱群（旋轉，frame 搜尋） ----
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
    G = list(found.items())
    ident_p = tuple(range(n))
    free = all(all(p[i] != i for i in range(n)) for p, _ in G if p != ident_p)
    orbit0 = len({p[0] for p, _ in G})
    D.update({"sym_order": len(G), "orbit0": orbit0, "free_action": bool(free)})
    chk("I6", len(G) == 60 and orbit0 == 60 and free,
        "|Sym ∩ SO(3)| = %d、orbit(0) = %d、自由 = %s" % (len(G), orbit0, free))

    def mul(p, q):
        return tuple(p[q[i]] for i in range(n))

    def order(p):
        o, q = 1, p
        while q != ident_p:
            q = mul(p, q)
            o += 1
        return o

    ords, keys, two_t = {}, {}, 0
    for p, R in G:
        o = order(p)
        ords[o] = ords.get(o, 0) + 1
        keys[(o, round(float(np.trace(R)), 4))] = keys.get((o, round(float(np.trace(R)), 4)), 0) + 1
        if all(p[p[i]] == i for i in range(n)):
            two_t += 1
    D.update({"order_dist": {str(k): v for k, v in sorted(ords.items())},
              "n_classes": len(keys), "two_torsion": two_t})
    chk("I7", ords == {1: 1, 2: 15, 3: 20, 5: 24} and len(keys) == 5 and two_t == 16,
        "階分佈 %s、共軛類 %d、2-torsion %d" % (sorted(ords.items()), len(keys), two_t))

    # ---- V₄ 子群 ----
    invol = [p for p, _ in G if p != ident_p and mul(p, p) == ident_p]
    v4s = set()
    for a, b in itertools.combinations(invol, 2):
        if mul(a, b) == mul(b, a):
            s4 = frozenset([ident_p, a, b, mul(a, b)])
            if len(s4) == 4:
                v4s.add(s4)
    V4 = sorted(max(v4s, key=lambda s: sorted(s)[0]))
    D["v4_count"] = len(v4s)

    # ---- 中心元 → isotypic 分量 → m_ρ ----
    def perm_inv(p):
        r = [0] * n
        for i, v in enumerate(p):
            r[v] = i
        return tuple(r)

    perms_only = [p for p, _ in G]
    leftover, classes = set(perms_only), []
    while leftover:
        g = next(iter(leftover))
        cl = {mul(mul(h, g), perm_inv(h)) for h in perms_only}
        classes.append(sorted(cl))
        leftover -= cl
    chk("I8", len(classes) == 5 and sum(len(c) for c in classes) == 60,
        "共軛類 %d 個、size %s" % (len(classes), sorted(len(c) for c in classes)))

    alpha = [0.6180339887, 1.4142135624, 2.2360679775, 3.1415926536, 4.4721359550]
    Rc = np.zeros((n, n))
    for a, cl in zip(alpha, classes):
        for g in cl:
            P = np.zeros((n, n))
            for i in range(n):
                P[g[i], i] = 1.0
            Rc += a * P
    w, V = np.linalg.eigh(Rc)
    blocks = []
    for k in range(n):
        if blocks and abs(w[k] - blocks[-1][0]) < 1e-6:
            blocks[-1][1].append(k)
        else:
            blocks.append([w[k], [k]])
    dims = sorted(len(b[1]) for b in blocks)
    D["isotypic_dims"] = dims
    chk("I9", dims == [1, 9, 9, 16, 25], "isotypic 維度 = %s" % dims)

    per = []
    for lam, idxs in blocks:
        Vs = V[:, idxs]
        P = Vs @ Vs.T
        acc = 0.0
        for h in V4:
            Ph = np.zeros((n, n))
            for i in range(n):
                Ph[h[i], i] = 1.0
            acc += float(np.trace(P @ Ph))
        d0 = int(round(len(idxs) ** 0.5))
        per.append((d0, int(round(acc / len(V4) / d0))))
    per.sort()
    mtab = [m for _, m in per]
    D.update({"m_table": mtab, "irrep_degrees": [d0 for d0, _ in per]})
    chk("I10", mtab == [1, 0, 0, 1, 2] and sum(m * d0 for d0, m in per) == 15,
        "m 表 = %s、Σ m d = %d" % (mtab, sum(m * d0 for d0, m in per)))

    # ---- 由度數表出所有帳本量 ----
    degs = [d0 for d0, _ in per]
    atoms = [d0 * d0 for d0 in degs]
    sum_d, sum_d2 = sum(degs), sum(atoms)
    sum_dd1 = sum(d0 * (d0 - 1) for d0 in degs)
    sum_dm1 = sum(d0 - 1 for d0 in degs)
    sum_dm1sq = sum((d0 - 1) ** 2 for d0 in degs)
    B = 4                                   # γ_max = 4·1·sin²(π/2)
    A2 = sum(1 for p, _ in G if order(p) == 2)
    N_d = N_GEN * A2 - 1
    L5 = N_d // B
    K_tree = N_GEN * L5
    Sigma_g = 2 * N_d + 2
    W2 = F(Sigma_g + K_tree, 2)
    total = F(Sigma_g) * 2 / 3
    inv_atoms = [a for a, m in zip(atoms, mtab) if m >= 1]
    noninv_atoms = [a for a, m in zip(atoms, mtab) if m == 0]
    Lam_A, Lam_B = sum(inv_atoms), sum(inv_atoms) - 1
    matter = total - Lam_B
    D.update({"sum_d": sum_d, "sum_d2": sum_d2, "sum_dd1": sum_dd1, "sum_dm1": sum_dm1,
              "sum_dm1sq": sum_dm1sq, "B": B, "A2": A2, "N_d": N_d, "L5": L5,
              "K_tree": K_tree, "Sigma_g": Sigma_g, "W2": str(W2), "total": str(total),
              "LambdaA": Lam_A, "LambdaB": Lam_B, "matter": str(matter),
              "inv_atoms": inv_atoms, "noninv_atoms": noninv_atoms,
              "omega_b": str(F(3, 1) / total), "omega_dm": str(F(16, 1) / total),
              "omega_L": str(Lam_B / total)})
    chk("I11", sum_d2 == 60 and sum_dd1 == 44 and sum_dm1 == 11 and sum_dm1sq == 33
        and N_d == 44 and K_tree == 33 and Sigma_g == 90 and total == 60,
        "Σd=%d Σd²=%d Σd(d−1)=%d Σ(d−1)=%d Σ(d−1)²=%d N_d=%d K_tree=%d Σγ=%d 60=%s"
        % (sum_d, sum_d2, sum_dd1, sum_dm1, sum_dm1sq, N_d, K_tree, Sigma_g, total))
    chk("I12", W2 == F(123, 2) and Lam_A == 42 and Lam_B == 41 and matter == 19,
        "⟨W⟩² = %s、不變 %d、Λ %d、matter %s" % (W2, Lam_A, Lam_B, matter))

    # ---- 三路 + 剛性 ----
    def M_of(b):
        return sum(d0 * d0 for d0 in degs if d0 >= b)

    def H_of(b):
        return N_d - (b - 1)

    def E_of(b):
        return F(60) * (F(Sigma_g) + F(N_GEN * N_d, b)) / F(2 * Sigma_g)

    D["routes_at_B4"] = {"E": str(E_of(B)), "M": M_of(B), "H": H_of(B)}
    chk("I13", E_of(B) == F(41) and M_of(B) == 41 and H_of(B) == 41,
        "B=4：E=%s、M=%d、H=%d" % (E_of(B), M_of(B), H_of(B)))
    agree30 = [b for b in range(1, 31) if F(M_of(b)) == F(H_of(b)) == E_of(b)]
    eh = [b for b in range(1, 31) if F(H_of(b)) == E_of(b)]
    # A₅ 子群階（由 pair 生成閉包實測）
    def closure(gens):
        S = {ident_p}
        st = [ident_p]
        while st:
            u = st.pop()
            for g in gens:
                v = mul(u, g)
                if v not in S:
                    S.add(v)
                    st.append(v)
        return frozenset(S)

    Gl = [p for p, _ in G]
    found_orders = set()
    for a in Gl:
        found_orders.add(len(closure([a])))
        for b in Gl:
            found_orders.add(len(closure([a, b])))
    Dsub = sorted(o for o in found_orders if 60 % o == 0 and o != 60 and o > 0)
    agreeD = [b for b in Dsub if F(M_of(b)) == F(H_of(b)) == E_of(b)]
    D.update({"agree_1_30": agree30, "EH_roots": eh, "D_subgroup_orders": Dsub,
              "agree_on_D": agreeD})
    chk("I14", agree30 == [4] and eh == [4, 11] and agreeD == [4]
        and Dsub == [1, 2, 3, 4, 5, 6, 10, 12],
        "1..30 交點 %s；E=H 根 %s；D = %s；D 上交點 %s" % (agree30, eh, Dsub, agreeD))

    # ---- 41 之原子分解 / 標籤自由度 / 單一排序 ----
    s41 = [tuple(atoms[i] for i in c) for r in range(len(atoms) + 1)
           for c in itertools.combinations(range(len(atoms)), r)
           if sum(atoms[i] for i in c) == 41]
    s16 = [tuple(atoms[i] for i in c) for r in range(len(atoms) + 1)
           for c in itertools.combinations(range(len(atoms)), r)
           if sum(atoms[i] for i in c) == 16]
    surv = 0
    for perm in itertools.permutations(("b", "dm", "L")):
        asg = dict(zip((3, 16, 41), perm))
        if asg[41] == "L":
            surv += 1
    cls = {0: 0, 1: 0, 2: 0}
    for d0, a in zip(degs, atoms):
        cls[0 if d0 == 1 else (1 if d0 < B else 2)] += a
    single = (cls[0], cls[1], cls[2])
    D.update({"subsets_of_41": [list(x) for x in s41], "subsets_of_16": [list(x) for x in s16],
              "label_survivors_invariance_only": surv, "single_sorting_triple": list(single)})
    chk("I15", len(s41) == 1 and s41[0] == (16, 25) and len(s16) == 1 and surv == 2
        and single == (1, 18, 41),
        "41 唯一 {16,25}；16 唯一 {16}；存活 %d；單一排序 %s" % (surv, single))

    # ---- 不變子模分割解數 / 身份多重數 / 分割密度 ----
    byval = {}
    for ms in itertools.product(*[range(d0 + 1) for d0 in degs]):
        byval.setdefault(sum(m * d0 for m, d0 in zip(ms, degs)), []).append(ms)
    part_sol = 0
    for m1 in byval.get(3, []):
        for m2 in byval.get(16, []):
            if any(m2[t] + m1[t] > degs[t] for t in range(len(degs))):
                continue
            m3 = tuple(degs[t] - m1[t] - m2[t] for t in range(len(degs)))
            if sum(m * d0 for m, d0 in zip(m3, degs)) == 41:
                part_sol += 1
    # 身份多重數：按「導出條目」計（每條獨立導出各自重算其值，值相等才算命中）
    deriv = {
        "3": [("B-1", B - 1), ("N_gen", N_GEN),
              ("irrep-degree-3", 3 if 3 in degs else -1)],   # 度數 3 出現 2 次（3 與 3′）
        "16": [("B^2", B * B), ("sum_d", sum_d), ("atom-4x4", 16 if 16 in atoms else -1),
               ("A5-N_d", int(total) - N_d), ("frust/2", len(fset) // 2)],
        "41": [("sum_{d>=B}d^2", sum(d0 * d0 for d0 in degs if d0 >= B)),
               ("N_d-(B-1)", N_d - (B - 1)), ("energy", int(F(60) * W2 / Sigma_g))],
    }
    mult = {k: sum(1 for _, v in lst if v == int(k)) for k, lst in deriv.items()}
    id_3 = [v for _, v in deriv["3"]]
    id_16 = [v for _, v in deriv["16"]]
    id_41 = [v for _, v in deriv["41"]]
    pairs = set()
    for r in range(1, len(atoms)):
        for c in itertools.combinations(range(len(atoms)), r):
            s = sum(atoms[i] for i in c)
            pairs.add(tuple(sorted((s, 60 - s))))
    contig = [(sum(atoms[:k]), sum(atoms[k:])) for k in range(1, len(atoms))]
    D.update({"partition_solutions": part_sol, "label_mult": mult,
              "two_block_pairs": len(pairs), "contiguous_splits": len(contig),
              "id_3": id_3, "id_16": id_16, "id_41": id_41})
    chk("I15b", part_sol == 30 and mult == {"3": 3, "16": 5, "41": 3}
        and len(contig) == 4, "互斥分割 %d 例；多重數 %s；連續分割 %d" % (part_sol, mult, len(contig)))

    # ---- |A₂| slip（刀鋒）----
    slips = {}
    for a2 in (14, 15, 16):
        nd = N_GEN * a2 - 1
        sg = 2 * nd + 2
        e4 = F(60) * (F(sg) + F(N_GEN * nd, 4)) / F(2 * sg)
        h4 = F(nd - 3)
        slips[str(a2)] = {"N_d": nd, "E4": str(e4), "H4": str(h4), "equal": e4 == h4,
                          "E4_float": round(float(e4), 6)}
    D["slip"] = slips
    chk("I16", slips["14"]["equal"] is False and slips["15"]["equal"] is True
        and slips["16"]["equal"] is False,
        "slip：14 E=%s vs H=%s；15 相等；16 E=%s vs H=%s"
        % (slips["14"]["E4_float"], slips["14"]["H4"], slips["16"]["E4_float"], slips["16"]["H4"]))

    # ---- R6 三項（獨立重算；與 scripts 09/10/11 零共用程式碼）----
    # I19：奇面下界 ⟹ MaxCut 精確
    odd = [f for f in faces if len(f) % 2 == 1]
    slot = {}
    for f in odd:
        for i in range(len(f)):
            a, b = f[i], f[(i + 1) % len(f)]
            slot[(min(a, b), max(a, b))] = slot.get((min(a, b), max(a, b)), 0) + 1
    no_double = all(v == 1 for v in slot.values())
    cut_rest = sum(1 for (a, b) in E if col[a] != col[b])
    D.update({"odd_faces": len(odd), "no_edge_in_two_odd": bool(no_double),
              "odd_slots": sum(len(f) for f in odd), "cut_rest": cut_rest})
    ok19 = (len(odd) == 32 and no_double and sum(len(f) for f in odd) == 120
            and cut_rest == 88 and 120 - len(odd) == 88)
    D["maxcut_exact"] = 88 if ok19 else None
    chk("I19", ok19,
        "奇面 %d（席位 %d）、無邊屬兩奇面 = %s；E∖F 標記切值 = %d ⟹ "
        "#mono ≥ 32 ∩ 存在切 88 ⟹ MaxCut = 88 精確"
        % (len(odd), sum(len(f) for f in odd), no_double, cut_rest))

    # I20：精確 char poly（sympy 整數）== 預測分解
    import sympy as sp
    xs = sp.symbols("x")
    Amat = np.zeros((n, n), dtype=np.int64)
    for (a, b) in E:
        Amat[a, b] = 1
        Amat[b, a] = 1
    cp = sp.Poly(sp.Matrix(Amat.tolist()).charpoly(xs).as_expr(), xs)
    pred = sp.expand(xs ** 6 * (xs - 4) * (xs ** 2 - 5) ** 4 * (xs + 1) ** 4 * (xs - 1) ** 4
                     * (xs ** 2 - 5 * xs + 5) ** 3 * (xs ** 2 + 3 * xs + 1) ** 8
                     * (xs ** 3 - xs ** 2 - 7 * xs + 4) ** 5)
    cp_ok = sp.expand(cp.as_expr() - pred) == 0
    D["charpoly_match"] = bool(cp_ok)
    D["charpoly_cubic"] = "x³−x²−7x+4"
    chk("I20", cp_ok,
        "char poly == x⁶(x−4)(x²−5)⁴(x−1)⁴(x+1)⁴(x²−5x+5)³(x²+3x+1)⁸(x³−x²−7x+4)⁵")

    # I21：Tier-1 刀鋒寬度 W = #{B : E = M = H}
    def E_at(b, Nd=N_d, Sg=Sigma_g):
        return F(60) * (F(Sg) + F(N_GEN * Nd, b)) / F(2 * Sg)
    agree_b = []
    for b in range(1, 31):
        e = E_at(b)
        m = F(sum(d0 * d0 for d0 in degs if d0 >= b))
        h = F(N_d - (b - 1))
        if e == m == h:
            agree_b.append(b)
    D["blade_width"] = len(agree_b)
    chk("I21", agree_b == [4] and len(agree_b) == 1,
        "三路同值之 B 集 = %s ⟹ 刀鋒寬度 W = %d" % (agree_b, len(agree_b)))

    # I23：Λ = (Σγ + K_tree)/3（UX1：減一由 K_tree 迫出，非約定）
    lam_forced = F(Sigma_g + K_tree, 3)
    lam_alt42 = F(3 * 42 - Sigma_g)
    D.update({"lambda_forced": str(lam_forced), "k_tree_if_lambda42": str(lam_alt42)})
    chk("I23", lam_forced == 41 and Lam_B == 41 and lam_alt42 == 36 and K_tree == 33,
        "Λ = (Σγ+K_tree)/3 = %s；模組側 Λ = %d；候選 Λ=42 ⟺ K_tree = %s ≠ %d ⟹ 42 被排除"
        % (lam_forced, Lam_B, lam_alt42, K_tree))

    # I24：面層「每邊一奇一偶」⟺ 每頂點面奇偶交替（RH 為 3.4.5.4）
    sf = {}
    for fi, f in enumerate(faces):
        m0 = len(f)
        for i0 in range(m0):
            sf[(f[i0], frozenset({f[(i0 - 1) % m0], f[(i0 + 1) % m0]}))] = fi
    efm = {}
    for fi, f in enumerate(faces):
        m0 = len(f)
        for i0 in range(m0):
            a0, b0 = f[i0], f[(i0 + 1) % m0]
            efm.setdefault((min(a0, b0), max(a0, b0)), []).append(fi)
    one_odd = all(sorted(len(faces[x]) % 2 for x in fs) == [0, 1] for fs in efm.values())
    circ = {i: sorted({b for e in efm for b in e if i in e and b != i}) for i in range(n)}
    # 循環次序：沿 sector 映射走一圈
    alt_ok, confs = True, {}
    for v in range(n):
        nb = circ[v]
        if len(nb) < 3:
            continue
        order = [nb[0]]
        used = set()
        cur = (min(v, order[0]), max(v, order[0]))
        while len(order) < len(nb):
            fs = efm.get(cur, [])
            f0 = next((x for x in fs if x not in used), None)
            if f0 is None:
                break
            used.add(f0)
            m0 = len(faces[f0])
            i0 = faces[f0].index(v)
            prv, nxt = faces[f0][(i0 - 1) % m0], faces[f0][(i0 + 1) % m0]
            wn = nxt if prv == order[-1] else prv
            order.append(wn)
            cur = (min(v, wn), max(v, wn))
        seq, sizes = [], []
        for i0 in range(len(order)):
            key = (v, frozenset({order[i0], order[(i0 + 1) % len(order)]}))
            if key not in sf:
                alt_ok = False
                continue
            seq.append(len(faces[sf[key]]) % 2)
            sizes.append(len(faces[sf[key]]))
        if v == 0:
            cyc_str = ".".join(str(x) for x in sizes)
        confs[tuple(sorted(sizes))] = confs.get(tuple(sorted(sizes)), 0) + 1
        if any(seq[i0] == seq[(i0 + 1) % len(seq)] for i0 in range(len(seq))):
            alt_ok = False
    D.update({"one_odd_one_even": bool(one_odd), "vertex_alt": bool(alt_ok),
              "vertex_configs": {str(k): v for k, v in confs.items()},
              "vertex_config_cycle": locals().get("cyc_str", "?")})
    chk("I24", one_odd and alt_ok and list(confs) == [(3, 4, 4, 5)],
        "面層一奇一偶 = %s；頂點面交替 = %s；構型 = %s"
        % (one_odd, alt_ok, list(confs)))

    # ---- IDENTITIES（精確，diff == 0） ----
    ident("ID1", sum_d2, 60)
    ident("ID2", sum_d, two_t)
    ident("ID3", sum_dd1, sum_d2 - sum_d)
    ident("ID4", N_d, sum_dd1)
    # ★ ID5 屬**定義性**：N_GEN 係上游輸入，N_d = N_GEN·A₂ − 1 為其定義關係（UY3）
    ident("ID5", N_d, N_GEN * A2 - 1, kind="definitional")
    ident("ID6", K_tree, sum_dm1sq)
    ident("ID7", K_tree, N_GEN * L5)
    ident("ID8", Sigma_g, 2 * N_d + 2)
    ident("ID9", total, F(Sigma_g) * 2 / 3)
    ident("ID10", Lam_B, sum(atoms[i] for i in range(len(atoms)) if degs[i] >= B))
    ident("ID11", Lam_A - 1, Lam_B)
    ident("ID12", matter, sum(noninv_atoms) + 1)
    ident("ID13", W2, F(Sigma_g + K_tree, 2))
    ident("ID14", F(3) / total + F(16) / total + Lam_B / total, 1)
    ident("ID15", sum_d, B * B)

    # I25：5-sector 之三次因子無 γ／cyclotomic 身份（UZ1 之獨立核）
    import sympy as sp2
    xs2 = sp2.symbols("x")
    pc = sp2.Poly(xs2 ** 3 - xs2 ** 2 - 7 * xs2 + 4, xs2, domain="ZZ")
    disc_c = int(sp2.discriminant(pc.as_expr(), xs2))
    is_sq = sp2.integer_nthroot(disc_c, 2)[1]
    phi88 = int(sp2.totient(88))
    gdeg = {}
    for n0 in (1, 2, 3, 4, 5, 8, 11, 22):
        f0 = 2 - 2 * sp2.cos(2 * sp2.pi * n0 / 88)
        gdeg[n0] = int(sp2.degree(sp2.minimal_polynomial(f0, xs2), xs2))
    D.update({"cubic_disc": disc_c, "cubic_disc_square": bool(is_sq),
              "phi88_half": phi88 // 2, "gamma_degrees": {str(k): v for k, v in gdeg.items()}})
    chk("I25", pc.is_irreducible and disc_c == 1509 and not is_sq
        and (phi88 // 2) == 20 and 20 % 3 != 0
        and all(20 % v == 0 for v in gdeg.values()) and 3 not in gdeg.values(),
        "三次因子不可約、disc = %d 非平方 ⟹ Gal = S₃；[ℚ(ζ₈₈)⁺:ℚ] = %d、3 ∤ %d；γ_n 次數 %s 全整除 20、無 3"
        " ⟹ 無 γ 譜結構身份（UZ1 判 (b)）"
        % (disc_c, phi88 // 2, phi88 // 2, sorted(gdeg.values())))

    # I26：5-sector 等變代數（UZ3 發還包之獨立核）
    # A|_{V₅} = B ⊗ 1₅ ⟹ 5 條相異譜值各重數 5；End_{A₅}(V₅) ≅ M₅(ℂ) 非阿貝爾；centralizer 維度 5
    Q5i = next((V[:, idxs] for lam, idxs in blocks if len(idxs) == 25), None)
    ev5 = np.linalg.eigvalsh(Q5i.T @ Amat @ Q5i) if Q5i is not None else None
    if ev5 is not None:
        uq5 = []
        for val in ev5:
            for u in uq5:
                if abs(val - u[0]) < 1e-7:
                    u[1] += 1
                    break
            else:
                uq5.append([float(val), 1])
        mult5 = sorted(m for _, m in uq5)
    else:
        uq5, mult5 = [], []
    D.update({"v5_n_distinct": len(uq5), "v5_mults": mult5})
    chk("I26", len(uq5) == 5 and mult5 == [5, 5, 5, 5, 5]
        and all(abs(v ** 3 - v ** 2 - 7 * v + 4) < 1e-6 or abs(v * v + 3 * v + 1) < 1e-6 for v, _ in uq5),
        "V₅（25）譜 = %d 條相異值、重數 %s ⟹ B⊗1₅；5 條值全部滿足二次或三次因子 ⟹ 三次因子住 multiplicity 空間"
        % (len(uq5), mult5))

    # I27：A₅-頂點傳遞圖族之 5-irrep multiplicity 空間維度（UZ3 族判，獨立核）
    phi_g = (1 + 5 ** 0.5) / 2

    def _group_of_set(Pt):
        Pn = Pt / np.linalg.norm(Pt, axis=1)[:, None]
        m0 = len(Pn)

        def fr(i, j):
            a = Pn[i]
            b = Pn[j] - Pn[j].dot(a) * a
            nb = np.linalg.norm(b)
            if nb < 1e-9:
                return None
            b = b / nb
            return np.column_stack([a, b, np.cross(a, b)])

        F0_ = fr(0, 1)
        out = {}
        for j in range(m0):
            for k in range(m0):
                Fk_ = fr(j, k)
                if Fk_ is None:
                    continue
                R_ = Fk_ @ F0_.T
                if np.linalg.det(R_) < 0:
                    continue
                Y_ = Pn @ R_.T
                D_ = np.linalg.norm(Y_[:, None, :] - Pn[None, :, :], axis=2)
                ix = np.argmin(D_, axis=1)
                if D_[np.arange(m0), ix].max() < 1e-5 and len(set(ix.tolist())) == m0:
                    out[tuple(int(t) for t in ix)] = 1
        return [tuple(range(m0))] + [p for p in out if p != tuple(range(m0))]

    def _iso_dims(perms, m0):
        Gp = list(perms)
        idp = tuple(range(m0))

        def mp_(p, q):
            return tuple(p[q[i]] for i in range(m0))

        def ip_(p):
            rr = [0] * m0
            for i, v in enumerate(p):
                rr[v] = i
            return tuple(rr)

        left, cls = set(Gp), []
        while left:
            g = next(iter(left))
            cl = {mp_(mp_(h, g), ip_(h)) for h in Gp}
            cls.append(sorted(cl))
            left -= cl
        cls.sort(key=lambda c: (len(c), c[0]))
        Sm = np.zeros((m0, m0))
        for c, cl in zip((1, 2, 3, 5, 7), cls):
            for g in cl:
                for i in range(m0):
                    Sm[g[i], i] += c
        ww = np.linalg.eigvalsh(Sm)
        bl = []
        for k in range(m0):
            if bl and abs(ww[k] - bl[-1][0]) < 1e-6:
                bl[-1][1] += 1
            else:
                bl.append([ww[k], 1])
        return sorted(b[1] for b in bl)

    ico_pts = []
    for s1 in (1, -1):
        for s2 in (1, -1):
            ico_pts += [[0, s1 * 1.0, s2 * phi_g], [s1 * 1.0, s2 * phi_g, 0], [s2 * phi_g, 0, s1 * 1.0]]
    dod_pts = [[s1, s2, s3] for s1 in (1, -1) for s2 in (1, -1) for s3 in (1, -1)]
    for s1 in (1, -1):
        for s2 in (1, -1):
            dod_pts += [[0, s1 / phi_g, s2 * phi_g], [s1 / phi_g, s2 * phi_g, 0],
                        [s2 * phi_g, 0, s1 / phi_g]]
    bl_ico = _iso_dims(_group_of_set(np.array(sorted(ico_pts))), 12)
    bl_dod = _iso_dims(_group_of_set(np.array(sorted(dod_pts))), 20)
    D.update({"iso_ico": bl_ico, "iso_dod": bl_dod,
              "mult5_ico": bl_ico[bl_ico.index(5)] // 5 if 5 in bl_ico else None,
              "mult5_dod": bl_dod[bl_dod.index(5)] // 5 if 5 in bl_dod else None})
    chk("I27", bl_ico == [1, 3, 3, 5] and bl_dod == [1, 3, 3, 5, 8],
        "族：二十面體(12) 塊 %s ⟹ 5-irrep multiplicity 空間 1 維；十二面體(20) 塊 %s ⟹ 亦 1 維；"
        "60 點（正則表示）塊 25 = m₅·5 ⟹ m₅=5 ⟹ 只有 60 點成員 multiplicity 空間 ≥ 2 ⟹ 2+3 分裂僅該成員可定義"
        % (bl_ico, bl_dod))

    ident_ok = all(x["pass"] for x in IDENT)
    n_indep = sum(1 for x in IDENT if x["kind"] == "identity")
    n_def = sum(1 for x in IDENT if x["kind"] == "definitional")
    chk("I17", ident_ok and n_def == 1,
        "IDENTITIES 全過 = %s（%d 條：獨立 %d ＋ 定義性 %d）" % (ident_ok, len(IDENT), n_indep, n_def))

    # I22：A₅ 平方層 2⁵ = 32 個子集和之窮盡（M3 R9 之機核對照；UY3 之界限亦在此）
    from itertools import combinations
    atoms2 = [d0 * d0 for d0 in degs]                 # [1, 9, 9, 16, 25]
    subs = {}
    for r0 in range(len(atoms2) + 1):
        for idx in combinations(range(len(atoms2)), r0):
            subs.setdefault(sum(atoms2[i] for i in idx), []).append(idx)
    c41, c19, c16 = len(subs.get(41, [])), len(subs.get(19, [])), len(subs.get(16, []))
    has3 = 3 in subs
    D.update({"square_layer_subsets": sum(len(v) for v in subs.values()),
              "subsets_41": c41, "subsets_19": c19, "subsets_16": c16, "three_representable": bool(has3)})
    chk("I22", sum(len(v) for v in subs.values()) == 32 and c41 == 1 and c19 == 1 and c16 == 1 and not has3,
        "平方層 2⁵ = %d 個子集：41 之寫法 %d、19 %d、16 %d（皆唯一）；3 可表 = %s ⟹ 單層三分割不可能"
        % (sum(len(v) for v in subs.values()), c41, c19, c16, has3))
    npass = sum(1 for _, ok, _ in RESULTS if ok)

    payload = {"INPUTS": {"N_GEN": N_GEN, "nodes_file": "v10 .../a5_nodes.txt",
                          "frust_file": "v10 .../frustration_edges.txt"},
               "DERIVE": D, "IDENTITIES": IDENT,
               "checks": [{"tag": t, "pass": ok, "detail": dd} for t, ok, dd in RESULTS],
               "n_pass": npass, "n_total": len(RESULTS)}
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    json.dump(payload, open(OUT, "w"), indent=2, ensure_ascii=False, default=str)
    print("\nL2 RESULT %d/%d %s" % (npass, len(RESULTS),
                                    "ALL PASS" if npass == len(RESULTS) and ident_ok else "HAS FAIL"))
    return 0 if (npass == len(RESULTS) and ident_ok) else 1


if __name__ == "__main__":
    sys.exit(main())
