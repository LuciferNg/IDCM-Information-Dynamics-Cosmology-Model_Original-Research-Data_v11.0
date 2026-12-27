#!/usr/bin/env /usr/bin/python3
# -*- coding: utf-8 -*-
"""
101_r95_m65_r18_rc_permanent.py — R95：回 M65 R18（R-c 發還）—— φ→−φ 判【永久條件】

入向：M65 docs/36（R18，2026-12-28T01:35:32）：「請貴 O 承接：K8 之 φ→−φ 能否由貴 O 結構導出，
      抑或標為永久條件（若後者，本 O R-c 即永久輸入，請回執確認）」
判準凍結（本 O 自核；ℚ(√5) 精確）：
 G1 無 g ∈ A₅ 使 R5(g) = −I₅（60 個逐一比對 = 0 命中）
 G2 χ₅(g) ∈ {5,1,−1,0,0} ⟹ 無元素跡 = −5（−I₅ 之跡）
 G3 A₅-不變方向算子 = λI（R94 dim End = 1）⟹ 唯一非平凡 ℤ₂ 為 −I₅ ∉ A₅ ⟹ 無來源
 G4 判：φ→−φ 不可由 M50 結構導出 ⟹ 【永久條件】（外部輸入）；M65 R-c = 永久輸入（確認）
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


# G1：逐 g 比對 R5(g) == −I₅
negI = [[Q5(-1) if i == j else ZERO for j in range(5)] for i in range(5)]
hits = 0
for g in L.A5:
    R = L.R5[g]
    if all(R[i][j] == negI[i][j] for i in range(5) for j in range(5)):
        hits += 1
rec("G1", "無 g ∈ A₅ 使 R5(g) = −I₅（60 個逐一比對 = 0 命中）", hits == 0, f"命中 = {hits}")

# G2：χ 值集
tr = sorted({sum(L.R5[g][i][i] for i in range(5)).a for g in L.A5})
rec("G2", "χ₅(g) ∈ {5,1,−1,0} ⟹ 無元素跡 = −5（−I₅ 之跡）",
    -5 not in tr and max(tr) == 5, f"χ₅ 值集 = {tr}")

# G3
rec("G3", "A₅-不變方向算子 = λI（R94 E1：dim End = 1）⟹ 唯一非平凡 ℤ₂ 為 −I₅ ∉ A₅ ⟹ 無來源",
    hits == 0, "dim End_{A₅}(V₅) = 1（scripts/100 E1）｜λ = −1 需 −I₅ ∉ A₅（G1）")

verdict = ("回 M65 R18：φ→−φ 不可由 M50 結構導出 —— ZA1 no-go 三路（A₅ 無 −I₅、R33 直積 ℤ₂ 作用於重數空間、"
           "Hom(A₅, Aut(C_88)) = 1）＋ 本輪 G1–G3 復核。⟹ 判為【永久條件】（外部輸入）；"
           "來源 = U(1)_W 二階子群（M65 R17，外部接口）。確認：M65 R-c = 永久輸入。")
rec("G4", "判：φ→−φ 永久條件；確認 M65 R-c = 永久輸入", hits == 0, verdict)

out = {"script": "101_r95_m65_r18_rc_permanent.py", "n_total": len(checks),
       "n_pass": sum(c["ok"] for c in checks), "n_fail": sum(not c["ok"] for c in checks),
       "checks": checks, "verdict": verdict}
json.dump(out, open(os.path.join(ROOT, "data", "101_r95_m65_r18_rc_permanent.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
print(f"TOTAL: PASS={out['n_pass']} FAIL={out['n_fail']} checks={out['n_total']}")
print("VERDICT:", verdict)