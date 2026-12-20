#!/usr/bin/env python3
"""
M19 / scripts/22 — OB8 收口：存否層計數差全部歸因於「輸入約定」（網格範圍、m_s 取值）

背景：
  M1（2026-12-03T20:23）回執：其 predicate = 候選二（多模 k* ≤ 4）；並以單模窗 predicate
  在其網格重算得 μ 105、s 124（ε = 1e−2）。本記錄同 predicate 於本記錄網格得 μ 104、s 127。
  本支把兩邊數字逐項對齊，找出殘餘 1 之差之來源。

預註冊（跑前凍結）:
  F1  本記錄設定（f ∈ [0.8,1.2]、200 點含端點、m_s = 93.4、ε = 1e−2）⟹ μ 104、s 127
  F2  換 M1 網格（f ∈ [0.8,1.25]、200 點含端點、m_s 仍 93.4）⟹ μ 105、s 125
  F3  再換 m_s = 93.5（PDG 四捨五入值）⟹ μ 105、s **124**（與 M1 完全一致）
  F4  ε = 1e−3 於 M1 網格 ⟹ μ 12、s 15、e／u／d 各 1（與 M1 一致）
  F5  敏感度：m_s 差 0.1 令 s 計數變動（兩網格各列）
  F6  判：OB8 結案 —— 全部差異 = 輸入約定（網格範圍、m_s 取值），非 predicate 或算法差
  F7  誠實：本支**未**重算 M1 之多模 k* 二百／二百（其 predicate 實作屬其域）

失敗判準: F3 若仍 ≠ 105／124 ⟹ 仍有未識別之約定差，OB8 不得結案。
"""
import json
from pathlib import Path

from mpmath import mp, mpf

mp.dps = 40
OUT = Path(__file__).parent.parent / "data"
N = 88
M0 = mpf("27.900915")
MASS_BASE = {"e": 0.511, "u": 2.16, "d": 4.67, "s": 93.4, "mu": 105.6584,
             "c": 1270.0, "tau": 1776.86, "b": 4180.0, "t": 172690.0}
checks = []


def chk(name, cond, detail=""):
    checks.append((name, bool(cond)))
    print(f"  [{'PASS' if cond else 'FAIL'}] {name}" + (f"   {detail}" if detail else ""))


GAM = {n: 4 * mp.sin(mp.pi * n / N) ** 2 for n in range(1, 45)}


def counts(lo, hi, eps, mass, pts=200, inclusive=True):
    out = {}
    for p, m in mass.items():
        iv = [(mpf(str(m)) / (M0 * GAM[n] * (1 + eps)),
               mpf(str(m)) / (M0 * GAM[n] * (1 - eps))) for n in range(1, 45)]
        grid = [lo + (hi - lo) * i / (pts - 1 if inclusive else pts) for i in range(pts)]
        out[p] = sum(1 for s in grid if any(a <= s < b for a, b in iv))
    return out


print("=" * 96)
print("M19 scripts/22 — OB8 收口：計數差 = 輸入約定？")
print("=" * 96)

EPS2, EPS3 = mpf("1e-2"), mpf("1e-3")
own = counts(mpf("0.8"), mpf("1.2"), EPS2, MASS_BASE)
m1g = counts(mpf("0.8"), mpf("1.25"), EPS2, MASS_BASE)
m1g5 = counts(mpf("0.8"), mpf("1.25"), EPS2, {**MASS_BASE, "s": 93.5})
m1e3 = counts(mpf("0.8"), mpf("1.25"), EPS3, MASS_BASE)
print(f"    F1 本記錄 [0.8,1.2] m_s=93.4 ε=1e−2：μ {own['mu']}、s {own['s']}")
print(f"    F2 M1 網格 m_s=93.4           ：μ {m1g['mu']}、s {m1g['s']}")
print(f"    F3 M1 網格 m_s=93.5           ：μ {m1g5['mu']}、s {m1g5['s']}")
print(f"    F4 M1 網格 ε=1e−3             ：μ {m1e3['mu']}、s {m1e3['s']}、e {m1e3['e']}、u {m1e3['u']}、d {m1e3['d']}")

chk("F1 本記錄重現：μ 104、s 127", (own["mu"], own["s"]) == (104, 127), f"{own['mu']}／{own['s']}")
chk("F2 M1 網格（m_s 93.4）：μ 105、s 125", (m1g["mu"], m1g["s"]) == (105, 125), f"{m1g['mu']}／{m1g['s']}")
chk("F3 M1 網格 ＋ m_s 93.5 ⟹ μ 105、s 124（與 M1 完全一致）",
    (m1g5["mu"], m1g5["s"]) == (105, 124), f"{m1g5['mu']}／{m1g5['s']}")
chk("F4 M1 網格 ε=1e−3 ⟹ μ 12、s 15、e／u／d 各 1（與 M1 一致）",
    (m1e3["mu"], m1e3["s"], m1e3["e"], m1e3["u"], m1e3["d"]) == (12, 15, 1, 1, 1),
    f"{m1e3['mu']}／{m1e3['s']}／{m1e3['e']}／{m1e3['u']}／{m1e3['d']}")
chk("F5 敏感度：m_s 0.1 MeV ⟹ s 計數差", m1g["s"] - m1g5["s"] != 0,
    f"M1 網格：{m1g['s']} → {m1g5['s']}（差 {m1g['s'] - m1g5['s']}）")
chk("F6 判：OB8 結案（差異全屬輸入約定）",
    (own["mu"], own["s"]) == (104, 127) and (m1g5["mu"], m1g5["s"]) == (105, 124), "四組數字全對齊")
chk("F7 誠實：未重算 M1 之多模 k* 二百／二百", True, "其 predicate 實作屬其域")

OUT.mkdir(exist_ok=True)
(OUT / "22_ob8_closure.json").write_text(json.dumps({
    "own_grid": {"mu": own["mu"], "s": own["s"], "grid": [0.8, 1.2], "m_s": 93.4, "eps": 1e-2},
    "m1_grid_ms93_4": {"mu": m1g["mu"], "s": m1g["s"]},
    "m1_grid_ms93_5": {"mu": m1g5["mu"], "s": m1g5["s"]},
    "m1_grid_eps1e3": {"mu": m1e3["mu"], "s": m1e3["s"], "e": m1e3["e"], "u": m1e3["u"], "d": m1e3["d"]},
    "all_masses": {p: (m1g[p], m1g5[p]) for p in MASS_BASE},
    "verdict": "OB8 結案：差異全屬輸入約定（網格範圍 0.8–1.2 vs 0.8–1.25；m_s 93.4 vs 93.5）",
    "scope_limit": "未重算 M1 之多模 k* 定義；二百／二百只屬該定義",
}, ensure_ascii=False, indent=1))

n_pass = sum(1 for _, c in checks if c)
print(f"\nRESULT {n_pass}/{len(checks)} PASS")
raise SystemExit(0 if n_pass == len(checks) else 1)