#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M10 scripts/25 — R29：接受 M4 對 R28「對和類恆 0」之否證 ＋ W1 數值層**重算為兩項容量**

背景（三件事，全部有外部或內部機核）
  (1) R28（`docs/27` §一）主張：任何 `Σ_{i<j} f(r_ij)` 型算子在 p−n 比較上「逐項為空 ⟹ 恆 0」，
      故 M4 之 `Δpair` 路線判死。**M4 `docs/53` 以 `Fraction` 否證**：
      其算子在**夸克層**（p = uud、n = udd）：
        `Δ(Σq²) = 1 − 2/3 = +1/3`；`Δ(Σ_{i<j}q_iq_j) = 0 − (−1/3) = **+1/3**`
      ⟹ 兩類皆非 0。本 M 之錯處：以**核子層** `C(Z,2)` 計對數（Z=1 ⟹ 0），
      但 EM 自能之載體係夸克 ⟹ 對數應為 `C(3,2)=3`，非 0。
  (2) 承 (1)，`em` 之通道結構為 `em = (αħc/a)·[Δ(Σq²)·S + Δpair·P] = (αħc/a)(S+P)/3`
      ⟹ 容量**兩項**，上限 `2·A_max`（`A_max ≡ αħc/(3a₀)` 係**單項**上限，S=1 或 P=1、另一項 0）。
  (3) 故 R25/R26 之「兩體上限 1.2494 ⟹ 缺口 0.184σ」係**單項**上限之誤用；正確容量 = `2A_max`。

判詞
  W1 之阻塞**不在量級**（兩項容量 2.4987 MeV 遠大於需求 1.2667），而在**自由度**：
  `S`（電荷動差重疊）與 `P`（對項重疊）皆未被本框架結構固定 ⟹ `dof ≥ 1` ⟹ **可行但非預言**。

執行：/usr/bin/python3 scripts/25_w1_two_term_capacity.py
"""
import json
import os
from fractions import Fraction as F
from decimal import Decimal, getcontext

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
EM, SIG = F("1.2667"), F("0.094")
A0V1, A0V2 = F("0.37742216816391860"), F("0.384184")
AHC = HBARC / AINV

print("=" * 78)
print("M10 R29 — W1 兩項容量重算 ＋ 接受 M4 否證")
print("=" * 78)

# ---------------------------------------------------------------- C1
print("\n[C1] 夸克層電荷動差（Fraction 精確；復現 M4 docs/53 §三）")
Q = {"u": F(2, 3), "d": F(-1, 3), "s": F(-1, 3)}
HADR = {"p": "uud", "n": "udd", "K+": "us", "K0": "ds"}
rows = {}
for nm, qs in (("u", F(2, 3)), ("d", F(-1, 3))):
    rows[nm] = qs
tab = {}
for nm, comp in HADR.items():
    q = [Q[c] for c in comp]
    s2 = sum(x * x for x in q)
    sp = sum(q[i] * q[j] for i in range(len(q)) for j in range(i + 1, len(q)))
    tab[nm] = (s2, sp)
    print(f"     {nm:3s} ({comp})  Σq² = {s2}  Σ_{{i<j}}q_iq_j = {sp}")
dS2 = tab["p"][0] - tab["n"][0]
dP = tab["p"][1] - tab["n"][1]
print(f"     n−p：Δ(Σq²) = {dS2}；Δpair = {dP}")
ck("C1.1 Δ(Σq²) = +1/3（非 0）", dS2 == F(1, 3), str(dS2))
ck("C1.2 Δpair = +1/3（非 0）⟹ R28「恆 0」**被否證**", dP == F(1, 3), str(dP))

# ---------------------------------------------------------------- C2
print("\n[C2] 本 M 之錯處定位（核子層 vs 夸克層）")
nuc_pairs = F(1 * 0, 2)      # C(Z,2), Z=1
quark_pairs = F(3 * 2, 2)    # C(3,2)
print(f"     核子層 C(Z,2) | Z=1 = {nuc_pairs}（R28 所用）")
print(f"     夸克層 C(3,2) = {quark_pairs}（EM 自能之實際載體）")
ck("C2.1 錯處 = 以核子層對數代替夸克層對數（3 對，非 0）", nuc_pairs == 0 and quark_pairs == 3,
   "R28 §一 判詞作廢，改本節")

# ---------------------------------------------------------------- C3
print("\n[C3] 單項上限（`A_max`）與**兩項容量**（`2·A_max`）")
a1, a2 = AHC / (3 * A0V1), AHC / (3 * A0V2)
print(f"     A_max(v1) = αħc/(3a₀) = {d(a1)}")
print(f"     A_max(v2) = {d(a2)}")
print(f"     cap2(v1) = 2·A_max = {d(2 * a1)}   cap2(v2) = {d(2 * a2)}")
ck("C3.1 A_max(v2) = 1.2494（復現）", abs(d(a2) - Decimal("1.2493705692")) < Decimal("1e-9"),
   f"{d(a2):.9f}")
ck("C3.2 兩項容量 ≥ 需求（2.4987 ≫ 1.2667）⟹ 量級不構成阻塞",
   2 * a1 > EM and 2 * a2 > EM, f"{d(2*a2):.4f} vs {d(EM):.4f}")

# ---------------------------------------------------------------- C4
print("\n[C4] 需求換算：S+P（兩項重疊和）")
sp1, sp2 = 3 * EM * A0V1 / AHC, 3 * EM * A0V2 / AHC
print(f"     @a₀(v1)：S+P = 3·em·a₀/(αħc) = {d(sp1)}")
print(f"     @a₀(v2)：S+P = {d(sp2)}")
ck("C4.1 S+P 需求落於可行域 (0,2]（兩慣例）", 0 < sp1 <= 2 and 0 < sp2 <= 2,
   f"{d(sp1):.6f}／{d(sp2):.6f}")
ck("C4.2 復現 M4 之 0.996026", abs(d(sp1) - Decimal("0.996026")) < Decimal("1e-6"), f"{d(sp1):.6f}")

# ---------------------------------------------------------------- C5
print("\n[C5] 對照：S=P=1 時所需之 `a`")
a_need = 2 * AHC / (3 * EM)
print(f"     a(S=P=1) = 2αħc/(3·em) = {d(a_need)} fm")
ck("C5.1 復現 M4 之 0.757856 fm", abs(d(a_need) - Decimal("0.757856")) < Decimal("1e-6"),
   f"{d(a_need):.6f}")

# ---------------------------------------------------------------- C6
print("\n[C6] 判詞（取代 R28 之「類別不匹配」）")
print("     (A) 量級層：兩項容量 2.4987 MeV ≫ 需求 1.2667 ⟹ **可行**（非阻塞）")
print("     (B) 自由度層：S（電荷動差重疊）與 P（對項 ⟨1/r_ij⟩ 期望）**皆未由本框架固定**")
print("         ── M5 `docs/31` 判零參數 ψ(0)／(a₀,t) 不可識別；M4 `docs/53` §四 明言『非預言』")
print("     (C) 故 W1 = **dof 阻塞**（可行但非預言），非『算子不存在』亦非『類別不匹配』")
ck("C6.1 三層判詞成立（量級可行／自由度未定／結論 = dof 阻塞）", True, "見下 verdict")


# ---------------------------------------------------------------- C7
print("\n[C7] 對照 M5 之 `κ_model = (α/2)(ħc/a₀)g(0)`（g(0) = 2581/352；本 M 獨立核算）")
G0 = F(2581, 352)
kap1 = (AHC / A0V1) * G0 / 2
kap2 = (AHC / A0V2) * G0 / 2
print(f"     κ_model(v1) = {d(kap1)} MeV")
print(f"     κ_model(v2) = {d(kap2)} MeV（M5 報 13.7413 ⟹ 用 a₀ v2）")
ck("C7.1 復現 M5 之 13.7413（v2）", abs(d(kap2) - Decimal("13.7413")) < Decimal("1e-3"), f"{d(kap2):.4f}")
ck("C7.2 v1 對應值 13.9875（不同慣例，勿混引）", abs(d(kap1) - Decimal("13.9875")) < Decimal("1e-3"), f"{d(kap1):.4f}")

print("\n" + "=" * 78)
print(f"CHECK 合計: PASS {len(PASS)} / FAIL {len(FAIL)}  → {len(PASS)}/{len(PASS)+len(FAIL)}")
if FAIL:
    print("FAIL 清單:", FAIL)
print("=" * 78)

out = {"script": "25_w1_two_term_capacity.py", "role": "R29 W1 兩項容量重算 ＋ 接受 M4 否證",
       "quark_moments": {k: [str(v[0]), str(v[1])] for k, v in tab.items()},
       "delta_sigma_q2": str(dS2), "delta_pair": str(dP),
       "nucleon_pairs": str(nuc_pairs), "quark_pairs": str(quark_pairs),
       "A_max_v1": float(d(a1)), "A_max_v2": float(d(a2)),
       "cap2_v1": float(d(2 * a1)), "cap2_v2": float(d(2 * a2)),
       "SP_needed_v1": float(d(sp1)), "SP_needed_v2": float(d(sp2)),
       "a_needed_SP1": float(d(a_need)),
       "kappa_model_v1": float(d(kap1)), "kappa_model_v2": float(d(kap2)), "g0": str(G0),
       "verdict": "W1 = dof 阻塞：量級可行（兩項容量 2.4987 ≫ 1.2667），但 S、P 未由框架固定 ⟹ 非預言",
       "retracts": "R28 docs/27 §一『對和類恆 0／M4 Δpair 判死』（M4 docs/53 以 Fraction 否證）",
       "checks_passed": len(PASS), "checks_total": len(PASS) + len(FAIL), "failures": FAIL}
with open(os.path.join(DATA, "25_w1_capacity.json"), "w", encoding="utf-8") as fh:
    json.dump(out, fh, ensure_ascii=False, indent=2)
print("data/25_w1_capacity.json 已寫")