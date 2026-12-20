#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M61 — scripts/09_ux3_frustration_theorem.py   （R6 / UX3）
==========================================================
判準凍結於 docs/15_prereg_r6.md §1 RZ1。本檔只執行，不得改判準。

問題：`#frust = 32 = 2B²` 係巧合，抑或**被迫**？
路線：奇面下界（每個奇面最少 1 條單色邊）＋ 補圖二部上界 ⟹ MaxCut 精確 = 88，無需枚舉。

輸出 data/09_ux3_frust.json；stdout → logs/09_ux3_frust.txt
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
OUT = os.path.join(HERE, os.pardir, "data", "09_ux3_frust.json")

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
    """a5_nodes.txt 為 (ra, dec)（度）⟹ 轉單位向量。"""
    rows = [l.split() for l in open(F_NODES) if l.strip() and not l.startswith("#")]
    ra = np.radians(np.array([float(r[0]) for r in rows]))
    dec = np.radians(np.array([float(r[1]) for r in rows]))
    return np.column_stack([np.cos(dec) * np.cos(ra), np.cos(dec) * np.sin(ra), np.sin(dec)])


def build_nn_graph(X):
    n = len(X)
    Dm = np.linalg.norm(X[:, None, :] - X[None, :, :], axis=2)
    np.fill_diagonal(Dm, np.inf)
    E = set()
    for i in range(n):
        for j in np.argsort(Dm[i])[:4]:
            a, b = (i, int(j)) if i < int(j) else (int(j), i)
            E.add((a, b))
    # 對稱化：任何一邊被一端選中即入圖（4-regular ⟹ 雙向）
    for (a, b) in list(E):
        E.add((a, b))
    return n, sorted(E), Dm


def chordless_cycles(adj, maxlen=5):
    """列出所有無弦環（長度 3..maxlen）。規範化：以最小頂點為起點，其餘遞增。"""
    n = len(adj)
    out = []
    seen = set()
    for s in range(n):
        stack = [(s, (s,), frozenset([s]))]
        while stack:
            u, path, vis = stack.pop()
            L = len(path)
            for w in adj[u]:
                if w == s and 3 <= L <= maxlen:
                    key = min(tuple(path[i:] + path[:i]) for i in range(L))
                    if (L, key) not in seen:
                        seen.add((L, key))
                        out.append((L, key))
                elif w > s and w not in vis and L < maxlen:
                    # 弦檢查：w 不可連 path[1..L−2]（path[0]=s 為收口點、path[L−1]=u 為當前點）
                    if any(w in adj[path[k]] for k in range(1, L - 1)):
                        continue          # 有弦 ⟹ 非面
                    stack.append((w, path + (w,), vis | {w}))
    return out


def main():
    print("=" * 78)
    print("M61 / scripts 09 — R6：UX3 阻挫數之必然性")
    print("=" * 78)

    X = load_nodes()
    n, E, Dm = build_nn_graph(X)
    adj = {i: set() for i in range(n)}
    for (a, b) in E:
        adj[a].add(b)
        adj[b].add(a)
    degs = sorted({len(adj[i]) for i in range(n)})
    chk("F1", n == 60 and len(E) == 120 and degs == [4],
        "點 = %d、邊 = %d、度數集 = %s" % (n, len(E), degs))

    # ---------- 面結構：旋轉系統（rotational system）循面 ----------
    # 只靠 3D 座標：每個頂點把 4 個鄰居按切平面極角排序，再沿「上一鄰居」循面。
    nbr = {i: sorted(adj[i]) for i in range(n)}
    rot = {}
    for i in range(n):
        e1 = X[i]
        t1 = np.cross(e1, np.array([0.0, 0.0, 1.0]))
        if np.linalg.norm(t1) < 1e-6:
            t1 = np.cross(e1, np.array([1.0, 0.0, 0.0]))
        t1 = t1 / np.linalg.norm(t1)
        t2 = np.cross(e1, t1)
        angs = sorted((float(np.arctan2((X[j] - X[j].dot(e1) * e1).dot(t2),
                                       (X[j] - X[j].dot(e1) * e1).dot(t1))), j) for j in nbr[i])
        rot[i] = [j for _, j in angs]

    def nxt(u, v):
        Lr = rot[v]
        k = Lr.index(u)
        return (v, Lr[(k - 1) % len(Lr)])

    seen_d, faces = set(), []
    for a in range(n):
        for b in nbr[a]:
            if (a, b) in seen_d:
                continue
            f, d0 = [], (a, b)
            while d0 not in seen_d:
                seen_d.add(d0)
                f.append(d0[0])
                d0 = nxt(*d0)
            faces.append(f)
    by_len = {}
    for f in faces:
        by_len[len(f)] = by_len.get(len(f), 0) + 1
    ecount = {}
    for f in faces:
        for i in range(len(f)):
            a, b = f[i], f[(i + 1) % len(f)]
            ecount[(min(a, b), max(a, b))] = ecount.get((min(a, b), max(a, b)), 0) + 1
    two_per_edge = all(v == 2 for v in ecount.values()) and len(ecount) == len(E)
    Fn = len(faces)
    euler = n - len(E) + Fn
    chk("F2", by_len == {3: 20, 4: 30, 5: 12} and two_per_edge and Fn == 62 and euler == 2,
        "面 f₃=%d、f₄=%d、f₅=%d、F=%d；每邊恰屬 2 面 = %s；Euler = %d"
        % (by_len.get(3, 0), by_len.get(4, 0), by_len.get(5, 0), Fn, two_per_edge, euler))

    # ---------- 奇面普查 ----------
    odd = [f for f in faces if len(f) % 2 == 1]
    even = [f for f in faces if len(f) % 2 == 0]
    chk("F3", len(odd) == 32 and len(even) == 30,
        "#奇面 = %d（△ %d ＋ ⬠ %d）、#偶面 = %d"
        % (len(odd), sum(1 for f in odd if len(f) == 3), sum(1 for f in odd if len(f) == 5), len(even)))

    # 邊 ↔ 奇面 之關聯（RZ1(a) 之前提）
    odd_of_edge = {}
    for f in odd:
        for i in range(len(f)):
            a, b = f[i], f[(i + 1) % len(f)]
            k = (min(a, b), max(a, b))
            odd_of_edge[k] = odd_of_edge.get(k, 0) + 1
    multi = {k: v for k, v in odd_of_edge.items() if v > 1}
    # 每個奇面有 3 或 5 條邊；20△ ＋ 12⬠ 共 120 個「邊-面」席位
    slots = sum(len(f) for f in odd)
    chk("F4", not multi and len(odd) == 32 and slots == 120 and len(odd_of_edge) == len(E),
        "屬 ≥2 個奇面之邊 = %d 條（故各奇面之邊互斥）；奇面席位 = %d、所覆相異邊 = %d ＝ |E| = %d"
        " ⟹ 每邊恰屬一個奇面＋一個偶面；下界 #mono ≥ #奇面 = %d 成立"
        % (len(multi), slots, len(odd_of_edge), len(E), len(odd)))

    # ---------- 上游阻挫集：係唔係某個 ±1 標記之單色邊集？ ----------
    frus = set()
    for line in open(F_FRUST):
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        p = line.split()
        u, v = int(p[0]), int(p[1])
        frus.add((min(u, v), max(u, v)))
    chk("F5", len(frus) == 32 and frus <= set(E),
        "上游阻挫邊 = %d 條、⊆ E = %s" % (len(frus), frus <= set(E)))

    # 帶奇偶約束之 DSU：E∖F 要求異色，F 要求同色
    par = list(range(n))
    rel = [0] * n          # 與父節點之差（mod 2）

    def find(x):
        if par[x] == x:
            return x, 0
        r, d = find(par[x])
        par[x] = r
        rel[x] = (rel[x] + d) % 2
        return par[x], rel[x]

    def union(x, y, w):
        rx, dx = find(x)
        ry, dy = find(y)
        if rx == ry:
            return (dx + dy) % 2 == w
        par[rx] = ry
        rel[rx] = (dx + dy + w) % 2
        return True

    ok = True
    for (a, b) in sorted(set(E) - frus):
        if not union(a, b, 1):
            ok = False
    for (a, b) in sorted(frus):
        if not union(a, b, 0):
            ok = False
    lab = {}
    for i in range(n):
        r, d = find(i)
        lab[i] = d
    mono = sorted(e for e in E if lab[e[0]] == lab[e[1]])
    cut = len(E) - len(mono)
    chk("F6", ok and sorted(mono) == sorted(frus) and cut == 88,
        "存在 ±1 標記使 E∖F 全異色、F 全同色 = %s ⟹ #mono = %d、切值 = %d"
        % (ok, len(mono), cut))

    # ---------- 上界：E∖F 二部 ⟹ 存在切成 88 ⟹ MaxCut ≥ 88 ----------
    rest = sorted(set(E) - frus)
    radj = {i: [] for i in range(n)}
    for (a, b) in rest:
        radj[a].append(b)
        radj[b].append(a)
    col, bip = {}, True
    for s in range(n):
        if s in col:
            continue
        col[s] = 0
        st = [s]
        while st:
            u = st.pop()
            for w in radj[u]:
                if w not in col:
                    col[w] = 1 - col[u]
                    st.append(w)
                elif col[w] == col[u]:
                    bip = False
    cut2 = sum(1 for (a, b) in E if col[a] != col[b])
    chk("F7", bip and len(rest) == 88 and cut2 >= 88,
        "E∖F = %d 條二部 = %s ⟹ 其標記之切值 = %d ≥ 88 ⟹ MaxCut ≥ 88" % (len(rest), bip, cut2))

    # ---------- 精確 MaxCut（兩界夾死） ----------
    chk("F8", len(odd) == 32 and len(mono) == 32 and cut == 88,
        "#mono ≥ #奇面 = %d（任意標記 ⟹ MaxCut ≤ %d）∩ 存在切 = %d（⟹ MaxCut ≥ %d）"
        "⟹ MaxCut = %d **精確**（非 hill-climb 上探）"
        % (len(odd), len(E) - len(odd), cut, cut, cut))

    # ---------- 隨機標記之單色數分佈（佐證下界非空談） ----------
    rs = np.random.RandomState(20261216)
    samples = []
    for _ in range(2000):
        s = rs.randint(0, 2, n)
        samples.append(sum(1 for (a, b) in E if s[a] == s[b]))
    info("F9 隨機標記", "2000 個隨機 ±1 標記之 #mono：min = %d、median = %d、max = %d（下界 32）"
                       % (min(samples), int(np.median(samples)), max(samples)))

    # ---------- RZ1(e) 結構式 ----------
    DEGS = [1, 3, 3, 4, 5]
    sumd = sum(DEGS)
    sumd2 = sum(d * d for d in DEGS)
    sumdd1 = sum(d * (d - 1) for d in DEGS)
    B = 4
    N_d = sumdd1
    MaxCut = cut
    ident = (len(E) - MaxCut == 2 * sumd2 - 2 * N_d == 2 * (sumd2 - sumdd1) == 2 * sumd == 2 * B ** 2)
    chk("F10", ident and len(E) == 2 * sumd2 and MaxCut == 2 * N_d,
        "#frust = |E| − MaxCut = %d − %d = %d；恆等鏈：2Σd² − 2N_d = 2(Σd² − Σd(d−1)) = 2Σd = 2B²"
        " = %d（Σd = B² = %d、MaxCut = 2N_d = %d、|E| = 2Σd² = %d）"
        % (len(E), MaxCut, len(E) - MaxCut, 2 * B ** 2, sumd, 2 * N_d, len(E)))

    payload = {
        "n": n, "edges": len(E), "faces_by_len": {str(k): v for k, v in by_len.items()},
        "F": Fn, "euler": euler, "two_faces_per_edge": bool(two_per_edge),
        "odd_faces": len(odd), "even_faces": len(even),
        "odd_face_edges": len(odd_of_edge), "edges_in_two_odd": len(multi),
        "frust_size": len(frus), "labeling_exists": bool(ok),
        "mono_count": len(mono), "maxcut": cut,
        "maxcut_lower_bound": len(odd_of_edge), "maxcut_upper_bound": 120 - 88,
        "rest_bipartite": bool(bip), "rest_edges": len(rest), "rest_cut": cut2,
        "random_mono": {"min": int(min(samples)), "median": int(np.median(samples)),
                        "max": int(max(samples)), "draws": len(samples)},
        "identity_frust_2B2": {"frust": len(E) - cut, "two_sumd": 2 * sumd,
                               "sumd": sumd, "B2": B * B, "N_d": N_d},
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
