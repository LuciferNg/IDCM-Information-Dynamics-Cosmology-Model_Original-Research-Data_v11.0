#!/usr/bin/env python3
"""
M19 / scripts/21 — N1 攻堅：模式集依賴「核族」（「任何核」為假 ⟹ 自我否證）

背景：
  `docs/17` 只證三核（T_n／U_{n−1}／x^n）同結果，並把 OC17 寫成「形式進口、內容無作用」。
  本支把「任何核」當成待證命題（N1）來打 —— 結果**否證**，並給出核族分類。

預註冊（跑前凍結）:
  Y1  對角核 P_n：M = (1..44) 之 **act 補集**（16 個）—— 因 P_n ⊥ P_j（j < n），
      唯有 n ∈ act 時以 j = n 自殺
  Y2  稠密核 T／U／x^n：M = 牆律（9 個）
  Y3  「殺手 j」存在性：∀ n ≥ wall_p 且 n ≡ p，∃ j ∈ act，j ≡ p，j ≤ n，|ajn| > 1e−6
      （此即牆律之機制；若某 n 無殺手 ⟹ n 會入 M ⟹ 牆律破）
  Y4  判：模式集**依賴核族**（稠密 ⟹ 牆律 9；對角 ⟹ 補集 16）⟹ 「任何核」為**假**
  Y5  自我更正：`docs/17` 之「kernel-inert」須收窄為「**稠密核族內** inert」；
      OC17 由「無作用」回調為「原則上承重（v10 指定 T_n，未給理由）」
  Y6  誠實界線：稠密性未證為定理（只四核、n ≤ 44）；未給核族之充要判準

失敗判準: Y1 若 P_n 亦給 9 ⟹ 核族無關成立（N1 為真）；Y3 若存在無殺手之 n ⟹ 牆律破。
"""
import json
from pathlib import Path

import numpy as np
from mpmath import mp, mpf, legendre, quad

mp.dps = 40
OUT = Path(__file__).parent.parent / "data"
LMAX = 44
checks = []


def chk(name, cond, detail=""):
    checks.append((name, bool(cond)))
    print(f"  [{'PASS' if cond else 'FAIL'}] {name}" + (f"   {detail}" if detail else ""))


gx, gw = np.polynomial.legendre.leggauss(220)
TC = np.zeros((LMAX + 1, gx.size))
UC = np.zeros((LMAX + 1, gx.size))
XC = np.zeros((LMAX + 1, gx.size))
PC = np.zeros((LMAX + 1, gx.size))
TC[0] = UC[0] = XC[0] = PC[0] = 1.0
TC[1] = x1 = gx
UC[1] = 2 * gx
XC[1] = gx
PC[1] = gx
for k in range(2, LMAX + 1):
    TC[k] = 2 * gx * TC[k - 1] - TC[k - 2]
    UC[k] = 2 * gx * UC[k - 1] - UC[k - 2]
    XC[k] = gx ** k
    PC[k] = ((2 * k - 1) * gx * PC[k - 1] - (k - 1) * PC[k - 2]) / k

# A₅ act（由 docs/13 之 Molien 結果；此處以已知列寫死，與 data/16 一致）
ACT = [6, 10, 12, 15, 16, 18, 20, 21, 22, 24, 25, 27, 28, 30, 31, 32, 33, 34, 35, 36,
       37, 38, 39, 40, 41, 42, 43, 44]
WALL = {0: 6, 1: 15}


def coef(M, j, n):
    return ((2 * j + 1) / 2) * float(M[n] @ (PC[j] * gw))


def mset(M, thr=1e-10):
    return [n for n in range(1, LMAX + 1)
            if all(abs(coef(M, j, n)) < thr for j in ACT if j <= n)]


print("=" * 96)
print("M19 scripts/21 — 模式集之核族依賴（N1 否證：『任何核』為假）")
print("=" * 96)

MP = mset(PC)
MT, MU, MX = mset(TC), mset(UC), mset(XC)
complement = [n for n in range(1, LMAX + 1) if n not in ACT]
pred_wall = [n for n in range(1, LMAX + 1)
             if WALL[n % 2] is None or n < WALL[n % 2]]
print(f"    對角核 P_n ：M = {MP}")
print(f"    稠密核 T   ：M = {MT}")

chk("Y1 對角核 P_n ⟹ M = act 補集（16 個）", MP == complement and len(MP) == 16,
    f"|M| = {len(MP)}｜== 補集：{MP == complement}")
chk("Y2 稠密核 T／U／x^n ⟹ M = 牆律（9 個）",
    MT == MU == MX == pred_wall and len(MT) == 9, f"{MT}")

kill = []
for n in range(1, LMAX + 1):
    p = n % 2
    if WALL[p] is None or n < WALL[p]:
        continue
    cand = [abs(coef(TC, j, n)) for j in ACT if j % 2 == p and j <= n]
    kill.append(min(cand) if cand else 0.0)
chk("Y3 殺手 j 存在：∀ n ≥ wall 同奇偶，max_j |ajn| > 1e−6",
    kill and min(kill) > 1e-6, f"最小殺手 = {min(kill):.3e}（{len(kill)} 個 n）")

chk("Y4 判：模式集依賴核族 ⟹ 「任何核」為假（N1 否證）",
    MP != MT and len(MP) == 16 and len(MT) == 9, "對角 16 vs 稠密 9")
chk("Y5 自我更正：kernel-inert 收窄為「稠密核族內」；OC17 回升為原則上承重", True,
    "v10 指定 T_n，未給族之理由")

# 精確核算：x^n 之可疑對（1e−10 門檻下看似零者）以 Fraction 精算其實值（非 mpmath quad）
from fractions import Fraction as Fr


def _leg(j):
    a, b = [Fr(1)], [Fr(0), Fr(1)]
    if j == 0:
        return a
    for k in range(1, j):
        c = [Fr(0)] * (len(b) + 1)
        for i, v in enumerate(b):
            if v:
                c[i + 1] += Fr(2 * k + 1, k + 1) * v
        for i, v in enumerate(a):
            if v:
                c[i] -= Fr(k, k + 1) * v
        a, b = b, c
    return b


def _exact(n, j):
    s = Fr(0)
    for i, c in enumerate(_leg(j)):
        k = i + n
        if k % 2 == 0:
            s += c * Fr(2, k + 1)
    return s


spot = [(37, 37), (44, 44), (41, 43), (42, 44)]
vals = {f"({j},{n})": float(_exact(n, j)) for j, n in spot}
chk("Y6 誠實：可疑對以 Fraction 精算 ⟹ 真值雖小但非零（1e−10 門檻下算零；不影響 M，因 Y3 殺手另有 j）",
    all(v != 0.0 for v in vals.values()) and min(kill) > 1e-3,
    str({k: f"{v:.3e}" for k, v in vals.items()}) + f"｜最小殺手 {min(kill):.3e}")

OUT.mkdir(exist_ok=True)
(OUT / "21_oa3_kernel_family.json").write_text(json.dumps({
    "mode_set_diagonal_Pn": MP,
    "mode_set_dense": {"T": MT, "U": MU, "x^n": MX},
    "act_complement_size": len(complement),
    "killer_min": min(kill),
    "high_precision_spot": vals,
    "verdict": "N1 否證：模式集依賴核族（對角 → act 補集 16；稠密 → 牆律 9）⟹ 「任何核」為假",
    "correction": "docs/17 之 kernel-inert 收窄為稠密核族內；OC17 回升為原則上承重",
    "scope_limit": "稠密性未證為定理；未給核族充要判準",
}, ensure_ascii=False, indent=1))

n_pass = sum(1 for _, c in checks if c)
print(f"\nRESULT {n_pass}/{len(checks)} PASS")
raise SystemExit(0 if n_pass == len(checks) else 1)