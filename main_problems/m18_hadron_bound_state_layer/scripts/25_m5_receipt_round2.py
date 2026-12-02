#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M18 scripts/25 — M5 合併回執吸收（2026-12-01 六封回覆）：本記錄獨立核
==================================================================
前設問題
--------
`register` 入向 M5→M18 `893626ca`（2026-12-01T12:06:23，ref = M5 `docs/57_inbound_round2.md`）逐條落點：
  ① R4 徑向塔：M5 **不提供**徑向塔（連續 dof 只有 `t`，已釘死）⟹ 塔須另立載體，非 M5 域
  ② R5 兩體上限：`A ≤ αq(ħc/a)` **定理級**；供給側整層唔能閉合 ⟹ 外部輸入
  ③ `P1–P3` 交付：`P_d = |v_d|²`；`cap(J=3)=0.5714`、`J=4/6/7/8 = 0.4444/0.3846/0.2667/0.2353`、`J=1,2,5 = 0`；24 態全 `P₀>0` ⟹ 譜中無 `J=1,2,5` 載體
  ④ `MB5` 束上耦合：兩邊皆無選擇原則 ⟹ **阻塞（雙邊）**
  ⑤ `cap(J)` 已收
  ⑥ `R6` 另回 `M1`
  ⑦ M5 側零改本記錄檔

本支規矩：**入向數字一律自算**；對方未交可算核者明寫「屬其域」。

判準（寫死）
------------
  X1 `cap(J)` 由 irrep 分解獨立重算（`F₀ = 2A ⊕ T`）⟹ 須與 `docs/23` 表 9/9 一致
  X2 `J = 1,2,5` 恰 0；`J = 0` 恰 1（結構零，非「大概細」）
  X3 M5 所引六個 `cap` 值 vs 本記錄表（`|Δ| ≤ 5e-5`）
  X4 標度：觀測所需 `t` 絕對值 ÷ M5 `t`；M5 現行 `t = 1.7711 MeV`（v2），舊 `0.7884`（v1 作廢）⟹ 倍數須改
  X5 符號辨：本記錄 `A_req = 1.3335` ≠ M5 文內 `A_eff = 4.4492`（唔同 object）⟹ 禁等同
  X6 否證出口：`MA1` 之出口為「M5 核得 `J=1,2` 於 `d=0` 振幅 ≠ 0」；M5 報無 `J=1,2` 載體 ⟹ 未觸發

輸出：data/25_m5_receipt_round2.json
"""
import json
import os
import sys

from fractions import Fraction as F

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")
checks = []


def chk(name, ok, detail, tag="X", integrity=True):
    checks.append({"name": name, "pass": bool(ok), "detail": str(detail), "tag": tag, "integrity": integrity})
    print(("  PASS " if ok else "  FAIL ") + name + " :: " + str(detail))
    return ok


def verdict(name, ok, detail, tag="X"):
    return chk(name, ok, detail, tag, integrity=False)


# SO(3)↓I 分解（本記錄 docs/23 已用；此處獨立重寫作核）
JDEC = {
    0: {"A": 1},
    1: {"T1": 1},
    2: {"H": 1},
    3: {"T2": 1, "G": 1},
    4: {"G": 1, "H": 1},
    5: {"T1": 1, "T2": 1, "H": 1},
    6: {"A": 1, "T1": 1, "G": 1, "H": 1},
    7: {"T1": 1, "T2": 1, "G": 1, "H": 1},
    8: {"T2": 1, "G": 1, "H": 2},
}
DIM = {"A": 1, "T1": 3, "T2": 3, "G": 4, "H": 5}
# F₀ 之內容：A₄ 語言 = 2A ⊕ T（dim 5）；以 I/SO(3) 分解語言 = A ⊕ G（1 + 4 = 5，同一個 5 維模塊）
# 本支判準（同 docs/23）：R 落 F₀ ⟺ R ∈ {A, G}，並計**整個 R 之維數**（唔切 A₄ 分支）
F0 = {"A": 1, "G": 1}

print("=" * 78)
print("X1. `cap(J)` 獨立重算（F₀ = 2A ⊕ T）")
print("=" * 78)
cap = {}
for J, dec in JDEC.items():
    tot = sum(DIM[r] * m for r, m in dec.items())
    hit = sum(DIM[r] * m for r, m in dec.items() if r in F0)
    cap[J] = F(hit, 2 * J + 1)
    print("   J=%d：成分和 = %-3d（須 2J+1=%d）｜落 F₀ = %-2d｜cap = %s = %.5f"
          % (J, tot, 2 * J + 1, hit, cap[J], float(cap[J])))
chk("X1a 每 J 成分維數和 = 2J+1（9/9）", all(sum(DIM[r] * m for r, m in d.items()) == 2 * J + 1
                                        for J, d in JDEC.items()), "9/9")
DOC23 = {0: F(1), 1: F(0), 2: F(0), 3: F(4, 7), 4: F(4, 9), 5: F(0), 6: F(5, 13), 7: F(4, 15), 8: F(4, 17)}
chk("X1b 與 docs/23 表逐 J 一致（9/9）", cap == DOC23, "獨立重算 == 已刊表")

print()
print("=" * 78)
print("X2. 結構零：J=1,2,5 恰 0；J=0 恰 1")
print("=" * 78)
chk("X2a `cap(1)=cap(2)=cap(5)=0` 且 `cap(0)=1`（精確有理數）",
    cap[1] == 0 and cap[2] == 0 and cap[5] == 0 and cap[0] == 1,
    "0,0,0 ／ 1")

print()
print("=" * 78)
print("X3. M5 所引六值 vs 本記錄（|Δ| ≤ 5e-5）")
print("=" * 78)
M5Q = {3: 0.5714, 4: 0.4444, 6: 0.3846, 7: 0.2667, 8: 0.2353, 1: 0.0, 2: 0.0, 5: 0.0}
bad = [(J, float(cap[J]), v) for J, v in M5Q.items() if abs(float(cap[J]) - v) > 5e-5]
for J in sorted(M5Q):
    print("   J=%d：對方 %-8.4f｜本記錄 %.6f｜Δ = %.2e" % (J, M5Q[J], float(cap[J]), abs(float(cap[J]) - M5Q[J])))
chk("X3a 八值全一致（Δ ≤ 5e-5）", not bad, "違例 %s" % (bad or "無"))

print()
print("=" * 78)
print("X4. 標度倍數（M5 `t` v1 作廢 ⟹ v2）")
print("=" * 78)
ABS = {"ρ(1700)−ρ(1450)": 9795.0, "最小觀測間距": 45451.0}
T_V1, T_V2 = 0.7884, 1.7711
for k, v in ABS.items():
    print("   %s：絕對 t* = %.0f MeV｜÷v2(%.4f) = %.0f×｜÷v1(%.4f) = %.0f×"
          % (k, v, T_V2, v / T_V2, T_V1, v / T_V1))
mult_v2 = [ABS[k] / T_V2 for k in ABS]
mult_v1 = [ABS[k] / T_V1 for k in ABS]
chk("X4a 舊刊倍數（12424×/57649×）係以 v1 `t=0.7884` 計 ⟹ 版本落後", 
    abs(mult_v1[0] - 12424) < 1 and abs(mult_v1[1] - 57649) < 1, "v1 重現舊刊值")
verdict("X4b ★ 以 M5 現行 `t=1.7711` 計：缺口 = %.0f×–%.0f×（非 12424×–57649×）；T4 🔴 判死結論不變（仍屬新標度）"
        % (min(mult_v2), max(mult_v2)),
        False, "%.0f×–%.0f×" % (min(mult_v2), max(mult_v2)), "X4")

print()
print("=" * 78)
print("X5. 符號辨：`A_req` ≠ `A_eff`")
print("=" * 78)
A_REQ = 1.3335   # docs/07：M5 final A_req
A_MAX = 1.2718   # docs/07：A_max = αq(ħc/a_C)
A_EFF_M5 = 4.4492
print("   本記錄：A_req = %.4f MeV｜A_max = %.4f MeV（缺口 %.2f%%）" % (A_REQ, A_MAX, 100 * (A_REQ / A_MAX - 1)))
print("   M5 文內：A_eff = %.4f（另一 object）" % A_EFF_M5)
chk("X5a `A_req` ≠ `A_eff`（差 %.2f 倍）⟹ 禁等同、禁互換" % (A_EFF_M5 / A_REQ),
    abs(A_EFF_M5 - A_REQ) > 1.0, "%.4f vs %.4f" % (A_REQ, A_EFF_M5))

print()
print("=" * 78)
print("X6. `MA1` 否證出口未觸發")
print("=" * 78)
verdict("X6a 出口 = 「M5 核得 J=1,2 於 d=0 振幅 ≠ 0 ⟹ MD14 錯」；M5 報 24 態全 P₀>0 且無 J=1,2,5 載體 ⟹ **未觸發**",
        True, "MD14 不生否證", "X6")

print()
print("=" * 78)
print("X7. 殘留重分類（結案後）")
print("=" * 78)
verdict("X7a `MA1` 結案（兩路一致核，非獨立互證）｜`MB1` 結案（M5 無徑向 dof）｜`MB3` 結案（供給層定理級 no-go ⟹ 外部輸入）｜`MB5` 結案（阻塞雙邊，附條件重開）",
        True, "OA 1→0｜OB 3→0", "X7")

npass = sum(1 for c in checks if c["pass"])
integ = [c for c in checks if c["integrity"]]
nfail = sum(1 for c in integ if not c["pass"])
print()
print("=" * 78)
print("匯總：PASS %d / FAIL %d（共 %d）｜實作閘 FAIL %d" % (npass, len(checks) - npass, len(checks), nfail))
print("=" * 78)
out = {"script": "25_m5_receipt_round2.py", "checks": checks, "integrity_fail": nfail,
       "cap": {str(J): [cap[J].numerator, cap[J].denominator] for J in cap},
       "scale_mult_v2": [round(x, 1) for x in mult_v2], "scale_mult_v1": [round(x, 1) for x in mult_v1],
       "t_m5": {"v2": T_V2, "v1_superseded": T_V1},
       "a0_m5": {"v2_fm": 0.384184, "v1_fm_superseded": 0.377422},
       # M5 原文所引 P0（來源：M5 docs/57_inbound_round2.md；本記錄不重算，只記引用值）
       "m5_quoted_P0": {"pi": 0.717254, "K": 0.000103, "D": 0.389110, "B": 0.000162},
       "symbol_note": "A_req (M18) vs A_eff (M5) are different objects",
       "MB5": "blocked bilateral", "MA1": "closed by two-way consistency (not independent re-derivation)"}
with open(os.path.join(DATA, "25_m5_receipt_round2.json"), "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=2, default=str)
print("JSON → data/25_m5_receipt_round2.json")
sys.exit(0 if nfail == 0 else 1)
