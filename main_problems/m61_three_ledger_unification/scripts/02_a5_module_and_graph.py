#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M61 — scripts/02_a5_module_and_graph.py  (v2)
==============================================
UB1 §3 之 R-族 A/B/D 掃描（結構層）。判據凍結於 docs/01_ub1_freeze.md。

v2 修正（v1 之兩處預測錯，屬【預測錯】型，已記錄）：
  ① 容差：a5_nodes.txt 只有 4 位小數 ⟹ 位置誤差 ~1e-4 deg ≈ 2.8e-6 (chord)，
     v1 用 1e-6 過緊 ⟹ 只捉到 4 個對稱（假 FAIL）。v2 用 1e-5（實測 maxerr = 2.77e-6）。
  ② 「60 點 = RH 頂點集」係本輪假設，並非已證事實：實測對徑殘差 9.3e-2 ⟹ **非中心對稱**
     ⟹ 唔係 RH 頂點集（RH 中心對稱）。故 RH 只作【比較用】參考結構，不作判定依據。

產出
  A 系列：對徑（INFO）、4-regular（CHECK）、A₅ 自由傳遞（CHECK）、階分佈／共軛類（CHECK）、
          2-torsion（CHECK）、irrep 度數唯一化（CHECK）、isotypic 維度（CHECK）、
          子集和／連續分割（CHECK）、不變子模分割（CHECK）
  B 系列：面結構（INFO ＋ Euler INFO）、鄰接譜（INFO ＋ λ_max CHECK）、
          阻挫邊 ↔ 2-著色（CHECK）、MaxCut 上探（CHECK）、88 = 2N_d（CHECK）
"""

import itertools
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
V10 = "/home/wsl/Projects/IDCM-Original/IDCM-v10.0--It-From-Beat"
F_NODES = V10 + "/open_problems_fresh/cmb_cold_spot/data/a5_nodes.txt"
F_FRUST = V10 + "/open_problems_fresh/cmb_cold_spot/data/frustration_edges.txt"
OUT = os.path.join(HERE, os.pardir, "data", "02_structure.json")

TOL = 1e-5
RESULTS = []
INFO = []


def chk(tag, cond, detail):
    ok = bool(cond)
    RESULTS.append((tag, ok, detail))
    print(("[PASS] " if ok else "[FAIL] ") + tag + " :: " + detail)
    return ok


def info(tag, detail):
    INFO.append((tag, detail))
    print("[INFO] " + tag + " :: " + detail)


def read_pairs(path):
    return [l.split() for l in open(path) if l.strip() and not l.startswith("#")]


def main():
    rows = read_pairs(F_NODES)
    ra = np.array([float(r[0]) for r in rows])
    dec = np.array([float(r[1]) for r in rows])
    n = len(rows)
    rr, dd = np.radians(ra), np.radians(dec)
    X = np.column_stack([np.cos(dd) * np.cos(rr), np.cos(dd) * np.sin(rr), np.sin(dd)])

    print("=" * 78)
    print("M61 / scripts 02 (v2) — A₅ 模結構 ＋ 圖結構")
    print("=" * 78)

    Dself = np.linalg.norm(X[:, None, :] - X[None, :, :], axis=2)
    off = Dself[~np.eye(n, dtype=bool)]
    chk("A1", n == 60 and off.min() > 1e-3,
        "n = %d；最近點距 = %.3e (chord) ⟹ 60 個相異點" % (n, off.min()))

    # 對徑（INFO：非判定）
    Yn = -X
    Da = np.linalg.norm(X[:, None, :] - Yn[None, :, :], axis=2)
    anti = np.argmin(Da, axis=1)
    aerr = Da[np.arange(n), anti].max()
    pairs = sorted({tuple(sorted((i, int(anti[i])))) for i in range(n)})
    info("A1b 對徑", "最近對徑殘差 max = %.3e（≫ 位數誤差 2.8e-6）⟹ **非中心對稱**，"
                     "唔係 rhombicosidodecahedron 頂點集；配對數 = %d 只屬最近鄰" % (aerr, len(pairs)))

    # 4-NN 圖
    dpair = Dself.copy()
    np.fill_diagonal(dpair, np.inf)
    nn = np.argsort(dpair, axis=1)[:, :4]
    E = set()
    for i in range(n):
        for j in nn[i]:
            E.add((min(i, int(j)), max(i, int(j))))
    deg = np.zeros(n, dtype=int)
    for a, b in E:
        deg[a] += 1
        deg[b] += 1
    symrel = all(i in set(int(t) for t in nn[j]) for i in range(n) for j in nn[i])
    chk("A2", len(E) == 120 and int(deg.min()) == 4 and int(deg.max()) == 4 and symrel,
        "|E| = %d；度數 %d..%d；kNN 對稱 = %s ⟹ 真 4-regular（120 = 60·4/2）"
        % (len(E), deg.min(), deg.max(), symrel))

    A = np.zeros((n, n))
    for a, b in E:
        A[a, b] = A[b, a] = 1.0

    # 旋轉對稱群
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
            Dm = np.linalg.norm(Y[:, None, :] - X[None, :, :], axis=2)
            idx = np.argmin(Dm, axis=1)
            if Dm[np.arange(n), idx].max() < TOL and len(set(idx.tolist())) == n:
                found[tuple(idx.tolist())] = R
    G = list(found.items())
    ident = tuple(range(n))
    freeness = all(all(p[i] != i for i in range(n)) for p, _ in G if p != ident)
    orbit0 = len({p[0] for p, _ in G})
    chk("A3", len(G) == 60 and orbit0 == 60 and freeness,
        "|Sym ∩ SO(3)| = %d；orbit(0) = %d；非單位元素零固定點 = %s ⟹ 自由傳遞 ⟹ "
        "ℂ[60 點] ≅ ℂ[A₅]（正則表示）" % (len(G), orbit0, freeness))

    # 階分佈 / 共軛類
    def perm_order(p):
        o, q = 1, list(p)
        while q != list(ident):
            q = [p[q[i]] for i in range(n)]
            o += 1
        return o

    ords, keys = {}, {}
    for p, R in G:
        o = perm_order(p)
        ords[o] = ords.get(o, 0) + 1
        tr = float(np.trace(R))
        keys[(o, round(tr, 4))] = keys.get((o, round(tr, 4)), 0) + 1
    chk("A4a", ords == {1: 1, 2: 15, 3: 20, 5: 24},
        "階分佈 = %s（期望 A₅ 之 {1:1, 2:15, 3:20, 5:24}，即 M3 docs/05 U11 同一組數）" % sorted(ords.items()))
    chk("A4b", len(keys) == 5,
        "共軛類（以 (階, tr R) 分辨；5 階分 72°/144° 兩類）= %d 類 %s" % (len(keys), sorted(keys.items())))

    twot = sum(1 for p, _ in G if all(p[p[i]] == i for i in range(n)))
    chk("A5", twot == 16, "#{g : g² = e} = %d（= 1 + 15 個對合）" % twot)

    # irrep 度數
    ncls = len(keys)
    divs = [d for d in range(1, 61) if 60 % d == 0]
    sols = [c for c in itertools.combinations_with_replacement(divs, ncls) if sum(d * d for d in c) == 60]
    chk("A6a", len(sols) == 1 and list(sols[0]) == [1, 3, 3, 4, 5],
        "%d 個 irrep 度數（每個整除 60、Σd² = |A₅| = 60）之解 = %s ⟹ 唯一" % (ncls, sols))
    degs = sols[0]
    dims = [d * d for d in degs]
    chk("A6b", sum(dims) == 60 and sum(degs) == 16 and sum(degs) == twot,
        "isotypic 維度 d² = %s（Σ=%d）；Σd = %d = #2-torsion ⟹ 兩條獨立算式同值"
        % (dims, sum(dims), sum(degs)))

    # 子集和 / 連續分割
    subset = set()
    for r in range(len(dims) + 1):
        for c in itertools.combinations(range(len(dims)), r):
            subset.add(sum(dims[i] for i in c))
    contig = [(sum(dims[:k]), sum(dims[k:])) for k in range(1, len(dims))]
    hit = [c for c in contig if tuple(sorted(c)) == (19, 41)]
    info("A7 子集和", "可達之模分割 = %s（共 %d 個）" % (sorted(subset), len(subset)))
    info("A7 連續分割", "按 irrep 度數排序之連續分割 = %s" % (contig,))
    chk("A7", sum(dims[:3]) == 19 and sum(dims[3:]) == 41 and len(hit) == 1,
        "19 = 1+9+9（d<B=4）；41 = 16+25（d≥B）；連續分割中命中 (19,41) 者 %d 個／共 %d 個"
        % (len(hit), len(contig)))

    # 不變子模分割
    byval = {}
    for ms in itertools.product(*[range(d + 1) for d in degs]):
        byval.setdefault(sum(m * d for m, d in zip(ms, degs)), []).append(ms)
    reach = set(byval)
    parts = (3, 16, 41)
    splits = []
    for m1 in byval.get(3, []):
        for m2 in byval.get(16, []):
            if any(m2[t] + m1[t] > degs[t] for t in range(len(degs))):
                continue
            m3 = tuple(degs[t] - m1[t] - m2[t] for t in range(len(degs)))
            if sum(m * d for m, d in zip(m3, degs)) == 41:
                splits.append((m1, m2, m3))
    chk("A8", all(p in reach for p in parts),
        "單一不變子模可達維度 %s；含 3/16/41 = %s（可達集 %d 個值）"
        % (sorted(reach), [p in reach for p in parts], len(reach)))
    chk("A9", len(splits) > 1,
        "互斥不變子模分割 (3,16,41) 之解數 = %d 例（例：%s）⟹ 存在但**非唯一**（3-dim irrep 重數 3 ⟹ 揀邊個 copy 冇典範性）"
        % (len(splits), splits[0] if splits else None))

    # 面結構（3D 幾何定出組合嵌入）
    nbr = {i: sorted(set(int(j) for j in nn[i])) for i in range(n)}
    cyc = {}
    for i in range(n):
        e1 = X[i]
        t1 = np.cross(e1, np.array([0.0, 0.0, 1.0]))
        if np.linalg.norm(t1) < 1e-6:
            t1 = np.cross(e1, np.array([1.0, 0.0, 0.0]))
        t1 = t1 / np.linalg.norm(t1)
        t2 = np.cross(e1, t1)
        angs = []
        for j in nbr[i]:
            v = X[j] - X[j].dot(e1) * e1
            angs.append((float(np.arctan2(v.dot(t2), v.dot(t1))), j))
        angs.sort()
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
            face, d = [], (a, b)
            while d not in seen:
                seen.add(d)
                face.append(d[0])
                d = nxt(*d)
            faces.append(face)
    sizes = {}
    for f in faces:
        sizes[len(f)] = sizes.get(len(f), 0) + 1
    euler = n - len(E) + len(faces)
    chk("B1", sizes.get(3, 0) == 20 and sizes.get(4, 0) == 30 and sizes.get(5, 0) == 12
        and len(faces) == 62 and euler == 2,
        "面（按邊數）：%s；F = %d；V−E+F = %d ⟹ **圖 = rhombicosidodecahedron**"
        "（Archimedean 3.4.5.4：20△+30□+12⬠、F=62）；60 點集本身非中心對稱（A1b），"
        "即「同一圖、非標準嵌法」" % (sorted(sizes.items()), len(faces), euler))

    # 譜（以容差聚類，避免四捨五入把近 4 之值併成「4」）
    ev = np.sort(np.linalg.eigvalsh(A))[::-1]
    clusters = []
    for v in ev:
        if clusters and abs(v - clusters[-1][0]) < 1e-7:
            clusters[-1][1] += 1
        else:
            clusters.append([v, 1])
    mult = [c[1] for c in clusters]
    info("B2 譜", "不同特徵值 × 重數 = %s；Σ重數 = %d"
                  % ([(round(c[0], 6), c[1]) for c in clusters], sum(mult)))
    m4 = next((c[1] for c in clusters if abs(c[0] - 4.0) < 1e-9), 0)
    chk("B2", abs(clusters[0][0] - 4.0) < 1e-9 and m4 == 1 and sum(mult) == 60,
        "λ_max = %.9f = 度數 = B = γ_max；重數 = %d（連通 ⟹ 必為 1）；Σ重數 = %d"
        % (clusters[0][0], m4, sum(mult)))

    # 阻挫邊
    fset = set()
    for r in read_pairs(F_FRUST):
        u, v = int(r[0]), int(r[1])
        fset.add((min(u, v), max(u, v)))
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
    chk("B3", len(fset) == 32 and bip and len(good) == 88 and fset <= E,
        "阻挫邊 %d ⊆ E；補圖 %d 邊二部 = %s ⟹ 存在切值 88 ⟹ MaxCut ≥ 88"
        % (len(fset), len(good), bip))

    rng_np = np.random.default_rng(20261216)
    best = 0
    for _ in range(300):
        s = rng_np.integers(0, 2, size=n)
        improved = True
        while improved:
            improved = False
            for i in range(n):
                same = sum(1 for j in nbr[i] if s[j] == s[i])
                if same > len(nbr[i]) - same:
                    s[i] = 1 - s[i]
                    improved = True
        cut = int(((np.outer(s, 1 - s) + np.outer(1 - s, s)) * A).sum() / 2)
        best = max(best, cut)
    chk("B4", best <= 88,
        "300 次 hill-climb 最大切值 = %d（未發現 > 88；精確值屬上游，本檔不重推）" % best)

    N_d = 3 * 15 - 1
    chk("B5", N_d == 44 and 2 * N_d == 88 and len(E) - len(fset) == 88,
        "N_d = N_gen·|A₂| − 1 = %d；2N_d = %d = |E| − #frust = %d（引用 M3 docs/05；本檔只核算術）"
        % (N_d, 2 * N_d, len(E) - len(fset)))

    payload = {
        "n": n, "edges": len(E), "knn_symmetric": symrel,
        "antipodal_max_residual": float(aerr), "antipodal_pairs": len(pairs),
        "sym_order": len(G), "orbit0": orbit0, "free": freeness,
        "order_dist": {str(k): v for k, v in sorted(ords.items())},
        "classes": len(keys), "two_torsion": twot,
        "irrep_degrees": list(degs), "isotypic_dims": dims,
        "sum_degrees": sum(degs), "subset_sums": sorted(subset),
        "contiguous_splits": contig, "reachable_submodule_dims": sorted(reach),
        "partition_solutions": len(splits),
        "faces_by_size": {str(k): v for k, v in sorted(sizes.items())},
        "F": len(faces), "euler": euler,
        "spectrum": [[round(c[0], 9), c[1]] for c in clusters],
        "spectrum_sum_multiplicity": int(sum(mult)),
        "frust_edges": len(fset), "maxcut_lower": len(good),
        "maxcut_local_search_best": best,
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
