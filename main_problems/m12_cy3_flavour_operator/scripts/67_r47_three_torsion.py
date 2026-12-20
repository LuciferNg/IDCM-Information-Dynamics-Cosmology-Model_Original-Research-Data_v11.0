#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""R47 — M27 之 T-A10（ℤ₃ 三分載體）之獨立核

預註冊判準（跑前寫死）
  P1 44-環封閉：`3 ∤ 44` 且 `3 ∤ C(44,2) = 946`（餘數須非 0）。
  P2 90-鏈三階元素：`(ℤ/90)^×`?? —— 此處用**加法**群 `ℤ/90` 之 3-撓元：`{t : 3t ≡ 0 (mod 90)}` 之非零者
     須恰為 `{30, 60}`（共 `φ(3) = 2` 個）。
  P3 自由作用：對 `t = 30`，`a + t ≡ a (mod 90)` 無解 ⟹ 作用於 `C(90,2) = 4005` 個價對上自由。
  P4 等分三元軌：`4005 / 3 = 1335`（整數，餘 0）⟹ 三軌等分存在（存在性）。
  P5 判詞：`Z₃` 等分協變三分**存在**於 90-鏈，但**無選出機制** ⟹ `OP9` 之設計約束（非判據）；
     本記錄**不**因此改任何判詞（存在 ≠ 唯一）。
  P6 `OP9` 登錄：90-鏈為唯一同時具備 `ℤ₃` × 等分可能之載體（44-環兩項皆封）。

跑法：/usr/bin/python3 scripts/67_r47_three_torsion.py
"""
from __future__ import annotations
import atexit as _atexit
import itertools
import json
import pathlib as _pl
import sys as _sys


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
_log = _Tee(ROOT / "data" / "run_67_r47_three_torsion.log")
_sys.stdout = _log
_atexit.register(_log.close)
FAIL = []


def chk(tag, ok, msg):
    print("  [%s] %-2s %s" % ("PASS" if ok else "FAIL", tag, msg))
    if not ok:
        FAIL.append(tag)


print("=" * 100)
print("R47 — M27 T-A10：ℤ₃ 三分載體之獨立核")
print("=" * 100)

# P1
print("\n§1 P1 44-環封閉")
c44 = 44 * 43 // 2
r1, r2 = 44 % 3, c44 % 3
print("   44 mod 3 = %d ｜ C(44,2) = %d，mod 3 = %d" % (r1, c44, r2))
chk("P1", r1 != 0 and r2 != 0, "3 ∤ 44、3 ∤ 946 ⟹ 44-環無 ℤ₃ 等分")

# P2
print("\n§2 P2 ℤ/90 之 3-撓元")
tor = [t for t in range(1, 90) if (3 * t) % 90 == 0]
print("   {t ∈ (0,90) : 3t ≡ 0} = %s" % tor)
chk("P2", tor == [30, 60], "3-撓元恰 {30, 60}（φ(3) = 2 個非零）")

# P3
print("\n§3 P3 自由作用（以 t = 30 作用於 C(90,2) 之價對）")
fixed = [a for a in range(90) if (a + 30) % 90 == a]
print("   a + 30 ≡ a (mod 90) 之解數 = %d" % len(fixed))
chk("P3", len(fixed) == 0, "無固定點 ⟹ 作用自由")

# P4
print("\n§4 P4 三元軌數")
pairs = 90 * 89 // 2
print("   C(90,2) = %d ｜ /3 = %d 餘 %d" % (pairs, pairs // 3, pairs % 3))
chk("P4", pairs % 3 == 0, "4005 = 3 × 1335 ⟹ 三軌等分存在")

# P4b 實際枚舉（獨立驗證：逐對取軌，確認每軌大小 3 且總數 1335）
seen, orbits = set(), 0
for a, b in itertools.combinations(range(90), 2):
    if (a, b) in seen:
        continue
    o = set()
    for k in (0, 30, 60):
        x, y = (a + k) % 90, (b + k) % 90
        o.add((min(x, y), max(x, y)))
    assert len(o) == 3, (a, b, o)
    seen |= o
    orbits += 1
print("   逐對枚舉：軌數 = %d ｜覆蓋對數 = %d" % (orbits, len(seen)))
chk("P4b", orbits == 1335 and len(seen) == pairs, "實際枚舉 1335 軌、覆蓋 4005 對（每軌 3 對）")

# P5/P6
print("\n§5 P5 判詞：存在 ≠ 唯一 ⟹ 只作 OP9 設計約束，不改任何判詞")
print("§6 P6 OP9 登錄：90-鏈同時具 ℤ₃ 與等分可能；44-環兩項皆封；選出機制仍缺")
print("\n   FAIL = %d ｜ written data/67_r47_three_torsion.json" % len(FAIL))
print("=" * 100)
(ROOT / "data" / "67_r47_three_torsion.json").write_text(
    json.dumps({"failed": FAIL, "orbits": orbits, "pairs": pairs, "torsion": tor}, ensure_ascii=False, indent=1),
    encoding="utf-8")
_sys.exit(0 if not FAIL else 1)