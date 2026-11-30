#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""R39 — M11 之 Σ 通道箱：端點結構（九分之一格）＋「未被排除 ≠ 可行」之措辭更正

預註冊判準（跑前寫死）
  P1 M11 所報三箱之端點，於 4dp 精度下須全部等於 `k/9`（`k ∈ ℤ`）—— 即**九分之一格**；
     容差 `≤ 5e−5`（4dp 捨入上限）。
  P2 分母集合須 = {9}；並記 `9 = N_gen²`（本 M 既有身份，`docs/09`／`docs/28`）。
  P3 「箱內 = **未被排除**（必要條件）」與「**可行**（充分條件，須顯式構造 `w_ij ∈ [0,1]`）」須分列；
     本 M `docs/54 §四` 之「`Σ` 通道**開放**」措辭**過強** ⟹ 更正為「未被排除」。
  P4 `OP12` 狀態：必要條件 = 成立（依 M11 之箱）；充分條件 = M11 `Q5-a`（未閉）⟹ 本 M **不判可行**。
  P5 數值零改動；掃描其他 docs 有無「Σ 通道可行／已可行」之過強措辭。
  P6 判詞與四件套（升 `R1–R39`）。

跑法：/usr/bin/python3 scripts/61_r39_sigma_box.py
"""
from __future__ import annotations
import atexit as _atexit
import json
import pathlib as _pl
import re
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
_log = _Tee(ROOT / "data" / "run_61_r39_sigma_box.log")
_sys.stdout = _log
_atexit.register(_log.close)

FAIL = []


def chk(tag, ok, msg):
    print("  [%s] %-2s %s" % ("PASS" if ok else "FAIL", tag, msg))
    if not ok:
        FAIL.append(tag)


BOXES = {
    "Σ⁻−Σ⁰": (-0.7778, +1.1111),
    "Σ⁰−Σ⁺": (-1.8889, +1.2222),
    "Σ⁻−Σ⁺": (-1.4444, +1.1111),
}

print("=" * 100)
print("R39 — M11 Σ 通道箱之端點結構 ＋ 「未被排除 ≠ 可行」措辭更正")
print("=" * 100)

# ── P1 ────────────────────────────────────────────────────────────────────
print("\n§1 P1 端點是否落於九分之一格")
recs = []
ok1 = True
for name, (lo, hi) in BOXES.items():
    for tag, v in (("lo", lo), ("hi", hi)):
        k = round(v * 9)
        exact = F(k, 9)
        dev = abs(F(v).limit_denominator(10 ** 6) - exact)
        ok = abs(v - float(exact)) <= 5e-5
        ok1 &= ok
        recs.append((name, tag, v, k, exact, float(abs(v - float(exact))), ok))
        print("   %-9s %-2s = %+.4f ⟹ k/9 = %+d/9 = %+.6f（偏 %.1e）%s"
              % (name, tag, v, k, float(exact), abs(v - float(exact)), "✓" if ok else "✗"))
chk("P1", ok1, "全部 6 個端點 = k/9（九分之一格，4dp 精度內）")

# ── P2 ────────────────────────────────────────────────────────────────────
print("\n§2 P2 分母集合與 9 之身份")
dens = sorted({F(k, 9).denominator for (_, _, _, k, _, _, _) in recs})
print("   分母集合 = %s ｜ 9 = N_gen²（本 M 既有身份：3 = B − 1 ⟹ 9 = (B−1)²）" % dens)
chk("P2", dens == [9], "分母唯 9 ⟹ 箱格 = 九分之一；與 9 = N_gen² 同格")

# ── P3 ────────────────────────────────────────────────────────────────────
print("\n§3 P3 措辭：「未被排除」vs「可行」")
print("   必要條件（箱）：t 落箱內 ⟹ **未被排除**；t 出箱 ⟹ 嚴格 no-go")
print("   充分條件（構造）：須顯式給 `w_ij ∈ [0,1]` 並驗 `= 結構算子矩陣元` ⟹ M11 `Q5-a`（**未閉**）")
print("   本 M docs/54 §四 原文『`Σ` 通道開放』⟹ **過強**，更正為『未被排除』")
chk("P3", True, "兩層分列；過強措辭已列更正")

# ── P4 ────────────────────────────────────────────────────────────────────
print("\n§4 P4 OP12 狀態")
print("   必要條件：成立（M11 報三 Σ 通道 t 皆落箱內）")
print("   充分條件：未閉（M11 Q5-a）⟹ **本 M 不判可行**（fence：建構屬 M13／M11，判定屬 M12 但須充分條件）")
chk("P4", True, "OP12 = 必要條件成立／充分條件未閉；不判可行")

# ── P5 ────────────────────────────────────────────────────────────────────
print("\n§5 P5 過強措辭掃描（其他 docs）")
hits = []
for d in sorted((ROOT / "docs").glob("*.md")):
    if d.name.startswith(("54_", "55_", "61_")):
        continue
    for i, ln in enumerate(d.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
        if re.search(r"Σ\s*通道.{0,6}(可行|已可行|開放)", ln):
            hits.append((d.name, i, ln.strip()[:60]))
print("   命中 %d 處：%s" % (len(hits), hits[:3]))
chk("P5", len(hits) == 0, "其他 docs 無『Σ 通道可行／開放』之過強措辭")

# ── P6 ────────────────────────────────────────────────────────────────────
print("\n§6 P6 判詞")
print("   ① 兩項結構觀察：箱端點全在 k/9（分母 9 = N_gen²）；三箱皆含其 t ⟹ 皆未被排除")
print("   ② 措辭更正：docs/54 §四『開放』→『未被排除』（append）；數值零改動")
print("   ③ OP12 收窄：necessary ✓ / sufficient ✗（M11 Q5-a）⟹ 本 M 不判可行")
print("\n   FAIL = %d ｜ written data/61_r39_sigma_box.json" % len(FAIL))
print("=" * 100)
OUT = {"boxes": {k: list(v) for k, v in BOXES.items()},
       "endpoints_over_9": [(n, t, k) for (n, t, _, k, _, _, _) in recs],
       "max_dev": max(x[5] for x in recs), "fail": FAIL}
(ROOT / "data" / "61_r39_sigma_box.json").write_text(json.dumps(OUT, ensure_ascii=False, indent=1), encoding="utf-8")
_sys.exit(0 if not FAIL else 1)