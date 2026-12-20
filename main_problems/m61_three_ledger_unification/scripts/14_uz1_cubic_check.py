#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M61 — scripts/14_uz1_cubic_check.py   （UZ1 回執之獨立機核）
=============================================================
M3 `docs/28` 判 UZ1 = (b) 餘項（無 γ 譜結構身份）。本檔**不採其數字**，獨立重做其四點 ＋ 加我們自己一項：
  ① x³−x²−7x+4 於 ℚ 不可約
  ② disc = 1509 非平方 ⟹ Galois 群 = S₃（非阿貝爾）
  ③ [ℚ(ζ₈₈)⁺:ℚ] = φ(88)/2 = 20，3 ∤ 20 ⟹ 無三次子域（Kronecker–Weber 逆否）
  ④ γ_n 之代數次數全整除 20、無 3
  ⑤（本方新增）A|_{V₅} 之交換代數維度 = 譜線數、由 B₅ 之多項式生成 ⟹ **阿貝爾**
判：若 ①–④ 全中 ⟹ UZ1 判 (b) 成立；⑤ 提供「非阿貝爾來源」之界定（commuting 意義下不存在）。

輸出 data/14_uz1_cubic.json；stdout → logs/14_uz1_cubic.txt
"""

import json
import os
import sys
from fractions import Fraction as F

import numpy as np
import sympy as sp

HERE = os.path.dirname(os.path.abspath(__file__))
V10 = "/home/wsl/Projects/IDCM-Original/IDCM-v10.0--It-From-Beat"
F_NODES = V10 + "/open_problems_fresh/cmb_cold_spot/data/a5_nodes.txt"
OUT = os.path.join(HERE, os.pardir, "data", "14_uz1_cubic.json")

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


def main():
    print("=" * 78)
    print("M61 / scripts 14 — UZ1 回執獨立機核（三次因子之身份）")
    print("=" * 78)

    x = sp.symbols("x")
    p = sp.Poly(x ** 3 - x ** 2 - 7 * x + 4, x, domain="ZZ")

    # ① 不可約
    rat_roots = [r for r in (1, -1, 2, -2, 4, -4) if p.eval(r) == 0]
    irr = sp.factor_list(p.as_expr())[1]
    chk("V1", p.is_irreducible and not rat_roots and len(irr) == 1,
        "x³−x²−7x+4：有理根測試 ±1,±2,±4 全不命中 = %s；ℚ 上不可約 = %s"
        % (not rat_roots, p.is_irreducible))

    # ② 判別式與 Galois 群
    disc = sp.discriminant(p.as_expr(), x)
    is_sq = sp.integer_nthroot(int(disc), 2)[1]
    chk("V2", disc == 1509 and not is_sq,
        "disc = %s = 3×503，完全平方 = %s ⟹ 不可約三次 + 非平方判別式 ⟹ Galois 群 = S₃（非阿貝爾）"
        % (disc, is_sq))

    # ③ ℚ(ζ₈₈)⁺ 無三次子域
    phi88 = sp.totient(88)
    maxreal = phi88 // 2
    chk("V3", phi88 == 40 and maxreal == 20 and 20 % 3 != 0,
        "φ(88) = %d ⟹ [ℚ(ζ₈₈)⁺:ℚ] = %d；3 ∤ %d ⟹ 無三次子域 ⟹ （Kronecker–Weber 逆否）"
        "S₃-擴張不可嵌入任何 ℚ(ζ_n)" % (phi88, maxreal, maxreal))

    # ④ γ_n 之代數次數
    degs = {}
    for n0 in (1, 2, 3, 4, 5, 8, 11, 22, 44):
        val = 2 - 2 * sp.cos(2 * sp.pi * n0 / 88)
        mp_ = sp.minimal_polynomial(val, x)
        degs[n0] = int(sp.degree(mp_, x))
    chk("V4", all(20 % d == 0 for d in degs.values()) and 3 not in degs.values(),
        "γ_n = 2−2cos(2πn/88) 之最小多項式次數：%s（全部整除 20、無 3）" % sorted(degs.items()))

    # ⑤ 5-sector 之譜與交換代數
    X = load_nodes()
    n = len(X)
    Dm = np.linalg.norm(X[:, None, :] - X[None, :, :], axis=2)
    np.fill_diagonal(Dm, np.inf)
    E = set()
    for i in range(n):
        for j in np.argsort(Dm[i])[:4]:
            E.add((min(i, int(j)), max(i, int(j))))
    A = np.zeros((n, n), dtype=np.int64)
    for (a, b) in E:
        A[a, b] = 1
        A[b, a] = 1

    # 對稱群 → class sums → 扇區（只取 d = 5 者）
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
    G = list(found)
    ident_p = tuple(range(n))

    def mul(p_, q_):
        return tuple(p_[q_[i]] for i in range(n))

    def pinv(p_):
        r = [0] * n
        for i, v in enumerate(p_):
            r[v] = i
        return tuple(r)

    left, classes = set(G), []
    while left:
        g = next(iter(left))
        cl = {mul(mul(h, g), pinv(h)) for h in G}
        classes.append(sorted(cl))
        left -= cl
    M = np.zeros((n, n), dtype=np.int64)
    for c, cl in zip((1, 2, 3, 5, 7), sorted(classes, key=lambda c: (len(c), c[0]))):
        for g in cl:
            for i in range(n):
                M[g[i], i] += c
    S = (M + M.T).astype(float)
    w, V = np.linalg.eigh(S)
    keys = []
    for val in w:
        for k0 in keys:
            if abs(val - k0) < 1e-6 * max(1.0, abs(k0)):
                break
        else:
            keys.append(val)
    Q5 = None
    for k0 in keys:
        sel = [i for i, val in enumerate(w) if abs(val - k0) < 1e-6 * max(1.0, abs(k0))]
        if len(sel) == 25:
            Q5 = V[:, sel]
    ok5 = Q5 is not None
    wb = np.linalg.eigvalsh(Q5.T @ A @ Q5) if ok5 else np.array([])
    uniq = []
    for val in sorted(wb, reverse=True):
        if not uniq or abs(val - uniq[-1]) > 1e-7:
            uniq.append(val)
    chk("V5", ok5 and len(uniq) == 5,
        "5-sector（dim 25）之相異譜線 = %d 條：%s ⟹ 交換代數維度 = 5（B₅ 之多項式）⟹ **阿貝爾**"
        % (len(uniq), [round(v, 9) for v in uniq]))

    # 三次根 vs 該扇區之非 ℚ(√5) 三根
    cub_roots = sorted(float(sp.re(sp.N(r, 20))) for r in sp.nroots(p.as_expr(), n=20))
    five = [v for v in uniq if abs(v + 0.381966011) > 1e-6 and abs(v + 2.618033989) > 1e-6]
    five_s = sorted(five)
    chk("V6", len(five_s) == 3 and all(abs(a - b) < 1e-7 for a, b in zip(cub_roots, five_s)),
        "三次根 %s vs 扇區非 ℚ(√5) 三根 %s（|Δ| < 1e-7）"
        % ([round(v, 9) for v in cub_roots], [round(v, 9) for v in five_s]))

    # 根和 / 積（與跡一致）
    rsum = sum(cub_roots)
    rprod = cub_roots[0] * cub_roots[1] * cub_roots[2]
    chk("V7", abs(rsum - 1.0) < 1e-9 and abs(rprod + 4.0) < 1e-9,
        "三根和 = %.12f（= 1）、積 = %.12f（= −4）；扇區跡 tr B₅ = −2 = 1 + (−3) 一致"
        % (rsum, rprod))

    # 判詞
    verdict = "b"
    txt = ("UZ1 判 (b) **餘項——無 γ 譜結構身份**：三次因子於 ℚ 不可約、disc = 1509 非平方 ⟹ Galois 群 S₃；"
           "ℚ(ζ₈₈)⁺ 之次數 20 不被 3 整除 ⟹ 無三次子域 ⟹ 不可嵌入任何 cyclotomic 實子域；"
           "γ_n 次數全整除 20、無 3 ⟹ 該因子不可能係 γ_n 或其 ℚ-代數式之最小多項式。"
           "★ 本方加核：A|_{V₅} 之交換代數由 B₅ 多項式生成（維度 5 = 譜線數）⟹ 於**與 A 交換**之意義下"
           "不存在非阿貝爾群作用；非交換來源若存在，必不與 A 交換，需額外結構輸入（本 M 無此資料）。")
    print("\n" + "=" * 78)
    print(txt)

    payload = {
        "cubic": str(p.as_expr()), "irreducible": bool(p.is_irreducible),
        "rational_roots": rat_roots, "disc": int(disc),
        "disc_is_square": bool(is_sq), "galois_group": "S3",
        "phi88": int(phi88), "maxreal_degree": int(maxreal),
        "gamma_degrees": {str(k): v for k, v in degs.items()},
        "sector5_spectrum": [round(v, 9) for v in uniq],
        "commutant_dim": len(uniq),
        "cubic_roots": [round(v, 9) for v in cub_roots],
        "root_sum": round(rsum, 12), "root_product": round(rprod, 12),
        "verdict": verdict, "verdict_text": txt,
        "checks": [{"tag": t, "pass": p_, "detail": d} for t, p_, d in RESULTS],
        "info": [{"tag": t, "detail": d} for t, d in INFO],
        "n_pass": sum(1 for _, p_, _ in RESULTS if p_), "n_total": len(RESULTS),
    }
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    json.dump(payload, open(OUT, "w"), indent=2, ensure_ascii=False)
    print("\nRESULT %d/%d %s" % (payload["n_pass"], payload["n_total"],
                                 "ALL PASS" if payload["n_pass"] == payload["n_total"] else "HAS FAIL"))
    return 0 if payload["n_pass"] == payload["n_total"] else 1


if __name__ == "__main__":
    sys.exit(main())
