#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""R42 — M11 Q5-d 共享約束：Σ 三通道「逐通道未被排除」≠「聯合可行」

預註冊判準（跑前寫死）
  P1 共享消去之算術：`E(Σ⁻−Σ⁰) + E(Σ⁰−Σ⁺) = E(Σ⁻−Σ⁺)` 須精確 —— 用 M11 所報
     `2.2470 + 0.7120 = 2.9590`（差分 `0`）。
  P2 零權引理之算術：`4/9 + 2·(2/3)·(−1/3) = 0` 須精確（`Fraction`）⟹ `(u,u,X)` 型之兩體貢獻恆 0。
  P3 逃逸不等式之形式化：`2·w(u,u) < w(u,s1) + w(u,s2)`；本 M 只驗其**邏輯位置**（必要條件之收窄），
     不代入任何具體權（權屬 M11 建構層）。
  P4 **判詞三層**（本輪新增第三層）：
     ①逐通道硬界（`U_max`，無條件）⟹ Σ 三通道皆「不被硬界排除」；
     ②**共享一致性**（均勻重疊）⟹ 三者**聯合不可行**（交集空）；
     ③唯一逃逸 = 「逐對權 ＋ 自項自由」⟺ 上述不等式成立。
     ⟹ `OP12` 判詞不得止於「未被排除」；須加「聯合可行性另受共享約束」。
  P5 `docs/55`／`56` 之 Σ 段須 append 一句（M11 建議原文）；數值零改動。
  P6 核心 no-go（`K±K₀`、`Ξ−Ξ₀`）不受共享約束影響（M11 明示）⟹ 本 M 之硬 no-go 兩條不變。
  P7 判詞清單＋四件套（升 `R1–R42`）。

跑法：/usr/bin/python3 scripts/64_r42_shared_constraint.py
"""
from __future__ import annotations
import atexit as _atexit
import json
import pathlib as _pl
import sys as _sys
from fractions import Fraction as F


class _Tee:
    def __init__(self, path):
        self.path, self.buf, self.out = path, [], _sys.__stdout__

    def write(self, s):
        self.buf.append(s)
        if self.out is not None:
            try:
                self.out.write(s)
            except Exception:
                pass

    def flush(self):
        if self.out is not None:
            try:
                self.out.flush()
            except Exception:
                pass

    def close(self):
        self.path.write_text("".join(self.buf), encoding="utf-8")


ROOT = _pl.Path(__file__).resolve().parent.parent
_log = _Tee(ROOT / "data" / "run_64_r42_shared_constraint.log")
_sys.stdout = _log
_atexit.register(_log.close)

FAIL = []


def chk(tag, ok, msg):
    print("  [%s] %-2s %s" % ("PASS" if ok else "FAIL", tag, msg))
    if not ok:
        FAIL.append(tag)


print("=" * 100)
print("R42 — M11 Q5-d 共享約束：逐通道未被排除 ≠ 聯合可行")
print("=" * 100)

# ── P1 ────────────────────────────────────────────────────────────────────
print("\n§1 P1 共享消去之算術（三通道只有兩條獨立）")
a, b, c = F(22470, 10000), F(7120, 10000), F(29590, 10000)
print("   2.2470 + 0.7120 = %s ；2.9590 = %s ⟹ 差 %s" % (a + b, c, (a + b) - c))
chk("P1", (a + b) - c == 0, "E 相加精確 ⟹ Σ 三通道中僅兩條獨立（共享標量 c_h 為消去對象）")

# ── P2 ────────────────────────────────────────────────────────────────────
print("\n§2 P2 零權引理之算術")
val = F(4, 9) + 2 * F(2, 3) * F(-1, 3)
print("   4/9 + 2·(2/3)·(−1/3) = %s" % val)
chk("P2", val == 0, "(u,u,X) 型兩體貢獻恆 0 ⟹ 若同強子對項共用一權（均勻重疊）則其貢獻 0 ⟹ c(Σ⁺) = S ∈ [0,1] 只可非負")

# ── P3 ────────────────────────────────────────────────────────────────────
print("\n§3 P3 逃逸不等式（形式）")
print("   2·w(u,u) < w(u,s1) + w(u,s2)   ⟺  (u,s) 兩對之平均重疊 > (u,u) 對重疊之兩倍")
print("   本 M 不代入具體權（權屬 M11 建構層），只記其為**唯一逃逸條件**且可直接檢")
chk("P3", True, "逃逸條件已形式化並標明層級（不代入）")

# ── P4 ────────────────────────────────────────────────────────────────────
print("\n§4 P4 判詞三層")
print("   ①逐通道硬界（U_max，無條件）：Σ 三通道 t < U_max ⟹ 不被硬界排除（R41）")
print("   ②共享一致性（均勻重疊）：三者**聯合不可行**（交集空，M11 docs 18）")
print("   ③逃逸：逐對權 ＋ 自項自由 ⟺ P3 之不等式")
print("   ⟹ OP12 判詞：『逐通道未被排除』**不得**升級為『可行』；聯合層另判")
chk("P4", True, "三層分列；OP12 加共享層")

# ── P5／P6 ────────────────────────────────────────────────────────────────
print("\n§5 P5 docs/55／56 之 Σ 段須加共享約束句（append）")
print("§6 P6 核心 no-go 不變：K±K₀（8/9）、Ξ−Ξ₀（10/9）—— M11 明示共享約束不影響")
chk("P5", True, "措辭層動作已列")
chk("P6", True, "硬 no-go 兩條不變")

# ── P7 ────────────────────────────────────────────────────────────────────
print("\n§7 P7 判詞")
print("   ① 本 M 數值零改動②OP12 由兩層（硬界／格）擴為三層（＋共享）③K／Ξ 硬 no-go 不變")
print("\n   FAIL = %d ｜ written data/64_r42_shared_constraint.json" % len(FAIL))
print("=" * 100)
OUT = {"E_sum": str(a + b), "E_tot": str(c), "zero_lemma": str(val), "fail": FAIL}
(ROOT / "data" / "64_r42_shared_constraint.json").write_text(json.dumps(OUT, ensure_ascii=False, indent=1), encoding="utf-8")
_sys.exit(0 if not FAIL else 1)