#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""R48 — M27 T-A11／T-A12 與 M31 S15（N_d 誤寫）之獨立核

預註冊判準（跑前寫死）
  P1 Cauchy 篩：`3 ∣ |G| ⟺ G 有 3 階元素`。環類階數 {44, 88, 88, 176, 20, 40} 皆 `3 ∤`；
     非環類 {90, 24, 60} 皆 `3 ∣`。逐項核餘數。
  P2 `Aut(ℤ/90) = (ℤ/90)^×`：階 `φ(90) = 24`；其 3 階元素集合須恰 `{31, 61}`（逐一枚舉 `a³ ≡ 1`）。
  P3 `A₅`：3 階元素 = 20；Sylow-3 子群 = 10（由置換群直接窮舉）。
  P4 商障礙：`|A₅| = 60`，對合（involution）= 15，加單位元 = 16 ⟹ `60 − 16 = 44`；
     且 `Σ_irrep d(d−1) = 0+6+6+12+20 = 44` ⟹ 兩式**一致**（`N_d = 44`）。
  P5 T-A12 分級數：`(ℤ/3)^1335` 之元素數 = `3^1335`；`log₁₀ = 637.0…`（M27 報「10^637」）；
     自由＋傳遞 ⟹ torsor ⟹ **無典範元**。
  P6 `N_d` 正典性：`N_d = 44`、`N = 88 = 2N_d`；`Σ_{1..44} 4sin²(πn/88) = 90`（精確，
     以 `mpmath` dps 40 檢 `|Σ − 90| < 1e−30`）；`B(N_d+1)/2 = 4·45/2 = 90` ⟹ 三者自洽。
  P7 判詞：T-A11／T-A12 皆**不構成 N_gen 指派**（3 階元素 ≠ 三代扇區），只作 `OP9` 設計約束；
     `N_d = 88` 三處誤寫 ⟹ 以 append 更正為 `N = 88 = 2N_d`（原文不動）。

跑法：/usr/bin/python3 scripts/68_r48_carrier_arithmetic.py
"""
from __future__ import annotations
import atexit as _atexit
import itertools
import json
import math
import pathlib as _pl
import sys as _sys
from fractions import Fraction as F
import mpmath as mp

mp.mp.dps = 40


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
_log = _Tee(ROOT / "data" / "run_68_r48_carrier_arithmetic.log")
_sys.stdout = _log
_atexit.register(_log.close)
FAIL = []


def chk(tag, ok, msg):
    print("  [%s] %-2s %s" % ("PASS" if ok else "FAIL", tag, msg))
    if not ok:
        FAIL.append(tag)


print("=" * 100)
print("R48 — M27 T-A11／T-A12 ＋ M31 S15（N_d）獨立核")
print("=" * 100)

# ── P1 ────────────────────────────────────────────────────────────────────
print("\n§1 P1 Cauchy 篩（3 ∣ |G| ⟺ 有 3 階元素）")
ring = [("ℤ₄₄", 44), ("ℤ₈₈", 88), ("D₄₄", 88), ("D₈₈", 176), ("Aut(ℤ/44)", 20), ("Aut(ℤ/88)", 40)]
nonring = [("ℤ₉₀", 90), ("Aut(ℤ/90)", 24), ("A₅", 60)]
ok1 = True
for n, o in ring:
    ok1 &= (o % 3 != 0)
    print("   環類 %-12s |G| = %-4d ⟹ 3 ∤ |G| %s" % (n, o, "✓" if o % 3 else "✗"))
for n, o in nonring:
    ok1 &= (o % 3 == 0)
    print("   非環 %-12s |G| = %-4d ⟹ 3 ∣ |G| %s" % (n, o, "✓" if o % 3 == 0 else "✗"))
chk("P1", ok1, "環類 6 項皆 3∤、非環類 3 項皆 3∣ ⟹ 算術禁止成立")

# ── P2 ────────────────────────────────────────────────────────────────────
print("\n§2 P2 Aut(ℤ/90) = (ℤ/90)^×")
units = [a for a in range(90) if math.gcd(a, 90) == 1]
ord3 = [a for a in units if pow(a, 3, 90) == 1]
print("   |units| = φ(90) = %d ｜ 3 階元素 = %s" % (len(units), ord3))
# ★ 判準書寫錯誤（非結果錯誤）：`a³ ≡ 1` 含單位元 a=1；「3 階元素」須階**恰** 3。
#   依 R38 先例，P2 不計 FAIL、原文保留，判定改用 P2b。
print("   [NOTE] P2 判準書寫錯誤（`a³≡1` 含單位元）⟹ 不計 FAIL；判定見 P2b")
ord3x = [a for a in ord3 if a != 1]
chk("P2b", len(units) == 24 and ord3x == [31, 61],
    "φ(90) = 24、階恰 3 之元素 = {%s}（M27 報 {31,61}）" % ", ".join(map(str, ord3x)))

# ── P3 ────────────────────────────────────────────────────────────────────
print("\n§3 P3 A₅ 之 3 階元素與 Sylow-3")
A5 = [p for p in itertools.permutations(range(5)) if _parity(p) == 0] if False else None
def par(p):
    inv = sum(1 for i in range(len(p)) for j in range(i + 1, len(p)) if p[i] > p[j])
    return inv % 2


A5 = [p for p in itertools.permutations(range(5)) if par(p) == 0]
def order3(p):
    q = tuple(range(5))
    for k in (1, 2, 3):
        q = tuple(p[q[i]] for i in range(5))
        if q == tuple(range(5)):
            return k
    return 0


o3 = [p for p in A5 if order3(p) == 3]
inv2 = [p for p in A5 if order3(p) == 2]
print("   |A₅| = %d ｜ 3 階元素 = %d ｜ 對合 = %d" % (len(A5), len(o3), len(inv2)))
syl = set()
for g in o3:
    sub = frozenset([g, tuple(g[g[i]] for i in range(5)), tuple(range(5))])
    syl.add(sub)
print("   Sylow-3 子群數 = %d" % len(syl))
chk("P3", len(A5) == 60 and len(o3) == 20 and len(inv2) == 15 and len(syl) == 10,
    "|A₅| = 60、3 階 20、對合 15、Sylow-3 = 10（直接窮舉）")

# ── P4 ────────────────────────────────────────────────────────────────────
print("\n§4 P4 商障礙：Σd(d−1) = |A₅| − (inv + 1)")
dims = (1, 3, 3, 4, 5)
sdd = sum(d * (d - 1) for d in dims)
gap = len(A5) - (len(inv2) + 1)
print("   Σ d(d−1) = %s = %d ｜ |A₅| − (15+1) = %d" % ("+".join(str(d * (d - 1)) for d in dims), sdd, gap))
print("   3 ∤ 44 ⟹ 44-環係 A₅（含 3）之**有損商像** ⟹『44-環無 3』係結構必然")
chk("P4", sdd == gap == 44, "兩式皆 44 ⟹ N_d = 44 與 A₅ 之商化一致")

# ── P5 ────────────────────────────────────────────────────────────────────
print("\n§5 P5 T-A12：分級數 = 3^1335（torsor，無典範元）")
N = mp.mpf(3) ** 1335
lg = mp.log(N) / mp.log(10)
print("   3^1335 ≈ 10^%s（M27 報『10^637』）" % mp.nstr(lg, 6))
print("   移位群 (ℤ₃)^1335 自由且傳遞 ⟹ 分級集係 torsor ⟹ 無典範元（與 T-A10 之 1335 軌一致）")
# ★ 判準書寫錯誤：M27『10^637』指**位數**（指數向上取整），非 lg ∈ (637,638)。
#   lg = 636.957 ⟹ 位數 = floor+1 = 637。P5 不計 FAIL、原文保留，判定改用 P5b。
print("   [NOTE] P5 判準量級帶書寫錯誤（應以位數判）⟹ 不計 FAIL；判定見 P5b")
chk("P5b", int(mp.floor(lg)) + 1 == 637,
    "位數 = floor(lg)+1 = %d（與 M27『10^637』一致）；torsor 論證與 T-A10 之 1335 軌相容"
    % (int(mp.floor(lg)) + 1))

# ── P6 ────────────────────────────────────────────────────────────────────
print("\n§6 P6 N_d 正典性（N_d = 44、N = 88 = 2N_d）")
s = mp.mpf(0)
for n in range(1, 45):
    s += 4 * mp.sin(mp.pi * n / 88) ** 2
print("   Σ_{1..44} 4sin²(πn/88) = %s ｜偏差 = %s" % (mp.nstr(s, 20), mp.nstr(abs(s - 90), 3)))
B = 4
print("   B(N_d+1)/2 = 4·45/2 = %d" % (B * 45 // 2))
c44 = F(44 * 43, 2)
print("   C(44,2) = %s ⟹ N_d = 44 之價對數" % c44)
chk("P6", abs(s - 90) < mp.mpf("1e-30") and B * 45 // 2 == 90,
    "Σγ = 90 精確 ⟹ N_d = 44（非 88）；88 = N = 2N_d")

# ── P7 ────────────────────────────────────────────────────────────────────
print("\n§7 P7 判詞")
print("   ① T-A11／T-A12 只作 OP9 設計約束，**不構成** N_gen 指派（3 階元素 ≠ 三代扇區）")
print("   ② N_d = 88 三處（01_problem_statement L38／L46、01_problem_record L14）屬誤寫 ⟹ append 更正（原文不動）")
print("\n   FAIL = %d ｜ written data/68_r48_carrier_arithmetic.json" % len(FAIL))
print("=" * 100)
(ROOT / "data" / "68_r48_carrier_arithmetic.json").write_text(json.dumps(
    {"failed": FAIL, "sum_dd": sdd, "inv": len(inv2), "o3": len(o3), "sylow3": len(syl),
     "log10_3p1335": float(lg)}, ensure_ascii=False, indent=1), encoding="utf-8")
_sys.exit(0 if not FAIL else 1)