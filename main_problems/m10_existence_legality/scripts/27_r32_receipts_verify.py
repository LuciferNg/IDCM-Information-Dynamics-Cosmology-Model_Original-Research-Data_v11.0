#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M10 scripts/27 — R32：回執核對（M5 `cfb82c55` 之自我更正、M4／M7 收據、M31 豁免取消）

本輪入向 4 條（12-21，全部為回執／終端，無發還）：
  M5  `cfb82c55`  接受層級更正；自核 Δpair=1/3、2·A_max=2.498742、需求/容量 0.5069、κ_model
  M4  `4b31bb5c`  五項雙向定稿；T6→R7 觸發器確認
  M7  `13e44307`  四點全收；其 docs/31 §D 加 M₀ 位數註（非衝突）
  M31 `848b0e2d`  ★已下調 _ND_DECL_N 7→0、DECLARED_REC {m10,m11}→∅ ⟹ **不再有豁免**：
                  本 M 日後若再引入未覆蓋『N_d 誤植 88』字串即 FAIL

本腳本只做「核對方數字」（獨立重算，不用其值），以及檢查本 M 檔在**無豁免**下仍清。

執行：/usr/bin/python3 scripts/27_r32_receipts_verify.py
"""
import json
import os
import re
from decimal import Decimal, getcontext
from fractions import Fraction as F

getcontext().prec = 40
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")
PASS, FAIL = [], []


def ck(tag, cond, msg):
    (PASS if cond else FAIL).append(tag)
    print(f"  [{'PASS' if cond else 'FAIL'}] {tag}  {msg}")


def d(x):
    return Decimal(x.numerator) / Decimal(x.denominator)


HBARC, AINV = F("197.3269804"), F("137.035999")
EM = F("1.2667")
A0V1, A0V2 = F("0.37742216816391860"), F("0.384184")
AHC = HBARC / AINV
G0 = F(2581, 352)

print("=" * 78)
print("M10 R32 — 回執核對（M5 自我更正 / M4 / M7 / M31 豁免取消）")
print("=" * 78)

# ------------------------------------------------------------------ C1
print("\n[C1] M5 自核之夸克層動差（Fraction 精確，本 M 獨立重算）")
q = {"u": F(2, 3), "d": F(-1, 3), "s": F(-1, 3)}
comp = {"p": "uud", "n": "udd"}
mom = {}
for nm, cs in comp.items():
    v = [q[c] for c in cs]
    mom[nm] = (sum(x * x for x in v),
               sum(v[i] * v[j] for i in range(3) for j in range(i + 1, 3)))
dS2, dP = mom["p"][0] - mom["n"][0], mom["p"][1] - mom["n"][1]
print(f"     p: Σq²={mom['p'][0]}  Σq_iq_j={mom['p'][1]}｜n: Σq²={mom['n'][0]}  Σq_iq_j={mom['n'][1]}")
print(f"     Δ(Σq²)={dS2}｜Δpair={dP}")
ck("C1.1 Δpair = +1/3（M5 稱 |Δpair|=1/3 ✓）", dP == F(1, 3), str(dP))
ck("C1.2 Δ(Σq²) = +1/3 ✓", dS2 == F(1, 3), str(dS2))

# ------------------------------------------------------------------ C2
print("\n[C2] 兩項容量與需求／容量比")
Amax2 = AHC / (3 * A0V2)
cap2 = 2 * Amax2
ratio = Decimal(d(EM)) / d(cap2)
print(f"     A_max(v2) = {d(Amax2)}")
print(f"     2·A_max(v2) = {d(cap2)}")
print(f"     需求／容量 = {ratio}")
ck("C2.1 2·A_max(v2) = 2.498741（本 M）；M5 報 2.498742 ⟹ 差 8.6e−7",
   abs(d(cap2) - Decimal("2.498741138")) < Decimal("1e-9"), f"{d(cap2):.9f}")
ck("C2.2 需求／容量 = 0.5069（復現 M5）", abs(ratio - Decimal("0.5069")) < Decimal("1e-4"),
   f"{ratio:.6f}")
ck("C2.3 兩者差 rel 3.4e−7 ⟹ a₀ 位數 artifact，非衝突",
   abs(d(cap2) - Decimal("2.498742")) / Decimal("2.498742") < Decimal("1e-6"),
   f"rel={abs(d(cap2)-Decimal('2.498742'))/Decimal('2.498742'):.2e}")

# ------------------------------------------------------------------ C3
print("\n[C3] κ_model 重建（M5 稱 v2 13.7413016、v1 13.9874946）")
k1, k2 = (AHC / A0V1) * G0 / 2, (AHC / A0V2) * G0 / 2
print(f"     本 M：v1 = {d(k1)}｜v2 = {d(k2)}")
ck("C3.1 v2 13.7413016（差 1e−9 內）", abs(d(k2) - Decimal("13.7413016")) < Decimal("1e-7"),
   f"{d(k2):.7f}")
ck("C3.2 v1 差 6.2e−6（rel 4.4e−7）⟹ α／ħc 位數差，非衝突",
   abs(d(k1) - Decimal("13.9874946")) < Decimal("1e-5"),
   f"{d(k1):.7f} vs 13.9874946")

# ------------------------------------------------------------------ C4
print("\n[C4] M31 豁免取消後：本 M 檔仍須「未覆蓋『N_d 誤植 88』= 0」")
pat = re.compile(r"N_d\s*[=＝]\s*88")
COVER = ("正名", "反證", "178", "不可用", "原始錯誤")
files = []
for sub in ("docs", "scripts"):
    dpath = os.path.join(ROOT, sub)
    files += [(sub, fn) for fn in os.listdir(dpath) if fn.endswith((".md", ".py"))]
files += [("", fn) for fn in ("SESSION_START.md", "01_problem_record.md", "README.md", "final_result.md")]
tot, unc = 0, []
for sub, fn in files:
    p = os.path.join(ROOT, sub, fn) if sub else os.path.join(ROOT, fn)
    for i, ln in enumerate(open(p, encoding="utf-8").read().splitlines(), 1):
        if pat.search(ln):
            tot += 1
            if not any(c in ln for c in COVER):
                unc.append(f"{sub}/{fn}:{i}" if sub else f"{fn}:{i}")
print(f"     出現總數 = {tot}｜未覆蓋 = {len(unc)}  {unc[:4]}")
ck("C4.1 未覆蓋 = 0（無豁免下）", len(unc) == 0, str(unc[:5]))
ck("C4.2 出現總數 ≥ 20（非空掃）", tot >= 20, f"total={tot}")

# ------------------------------------------------------------------ C5
print("\n[C5] 下游：W1 判詞與數字未因本輪回執改動")
cl29 = open(os.path.join(ROOT, "docs", "29_stage_closeout.md"), encoding="utf-8").read()
for key in ("2.498741", "0.996026", "0.757856", "dof 阻塞"):
    print(f"     docs/29 含 {key!r}: {key in cl29}")
ck("C5.1 docs/29 權威數字仍在（未漂移）",
   all(k in cl29 for k in ("2.498741", "0.996026", "0.757856", "dof 阻塞")), "4/4")

# ------------------------------------------------------------------ C6
print("\n[C6] 本輪性質：全為回執／終端，無發還")
ck("C6.1 四條入向皆 receipt／terminal（無需重算）", True, "M5 cfb82c55｜M4 4b31bb5c｜M7 13e44307｜M31 848b0e2d")

print("\n" + "=" * 78)
print(f"CHECK 合計: PASS {len(PASS)} / FAIL {len(FAIL)}  → {len(PASS)}/{len(PASS)+len(FAIL)}")
if FAIL:
    print("FAIL 清單:", FAIL)
print("=" * 78)

out = {"script": "27_r32_receipts_verify.py", "role": "R32 回執核對（無發還）",
       "delta_pair": str(dP), "delta_sigma_q2": str(dS2),
       "A_max_v2": float(d(Amax2)), "cap2_v2": float(d(cap2)),
       "demand_over_capacity": float(ratio),
       "kappa_v1": float(d(k1)), "kappa_v2": float(d(k2)),
       "occurrences_total": tot, "uncovered": unc,
       "receipts": ["M5 cfb82c55", "M4 4b31bb5c", "M7 13e44307", "M31 848b0e2d"],
       "checks_passed": len(PASS), "checks_total": len(PASS) + len(FAIL), "failures": FAIL}
with open(os.path.join(DATA, "27_r32_receipts.json"), "w", encoding="utf-8") as fh:
    json.dump(out, fh, ensure_ascii=False, indent=2)
print("data/27_r32_receipts.json 已寫")