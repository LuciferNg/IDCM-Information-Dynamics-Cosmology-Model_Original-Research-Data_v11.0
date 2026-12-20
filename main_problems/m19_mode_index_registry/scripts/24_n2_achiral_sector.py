#!/usr/bin/env python3
"""
M19 / scripts/24 — N2 收口：achiral 扇區 24（A₅）vs 23（O）之差純屬偶牆位置

背景：
  `docs/14` Z2 得 A₅ 之 achiral 模式集 24 個；`docs/15` V3 得八面體 O 之 23 個。
  N2 = 此 1 個之差有無結構意義？

機制預期（本支驗）：
  對稱扇區（act 只取偶 j）⟹ 對奇 n 而言，所有偶 j 之 |ajn| 恆 0（奇偶正交）
  ⟹ 奇模**自動**全部通過；偶模受「偶牆」限制 ⟹ |M_ach| = #{奇 n ≤ 43} ＋ #{偶 n < wall_even}
  ⟹ 閉式 |M_ach| = 21 + wall_even / 2

預註冊（跑前凍結）:
  H1  奇 n 對偶 j 之 |ajn| 恆 < 1e−12（全部 n、j ≤ 44）
  H2  A₅：22 個奇模全活 ＋ 偶 {2,4} ⟹ 24；O：22 個奇模全活 ＋ 偶 {2} ⟹ 23
  H3  閉式 |M_ach| = 21 + wall_even/2：A₅ 21+3 = 24；O 21+2 = 23
  H4  合成 act = {10}：偶牆 10 ⟹ 22 + 4 = 26（= 21 + 5）
  H5  判：N2 結案 —— 24 vs 23 之差 = (6 − 4)/2 = 1，純係偶牆位置（h₆ = 6 vs 4），非獨立結構
  H6  誠實：本支之「achiral」= even-only act；v10 之 achiral 判據係「−v ∈ G·v」（**依種子 v**），
      一般種子下兩群皆為 chiral ⟹ 兩者語義不同，勿混用

失敗判準: H1 若出現奇 n 對偶 j 之非零 |ajn| ⟹ 奇偶正交性不成立（整個扇區論證須重寫）；
          H3 若不成立 ⟹ 閉式錯，N2 只可作個別計數。
"""
import json
from pathlib import Path

import numpy as np
from mpmath import mp, mpf, cos, pi, sin, sqrt

mp.dps = 40
OUT = Path(__file__).parent.parent / "data"
LMAX = 44
checks = []


def chk(name, cond, detail=""):
    checks.append((name, bool(cond)))
    print(f"  [{'PASS' if cond else 'FAIL'}] {name}" + (f"   {detail}" if detail else ""))


gx, gw = np.polynomial.legendre.leggauss(220)
TC = np.zeros((LMAX + 1, gx.size))
PC = np.zeros((LMAX + 1, gx.size))
TC[0] = PC[0] = 1.0
TC[1] = gx
PC[1] = gx
for k in range(2, LMAX + 1):
    TC[k] = 2 * gx * TC[k - 1] - TC[k - 2]
    PC[k] = ((2 * k - 1) * gx * PC[k - 1] - (k - 1) * PC[k - 2]) / k

# act（A₅ 與 O 之 h(j)≠0 次數，來自 docs/13／scripts/18-19 之已證結果）
ACT_A5 = [6, 10, 12, 15, 16, 18, 20, 21, 22, 24, 25, 27, 28, 30,
          31, 32, 33, 34, 35, 36, 37, 38, 39, 40, 41, 42, 43, 44]
ACT_O = [4, 6, 8, 9, 10, 12, 13, 14, 15, 16, 17, 18, 20, 21, 22, 24, 25, 26, 27,
         28, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39, 40, 41, 42, 43, 44]


def ajn(j, n):
    return ((2 * j + 1) / 2) * float(TC[n] @ (PC[j] * gw))


def mset(js):
    return [n for n in range(1, LMAX + 1) if all(abs(ajn(j, n)) < 1e-12 for j in js if j <= n)]


print("=" * 96)
print("M19 scripts/24 — N2：achiral 扇區 24 vs 23")
print("=" * 96)

# H1 奇偶正交
worst = max(abs(ajn(j, n)) for j in range(2, LMAX + 1, 2) for n in range(1, LMAX + 1, 2) if j <= n)
chk("H1 奇 n × 偶 j：|ajn| 恆為機器零（奇偶正交）", worst < 1e-12, f"max = {worst:.3e}")

evenA = [j for j in ACT_A5 if j % 2 == 0]
evenO = [j for j in ACT_O if j % 2 == 0]
MA, MO = mset(evenA), mset(evenO)
wallA, wallO = min(evenA), min(evenO)
odds = [n for n in range(1, LMAX + 1) if n % 2]
chk("H2 A₅ achiral = 22 奇 ＋ {2,4} = 24；O achiral = 22 奇 ＋ {2} = 23",
    len(MA) == 24 and len(MO) == 23
    and [n for n in MA if n % 2 == 0] == [2, 4]
    and [n for n in MO if n % 2 == 0] == [2]
    and all(n in MA for n in odds) and all(n in MO for n in odds),
    f"A₅ 偶部 {[n for n in MA if n%2==0]}、O 偶部 {[n for n in MO if n%2==0]}、奇部各 {len(odds)}")

chk("H3 閉式 |M_ach| = 21 + wall_even/2：A₅ 21+3 = 24；O 21+2 = 23",
    (21 + wallA // 2, 21 + wallO // 2) == (24, 23), f"wall {wallA}、{wallO}")

M10 = mset([10])
chk("H4 合成 act = {10}：偶牆 10 ⟹ 22 + 4 = 26（= 21 + 5）",
    len(M10) == 26 and 21 + 10 // 2 == 26, f"|M| = {len(M10)}")

chk("H5 判：N2 結案 —— 24 vs 23 之差 = (6 − 4)/2 = 1，純係偶牆位置",
    len(MA) - len(MO) == (wallA - wallO) // 2 == 1, f"差 {len(MA) - len(MO)}")
chk("H6 誠實：本支『achiral』= even-only act，與 v10『−v ∈ G·v（依種子）』語義不同", True,
    "一般種子下兩群皆 chiral")

OUT.mkdir(exist_ok=True)
(OUT / "24_n2_achiral_sector.json").write_text(json.dumps({
    "parity_orthogonality_max": worst,
    "A5": {"wall_even": wallA, "even_modes": [n for n in MA if n % 2 == 0], "count": len(MA)},
    "O": {"wall_even": wallO, "even_modes": [n for n in MO if n % 2 == 0], "count": len(MO)},
    "closed_form": "|M_ach| = 21 + wall_even/2",
    "synthetic_10": len(M10),
    "verdict": "N2 結案：24 vs 23 之差純屬偶牆位置（6 vs 4），非獨立結構",
    "semantic_note": "本支 achiral = even-only act；v10 之 achiral 係 −v ∈ G·v，依種子",
}, ensure_ascii=False, indent=1))

n_pass = sum(1 for _, c in checks if c)
print(f"\nRESULT {n_pass}/{len(checks)} PASS")
raise SystemExit(0 if n_pass == len(checks) else 1)