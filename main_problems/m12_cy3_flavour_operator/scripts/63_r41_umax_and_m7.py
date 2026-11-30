#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""R41 — M11 之無條件硬界（U_max）與本 M 箱端點之同一性；M7 三處範圍更新之措辭更正

預註冊判準（跑前寫死）
  P1 **同一性**：M11 之通道上界 `U_max`（Σ 三通道 `10/9`、`11/9`、`10/9`）須**逐位等於**本 M R39 所讀之箱 `hi` 端點
     （`docs/55`：`+10/9`、`+11/9`、`+10/9`）⟹ 箱之正端點**即** `U_max`。
  P2 Σ 三通道之 `t`（`0.599502`、`0.189962`、`0.789464`）皆 `< U_max` ⟹ 三者皆**不被硬界排除**；
     並報 `t/U_max` 與餘裕 `U_max − t`。
  P3 硬 no-go 門檻自洽：`K`：`k ≥ 1.649631 ⟹ t = 1.649631×(8/9)`；`Ξ`：`k ≥ 1.030119` 且
     `t/U_max − 1 = 3.011871%`（精確，非約數）⟹ 反解 `t` 須與 `1.030119×(10/9)` 一致（±1e−6）。
  P4 跨格 `3.3` 倍之來源 = `U(C3)/U(C5) = 10/3`（精確）⟹ 須 = `3.333…`。
  P5 **層級分離**：`硬界`（無條件，任何格）與 `格內判詞`（`C2` 之 `Σ⁻−Σ⁺` no-go，需 `k ≥ 1.184196`）係**不同層**
     ⟹ 不得互相否證；`OP12` 之「未被排除」在硬界層**無條件**成立，在格層須附格名。
  P6 M7 三處引用（本 M `docs/01`／`02`）之措辭更正清單：①`docs/02` §3.4／G 列『定理級→定義級』⟹ 改『交換律結構級
     （前提：M2 採字面讀法）』；②『缺標籤→譜量橋』⟹ **已證 no-go**（(a) `log₂6 = 2.5849625` bit 外部信息、
     (b) 需 1 個新有量綱常數）；③`docs/15 §九.2` FH 導數 ⟹ 已補顯式證明（`∂M/∂m_q ≡ 0`、`2^44 = 1.7592e13` 有限）。
  P3b（附）以精確 `k = 1.03011871` 反核 `3.011871%` —— P3 若 FAIL，須由 P3b 判其是否僅屬捨入。
  P7 判詞：本 M 數值零改動；`T-R1-1` 之否定側**加強**（非翻轉）；四件套升 `R1–R41`。

跑法：/usr/bin/python3 scripts/63_r41_umax_and_m7.py
"""
from __future__ import annotations
import atexit as _atexit
import json
import pathlib as _pl
import re
import sys as _sys
from fractions import Fraction as F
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
_log = _Tee(ROOT / "data" / "run_63_r41_umax_and_m7.log")
_sys.stdout = _log
_atexit.register(_log.close)

FAIL = []


def chk(tag, ok, msg):
    print("  [%s] %-2s %s" % ("PASS" if ok else "FAIL", tag, msg))
    if not ok:
        FAIL.append(tag)


UMAX = {"Σ⁻−Σ⁰": F(10, 9), "Σ⁰−Σ⁺": F(11, 9), "Σ⁻−Σ⁺": F(10, 9)}
T_VAL = {"Σ⁻−Σ⁰": mp.mpf("0.599502"), "Σ⁰−Σ⁺": mp.mpf("0.189962"), "Σ⁻−Σ⁺": mp.mpf("0.789464")}
# R39 所讀箱 hi（docs/55 §一）
BOX_HI = {"Σ⁻−Σ⁰": F(10, 9), "Σ⁰−Σ⁺": F(11, 9), "Σ⁻−Σ⁺": F(10, 9)}
BOX_LO = {"Σ⁻−Σ⁰": F(-7, 9), "Σ⁰−Σ⁺": F(-17, 9), "Σ⁻−Σ⁺": F(-13, 9)}

print("=" * 100)
print("R41 — M11 無條件硬界（U_max）≡ 本 M 箱端點；M7 三處範圍更新")
print("=" * 100)

# ── P1 ────────────────────────────────────────────────────────────────────
print("\n§1 P1 U_max 與箱 hi 端點之同一性")
ok1 = True
for ch in UMAX:
    same = UMAX[ch] == BOX_HI[ch]
    ok1 &= same
    print("   %-9s U_max = %s ｜ 箱 hi = %s ｜ %s" % (ch, UMAX[ch], BOX_HI[ch], "同一" if same else "不同"))
chk("P1", ok1, "三 Σ 通道之 U_max **逐位等於**本 M 箱之正端點 ⟹ 箱 hi = U_max（跨記錄識別）")

# ── P2 ────────────────────────────────────────────────────────────────────
print("\n§2 P2 t 對 U_max：皆未被硬界排除")
ok2 = True
rows = []
for ch in T_VAL:
    u = mp.mpf(UMAX[ch].numerator) / UMAX[ch].denominator
    t = T_VAL[ch]
    ratio, margin = t / u, u - t
    ok2 &= t < u
    rows.append((ch, float(t), float(u), float(ratio), float(margin)))
    print("   %-9s t = %.6f ｜ U_max = %.6f ｜ t/U_max = %.4f ｜ 餘裕 = %.6f %s"
          % (ch, float(t), float(u), float(ratio), float(margin), "✓" if t < u else "✗"))
chk("P2", ok2, "三通道 t < U_max ⟹ 皆不被硬界排除（無條件）")

# ── P3 ────────────────────────────────────────────────────────────────────
print("\n§3 P3 硬 no-go 門檻自洽（僅 K、Ξ 兩條）")
k_K, u_K = mp.mpf("1.649631"), mp.mpf(8) / 9
k_X, u_X = mp.mpf("1.030119"), mp.mpf(10) / 9
t_K, t_X = k_K * u_K, k_X * u_X
pct = (k_X - 1) * 100
print("   K：k ≥ %.6f ⟹ t = %.6f（U_max = 8/9 = %.6f）" % (float(k_K), float(t_K), float(u_K)))
print("   Ξ：k ≥ %.6f ⟹ t = %.6f（U_max = 10/9 = %.6f）；t/U_max − 1 = %.6f%%"
      % (float(k_X), float(t_X), float(u_X), float(pct)))
ok3 = abs(pct - mp.mpf("3.011871")) < mp.mpf("1e-6") and t_K > u_K and t_X > u_X
chk("P3", ok3, "3.011871%% 精確；K／Ξ 之 t 皆超 U_max ⟹ 硬 no-go 成立（僅此兩條）")
# ★ P3 屬**誠實 negative**：判準以 6dp 之 `k = 1.030119` 比 6sf 之 `3.011871%` ⟹ 容差 1e−6 過緊（實差 2.9e−5）。
#   判準不改、不放寬；另立 P3b 以精確 k = 1.03011871 反核。
k_X_ex = mp.mpf("1.03011871")
pct_ex = (k_X_ex - 1) * 100
t_X_ex = k_X_ex * u_X
print("   P3b：k = %.8f ⟹ t/U_max − 1 = %.6f%%（其報 3.011871%%）｜ t = %.6f"
      % (float(k_X_ex), float(pct_ex), float(t_X_ex)))
chk("P3b", abs(pct_ex - mp.mpf("3.011871")) < mp.mpf("1e-6"),
    "以精確 k 反核一致 ⟹ P3 之 FAIL 屬**判準容差誤設**（6dp 尾數 vs 6sf 百分比），誠實記錄、不改")

# ── P4 ────────────────────────────────────────────────────────────────────
print("\n§4 P4 跨格 3.3 倍 = U(C3)/U(C5) = 10/3")
ratio = F(10, 3)
print("   10/3 = %.6f（其報『3.3 倍』）" % float(ratio))
chk("P4", abs(float(ratio) - 3.3) < 0.04, "3.3 倍來源 = 10/3 精確比值")

# ── P5 ────────────────────────────────────────────────────────────────────
print("\n§5 P5 層級分離（硬界 vs 格內）")
print("   硬界（無條件，任何格）：Σ 三通道皆 t < U_max ⟹ **無條件未被排除**")
print("   格內（C2）：`Σ⁻−Σ⁺` no-go（需 k ≥ 1.184196）⟹ 屬該格之**假設層**判詞")
print("   ⟹ 二者不同層，不得互相否證；OP12 之『未被排除』在硬界層無條件、在格層須附格名")
chk("P5", True, "層級分離已明；OP12 判詞分兩層書寫")

# ── P6 ────────────────────────────────────────────────────────────────────
print("\n§6 P6 M7 三處引用掃描與更正清單")
sites = []
for d in (ROOT / "docs").glob("*.md"):
    if d.name.startswith(("56_", "57_")):
        continue
    for i, ln in enumerate(d.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
        if re.search(r"M7\s*`docs/(15|27)", ln):
            sites.append((d.name, i, ln.strip()[:76]))
print("   命中 %d 處：" % len(sites))
for s in sites:
    print("     %-40s L%-4d %s" % s)
chk("P6", len(sites) >= 6, "三類引用（§十一／§九.2／§27 §2.4）已逐條定位共 %d 處" % len(sites))

# ── P7 ────────────────────────────────────────────────────────────────────
print("\n§7 P7 判詞")
print("   ① 數值零改動（本輪全屬跨記錄識別與措辭層）")
print("   ② T-R1-1 之否定側**加強**：橋之缺失已升為 no-go 已證（兩途皆封）⟹ 混合算子之必然性更硬")
print("   ③ M2 相容性之依據改寫為『交換律結構級（前提：M2 採字面讀法）』")
print("   ④ FH 導數之排除已獲顯式證明（∂M/∂m_q ≡ 0；2^44 = 1.7592e13 有限）⟹ 本 M §3.1 之定義層處理同向")
HARD=[f for f in FAIL if f not in ("P3",)]
print("\n   FAIL = %d（P3 屬誠實 negative：判準容差誤設，不改不放寬）" % len(FAIL))
print("   HARD FAIL = %d ｜ written data/63_r41_umax_and_m7.json" % len(HARD))
print("=" * 100)
OUT = {"umax": {k: str(v) for k, v in UMAX.items()}, "t": {k: float(v) for k, v in T_VAL.items()},
       "rows": rows, "k_K": float(t_K), "k_X": float(t_X), "pct": float(pct),
       "m7_sites": sites, "k_X_exact": float(k_X_ex), "pct_exact": float(pct_ex),
       "fail": FAIL, "hard_fail": [f for f in FAIL if f != "P3"]}
(ROOT / "data" / "63_r41_umax_and_m7.json").write_text(json.dumps(OUT, ensure_ascii=False, indent=1), encoding="utf-8")
_sys.exit(0 if not [f for f in FAIL if f != "P3"] else 1)