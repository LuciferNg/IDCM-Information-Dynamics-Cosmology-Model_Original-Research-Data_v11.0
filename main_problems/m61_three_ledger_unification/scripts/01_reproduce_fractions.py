#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M61 — 重現閘 scripts/01_reproduce_fractions.py
================================================
用途：承接 session 第一件事 —— 核 F1–F3 前提仍然成立（SESSION_START §二）。
      前提一變（任何一項 FAIL）⟹ 停手，本 M 失效。

紀律
  · 零 import 上游腳本（上游 p11 腳本只作閱讀，不 import、不 exec）
  · 純 Fraction 做份額算術；R1–R3 零浮點
  · 圖幾何（A₅ 60 點 k=4 最近鄰）用 mpmath dps=60，排序用 haversine h（對角度單調，
    避免 arccos 端點不穩）；並顯式檢 rank-4/5 邊界間隙（平手 = 4-regular 前提有歧義）
  · 輸出 data/01_reproduce.json；stdout 即 canonical log（另存 logs/01.txt）

期望（SESSION_START §二）
  [R1] 3/60 + 16/60 + 41/60 == 1
  [R2] 32/120 == 16/60 == 4/15
  [R3] 615/900 == 41/60
  [R4] p11/data/a5_routing_weighted.json：60 節點、4-regular ⟹ E=120；
       Σ frust_count = 64 ⟹ 阻挫邊 32 ⟹ 32/120
附加（本閘自行加嚴，唔改上游任何數字）
  [R5] 由原始 a5_nodes.txt 以高精度重建 k=4 最近鄰無向圖 ⟹ 度數全 4、|E|=120（獨立於上游 JSON）
  [R6] 32 條阻挫邊 ⊆ 該圖邊集；逐節點 frust_count（由 frustration_edges.txt 直算）== JSON 值
  [R7] 4-regular 無平手歧義（rank-4/5 間隙 > 0，逐節點）
"""

import json
import os
import sys
from fractions import Fraction

import mpmath as mp

mp.mp.dps = 60

V10 = "/home/wsl/Projects/IDCM-Original/IDCM-v10.0--It-From-Beat"
JSON_W = V10 + "/main_problems/p11_little_red_dots/data/a5_routing_weighted.json"
F_NODES = V10 + "/open_problems_fresh/cmb_cold_spot/data/a5_nodes.txt"
F_FRUST = V10 + "/open_problems_fresh/cmb_cold_spot/data/frustration_edges.txt"

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, os.pardir, "data", "01_reproduce.json")

RESULTS = []


def chk(tag, cond, detail):
    ok = bool(cond)
    RESULTS.append((tag, ok, detail))
    print(("[PASS] " if ok else "[FAIL] ") + tag + " :: " + detail)
    return ok


def read_pairs(path):
    rows = []
    with open(path) as fh:
        for line in fh:
            s = line.strip()
            if not s or s.startswith("#"):
                continue
            rows.append(s.split())
    return rows


def main():
    print("=" * 78)
    print("M61 reproduce gate — F1/F2/F3 前提重現")
    print("=" * 78)

    # ---------------- R1 / R2 / R3 : 純 Fraction ----------------
    s = Fraction(3, 60) + Fraction(16, 60) + Fraction(41, 60)
    chk("R1", s == 1, "3/60+16/60+41/60 = %s == 1" % s)

    eq2 = (Fraction(32, 120) == Fraction(16, 60) == Fraction(4, 15))
    chk("R2", eq2, "32/120 = %s ; 16/60 = %s ; 4/15 = %s"
        % (Fraction(32, 120), Fraction(16, 60), Fraction(4, 15)))

    eq3 = (Fraction(615, 900) == Fraction(41, 60))
    chk("R3", eq3, "615/900 = %s ; 41/60 = %s" % (Fraction(615, 900), Fraction(41, 60)))

    # ---------------- R4 : 讀上游 JSON ----------------
    with open(JSON_W) as fh:
        W = json.load(fh)
    nodes = W["nodes"]
    n = W["n_nodes"]
    fc = [int(nd["frust_count"]) for nd in nodes]
    dist = {}
    for v in fc:
        dist[v] = dist.get(v, 0) + 1
    sum_fc = sum(fc)

    chk("R4a", n == 60 and len(nodes) == 60, "n_nodes = %d ; len(nodes) = %d" % (n, len(nodes)))
    chk("R4b", sum_fc == 64, "Σ frust_count = %d (期望 64)" % sum_fc)
    chk("R4c", dist == {0: 8, 1: 40, 2: 12},
        "分佈 = %s (期望 {0:8, 1:40, 2:12})" % sorted(dist.items()))
    chk("R4d", Fraction(sum_fc, 2) == 32 and Fraction(32, 120) == Fraction(4, 15),
        "Σ/2 = %s 阻挫邊 ⟹ %s/120 = %s"
        % (Fraction(sum_fc, 2), sum_fc // 2, Fraction(sum_fc // 2, 120)))

    # ---------------- R5/R6/R7 : 高精度重建 k=4 最近鄰圖 ----------------
    rows = read_pairs(F_NODES)
    pts = [(mp.mpf(r[0]), mp.mpf(r[1])) for r in rows]  # (ra, dec) 度，字串精確轉換
    nnode = len(pts)
    rad = mp.pi / 180
    R = [(p[0] * rad, p[1] * rad) for p in pts]

    def hval(i, j):
        d1, d2 = R[i][1], R[j][1]
        dra = R[i][0] - R[j][0]
        ddec = R[i][1] - R[j][1]
        return mp.sin(ddec / 2) ** 2 + mp.cos(d1) * mp.cos(d2) * mp.sin(dra / 2) ** 2

    # 逐行排序（h 對角距單調）
    order = []
    gaps = []
    for i in range(nnode):
        hs = sorted((hval(i, j), j) for j in range(nnode) if j != i)
        order.append([j for _, j in hs])
        h4, h5 = hs[3][0], hs[4][0]
        gaps.append((i, h5 - h4, h4, h5))

    nn4 = [set(order[i][:4]) for i in range(nnode)]
    E = set()
    for i in range(nnode):
        for j in nn4[i]:
            E.add((min(i, j), max(i, j)))
    deg = [0] * nnode
    for (a, b) in E:
        deg[a] += 1
        deg[b] += 1

    chk("R5a", nnode == 60, "a5_nodes.txt 節點數 = %d" % nnode)
    chk("R5b", all(d == 4 for d in deg),
        "無向度數：min=%d max=%d 全 4=%s" % (min(deg), max(deg), all(d == 4 for d in deg)))
    chk("R5c", len(E) == 120, "|E| = %d (4-regular, 60 點 ⟹ 120)" % len(E))

    # R7 平手檢查（4-regular 之前提：每點第 4/5 近鄰唔並列）
    minvar = min(gaps, key=lambda t: t[1])
    min_gap = minvar[1]
    # 相對間隙（以 h4 標度）
    rel = min_gap / minvar[2] if minvar[2] != 0 else mp.mpf(0)
    chk("R7", min_gap > 0,
        "rank-4/5 最小間隙 = %s (node %d, 相對 h4 = %s) ⟹ 無平手歧義"
        % (mp.nstr(min_gap, 12), minvar[0], mp.nstr(rel, 8)))
    # 報最細相對間隙（資訊用）
    rels = sorted((( (g[1] / g[2]) if g[2] != 0 else mp.mpf(0)), g[0]) for g in gaps)
    print("       排名前五細相對間隙: " +
          ", ".join("node%d:%s" % (nd, mp.nstr(v, 6)) for v, nd in rels[:5]))

    # ---------------- R6 : 阻挫邊 ⊆ E，逐點計數一致 ----------------
    frows = read_pairs(F_FRUST)
    fset = set()
    for r in frows:
        u, v = int(r[0]), int(r[1])
        fset.add((min(u, v), max(u, v)))
    outside = sorted(fset - E)
    chk("R6a", len(fset) == 32, "frustration_edges.txt 條數 = %d (期望 32, 已去重)" % len(fset))
    chk("R6b", len(outside) == 0,
        "32 條阻挫邊 ⊆ k=4 圖邊集? 越界數 = %d %s"
        % (len(outside), ("例: " + str(outside[:6])) if outside else ""))
    fcount = [0] * nnode
    for (u, v) in fset:
        fcount[u] += 1
        fcount[v] += 1
    mismatch = [(i, fcount[i], fc[i]) for i in range(nnode) if fcount[i] != fc[i]]
    chk("R6c", len(mismatch) == 0,
        "逐節點 frust_count：txt 直算 vs JSON，不一致數 = %d %s"
        % (len(mismatch), ("例: " + str(mismatch[:6])) if mismatch else ""))
    chk("R6d", sum(fcount) == sum_fc,
        "兩路 Σ = %d 對 %d" % (sum(fcount), sum_fc))

    # 份額（若 |E| 真係 120）
    frac = Fraction(len(fset), len(E))
    print("\n[INFO] 阻挫邊佔比 = %d/%d = %s = %s"
          % (len(fset), len(E), frac, mp.nstr(mp.mpf(frac.numerator) / frac.denominator, 20)))
    print("[INFO] 4/15 = %s" % mp.nstr(mp.mpf(4) / 15, 20))

    payload = {
        "n_nodes_json": n,
        "n_nodes_txt": nnode,
        "sum_frust_count": sum_fc,
        "frust_count_dist": {str(k): v for k, v in sorted(dist.items())},
        "frust_edges": len(fset),
        "undirected_edges": len(E),
        "degrees": deg,
        "frust_edges_outside_graph": len(outside),
        "frac_frust_over_E": "%d/%d" % (frac.numerator, frac.denominator),
        "min_rank45_gap": mp.nstr(min_gap, 20),
        "min_rank45_gap_node": minvar[0],
        "checks": [{"tag": t, "pass": ok, "detail": d} for t, ok, d in RESULTS],
        "n_pass": sum(1 for _, ok, _ in RESULTS if ok),
        "n_total": len(RESULTS),
    }
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as fh:
        json.dump(payload, fh, indent=2, ensure_ascii=False)

    np_, nt = payload["n_pass"], payload["n_total"]
    print("\n" + "=" * 78)
    print("RESULT %d/%d %s" % (np_, nt, "ALL PASS" if np_ == nt else "HAS FAIL"))
    print("=" * 78)
    return 0 if np_ == nt else 1


if __name__ == "__main__":
    sys.exit(main())
