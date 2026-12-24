#!/usr/bin/env /usr/bin/python3
# -*- coding: utf-8 -*-
"""
75_r68_zx1_potential_axis_selection.py — R68：ZX1 結 —— 三軸型之勢能取捨（不變量層）

問：V₄（orbit 15）／D₃（orbit 10）／D₅（orbit 6）三個 A₅-orbit，能否由 A₅-不變勢能選出？
本輪只做不變量層（可機核部分），係數層留作外部輸入。

判準凍結：
 N1 Inv(Sym^d V₅) 維數表（d = 1..12）：0,1,2,2,4,7,7,12,17,21,28,39
 N2 d = 2 維數 = 1 ⟹ 二次型唯一（球對稱）⟹ 純二次勢能在同一球面上為常數 ⟹ 【無角向選擇】
 N3 d = 3 維數 = 2 ⟹ 角向不變量【最早出現在 3 次】（非 6 次；我方先前預期錯誤，本輪更正）
 N4 管線有效性核：同一程式施於 V₃（3-rep）得 d=2:1｜3:0｜4:1｜6:2｜10:3 ⟹ 與 icosahedral（2,6,10）一致
 N5 三 orbit 大小 = 15／10／6 = 60/|H|
 N6 結論斷言：因 d=2 無角向、d=3 起有角向 ⟹ 選軸勢能至少需 2 個係數（2 次 + ≥1 個 ≥3 次；
    且需偶次正項有界）⟹ 軸取捨依係數 ⟹ 【不可內部判定】，選擇代價 ≥1 連續係數
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m50lib as L
from m50lib import Q5, ONE, ZERO

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
checks = []


def rec(gid, name, ok, detail):
    checks.append({"id": gid, "name": name, "ok": bool(ok), "detail": detail})
    print(f"[{'PASS' if ok else 'FAIL'}] {gid} {name}  | {detail}")


def powtr(M, k):
    n = len(M)
    P = [row[:] for row in M]
    for _ in range(k - 1):
        P = L.matmul(P, M)
    return sum((P[i][i] for i in range(n)), ZERO)


def hm(M, m):
    """完全對稱多項式 h_m（特徵值上），Newton 恆等式"""
    h = [ONE]
    for mm in range(1, m + 1):
        s = ZERO
        for k in range(1, mm + 1):
            s = s + powtr(M, k) * h[mm - k]
        h.append(s / Q5(mm))
    return h[m]


def inv_dims(Mget, D):
    out = {}
    for d in range(1, D + 1):
        tot = ZERO
        for g in L.A5:
            tot = tot + hm(Mget(g), d)
        out[d] = tot / Q5(len(L.A5))
    return out


D5tab = inv_dims(lambda g: L.R5[g], 12)
expect = {1: 0, 2: 1, 3: 2, 4: 2, 5: 4, 6: 7, 7: 7, 8: 12, 9: 17, 10: 21, 11: 28, 12: 39}
rec("N1", "Inv(Sym^d V₅) 維數表（d = 1..12）", all(D5tab[d] == Q5(expect[d]) for d in expect),
    "、".join(f"{d}:{D5tab[d]!r}" for d in range(1, 13)))

rec("N2", "二次型唯一（d = 2 ⟹ 1）⟹ 純二次勢能無角向", D5tab[2] == Q5(1),
    "⟹ 同一球面上 V = a|φ|² 為常數 ⟹ 三個 orbit 若同半徑則完全簡併")

rec("N3", "★角向不變量最早 = 3 次（d = 3 ⟹ 2），非 6 次", D5tab[3] == Q5(2),
    f"d=3 維數 = {D5tab[3]!r} ⟹ 三次不變量存在 ⟹ 選軸可由三次項開始（我方原以為 6 次，錯）")

D3tab = inv_dims(lambda g: L.R3[g], 10)
pipe_ok = (D3tab[2] == Q5(1) and D3tab[3] == Q5(0) and D3tab[4] == Q5(1)
           and D3tab[6] == Q5(2) and D3tab[10] == Q5(3) and D3tab[1] == Q5(0))
rec("N4", "管線有效性核（V₃ ⟹ icosahedral 2,6,10 結構）", pipe_ok,
    "、".join(f"{d}:{D3tab[d]!r}" for d in (1, 2, 3, 4, 6, 10)))


def stab(v):
    out = []
    for g in L.A5:
        M = L.R5[g]
        w = [sum((M[i][j] * v[j] for j in range(5)), ZERO) for i in range(5)]
        if all((a - b).is_zero() for a, b in zip(w, v)):
            out.append(g)
    return out


def orbit_size(v):
    s = set()
    for g in L.A5:
        M = L.R5[g]
        w = tuple((x.a, x.b) for x in
                  (sum((M[i][j] * v[j] for j in range(5)), ZERO) for i in range(5)))
        s.add(w)
    return len(s)


reps = {4: (ONE, ZERO, ZERO, ONE, ZERO), 6: (ONE, ONE, ONE, ZERO, ZERO), 10: (ONE, ZERO, ZERO, ZERO, ZERO)}
sizes = {k: orbit_size(v) for k, v in reps.items()}
rec("N5", "三 orbit 大小 = 15／10／6 = 60/|H|", sizes == {4: 15, 6: 10, 10: 6},
    "｜".join(f"|H|={k} ⟹ {sizes[k]}" for k in sizes))

rec("N6", "結論：軸取捨依係數 ⟹ 不可內部判定（代價 ≥1 連續係數）", D5tab[2] == Q5(1) and D5tab[3] == Q5(2),
    "d=2 無角向、d=3 起有角向 ⟹ 選軸勢能 ≥2 個係數（2 次＋≥1 個奇/高次；有界需偶次正項）")

out = {"script": "75_r68_zx1_potential_axis_selection.py", "n_total": len(checks),
       "n_pass": sum(c["ok"] for c in checks), "n_fail": sum(not c["ok"] for c in checks),
       "checks": checks,
       "inv_dims_V5": {str(d): repr(D5tab[d]) for d in D5tab},
       "inv_dims_V3": {str(d): repr(D3tab[d]) for d in D3tab},
       "orbit_sizes": {str(k): sizes[k] for k in sizes},
       "verdict": ("ZX1 結（不變量層）：二次型唯一 ⟹ 純二次勢能無角向選擇（球對稱）；"
                   "★角向不變量最早在 3 次（dim Inv(Sym³V₅) = 2）⟹ 選軸需 ≥2 個勢能係數；"
                   "三 orbit（15／10／6）之取捨依係數 ⟹ 不可由公設集內部強制（與 ZT1 同型）；"
                   "選擇代價 = ≥1 個連續係數（若係數被固定則降為 1 個離散選擇）。"
                   "★自我更正：我方原以為角向最早 6 次（按 3-rep 之 icosahedral 2,6,10）—— 對 V₅ 不成立。")}
os.makedirs(os.path.join(ROOT, "data"), exist_ok=True)
json.dump(out, open(os.path.join(ROOT, "data", "75_r68_zx1_potential_axis_selection.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
print(f"TOTAL: PASS={out['n_pass']} FAIL={out['n_fail']} checks={out['n_total']}")
print("VERDICT:", out["verdict"])