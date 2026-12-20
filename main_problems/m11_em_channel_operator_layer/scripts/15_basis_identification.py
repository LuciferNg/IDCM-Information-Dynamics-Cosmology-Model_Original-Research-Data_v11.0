#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
M11 scripts/15 — basis 判別（獨立重算；回應 M5 2026-11-22 13:18 handoff）
=========================================================================
問題：M11 之 v1／v2 兩支（a₀ = 0.377422… vs 0.384184）之裁決，取決於
      「生產 H 之矩陣元定義於哪個 basis」，與 N1（機率歸一）無關。
      M5 docs/59 宣稱已於矩陣元層判別。本支**不引用其輸出**，由結構自行重建並逐項機核。

判準（事前寫死）：
  P1 樹：根 B=4 子、其餘 B−1=3 子、深度 4 ⟹ N_d = [1,4,12,36,108]、總 161 節點。
  P2 歸一化層基 |d⟩ = N_d^(−1/2) Σ_{i∈layer d} |i⟩ 下，⟨d|A_tree|d+1⟩ = √(N_{d+1}/N_d)，
     且非相鄰層矩陣元恰 0（無洩漏）。
  P3 生產形式之層級 OFF = [−√B, −√(B−1), −√(B−1)] 與 P2 之序列逐項相符（相對差 ≤ 1e−14）。
  P4 反支（per-site 讀法，|d⟩ = Σ_{i∈d}|i⟩ 未歸一）：⟨d|A|d+1⟩ = −N_{d+1} ⟹ 隨 d 變
     （4, 12, 36, 108）⟹ **不可能**等於生產 H 之常數 OFF ⟹ v1 非 basis 相容。
  P5 生產 H（V=0）之基態：Σ|v_d|² = 1（恰）；Σ N_d|v_d|² ≠ 1（per-site 讀法自我矛盾）。
  P6 判詞：若 P2–P5 全過 ⟹ 層機率 = |v_d|² ⟹ v2（a₀ = 0.384184）為唯一 basis 相容正典。
輸出：data/15_basis_identification.json（log 由 shell redirect 產生）
"""
import json
import os

import mpmath as mp

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(os.path.dirname(HERE), "data")
B = 4
DEPTH = 4                      # 層 0..4
CHECK = []


def chk(tag, cond, detail=""):
    CHECK.append((tag, bool(cond), detail))
    print(f"[{'PASS' if cond else 'FAIL'}] {tag}" + (f"  |  {detail}" if detail else ""))


def main():
    mp.mp.dps = 40
    print("=" * 90)
    print("M11 scripts/15 — basis 判別（獨立重算，不引用 M5 輸出）")
    print("=" * 90)

    # ---------- P1 樹 ----------
    N = [1]
    for _ in range(DEPTH):
        N.append(N[-1] * B if len(N) == 1 else N[-1] * (B - 1))
    ntot = sum(N)
    print(f"\n[P1] B={B}｜N_d = {N}｜總節點 = {ntot}")
    chk("P1 樹層節點數 N_d = [1,4,12,36,108] 且總 161", N == [1, 4, 12, 36, 108] and ntot == 161,
        f"N={N} total={ntot}")

    # ---------- 顯式建樹 ＋ A_tree ----------
    layers = [[0]]
    parent = {0: None}
    nid = 1
    for d in range(1, DEPTH + 1):
        cur = []
        for p in layers[d - 1]:
            for _ in range(B if d == 1 else B - 1):
                parent[nid] = p
                cur.append(nid)
                nid += 1
        layers.append(cur)
    edges = [(parent[c], c) for c in range(1, ntot)]
    print(f"     節點 {ntot}｜邊 {len(edges)}｜層大小 {[len(l) for l in layers]}")
    chk("P1b 邊數 = 節點數 − 1（樹）", len(edges) == ntot - 1, f"{len(edges)} vs {ntot-1}")

    # 層指示向量（未歸一／歸一）
    def layer_vec(d, normalize):
        v = {i: mp.mpf(1) for i in layers[d]}
        if normalize:
            s = mp.sqrt(len(layers[d]))
            v = {k: val / s for k, val in v.items()}
        return v

    def matel(bra, ket):
        """⟨bra|A_tree|ket⟩ = Σ_edges (bra_i ket_j + bra_j ket_i)"""
        s = mp.mpf(0)
        for i, j in edges:
            s += bra.get(i, 0) * ket.get(j, 0) + bra.get(j, 0) * ket.get(i, 0)
        return s

    # ---------- P2 歸一化層基 ----------
    print("\n[P2] 歸一化層基之矩陣元 ⟨d|A|d+1⟩ 與洩漏")
    off_norm, leak_max = [], mp.mpf(0)
    for d in range(DEPTH):
        b, k = layer_vec(d, True), layer_vec(d + 1, True)
        m = matel(b, k)
        pred = mp.sqrt(mp.mpf(N[d + 1]) / mp.mpf(N[d]))
        off_norm.append(m)
        print(f"     d={d}→{d+1}: 實算 {mp.nstr(m, 18)}｜√(N_{{d+1}}/N_d) = {mp.nstr(pred, 18)}"
              f"｜相對差 {mp.nstr(abs(m - pred) / pred, 3)}")
        for e in range(DEPTH + 1):
            if abs(e - d) > 1:
                leak_max = max(leak_max, abs(matel(b, layer_vec(e, True))))
    print(f"     非相鄰層洩漏 max = {mp.nstr(leak_max, 3)}")
    chk("P2 歸一化層基 ⟨d|A|d+1⟩ = √(N_{d+1}/N_d) 逐項，洩漏恰 0",
        all(abs(off_norm[d] - mp.sqrt(mp.mpf(N[d + 1]) / N[d])) / mp.sqrt(mp.mpf(N[d + 1]) / N[d]) < mp.mpf("1e-30")
            for d in range(DEPTH)) and leak_max == 0,
        f"off={[mp.nstr(x, 10) for x in off_norm]} leak={mp.nstr(leak_max, 3)}")

    # ---------- P3 生產形式 ----------
    prod = [-mp.sqrt(B)] + [-mp.sqrt(B - 1)] * (DEPTH - 1)
    rel = [abs(off_norm[d] - (-prod[d])) / abs(prod[d]) for d in range(DEPTH)]
    print(f"\n[P3] 生產形式 OFF = [−√B, −√(B−1)×{DEPTH-1}] = {[mp.nstr(x, 12) for x in prod]}")
    print(f"     實算 −√(N_{{d+1}}/N_d) = {[mp.nstr(-x, 12) for x in off_norm]}"
          f"｜相對差 max = {mp.nstr(max(rel), 3)}")
    chk("P3 生產 H 之常數 OFF 等於歸一化層基矩陣元（相對差 ≤ 1e−14）",
        max(rel) < mp.mpf("1e-14"), f"max rel = {mp.nstr(max(rel), 3)}")

    # ---------- P4 per-site 讀法 ----------
    print("\n[P4] per-site（未歸一層和）讀法之 ⟨d|A|d+1⟩")
    off_site = [matel(layer_vec(d, False), layer_vec(d + 1, False)) for d in range(DEPTH)]
    print(f"     = {[mp.nstr(x, 12) for x in off_site]}（= −N_{{d+1}}）⟹ 隨 d 變，非常數")
    d_dep = len(set(mp.nstr(x, 20) for x in off_site)) > 1
    chk("P4 per-site 讀法矩陣元隨 d 變 ⟹ 與生產 H 常數 OFF 不相容（v1 非 basis 相容）",
        d_dep, f"distinct={len(set(mp.nstr(x,20) for x in off_site))}")

    # ---------- P5 基態權重 ----------
    H = mp.matrix(DEPTH + 1, DEPTH + 1)
    for d in range(DEPTH):
        H[d, d + 1] = prod[d]
        H[d + 1, d] = prod[d]
    E, V = mp.eigsy(H)
    g = [V[i, 0] for i in range(DEPTH + 1)]
    s1 = mp.fsum(x * x for x in g)
    sN = mp.fsum(N[i] * g[i] * g[i] for i in range(DEPTH + 1))
    print(f"\n[P5] 生產 H（V=0）基態：E0 = {mp.nstr(E[0], 12)}")
    print(f"     v_d² = {[mp.nstr(g[i] * g[i], 8) for i in range(DEPTH + 1)]}")
    print(f"     Σ|v_d|² = {mp.nstr(s1, 15)}｜Σ N_d|v_d|² = {mp.nstr(sN, 12)}")
    chk("P5 Σ|v_d|² = 1（恰）", abs(s1 - 1) < mp.mpf("1e-30"), f"{mp.nstr(s1, 15)}")
    chk("P5b Σ N_d|v_d|² ≠ 1 ⟹ per-site 讀法自我矛盾", abs(sN - 1) > mp.mpf("1e-3"),
        f"{mp.nstr(sN, 12)}")

    # ---------- P6 判詞 ----------
    ok = all(c for _, c, _ in CHECK)
    print(f"\n[P6] 判詞：P1–P5 {'全過 ⟹ 層機率 = |v_d|² ⟹ v2（a₀ = 0.384184）唯一 basis 相容' if ok else '未全過 ⟹ 不裁'}")
    p, t = sum(1 for _, c, _ in CHECK if c), len(CHECK)
    print(f"\n檢查項 = {t}，FAIL = {t - p}")
    out = dict(B=B, depth=DEPTH, N_d=N, n_nodes=ntot, n_edges=len(edges),
               off_norm=[mp.nstr(x, 18) for x in off_norm],
               off_prod=[mp.nstr(x, 18) for x in prod],
               off_site=[mp.nstr(x, 12) for x in off_site],
               leak_max=mp.nstr(leak_max, 3),
               ground_w=[mp.nstr(g[i] * g[i], 12) for i in range(DEPTH + 1)],
               sum_w=mp.nstr(s1, 18), sum_Nw=mp.nstr(sN, 12),
               verdict="v2 basis-compatible (w=|v|^2)" if ok else "inconclusive",
               checks=[dict(tag=a, pass_=b, detail=c) for a, b, c in CHECK],
               n_pass=p, n_total=t, n_fail=t - p)
    with open(os.path.join(DATA, "15_basis_identification.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())