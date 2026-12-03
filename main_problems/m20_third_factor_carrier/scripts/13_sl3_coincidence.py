#!/usr/bin/python3
"""
M20 — scripts/13_sl3_coincidence.py
===================================
**殘留 `SL3` 閉合**：`L5`（`2ρ_d+ρ_u ≡ 2`）之 39 個「近端仍 `R = 0`」例外，其**精確刻畫**。

判據（跑前寫死）：
  D0  n = 3606；near（`min(i,j) < 4`）= 487；near 中 `R = 0` = 39
  D1  例外集 == `{(M, −1, 1, j) : j = 5..43}`（集合相等，非包含）
  D2  合成判準 `R = 0 ⟺ min(i,j) ≥ 4 ∨ (M−1 ∧ i = 1 ∧ 5 ≤ j ≤ 43)` 對 3,606 全對
  D3  邊界：(1,3)／(1,4)／(1,44) 之 M−1 弦 `R ≠ 0`
"""

import io
import os
import sys
import json
import contextlib
import importlib.util
from fractions import Fraction as F

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P02 = os.path.join(ROOT, "scripts", "02_single_chord_exhaustive.py")

P = Fl = 0
def chk(name, ok, detail=""):
    global P, Fl
    print(f"[{'PASS' if ok else 'FAIL'}] {name}" + (f" :: {detail}" if detail else ""))
    if ok:
        P += 1
    else:
        Fl += 1

spec = importlib.util.spec_from_file_location("m20_s02", P02)
S02 = importlib.util.module_from_spec(spec)
with contextlib.redirect_stdout(io.StringIO()):
    try:
        spec.loader.exec_module(S02)
    except SystemExit:
        pass
ROWS = S02.rows
g0 = S02.g0

print("=" * 90)
print("M20 / scripts/13 — SL3：L5 之 39 個近端例外（精確刻畫）")
print("=" * 90)

def R(r):
    return 2 * r[4] + r[5] - 2

near = [r for r in ROWS if min(r[2], r[3]) < 4]
near_zero = [r for r in near if R(r) == 0]
chk("D0a n = 3606", len(ROWS) == 3606, f"{len(ROWS)}")
chk("D0b near = 487", len(near) == 487, f"{len(near)}")
chk("D0c near 且 R=0 = 39", len(near_zero) == 39, f"{len(near_zero)}")

exc = set((r[0], r[1], r[2], r[3]) for r in near_zero)
pred = set(("M", -1, 1, j) for j in range(5, 44))
print(f"\n  例外集實際（前 6）：{sorted(exc)[:6]}")
print(f"  例外集實際（後 3）：{sorted(exc)[-3:]}")
print(f"  預測集（M−1, 1, j=5..43）大小 = {len(pred)}")
chk("D1 例外集 == {(M,−1,1,j) : j = 5..43}（集合相等）", exc == pred,
    f"實際 − 預測 = {sorted(exc - pred)}；預測 − 實際 = {sorted(pred - exc)}")

def law(r):
    far = min(r[2], r[3]) >= 4
    special = (r[0] == "M" and r[1] == -1 and r[2] == 1 and 5 <= r[3] <= 43)
    return far or special

bad = [r for r in ROWS if (R(r) == 0) != law(r)]
chk("D2 合成判準對 3,606 全對", not bad,
    f"違反 = {len(bad)}；樣本 = {[(r[0], r[1], r[2], r[3], str(R(r))) for r in bad[:5]]}")

for (i, j) in ((1, 3), (1, 4), (1, 44)):
    hit = [r for r in ROWS if r[0] == "M" and r[1] == -1 and r[2] == i and r[3] == j]
    if not hit:
        print(f"  邊界 (M−1 {i},{j})：不在類內（退化/奇異）")
        continue
    chk(f"D3 邊界 M−1({i},{j}) 之 R ≠ 0", R(hit[0]) != 0, f"R = {R(hit[0])}")

print("\n" + "-" * 90)
print("代數註（記錄性，未作完整展開）：")
print("  近端（觸 {1,2,3}）本應破 R=0；39 例之相消發生於 M 型 Schur 補（λ = −1, i = 1）。")
print(f"  檢查因子：wᵀG₀e₁ = 2g₀(1,3)+g₀(1,2)−2g₀(1,4) = "
      f"{2 * g0(1, 3) + g0(1, 2) - 2 * g0(1, 4)}（≠ 0 ⟹ 樸素因子論不成立，相消在 2×2 逆內）")
print("  ⟹ 本條閉合形式：**精確刻畫（集合相等 + 合成判準 3,606/3,606）**，機制留作記錄性。")

zero_all = [r for r in ROWS if R(r) == 0]
print(f"\n  R = 0 總數 = {len(zero_all)}／{len(ROWS)} = {100.0 * len(zero_all) / len(ROWS):.2f}%"
      f"（= 3,119 遠端 ＋ 39 例外）")

out = {
    "n_members": len(ROWS), "n_near": len(near), "n_near_R0": len(near_zero),
    "exception_set_matches": exc == pred,
    "law_holds_all": not bad,
    "n_R0_total": len(zero_all),
    "R0_pct": 100.0 * len(zero_all) / len(ROWS),
    "own_checks": {"n_pass": P, "n_total": P + Fl, "n_fail": Fl},
}
with open(os.path.join(ROOT, "data", "13_sl3_coincidence.json"), "w", encoding="utf-8") as fh:
    json.dump(out, fh, ensure_ascii=False, indent=1)

print("\n" + "=" * 90)
print(f"TOTAL: PASS = {P} ｜ FAIL = {Fl}")
print("=" * 90)
sys.exit(0 if Fl == 0 else 1)
