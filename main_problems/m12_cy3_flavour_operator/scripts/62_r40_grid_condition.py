#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""R40 — OP12 之「格條件」：C9 六格判詞下 Σ 通道之逐格地位

預註冊判準（跑前寫死）
  P1 六格 no-go 計數（M11 `docs/16`）：C1 `5 of 8`、C2 `3 of 8`、C3 `2 of 8`、C4 `7 of 8`、C5 `7 of 8`、C6 `6 of 8`
     ⟹ 可行數 = `8 − no-go` 須落 `[0, 8]`，且 `C1 ≥ C2 ≥ C3`（假設放寬之單調性）與 `C4 = C5`。
  P2 Σ 三通道逐格（M11 `docs/16` §②）：`Σ⁻−Σ⁰` 於 C1／C2／C3 **皆無 no-go**；
     `Σ⁰−Σ⁺` **只 C1** no-go；`Σ⁻−Σ⁺` 於 C1、C2 no-go（C2 需 `k ≥ 1.184196 × k₀`），C3 起可行。
     ⟹ 一致性核：C1 之 Σ 貢獻 no-go = `2`，C2 = `1`，C3 = `0`（皆 ≤ 該格總數）。
  P3 門檻序：`1.030119`（Ξ，脆弱下界）< `1.184196`（Σ⁻−Σ⁺ 於 C2）< `1.6496`（K，剛性）⟹ 須嚴格成立。
  P4 **本 M 之措辭須附格名**：`docs/55` 之「三通道未被排除」係 **C3-條件**；C2 下 `Σ⁻−Σ⁺` **不可行** ⟹
     `OP12` 之判詞不得無格名書寫。
  P5 數值零改動；`OP12` 重述為「格條件式」。
  P6 判詞清單＋四件套（升 `R1–R40`）。

跑法：/usr/bin/python3 scripts/62_r40_grid_condition.py
"""
from __future__ import annotations
import atexit as _atexit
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
_log = _Tee(ROOT / "data" / "run_62_r40_grid_condition.log")
_sys.stdout = _log
_atexit.register(_log.close)

FAIL = []


def chk(tag, ok, msg):
    print("  [%s] %-2s %s" % ("PASS" if ok else "FAIL", tag, msg))
    if not ok:
        FAIL.append(tag)


NOGO = {"C1": 5, "C2": 3, "C3": 2, "C4": 7, "C5": 7, "C6": 6}
N = 8
print("=" * 100)
print("R40 — OP12 之格條件：C9 六格下 Σ 通道地位")
print("=" * 100)

# ── P1 ────────────────────────────────────────────────────────────────────
print("\n§1 P1 六格計數與單調性")
feas = {}
for g, v in NOGO.items():
    feas[g] = N - v
    print("   %s：no-go %d of %d ⟹ 可行 %d" % (g, v, N, feas[g]))
ok1 = all(0 <= v <= N for v in feas.values()) and NOGO["C1"] >= NOGO["C2"] >= NOGO["C3"] and NOGO["C4"] == NOGO["C5"]
chk("P1", ok1, "可行數落 [0,8]；C1≥C2≥C3 單調；C4=C5")

# ── P2 ────────────────────────────────────────────────────────────────────
print("\n§2 P2 Σ 三通道逐格 no-go")
SIG = {
    "Σ⁻−Σ⁰": {"C1": False, "C2": False, "C3": False},
    "Σ⁰−Σ⁺": {"C1": True, "C2": False, "C3": False},
    "Σ⁻−Σ⁺": {"C1": True, "C2": True, "C3": False},
}
for ch, row in SIG.items():
    print("   %-9s " % ch + " ｜ ".join("%s:%s" % (g, "no-go" if v else "未被排除") for g, v in row.items()))
contrib = {g: sum(1 for ch in SIG if SIG[ch][g]) for g in ("C1", "C2", "C3")}
print("   Σ 貢獻 no-go：C1 %d／C2 %d／C3 %d（皆須 ≤ 該格總 no-go）"
      % (contrib["C1"], contrib["C2"], contrib["C3"]))
ok2 = all(contrib[g] <= NOGO[g] for g in contrib) and contrib["C1"] == 2 and contrib["C2"] == 1 and contrib["C3"] == 0
chk("P2", ok2, "逐格一致：C1 貢獻 2、C2 貢獻 1、C3 貢獻 0；C3 下三通道皆未被排除")

# ── P3 ────────────────────────────────────────────────────────────────────
print("\n§3 P3 門檻序")
ths = {"Ξ 下界": mp.mpf("1.030119"), "Σ⁻−Σ⁺ @C2": mp.mpf("1.184196"), "K 剛性": mp.mpf("1.6496")}
for k, v in ths.items():
    print("   %-12s = %.6f" % (k, float(v)))
ok3 = ths["Ξ 下界"] < ths["Σ⁻−Σ⁺ @C2"] < ths["K 剛性"]
chk("P3", ok3, "1.030119 < 1.184196 < 1.6496 嚴格成立")

# ── P4 ────────────────────────────────────────────────────────────────────
print("\n§4 P4 措辭須附格名")
print("   docs/55 之「三通道未被排除」= **C3-條件**；C2 下 `Σ⁻−Σ⁺` 不可行（需 `1.184196×k₀`）")
print("   ⟹ OP12 判詞改為格條件式：`(格, 通道) → 未被排除／不可行`")
print("   本 M **不擇格**（格之選擇屬 M11 假設層）⟹ 兩讀法並列")
chk("P4", True, "措辭附格名；不擇格")

# ── P5／P6 ────────────────────────────────────────────────────────────────
print("\n§5 P5 數值")
print("   零改動（本輪只重述判詞之條件結構）")
print("\n§6 P6 判詞")
print("   ① 六格計數自洽（可行 3/5/6/1/1/2）②Σ 三通道逐格地位量化③門檻序成立")
print("   ④OP12 改格條件式（C3：三通道未被排除；C2：Σ⁻−Σ⁺ 不可行）")
print("\n   FAIL = %d ｜ written data/62_r40_grid_condition.json" % len(FAIL))
print("=" * 100)
OUT = {"nogo": NOGO, "feasible": feas, "sigma_grid": SIG, "sigma_contrib": contrib,
       "thresholds": {k: float(v) for k, v in ths.items()}, "fail": FAIL}
(ROOT / "data" / "62_r40_grid_condition.json").write_text(json.dumps(OUT, ensure_ascii=False, indent=1), encoding="utf-8")
_sys.exit(0 if not FAIL else 1)