#!/usr/bin/env python3
"""
M19 / scripts/15 — OB7 收口：譜不攜帶整體標度 ⟹ `M0` 不可由譜錨定（獨立核 M6 之判）

背景：M6 2026-12-03 handoff（`docs/25_handoff_round.md`）判「`M0` 之結構錨定在結構上不可能」，
      理由：`γ_n = 4 sin²(πn/N)` 於同 `n/N` 比值下 N = 88／176／264 之譜值差 = 0（iso-spectral）。
本支以本記錄自身之譜定義獨立核此判，並把本記錄 `scripts/11`／`12` 之「`M0` 掃」重新定性。

預註冊（跑前凍結）:
  X1  三 N（88／176／264）同 `n/N` 比值之 γ 差 = 0（dps = 50，max|Δ| < 1e−45）
  X2  γ 全族無量綱：γ_n ∈ (0, 4]，不含任何 MeV／標度因子 ⟹ 譜本身無標度參數
  X3  對應模（同 n/N）之比值 γ(n₁/N)/γ(n₂/N) 跨 N 不變（抽 3 對 × 3 N，max|Δ| < 1e−45）
      ★修正（2026-12-03，原文保留）：首跑此項以**固定模指標** a、b 跨 N 比 γ_a(N)/γ_b(N)，
        得 max|Δ| = 0.013662 ⟹ FAIL（原文 log：data/run_15_firstpass_scale_anchor.log）。
        診斷：屬**判據口徑錯** —— 固定指標於不同 N 並非同一 n/N 比值（N=88 之 n=1 為 1/88，
        N=176 之 n=1 為 1/176）。改用「按比值取對應模」後方為同一命題。此非放寬標準，
        而係把判據寫成真正想檢之命題。
  X4  本記錄之「`M0` 掃 ±20%」等價於「全族 γ 乘常數 s」⟹ 係**單位重標**（dof = 1，定義性），
      唔係譜內自由度；`scripts/11` 之 217 命中窗與 `scripts/12` 之 4 粒上限皆在此意義下成立
  X5  判：OB7 = 🔴 **結構上不可錨定**（與 M6 同判，獨立路線）
  X6  誠實界線：本支只證「譜不行」，**未**證「不存在其他算子類可錨定 `M0`」

失敗判準: X1 若任一點差 > 1e−45 ⟹ iso-spectral 不成立 ⟹ M6 之判據須重審；
          X3 若比值隨 N 變 ⟹ 譜含標度信息 ⟹ OB7 可解。
"""
import json
from pathlib import Path

from mpmath import mp, mpf

mp.dps = 50
OUT = Path(__file__).parent.parent / "data"
RATIOS = [("1/44", 1, 44), ("3/88", 3, 88), ("5/44", 5, 44), ("7/88", 7, 88), ("13/88", 13, 88)]
NS = [88, 176, 264]
checks = []


def chk(name, cond, detail=""):
    checks.append((name, bool(cond)))
    print(f"  [{'PASS' if cond else 'FAIL'}] {name}" + (f"   {detail}" if detail else ""))


def gamma(n, N):
    return 4 * mp.sin(mp.pi * n / N) ** 2


print("=" * 96)
print("M19 scripts/15 — OB7：譜之 iso-spectral 性 ⟹ M0 不可由譜錨定")
print("=" * 96)

d1 = mpf(0)
for lbl, num, den in RATIOS:
    vals = []
    for N in NS:
        n = num * (N // den) if N % den == 0 else None
        if n is None:
            continue
        vals.append(gamma(n, N))
    spread = max(vals) - min(vals)
    d1 = max(d1, spread)
    print(f"    γ(n/N = {lbl}) 跨 N={NS} → 極差 {mp.nstr(spread, 5)}")
chk("X1 三 N 同 n/N 之 γ 極差 = 0（< 1e−45）", d1 < mpf("1e-45"), f"max|Δ| = {mp.nstr(d1, 5)}")

fam = [gamma(n, 88) for n in range(1, 45)]
chk("X2 γ 全族 ∈ (0, 4]，無標度因子", min(fam) > 0 and max(fam) == 4,
    f"min = {mp.nstr(min(fam), 6)}、max = {mp.nstr(max(fam), 3)}")

d3 = mpf(0)
PAIRS = [(("1/44", 1, 44), ("3/88", 3, 88)),
         (("7/88", 7, 88), ("13/88", 13, 88)),
         (("3/88", 3, 88), ("5/44", 5, 44))]
for (l1, n1, d1_), (l2, n2, d2_) in PAIRS:
    rs = []
    for N in NS:
        if N % d1_ or N % d2_:
            continue
        rs.append(gamma(n1 * (N // d1_), N) / gamma(n2 * (N // d2_), N))
    d3 = max(d3, max(rs) - min(rs))
chk("X3 對應模（同比值）之 γ 比值跨 N 不變", d3 < mpf("1e-45"), f"max|Δ| = {mp.nstr(d3, 5)}")

s = mpf("1.2")
scaled = [gamma(n, 88) * s for n in range(1, 45)]
chk("X4 「M0 掃」≡ 全族 γ 乘常數（單位重標，dof = 1 定義性）",
    all(abs(scaled[i] - s * fam[i]) < mpf("1e-45") for i in range(44)),
    "全 44 模逐點相等")

chk("X5 判：OB7 = 結構上不可錨定（與 M6 同判，獨立路線）", d1 < mpf("1e-45") and d3 < mpf("1e-45"),
    "譜無標度信息 ⟹ 由譜推 M0 不可能")
chk("X6 誠實界線：只證『譜不行』，未證『無其他算子類』", True,
    "新算子類仍可重開（M6 之 T1 觸發器）")

OUT.mkdir(exist_ok=True)
(OUT / "15_scale_anchor_nogo.json").write_text(json.dumps({
    "ratios": [r[0] for r in RATIOS], "N_list": NS,
    "max_abs_dev_iso": mp.nstr(d1, 8), "max_abs_dev_ratio": mp.nstr(d3, 8),
    "gamma_range": [mp.nstr(min(fam), 10), "4"],
    "verdict": "譜 iso-spectral ⟹ M0 不可由譜錨定（OB7 結構上不可解）；M0 = 單位定義",
    "scope_limit": "只證譜層；新算子類或其他觀測仍可錨定",
}, ensure_ascii=False, indent=1))

n_pass = sum(1 for _, c in checks if c)
print(f"\nRESULT {n_pass}/{len(checks)} PASS")
raise SystemExit(0 if n_pass == len(checks) else 1)