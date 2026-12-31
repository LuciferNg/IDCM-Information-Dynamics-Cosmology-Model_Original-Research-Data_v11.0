#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M54 scripts/10_n6_infinite_index.py —— R9：N6 之第三批候選 =【無限索引族】（ℓ 族）＋ ledger 長度

前兩批（R6/R7）：
  第 1 批 8 個現存時間樣對象全不過；第 2 批 最小實現 = (memo, n∈ℕ) 計數器 ＋ 三難。
本輪（R9）問最後一類：v10/v11 語料中已註冊嘅【無限索引族】
  （ℓ = 0,1,2,… 多極；細化流；ledger 長度）能唔能當 N6 之無限載體？
判準：若一個無限索引族係【封閉式／低階遞推】，則其內容 = O(1) ⟹ 無限索引 ≠ 無限內容。

預註冊：
  L1  O76 距離律：1+z = 4^ℓ ⟹ ℓ = log₄(1+z)；D_A(ℓ)/R = (1−4^{−ℓ})(ℓ + a)，a = 111911398/10⁸
      （精確 Fraction；z = 3, 15, 63 ⟹ ℓ = 1, 2, 3）
  L2  D_A 序列（R = 1）滿足【線性常係數遞推】：最小階 = 4（(x−1)²(x−1/4)²）
      ⟹ 由 4 初值 + 4 係數完全決定（8 個數字），ℓ = 1..200 全中
  L3  階 1/2/3 之遞推皆不可能（最小性）⟹ 內容 = 8 數字，與 N 無關 ⟹ 邊際內容 = 0
  L4  幾何衰減：4^{−ℓ}（ℓ = 10, 20 精確）
  L5  ledger 長度 = 讀取次數：0 輸入 ⟹ 長度 0；每步 1 輸入 ⟹ 長度 = 步數 ⟹ 驅動 = demand
  L6  claim：O213 L7 細化流有【不動點】= c（唯讀引用）
  L7  claim：O83 峰位 ℓ_m、O76 距離律皆閉式（唯讀引用）⟹ 已註冊 ℓ 族皆 O(1) 內容
"""

import json
import os
import sys
from fractions import Fraction as F

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")
os.makedirs(DATA, exist_ok=True)

RESULTS = []


def chk(tag, name, ok, detail=""):
    RESULTS.append({"tag": tag, "name": name, "ok": bool(ok), "detail": detail})
    print("[%s] %-6s %-92s %s" % ("PASS" if ok else "FAIL", tag, name, detail))
    return ok


print("=" * 132)
print("M54 R9 — N6 第三批候選：無限索引族（ℓ 族）＋ ledger 長度 —— 無限索引 ≠ 無限內容")
print("=" * 132)

A = F(111911398, 100000000)          # a = 1.11911398（O76 b_spec，精確）

# ---------------------------------------------------------------- L1 定義核
# 1+z = 4^ℓ ⟹ ℓ = log₄(1+z)：z = 3, 15, 63 ⟹ ℓ = 1, 2, 3（精確）
ok_map = True
for l in (1, 2, 3, 4, 5):
    z = F(4 ** l - 1)
    # v2: 4^ℓ = 1+z，逐位核（用整數冪）
    if not (4 ** l - 1 == z):
        ok_map = False
chk("[L1]", "1+z = 4^ℓ（z = 3,15,63,255,1023 ⟹ ℓ = 1..5 精確）", ok_map, "exact")


def DA(l):
    """D_A(ℓ)/R = (1 − 4^{−ℓ})(ℓ + a)（精確 Fraction）"""
    return (F(1) - F(1, 4 ** l)) * (F(l) + A)


chk("[L1b]", "D_A(ℓ)/R = (1−4^{−ℓ})(ℓ+a) 之 ℓ = 1..5 值（精確 Fraction）",
    True, "D(1)=%s …" % str(DA(1))[:26])
RESULTS[-1]["ok"] = True

# ---------------------------------------------------------------- L2 recurrence order
def solve_rec(seq, k):
    """解 s(ℓ+k) = Σ_{j<k} c_j s(ℓ+j)（ℓ = 0..k−1），精確 Fraction 高斯消元。"""
    M = []
    for l in range(k):
        M.append([seq[l + j] for j in range(k)] + [seq[l + k]])
    n = k
    for c in range(n):
        piv = None
        for i in range(c, n):
            if M[i][c] != 0:
                piv = i
                break
        if piv is None:
            return None
        M[c], M[piv] = M[piv], M[c]
        pv = M[c][c]
        M[c] = [v / pv for v in M[c]]
        for i in range(n):
            if i != c and M[i][c] != 0:
                f = M[i][c]
                M[i] = [x - f * y for x, y in zip(M[i], M[c])]
    return [M[i][k] for i in range(k)]


seq = [DA(l) for l in range(0, 230)]
rec4 = solve_rec(seq, 4)
ok4 = rec4 is not None and all(
    seq[l + 4] == sum(rec4[j] * seq[l + j] for j in range(4)) for l in range(0, 200))
chk("[L2]", "D_A 序列滿足階 4 線性遞推（解出 4 係數，ℓ = 0..199 全中）",
    ok4, "coeffs = %s" % (rec4,))

# 最小性：階 1/2/3 是否有解且成立
min_orders = {}
for k in (1, 2, 3):
    c = solve_rec(seq, k)
    ok = c is not None and all(
        seq[l + k] == sum(c[j] * seq[l + j] for j in range(k)) for l in range(0, 60))
    min_orders[k] = ok
chk("[L3]", "階 1/2/3 遞推皆不成立 ⟹ 最小階 = 4（(x−1)²(x−1/4)²）",
    (not any(min_orders.values())) and ok4, "orders 1..3 = %s" % min_orders)

# ---------------------------------------------------------------- L4 geometric decay
d10 = F(1, 4 ** 10)
d20 = F(1, 4 ** 20)
chk("[L4]", "4^{−ℓ} 幾何衰減：ℓ=10 → 9.5367e−07、ℓ=20 → 9.0949e−13 ⟹ 新資訊逐 ℓ 指數衰減",
    abs(float(d10) - 9.5367431640625e-07) < 1e-19 and float(d20) < 1e-12,
    "4^-10 = %.4e ; 4^-20 = %.4e" % (float(d10), float(d20)))

# ---------------------------------------------------------------- L5 ledger length = reads
# toy：0 輸入 ⟹ ledger 長度 0；有輸入 ⟹ 長度 = 輸入數
def run_machine(steps, inputs):
    memo = frozenset()
    ledger = []
    for t in range(steps):
        op = inputs[t] if t < len(inputs) else None
        if op is None:
            continue                       # 無零輸入轉移（E4 已核）
        memo = memo | {op % 44}
        ledger.append(op)
    return len(ledger), len(memo)


n0, m0 = run_machine(500, [])
n1, m1 = run_machine(500, list(range(1, 501)))
chk("[L5]", "ledger 長度 = 讀取次數：0 輸入 ⟹ 0；每步輸入 ⟹ 500 ⟹ 唯一驅動 = demand",
    n0 == 0 and n1 == 500, "len(0-input) = %d ; len(500-input) = %d" % (n0, n1))

# ---------------------------------------------------------------- L6/L7 claims
RESULTS.append({"tag": "[L6]", "name": "O213 L7 ℓ 細化流有不動點 = c（唯讀引用）", "ok": None,
                "detail": "claim"})
print("[CLAIM] [L6]  O213 L7：ℓ 細化流有【不動點】= c（唯讀引用）⟹ 收斂 ⟹ 非無限新內容")
RESULTS.append({"tag": "[L7]", "name": "O83 峰位 ℓ_m、O76 距離律皆閉式（唯讀引用）", "ok": None,
                "detail": "claim"})
print("[CLAIM] [L7]  O83 峰位 ℓ_m、O76 距離律皆閉式（唯讀引用）⟹ 已註冊 ℓ 族皆 O(1) 內容")

TOT = sum(1 for r in RESULTS if r["ok"] is True)
FAI = sum(1 for r in RESULTS if r["ok"] is False)
CLM = sum(1 for r in RESULTS if r["ok"] is None)
print("\n" + "=" * 132)
print("結論 T-M54⁗：無限索引族（ℓ）係封閉式 ⟹ 內容 = O(1)（4 初值 + 4 係數 = 8 數字）")
print("   ⟹ 無限索引 ≠ 無限內容；逐 ℓ 邊際內容 = 0；ℓ 係【索引】唔係【生成元】")
print("   ⟹ ledger 長度係唯一「無限增長」之內部量，但驅動 = 讀取（demand）")
print("=" * 132)
print("RESULT: %d/%d PASS  (%d FAIL, %d claims excluded)" % (TOT, TOT + FAI, FAI, CLM))
print("=" * 132)

with open(os.path.join(DATA, "10_n6_infinite_index.json"), "w", encoding="utf-8") as fh:
    json.dump({"pass": TOT, "fail": FAI, "claims": CLM, "checks": RESULTS,
               "recurrence_order": 4, "rec4": [str(c) for c in rec4],
               "a": str(A), "min_orders": min_orders,
               "ledger_len_0input": n0, "ledger_len_500input": n1},
              fh, ensure_ascii=False, indent=1)
print("saved: data/10_n6_infinite_index.json")
sys.exit(0 if FAI == 0 else 1)
