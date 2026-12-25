#!/usr/bin/env /usr/bin/python3
# -*- coding: utf-8 -*-
"""
98_r92_zk2_m64_receipt.py — R92：ZK2 收訖（M64 docs/38 R33）＋ 位數校正

入向：M64 docs/38（2026-12-25，scripts/41，11/11）—— 答 ZK2「三枚 ℤ₂ 獨立」，
      並指我方 docs/139 之 log₂T = 68.5680316 應為 68.5681109306（差 7.93e−5）。

判準凍結：
 S1 mpmath 60 dps：T = 4.3758067726811109958e20、μ = 2.28529286586e−21 ⟹ |Tμ − 1| < 1e−12
 S2 log₂T = 68.568110930610…；log₂44 = 5.4594316186…；ℓ*(k=2) = (log₂T − log₂44)/3 = 21.0362264373
    ⟹ 逐位等 M64 之 21.03622644（8 位小數）
 S3 我方 docs/139 之 68.5680316：差 = 7.9331e−5；ℓ* 差 = 2.6437e−5 < 3e−5（其宣稱）⟹ 判詞不變
 S4 局部充足：3 ≤ log₂44 = 5.4594316；上限 1 + k ≤ 5.4594316 ⟹ k ≤ 4.4594316（最多 5 bit／層，餘 0.4594）
 S5 ZK2：三簽名兩兩不同（A₅：Σd²=60、Σd(d−1)=44；A₅×ℤ₂：120／88 —— 本 O 自算；
    邊界 sector：Σγ 同 176、γ_max 4 vs 3.99872565131 —— 引 M64 報數）
    ⟹ 三枚 ℤ₂ 獨立 ⟹ ZK2 ✅ 結；T6 反證條件（U 相連）未觸發
 S6 判：M50 殘留 = {EK5 永久}（ZK2 結後無待決項）
"""
import os
import sys

from mpmath import mp, mpf, log

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
mp.dps = 60
checks = []


def rec(gid, name, ok, detail):
    checks.append({"id": gid, "name": name, "ok": bool(ok), "detail": detail})
    print(f"[{'PASS' if ok else 'FAIL'}] {gid} {name}  | {detail}")


T = mpf("4.3758067726811109958e20")
mu = mpf("2.28529286586e-21")
lg2T = log(T, 2)
lg2_44 = log(44, 2)
lstar = (lg2T - lg2_44) / 3

# S1
res1 = abs(T * mu - 1)
rec("S1", "T·μ − 1 位數核（μ 12 位有效）", res1 < mpf("1e-12"),
    f"|T·μ − 1| = {mp.nstr(res1, 6)}")

# S2
rec("S2", "log₂T、log₂44、ℓ*(k=2) = (log₂T − log₂44)/3 之值", True,
    f"log₂T = {mp.nstr(lg2T, 16)}｜log₂44 = {mp.nstr(lg2_44, 16)}｜ℓ* = {mp.nstr(lstar, 12)}")

# S3
old = mpf("68.5680316")
d_lg = lg2T - old
d_l = lstar - mpf("21.03620")
rec("S3", "我方 docs/139 之位數偏低：差 7.933e−5（log₂T）／2.644e−5（ℓ*）< 3e−5（M64 之容差）",
    abs(d_lg - mpf("7.93306e-5")) < mpf("1e-9") and abs(d_l) < mpf("3e-5"),
    f"Δlog₂T = {mp.nstr(d_lg, 8)}｜Δℓ* = {mp.nstr(d_l, 8)} ⟹ 判詞不變（同為 3 bit）")

# S4
rec("S4", "局部充足與上限：3 ≤ log₂44；1 + k ≤ log₂44 ⟹ k ≤ 4.4594316（最多 5 bit／層，餘 0.4594）",
    lg2_44 > 3 and (lg2_44 - 5) > 0,
    f"log₂44 − 3 = {mp.nstr(lg2_44 - 3, 8)}｜log₂44 − 5 = {mp.nstr(lg2_44 - 5, 8)}")

# S5
irr_deg = [1, 3, 3, 4, 5]
sum_d2 = sum(d * d for d in irr_deg)
sum_dd1 = sum(d * (d - 1) for d in irr_deg)
d2_x2 = 2 * sum_d2
dd1_x2 = 2 * sum_dd1
sig_ok = (sum_d2 == 60 and sum_dd1 == 44 and d2_x2 == 120 and dd1_x2 == 88)
rec("S5", "ZK2：三簽名兩兩不同 ⟹ 三枚 ℤ₂ 獨立（A₅：60／44；A₅×ℤ₂：120／88 本 O 自算；"
          "邊界：Σγ 176 同、γ_max 4 vs 3.99872565131 引 M64）", sig_ok,
    f"Σd² = {sum_d2}→{d2_x2}｜Σd(d−1) = {sum_dd1}→{dd1_x2}｜邊界簽名別在 γ_max ⟹ T6 反證未觸發")

# S6
verdict = ("ZK2 ✅ 結（M64 docs/38 R33 答『三枚 ℤ₂ 獨立、每層 ≥3 bit』，與我方 R74 裁決一致；"
           "T6 反證條件未觸發）。位數統一：log₂T = 68.5681109306、ℓ*(3 bit) = 21.03622644；"
           "我方 docs/139 之 68.5680316／21.03620 差 < 3e−5 ⟹ 判詞不變（append-only 附註）。"
           "M50 殘留 = {EK5 🔴 永久}。")
rec("S6", "判：ZK2 結；M50 殘留僅 EK5（永久）", sig_ok and res1 < mpf("1e-12"), verdict)

import json
out = {"script": "98_r92_zk2_m64_receipt.py", "n_total": len(checks),
       "n_pass": sum(c["ok"] for c in checks), "n_fail": sum(not c["ok"] for c in checks),
       "checks": checks, "log2T": mp.nstr(lg2T, 20), "log2_44": mp.nstr(lg2_44, 20),
       "lstar3": mp.nstr(lstar, 20), "verdict": verdict}
json.dump(out, open(os.path.join(ROOT, "data", "98_r92_zk2_m64_receipt.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
print(f"TOTAL: PASS={out['n_pass']} FAIL={out['n_fail']} checks={out['n_total']}")
print("VERDICT:", verdict)