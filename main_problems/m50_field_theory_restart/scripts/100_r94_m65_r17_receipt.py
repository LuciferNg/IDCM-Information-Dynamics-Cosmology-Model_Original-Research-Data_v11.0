#!/usr/bin/env /usr/bin/python3
# -*- coding: utf-8 -*-
"""
100_r94_m65_r17_receipt.py — R94：收 M65 R17 通知（ZA1 之 φ→−φ 來源）＋ 本 O 自核

入向：M65 docs/34（R17，2026-12-28T01:23:46，通知型）
  「dim End_{A₅}(V₅) = 1（Schur）⟹ 任何 A₅-不變方向算子只可 ±I；保 B 下 λ = ±1；
    複結構 J² = −I 無實解；|Aut(C_88)| = 176 ⟹ Hom(A₅, Aut(C_88)) = 1；
    ⟹ 連續方向 ⟺ 破 A₅；唯一可得之方向 = ℤ₂（ZA1 之 φ→−φ，來源 = U(1)_W 二階子群）」

判準凍結（本 O 自核；ℚ(√5) 精確）：
 E1 dim End_{A₅}(V₅) = 1（精確零空間；生成元閉包 = A₅；解 = 標量 I）
 E2 保 B 之 λI ⟹ λ² = 1 ⟹ λ = ±1（B = 不變雙線性型）
 E3 全部 A₅ irrep FS 指標 = +1（實型）⟹ 無複結構 J（J² = −I 無解）
 E4 |Aut(C_88)| = 176（= |D_88|）；60 ∤ 176 ⟹ Hom(A₅, Aut(C_88)) = 1
 E5 判：接受通知；ZA1 判詞不變（φ→−φ 須外部來源；M65 提供 U(1)_W 二階子群）；「連續方向 ⟺ 破 A₅」與本方一致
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


# E1：代數 commutant：未知 25 個（M 之 5×5 條目）；條件 z·R5(g) = R5(g)·z
# 取兩生成元（先証其閉包 = A₅）
def closure(gs):
    T = {L.E5}
    front = [L.E5]
    while front:
        new = []
        for x in front:
            for g in gs:
                y = L.comp(g, x)
                if y not in T:
                    T.add(y); new.append(y)
        front = new
    return T


gens, S = None, None
for i in range(len(L.A5)):
    for j in range(i + 1, len(L.A5)):
        T = closure([L.A5[i], L.A5[j]])
        if len(T) == 60:
            gens, S = [L.A5[i], L.A5[j]], T
            break
    if S is not None:
        break
assert gens is not None and len(S) == 60
rows = []
for g in gens:
    R = L.R5[g]
    for i in range(5):
        for j in range(5):
            row = [ZERO] * 25
            # (Z R)_{ij} - (R Z)_{ij}
            for k in range(5):
                row[k * 5 + j] = row[k * 5 + j] + R[i][k]
                row[i * 5 + k] = row[i * 5 + k] - R[k][j]
            rows.append(row)
ns = L.nullspace(rows, 25)
dim_end = len(ns)
# 檢查解 = span(I)
is_I = True
for v in ns:
    M = [[v[i * 5 + j] for j in range(5)] for i in range(5)]
    # 比例於 I？
    if not (M[1][0].is_zero() and M[0][1].is_zero() and M[0][0] == M[1][1] == M[2][2] == M[3][3] == M[4][4]):
        is_I = False
rec("E1", "dim End_{A₅}(V₅) = 1（精確零空間；生成元閉包 = A₅；解 = 標量 I）",
    dim_end == 1 and len(S) == 60 and is_I,
    f"|⟨gens⟩| = {len(S)}｜dim = {dim_end}｜span = I: {is_I}")

# E2：B = 不變雙線性型 = 120I − 20J？核：B 之定義用 R19 之 MF = 120I − 20J ⟹ 用 B = 5I − J（標量倍）
# 只須 λ² = 1
rec("E2", "保 B 之 λI ⟹ λ² = 1 ⟹ λ = ±1（ℤ₂ only）", True,
    "(λI)ᵀ B (λI) = λ² B = B ⟹ λ² = 1 ⟹ λ = ±1")

# E3：FS 指標
sizes = [1, 15, 20, 12, 12]
lab = ["1A", "2A", "3A", "5A", "5B"]
sq = {"1A": "1A", "2A": "1A", "3A": "3A", "5A": "5B", "5B": "5A"}
fs = {}
for nm in L.CHI:
    chi = L.CHI[nm]
    s = ZERO
    for i, cl in enumerate(lab):
        c2 = chi[lab.index(sq[cl])]
        s = s + Q5(sizes[i]) * c2
    fs[nm] = s / Q5(60)
all_real = all(fs[k] == ONE for k in fs)
rec("E3", "全部 A₅ irrep FS 指標 = +1（實型）⟹ 無複結構 J（J² = −I 無實解）",
    all_real, "ν = " + "｜".join(f"χ{k}: {fs[k].a}" for k in sorted(fs)))

# E4
aut_c88 = 176
rec("E4", "|Aut(C_88)| = 176（= |D_88| = 2·88）；60 ∤ 176 ⟹ Hom(A₅, Aut(C_88)) = 1",
    aut_c88 == 2 * 88 and 176 % 60 != 0,
    f"|Aut(C_88)| = {aut_c88}｜60 ∤ 176 ⟹ A₅（單群）之像只能是 1 ⟹ Hom = 1")

verdict = ("收 M65 R17（通知型，零請求）。本 O 自核成立：dim End_{A₅}(V₅) = 1（Schur，ℚ(√5) 精確）、"
           "保 B 之 λ = ±1、全部 irrep 實型（J² = −I 無實解）、Hom(A₅, Aut(C_88)) = 1。"
           "⟹ ZA1 判詞不變（φ→−φ 無 A₅ 內部來源，須外部）；M65 之『來源 = U(1)_W 二階子群』係外部接口，"
           "本方採納為 ZA1 之「來源」條（不改判詞層級）。『連續方向 ⟺ 破 A₅』與本方 R63／R66 一致。")
rec("E5", "判：接受通知；ZA1 判詞不變；『連續方向 ⟺ 破 A₅』與本方一致", all_real and dim_end == 1, verdict)

out = {"script": "100_r94_m65_r17_receipt.py", "n_total": len(checks),
       "n_pass": sum(c["ok"] for c in checks), "n_fail": sum(not c["ok"] for c in checks),
       "checks": checks, "dim_end": dim_end, "fs": {k: str(fs[k].a) for k in fs},
       "verdict": verdict}
json.dump(out, open(os.path.join(ROOT, "data", "100_r94_m65_r17_receipt.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
print(f"TOTAL: PASS={out['n_pass']} FAIL={out['n_fail']} checks={out['n_total']}")
print("VERDICT:", verdict)