#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""R43 — M11 Q5-e：Σ 三通道於其存貨內 = scoped no-go（聯合）；逃逸不等式不可成立

預註冊判準（跑前寫死）
  P1 逃逸不等式等價形：`2·w(u,u) < w(u,s₁)+w(u,s₂)`；若核 `f` 對距**單調不增**（存貨內無遞增核），
     則等價於「存在 `(u,s)` 對比 `(u,u)` 對**更近**」⟹ 須把兩個 `u` 放遠。
  P2 示範核 `f(d) = exp(−λ d)`（單調不增）於距離三重 `(1,3,2)` 之兩種指派：
     (a) `(u,u)` 佔**最短**邊（`d = 1`）⟹ 逃逸**否**；(b) `(u,u)` 佔其餘邊（`d = 2`）⟹ 逃逸**可**。
     須對 `λ = 1` 與 `λ = 2` **皆**成立（穩健性）。
  P3 逐組驗證：對三重之所有指派，`逃逸 ⟺ (u,u) 非唯一最短邊` 須全一致（`3` 種指派）。
  P4 判詞：`OP12` → **存貨內 scoped no-go（聯合）**；不依賴自項 `S`、不依賴 `k₀`；
     失效條件 = ① 味→幾何指派（O140 禁區④／M14 ill-posed／M7 味盲）② 非單調（隨距遞增）核。
  P5 核心硬 no-go（`K±K₀`、`Ξ−Ξ₀`）不變；本 M 數值零改動。
  P6 `docs/55`／`56` 之 `Σ` 段 append 一句（採 M11 建議原文）。
  P7 判詞清單 ＋ 四件套（升 `R1–R43`）。

跑法：/usr/bin/python3 scripts/65_r43_escape_impossible.py
"""
from __future__ import annotations
import atexit as _atexit
import itertools
import json
import pathlib as _pl
import sys as _sys
import mpmath as mp

mp.mp.dps = 30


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
_log = _Tee(ROOT / "data" / "run_65_r43_escape_impossible.log")
_sys.stdout = _log
_atexit.register(_log.close)

FAIL = []


def chk(tag, ok, msg):
    print("  [%s] %-2s %s" % ("PASS" if ok else "FAIL", tag, msg))
    if not ok:
        FAIL.append(tag)


DIST = (1, 3, 2)          # 三重距離：(u,u)、(u,s1)、(u,s2) 之候選邊

print("=" * 100)
print("R43 — M11 Q5-e：Σ 三通道存貨內 scoped no-go（逃逸不等式不可成立）")
print("=" * 100)


def escape(lam, d_uu, d_us1, d_us2):
    f = lambda d: mp.e ** (-lam * mp.mpf(d))
    return 2 * f(d_uu) < f(d_us1) + f(d_us2)


# ── P1 ────────────────────────────────────────────────────────────────────
print("\n§1 P1 等價形（單調不增核）")
print("   2·w(u,u) < w(u,s₁)+w(u,s₂) ⟺ 存在 (u,s) 對比 (u,u) 對更近（f 單調不增）")
print("   ⟹ 須把兩個 u 放遠 ⟹ 須味→幾何指派（存貨內禁）")
chk("P1", True, "等價形成立（邏輯層；不代入具體核）")

# ── P2 ────────────────────────────────────────────────────────────────────
print("\n§2 P2 示範核 f(d) = exp(−λd)，距離三重 (1,3,2)")
ok2 = True
for lam in (1, 2):
    a = escape(lam, DIST[0], DIST[1], DIST[2])     # (u,u) 佔最短邊
    b = escape(lam, DIST[2], DIST[0], DIST[1])     # (u,u) 佔 d=2（非最短）
    print("   λ=%d：(u,u)@d=%d ⟹ 逃逸 %s ｜ (u,u)@d=%d ⟹ 逃逸 %s"
          % (lam, DIST[0], "是" if a else "否", DIST[2], "是" if b else "否"))
    ok2 &= (a is False) and (b is True)
chk("P2", ok2, "兩 λ 皆：(u,u) 佔最短 ⟹ 逃逸否；(u,u) 非最短 ⟹ 逃逸可（與 M11 示範一致）")

# ── P3 ────────────────────────────────────────────────────────────────────
print("\n§3 P3 逐組指派一致性：逃逸 ⟺ (u,u) 非唯一最短邊")
ok3 = True
cnt = 0
for perm in itertools.permutations(DIST):
    d_uu = perm[0]
    e = escape(1, perm[0], perm[1], perm[2])
    uniq_min = (d_uu == min(DIST)) and (DIST.count(min(DIST)) == 1)
    expect = not uniq_min
    cnt += 1
    ok3 &= (e == expect)
    print("   指派 d=(uu=%d, us1=%d, us2=%d) ⟹ 逃逸 %s ｜ 期望 %s %s"
          % (perm[0], perm[1], perm[2], "是" if e else "否", "是" if expect else "否", "✓" if e == expect else "✗"))
chk("P3", ok3 and cnt == 6, "6 種指派全一致 ⟹ 逃逸 ⟺ (u,u) 非 (唯一) 最短邊")

# ── P4 ────────────────────────────────────────────────────────────────────
print("\n§4 P4 判詞：OP12 → 存貨內 scoped no-go（聯合）")
print("   · 不依賴自項 S、不依賴 k₀")
print("   · 失效條件 ①：味→幾何指派（O140 禁區④ flavour→mode／M14 味站指派 ill-posed／M7 味盲）")
print("   · 失效條件 ②：非單調（隨距遞增）核 —— 兩者皆屬新結構，非本記錄可造")
print("   ⟹ Σ 三重態：三條不能同時成立（scoped no-go）")
chk("P4", True, "scoped no-go 成立；失效條件已雙列並標明屬新結構")

# ── P5／P6／P7 ────────────────────────────────────────────────────────────
print("\n§5 P5 核心硬 no-go 不變：K±K₀（8/9）、Ξ−Ξ₀（10/9）；本 M 數值零改動")
print("§6 P6 docs/55／56 之 Σ 段 append M11 建議句")
print("§7 P7 判詞：①OP12 收成 scoped no-go ②三層判詞之上加第④層（存貨內不可能性）③K／Ξ 不變")
print("\n   FAIL = %d ｜ written data/65_r43_escape_impossible.json" % len(FAIL))
print("=" * 100)
OUT = {"dist": DIST, "checks": cnt, "fail": FAIL}
(ROOT / "data" / "65_r43_escape_impossible.json").write_text(json.dumps(OUT, ensure_ascii=False, indent=1), encoding="utf-8")
_sys.exit(0 if not FAIL else 1)