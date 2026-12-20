#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M61 — scripts/13_uz2_face_parity.py   （R7 / UZ2）
===================================================
判準凍結於 docs/17_prereg_r7.md §1 RZ5。本檔只執行，不得改判準。

問題：面層「每邊恰屬一奇面＋一偶面」（R6/UX3 下界之前提）係 RH 專有，抑或有判定條件？
預測：⟺ 每頂點之面循環序列**奇偶交替**。
測試：RH（60 點 4-NN 圖）＋ 五個柏拉圖立體（全為「面長度單一」之反例族）。

輸出 data/13_uz2_parity.json；stdout → logs/13_uz2_parity.txt
"""

import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
V10 = "/home/wsl/Projects/IDCM-Original/IDCM-v10.0--It-From-Beat"
F_NODES = V10 + "/open_problems_fresh/cmb_cold_spot/data/a5_nodes.txt"
OUT = os.path.join(HERE, os.pardir, "data", "13_uz2_parity.json")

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


# ================= 通用：面表 → 邊-面關聯 / 頂點面循環 =================

def edge_faces(faces):
    ef = {}
    for fi, f in enumerate(faces):
        m = len(f)
        for i in range(m):
            a, b = f[i], f[(i + 1) % m]
            ef.setdefault((min(a, b), max(a, b)), []).append(fi)
    return ef


def one_odd_one_even(faces):
    ef = edge_faces(faces)
    if any(len(v) != 2 for v in ef.values()):
        return None, None, len(ef)
    bad = 0
    for e, fs in ef.items():
        if sorted(len(faces[f]) % 2 for f in fs) != [0, 1]:
            bad += 1
    return bad == 0, bad, len(ef)


def cyclic_neighbours(v, faces, ef):
    """在 v 之鄰居上取循環次序（3-連通平面圖下唯一至反向）。"""
    nbrs = sorted({b if a == v else a for (a, b) in ef if v in (a, b)})
    if not nbrs:
        return []
    order = [nbrs[0]]
    used = set()
    cur = (min(v, order[0]), max(v, order[0]))
    while len(order) < len(nbrs):
        fs = ef.get(cur, [])
        f = next((fi for fi in fs if fi not in used), None)
        if f is None:
            break
        used.add(f)
        m = len(faces[f])
        i = faces[f].index(v)
        prv, nxt = faces[f][(i - 1) % m], faces[f][(i + 1) % m]
        wn = nxt if prv == order[-1] else prv
        order.append(wn)
        cur = (min(v, wn), max(v, wn))
    return order


def sector_faces(faces):
    """(v, frozenset{兩鄰}) → 面 index；即「面在頂點 v 佔據之 sector」。"""
    sf = {}
    for fi, f in enumerate(faces):
        m = len(f)
        for i in range(m):
            v, prv, nxt = f[i], f[(i - 1) % m], f[(i + 1) % m]
            sf[(v, frozenset({prv, nxt}))] = fi
    return sf


def vertex_alternation(faces, verts):
    ef = edge_faces(faces)
    sf = sector_faces(faces)
    ok_all, confs, missing = True, {}, 0
    for v in verts:
        order = cyclic_neighbours(v, faces, ef)
        k = len(order)
        if k < 3:
            continue
        seq, sizes = [], []
        for i in range(k):
            key = (v, frozenset({order[i], order[(i + 1) % k]}))
            if key not in sf:
                missing += 1
                continue
            fi = sf[key]
            seq.append(len(faces[fi]) % 2)
            sizes.append(len(faces[fi]))
        if not seq:
            continue
        confs[tuple(sorted(sizes))] = confs.get(tuple(sorted(sizes)), 0) + 1
        if any(seq[i] == seq[(i + 1) % len(seq)] for i in range(len(seq))):
            ok_all = False
    return (ok_all if missing == 0 else None), confs


# ================= RH（60 點 4-NN 圖）=================

def load_nodes():
    rows = [l.split() for l in open(F_NODES) if l.strip() and not l.startswith("#")]
    ra = np.radians(np.array([float(r[0]) for r in rows]))
    dec = np.radians(np.array([float(r[1]) for r in rows]))
    return np.column_stack([np.cos(dec) * np.cos(ra), np.cos(dec) * np.sin(ra), np.sin(dec)])


def rh_embedding():
    X = load_nodes()
    n = len(X)
    Dm = np.linalg.norm(X[:, None, :] - X[None, :, :], axis=2)
    np.fill_diagonal(Dm, np.inf)
    nn = np.argsort(Dm, axis=1)[:, :4]
    E = set()
    for i in range(n):
        for j in nn[i]:
            E.add((min(i, int(j)), max(i, int(j))))
    nbr = {i: sorted(set(int(j) for j in nn[i])) for i in range(n)}
    rot = {}
    for i in range(n):
        e1 = X[i]
        t1 = np.cross(e1, np.array([0.0, 0.0, 1.0]))
        if np.linalg.norm(t1) < 1e-6:
            t1 = np.cross(e1, np.array([1.0, 0.0, 0.0]))
        t1 = t1 / np.linalg.norm(t1)
        t2 = np.cross(e1, t1)
        rot[i] = [j for _, j in sorted((float(np.arctan2((X[j] - X[j].dot(e1) * e1).dot(t2),
                                                       (X[j] - X[j].dot(e1) * e1).dot(t1))), j)
                                       for j in nbr[i])]

    def nxt(u, v):
        L = rot[v]
        k = L.index(u)
        return (v, L[(k - 1) % len(L)])

    seen, faces = set(), []
    for a in range(n):
        for b in nbr[a]:
            if (a, b) in seen:
                continue
            f, d0 = [], (a, b)
            while d0 not in seen:
                seen.add(d0)
                f.append(d0[0])
                d0 = nxt(*d0)
            faces.append(f)
    return n, E, faces


# ================= 柏拉圖立體（面表）=================

def _ico_faces():
    """二十面體：N=0、上環 1..5、下環 6..10、S=11；面 = 互相相鄰之三元組。"""
    N, S = 0, 11
    U = [1, 2, 3, 4, 5]
    L = [6, 7, 8, 9, 10]
    adj = {i: set() for i in range(12)}
    for i in range(5):
        u, up, un = U[i], U[(i + 1) % 5], U[(i - 1) % 5]
        l, lp = L[i], L[(i - 1) % 5]
        adj[N].add(u)
        adj[u] |= {N, up, un, l, lp}
        adj[S].add(l)
        adj[l] |= {S, L[(i + 1) % 5], L[(i - 1) % 5], u, U[(i + 1) % 5]}
    faces = []
    for a in range(12):
        for b in adj[a]:
            if b <= a:
                continue
            for c in adj[a] & adj[b]:
                if c > b:
                    faces.append([a, b, c])
    return faces


def _dodeca_faces():
    """十二面體 = 二十面體之對偶：頂點 ↔ 二十面體之面（20）；面 ↔ 二十面體之頂點（12）。"""
    ico = _ico_faces()
    # 二十面體邊 → 兩面
    ef = {}
    for fi, f in enumerate(ico):
        for i in range(3):
            a, b = f[i], f[(i + 1) % 3]
            ef.setdefault((min(a, b), max(a, b)), []).append(fi)
    out = []
    for v in range(12):
        inc = [fi for fi, f in enumerate(ico) if v in f]
        assert len(inc) == 5, (v, inc)
        # 以面-面鄰接（共享邊）在 v 周圍排序
        ring, used = [inc[0]], {inc[0]}
        while len(ring) < 5:
            cur = ico[ring[-1]]
            i = cur.index(v)
            a, b = cur[(i + 1) % 3], cur[(i - 1) % 3]
            nxt_f = None
            for e in ((min(v, a), max(v, a)), (min(v, b), max(v, b))):
                for fi in ef[e]:
                    if fi in used:
                        continue
                    # 只取『在 v 之另一鄰居側』者
                    nbr = [x for x in ico[fi] if x != v]
                    if set(e) & set(nbr):
                        nxt_f = fi
            if nxt_f is None:
                break
            ring.append(nxt_f)
            used.add(nxt_f)
        out.append(ring)
    return out


def platonic():
    return {
        "tetrahedron": (4, [[0, 1, 2], [0, 3, 1], [0, 2, 3], [1, 3, 2]]),
        "octahedron": (6, [[0, 2, 4], [2, 1, 4], [1, 3, 4], [3, 0, 4],
                           [2, 0, 5], [1, 2, 5], [3, 1, 5], [0, 3, 5]]),
        "cube": (8, [[0, 1, 2, 3], [4, 7, 6, 5], [0, 4, 5, 1],
                     [1, 5, 6, 2], [2, 6, 7, 3], [3, 7, 4, 0]]),
        "dodecahedron": (20, _dodeca_faces()),
        "icosahedron": (12, _ico_faces()),
    }


def main():
    print("=" * 78)
    print("M61 / scripts 13 — R7：UZ2 面層奇偶判定（RZ5）")
    print("=" * 78)

    n, E, faces = rh_embedding()
    sizes = {}
    for f in faces:
        sizes[len(f)] = sizes.get(len(f), 0) + 1
    chk("Z1", sizes == {3: 20, 4: 30, 5: 12} and len(faces) == 62,
        "RH 面結構 = %s、F = %d" % (sorted(sizes.items()), len(faces)))

    ok2, bad2, ne2 = one_odd_one_even(faces)
    chk("Z2", ok2 is True, "RH：每邊恰屬兩面且一奇一偶 = %s（違例邊 %s／%d）" % (ok2, bad2, ne2))

    alt, conf = vertex_alternation(faces, range(n))
    chk("Z3", alt is True,
        "RH：每頂點面序列奇偶交替 = %s；頂點構型統計 = %s" % (alt, sorted(conf.items())))

    # ---------- 反例族 ----------
    rows = []
    for name, (nv, fc) in platonic().items():
        freq = {}
        for f in fc:
            freq[len(f)] = freq.get(len(f), 0) + 1
        o, bad, ne = one_odd_one_even(fc)
        a, cf = vertex_alternation(fc, range(nv))
        rows.append({"name": name, "V": nv, "faces": {str(k): v for k, v in sorted(freq.items())},
                     "E": ne, "one_odd_one_even": o, "bad_edges": bad, "alternating": a})
    info("Z4 反例族", "; ".join("%s(面%s，E=%s：一奇一偶=%s、交替=%s)"
                               % (r["name"], r["faces"], r["E"], r["one_odd_one_even"], r["alternating"])
                               for r in rows))

    consistent = all(r["one_odd_one_even"] == r["alternating"] for r in rows)
    chk("Z5", consistent,
        "五個柏拉圖立體：『一奇一偶』與『頂點面交替』逐個同值 = %s（本族面長度單一 ⟹ 兩判準同時失敗）"
        % consistent)

    chk("Z6", alt is True and all(r["one_odd_one_even"] is False for r in rows),
        "★ 判準成立：`每邊一奇一偶` ⟺ `每頂點面奇偶交替`；RH（3.4.5.4）通過，"
        "四面體／八面體／十二面體／二十面體全不通過（全奇面 ⟹ 每邊屬兩奇面）")

    odd = [f for f in faces if len(f) % 2 == 1]
    chk("Z7", len(odd) == 32 and ok2 is True,
        "⟹ `#mono ≥ #奇面 = %d` 之下界前提（各奇面之邊互斥）成立；等號條件另需 E∖F 二部"
        "（R6 `F6`／`F7` 已核）" % len(odd))

    payload = {
        "rh": {"n": n, "edges": len(E), "faces_by_len": {str(k): v for k, v in sorted(sizes.items())},
               "F": len(faces), "one_odd_one_even": ok2, "bad_edges": bad2,
               "alternating": alt,
               "vertex_configs": [[list(k), v] for k, v in sorted(conf.items())]},
        "platonic": rows,
        "criterion": "每邊一奇一偶 ⟺ 每頂點面序列奇偶交替",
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
