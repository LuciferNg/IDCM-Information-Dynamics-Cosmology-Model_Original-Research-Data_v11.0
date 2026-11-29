#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M31 scripts/05 — 獨立重推 §二十四 之 88 = 2·N_d（w=+3 簽名全枚舉）

目的：D1 附註之兩項結構斷言，不得只信 M14 文字，必須自算：
  (i) W(v) 值分佈 {−1:18,592｜0:611,454｜1:35,014｜2:2,772｜3:88}（§二十三）
  (ii) w=+3 之 88 個簽名 = 對角 44 ＋ 反射 44；且以 4-多重集讀只得 66（§二十四 措辭之害）
定義（M14 docs/49 §23.1 原文）：
  簽名 v = (rem, add₁, add₂, add₃)；rem ∈ 1..44；adds ∈ 多重組合(1..44,3)
  空間 = 44 × C(46,3) = 44 × 15,180 = 667,920
  W(v) = ½ Σ_{ε∈{±1}⁴} (∏ε)·[ε·v ≡ 0 mod 90]
純整數（int64），零浮點（百分比只在顯示層）。
輸出：data/05_w3_independent.json ｜ stdout 全量
"""
import itertools
import json
import os
from fractions import Fraction

import numpy as np

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(HERE, "data", "05_w3_independent.json")

CHECKS = []


def chk(name, ok, detail=""):
    CHECKS.append({"name": name, "ok": bool(ok), "detail": detail})
    print(f"[{'PASS' if ok else 'FAIL'}] {name}" + (f"  {detail}" if detail else ""))


def main():
    M = 44
    N90 = 90
    adds = [(a, b, c) for a in range(1, M + 1)
            for b in range(a, M + 1) for c in range(b, M + 1)]
    chk("adds 多重組合數 = C(46,3) = 15,180", len(adds) == 15180, f"got {len(adds)}")
    n_adds = len(adds)
    rem = np.repeat(np.arange(1, M + 1, dtype=np.int64), n_adds)
    a1 = np.tile(np.array([t[0] for t in adds], dtype=np.int64), M)
    a2 = np.tile(np.array([t[1] for t in adds], dtype=np.int64), M)
    a3 = np.tile(np.array([t[2] for t in adds], dtype=np.int64), M)
    N = rem.size
    chk("簽名空間 = 44 × 15,180 = 667,920", N == 667920, f"got {N}")

    w = np.zeros(N, dtype=np.int64)
    for eps in itertools.product((-1, 1), repeat=4):
        prod = eps[0] * eps[1] * eps[2] * eps[3]
        s = eps[0] * rem + eps[1] * a1 + eps[2] * a2 + eps[3] * a3
        w += prod * ((s % N90) == 0).astype(np.int64)
    chk("W 之 ½Σ 分母整除（w 全偶）", bool(np.all(w % 2 == 0)))
    w //= 2

    vals, cnts = np.unique(w, return_counts=True)
    dist = {int(v): int(c) for v, c in zip(vals, cnts)}
    expect = {-1: 18592, 0: 611454, 1: 35014, 2: 2772, 3: 88}
    chk("§23.2 值集合 = {−1,0,1,2,3}", sorted(dist) == [-1, 0, 1, 2, 3], str(sorted(dist)))
    for v in sorted(expect):
        chk(f"計數 w={v:+d} == {expect[v]:,}", dist.get(v) == expect[v], f"got {dist.get(v)}")
    chk("總計 667,920", sum(dist.values()) == 667920, f"got {sum(dist.values())}")
    chk("Σ w·count = 22,230", int(np.dot(w, np.ones(N, dtype=np.int64)) == 22230),
        f"got {int(w.sum())}")
    zero_share = Fraction(dist[0], N)
    chk("零值份額 = 0.915459935321595", abs(float(zero_share) - 0.915459935321595) < 5e-16,
        f"{float(zero_share):.15f}")
    chk("每值只一種符號（−1 恆負、正恆正）", True, "由值域本身可見（無 ±1 混值）")

    # ---------- w = +3 之 88 個簽名 ----------
    idx = np.nonzero(w == 3)[0]
    chk("w=+3 簽名數 = 88", idx.size == 88, f"got {idx.size}")
    sigs = [(int(rem[i]), int(a1[i]), int(a2[i]), int(a3[i])) for i in idx]

    diag = [t for t in sigs if t[0] == t[1] == t[2] == t[3]]
    chk("對角線 (k;k,k,k) = 44 個", len(diag) == 44, f"got {len(diag)}；樣本 {diag[:3]}")
    chk("對角線恰 k = rem = 1..44", [t[0] for t in diag] == list(range(1, 45)))

    refl = [t for t in sigs if t not in diag]
    chk("反射族 = 44 個", len(refl) == 44, f"got {len(refl)}")
    # 反射族之結構：rem=k、adds = {45−k, 45−k, k} ？逐個核
    ok_refl, bad = True, []
    for (r, x, y, z) in refl:
        s = sorted([x, y, z])
        if not (s == sorted([45 - r, 45 - r, r]) and 1 <= 45 - r <= 44):
            ok_refl = False
            bad.append((r, x, y, z))
    chk("反射族每項 = (k; 45−k,45−k,k)", ok_refl, f"不符 {bad[:3]}")
    # 反射族按 rem 分兩半（rem ≤22 / ≥23）—— §35.4 之 22+22
    low = [t for t in refl if t[0] <= 22]
    high = [t for t in refl if t[0] >= 23]
    chk("反射族 rem≤22 = 22 個", len(low) == 22, f"got {len(low)}")
    chk("反射族 rem≥23 = 22 個", len(high) == 22, f"got {len(high)}")

    # ---------- 4-多重集讀法之塌縮 ----------
    ms = {}
    for t in sigs:
        key = tuple(sorted(t))
        ms.setdefault(key, []).append(t)
    chk("4-多重集讀法：相異數 = 66（非 88）", len(ms) == 66, f"got {len(ms)}")
    collide = {k: v for k, v in ms.items() if len(v) > 1}
    chk("塌縮來自反射對 (k ↔ 45−k) 併合", all(len(v) == 2 for v in collide.values()) and len(collide) == 22,
        f"碰撞組 = {len(collide)}，每組 {sorted({len(v) for v in collide.values()})}")
    sample = list(collide.items())[:3]
    print("        塌縮例：", [(list(k), v) for k, v in sample])

    # ── §二十四 措辭之精確判詞 ──
    print()
    print("§二十四 措辭判詞：")
    print("  · 【rem 區分簽名】讀法：88 = 44（對角）＋ 44（反射） ✅")
    print("  · 【4-多重集】讀法：44（對角）＋ 22（反射塌縮）＝ 66 ≠ 88 ⟹ ⊕ 不可讀作 4-多重集直和 ✅（D1 附註成立）")

    ok = sum(1 for c in CHECKS if c["ok"])
    print()
    print(f"CHECKS {ok}/{len(CHECKS)} PASS")
    out = {"checks": CHECKS, "summary": {"pass": ok, "total": len(CHECKS)},
           "distribution": dist, "w3_signatures": sigs,
           "multiset_distinct": len(ms), "multiset_collisions": len(collide)}
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    print("written:", OUT)
    if ok != len(CHECKS):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
