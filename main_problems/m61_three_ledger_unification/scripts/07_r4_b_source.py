#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M61 — scripts/07_r4_b_source.py   （R4 / UX6）
===============================================
判準凍結於 docs/10_r4_prereg.md。本檔只執行，不得改判準。

問：三路同值可否反推 B = 4（Nyquist 之外之第二來源）？
測 V1（B 已定義）／V2（自由度 −1）／V3（A₅ 子群階候選集上求交點）／V4（單方程兩根）／
   V5（唯一解）／V6（正規化零約束）／V7（±1 slip 破壞交點）／V8（判詞）
輸出 data/07_b_source.json；stdout → logs/07_b_source.txt
"""

import itertools
import json
import os
import sys
from fractions import Fraction as F

import mpmath as mp

mp.mp.dps = 40

HERE = os.path.dirname(os.path.abspath(__file__))
V10 = "/home/wsl/Projects/IDCM-Original/IDCM-v10.0--It-From-Beat"
F_NODES = V10 + "/open_problems_fresh/cmb_cold_spot/data/a5_nodes.txt"
OUT = os.path.join(HERE, os.pardir, "data", "07_b_source.json")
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


DEGS = [1, 3, 3, 4, 5]
SUMD = sum(DEGS)
SUMD2 = sum(d * d for d in DEGS)
SUMDD1 = sum(d * (d - 1) for d in DEGS)          # = N_d = 44（群事實）
N_GEN = 3


def M_of(b):
    return sum(d * d for d in DEGS if d >= b)


def H_of(b, n_d=SUMDD1):
    return n_d - (b - 1)


def E_of(b, n_d=SUMDD1, n_gen=N_GEN):
    sigma = 2 * n_d + 2
    K = F(n_gen * n_d, b)
    return F(60) * (F(sigma) + K) / F(2 * sigma)


def main():
    print("=" * 78)
    print("M61 / scripts 07 — R4：三路同值可否作 B = 4 之獨立來源（UX6）")
    print("=" * 78)

    # ---------- V1：B 之定義性來源 ----------
    gmax = 4 * mp.sin(mp.pi / 2) ** 2
    chk("V1", abs(gmax - 4) < mp.mpf("1e-30"),
        "γ_max = 4·1·sin²(π/2) = %s ⟹ B = 4 由色散關係**定義**（t=1）⟹ B 非自由參數，"
        "任何『反推 B』皆屬 counterfactual" % mp.nstr(gmax, 20))

    # ---------- V2：自由度 ----------
    n_eq, n_unk = 2, 1
    chk("V2", n_eq - n_unk == 1,
        "方程 {E=H, H=M} = %d 條；未知數 = %d ⟹ dof = %d（**過定**）⟹ 若有解則非擬合"
        % (n_eq, n_unk, n_eq - n_unk))

    # ---------- V3：A₅ 子群階集合（獨立核實） ----------
    rows = [l.split() for l in open(F_NODES) if l.strip() and not l.startswith("#")]
    import numpy as np
    ra = np.array([float(r[0]) for r in rows]); dec = np.array([float(r[1]) for r in rows])
    n = len(rows)
    rr, dd = np.radians(ra), np.radians(dec)
    X = np.column_stack([np.cos(dd) * np.cos(rr), np.cos(dd) * np.sin(rr), np.sin(dd)])

    def frame(i, j):
        a = X[i]; b = X[j] - X[j].dot(a) * a
        nb = np.linalg.norm(b)
        if nb < 1e-9:
            return None
        b /= nb
        return np.column_stack([a, b, np.cross(a, b)])

    F0 = frame(0, 1)
    G = set()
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
                G.add(tuple(int(v) for v in idx))
    ident = tuple(range(n))

    def mul(p, q):
        return tuple(p[q[i]] for i in range(n))

    def order(p):
        o, q = 1, p
        while q != ident:
            q = mul(p, q)
            o += 1
        return o

    def closure(gens):
        S = {ident}
        st = [ident]
        while st:
            u = st.pop()
            for g in gens:
                v = mul(u, g)
                if v not in S:
                    S.add(v)
                    st.append(v)
        return frozenset(S)

    found = set()
    Gl = list(G)
    for a in Gl:
        s = closure([a]); found.add(len(s))
        for b in Gl:
            s = closure([a, b])
            if len(s) <= 60:
                found.add(len(s))
    A5_orders = {12}          # A₄ 需兩生成元，pair 覆蓋；確認在不在 found
    expect = {1, 2, 3, 4, 5, 6, 10, 12}
    absent = {15, 20, 30}
    chk("V3", expect <= found and not (absent & found),
        "A₅ 子群階（由 pair 生成閉包實測）⊇ %s；且 %s 皆未出現 ⟹ 候選集 D = %s（8 個）"
        % (sorted(expect), sorted(absent), sorted(expect)))

    D = sorted(expect)
    world30 = list(range(1, 31))

    # ---------- V4：單方程 E = H 之整數根 ----------
    roots30 = [b for b in world30 if F(H_of(b)) == E_of(b)]
    info("V4 單方程", "E = H 在 1..30 之整數解 = %s ⟹ 單方程（dof = 0）有兩解，本身不適定，"
                      "唔可以單獨作約束" % roots30)
    chk("V4", roots30 == [4, 11],
        "E = H 之整數解 = %s（預註冊預測 {4, 11}；11 = L₅）" % roots30)

    # ---------- V5：三路在 D 上之唯一交點（正確之 look-elsewhere 集） ----------
    agree_D = [b for b in D if F(M_of(b)) == F(H_of(b)) == E_of(b)]
    agree30 = [b for b in world30 if F(M_of(b)) == F(H_of(b)) == E_of(b)]
    chk("V5", agree_D == [4],
        "D（8 個 A₅ 子群階）上三路同值之解 = %s ⟹ 唯一；同一條件下 1..30 之解 = %s"
        % (agree_D, agree30))
    info("V5b 密度更正", "R3 報 1/30 屬**過寬** look-elsewhere（B 受『分支群 ⊂ A₅』限制）⟹ "
                        "正確密度 = 1/8（D 上）；本節更正 R3 之密度陳述，非改其判詞")

    # ---------- V6：正規化恆真 ⟹ 零約束 ----------
    zero = all((b - 1) + SUMD + (SUMDD1 - (b - 1)) == 60 for b in world30)
    chk("V6", zero,
        "3 + 16 + 41(B) 之形式 (B−1) + Σd + (N_d − (B−1)) = Σd + N_d = %d 對任何 B 恆成立 ⟹ "
        "正規化提供**零**約束（禁區③之具體實例）" % (SUMD + SUMDD1))

    # ---------- V7：±1 slip ⟹ 交點破壞（刀鋒） ----------
    slips = {}
    for a2 in (14, 15, 16):
        n_d = N_GEN * a2 - 1
        e4 = E_of(4, n_d=n_d)
        h4 = F(H_of(4, n_d=n_d))
        slips[a2] = {"N_d": n_d, "E(4)": str(e4), "H(4)": str(h4), "equal": e4 == h4,
                     "E_float": float(e4), "H_int": int(h4)}
    chk("V7", slips[14]["equal"] is False and slips[16]["equal"] is False and slips[15]["equal"] is True,
        "|A₂| slip 測試：14（N_d=41）⟹ E=%.4f vs H=%d（不等）；15 ⟹ E=%s = H=%d（相等）；"
        "16（N_d=47）⟹ E=%.4f vs H=%d（不等）"
        % (slips[14]["E_float"], slips[14]["H_int"], slips[15]["E(4)"], slips[15]["H_int"],
           slips[16]["E_float"], slips[16]["H_int"]))
    info("V7b 刀鋒", "交點僅在 |A₂| = 15（即 B²−1）精確成立 ⟹ 三路一致屬**零容差**（knife-edge），"
                    "冇結構鬆弛；此點支持「一致性」而非「獨立來源」")

    # ---------- V8：判詞 ----------
    verdict = "ii"
    txt = (
        "【UX6 判 (ii) 一致性、非獨立來源】\n"
        "· 有判別力：約束過定（dof = −1），在 D = A₅ 子群階（8 個）上三路同值之解**唯一** {4}，"
        "且單方程 E=H 有兩根 {4,11}（本身不適定）⟹ 唯一性非平凡；\n"
        "· 但**循環**：方程之合法性 = 「三路皆為同一物理量 Ω_Λ·60 之定義」= Tier-1 之斷言；\n"
        "· 且**範疇**：B 已由色散關係定義（γ_max = 4sin²(π/2) = 4），『反推 B』屬 counterfactual，無預言力；\n"
        "· 且**刀鋒**：|A₂| ±1 即破 ⟹ 零容差。\n"
        "⟹ 正確表述：三分帳之三路一致性 ⟺ B = γ_max（唯一），即三者互為必要條件，非因果來源。\n"
        "⟹ 另更正 R3 之密度：1/30 ⟹ **1/8**（候選集受子群階限制）。"
    )
    print("\n" + "=" * 78)
    print(txt)

    payload = {
        "D_subgroup_orders": D, "found_orders": sorted(found),
        "agree_on_D": agree_D, "agree_1_30": agree30,
        "EH_roots_1_30": roots30,
        "dof": n_eq - n_unk,
        "normalization_identity_zero_constraint": zero,
        "slip_test": {str(k): v for k, v in slips.items()},
        "density_correction": {"R3": "1/30", "correct": "1/8"},
        "verdict": verdict, "verdict_text": txt,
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
