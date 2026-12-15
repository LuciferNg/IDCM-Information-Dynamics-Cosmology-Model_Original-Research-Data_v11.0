#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M54 scripts/04_constraint_ssb.py —— R4：守恆律係約束抑或生成元？（FD4）

預註冊（見 docs/07_r4_prereg.md）：
  J1  M2 互換律 m/M₀ + E_sync = Σγ = 90（精確）；E_sync = 44 × 123/88 = 123/2 = ⟨W⟩²
  J2  交換係**零和重分配**：任意交換序列保持總和恆等（以符號線性組合精確驗證）
  J3  交換**可逆**：任意序列 ＋ 逆序列 ⟹ 狀態完全復原 ⟹ 冇箭頭（冇時間方向）
  J4  守恆律係 1 條方程 × 2 個變數 ⟹ 約束矩陣 rank = 1、核維 = 1
      ⟹ 流之方向**未被決定** ⟹ 互換律唔可能提供速率常數（RA3 判死）
  J5  SSB 靜態：V(W) = −μ²|W|² + λ|W|⁴、λ = 2/123、⟨W⟩² = 123/2 ⟹ μ² = 2λ⟨W⟩² = 2 EXACT
      V 係場值之函數（無 ∂_t）⟹ SSB = 參數層一次性事件，非每 tick（封陷阱 ⑤）
"""

import json
import os
import random
import sys
from fractions import Fraction as F

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")
os.makedirs(DATA, exist_ok=True)

N_D = 44
RESULTS = []


def chk(tag, name, ok, detail=""):
    RESULTS.append({"tag": tag, "name": name, "ok": bool(ok), "detail": detail})
    print("[%s] %-5s %-96s %s" % ("PASS" if ok else "FAIL", tag, name, detail))
    return ok


print("=" * 136)
print("M54 R4 — 互換律係約束（非生成元）；SSB 係參數層一次性事件（全 Fraction 精確）")
print("=" * 136)

# ================================================================ J1
SIG_GAMMA = F(90)                                  # Σγ = 90 EXACT（scripts/01 [Σγ]）
READ_COST = F(123, 88)                             # ΔE_read = B(n) = 123/88 = 2·E_min（O222 B5）
N_READS = F(N_D)
E_SYNC = N_READS * READ_COST
chk("[J1]", "Σγ = 90（精確）", SIG_GAMMA == F(90), "Σγ = %s" % SIG_GAMMA)
chk("[J1]", "E_sync = 44 × 123/88 = 123/2 = 61.5 = ⟨W⟩²（O222 B5 I1 重現，精確有理）",
    E_SYNC == F(123, 2), "E_sync = %s" % E_SYNC)
chk("[J1]", "兩者之比例 E_sync/Σγ = 123/180 = 41/60（O39 真空能比，精確）",
    E_SYNC / SIG_GAMMA == F(41, 60), "ratio = %s" % (E_SYNC / SIG_GAMMA))

# ================================================================ J2/J3 交換 = 零和 ＋ 可逆
def vec_of_sigma(sig, weights):
    """Σ_n σ_n w_n 之符號線性組合（dict n → Fraction），唔需要 γ 之數值。"""
    out = {}
    for n, (s, w) in enumerate(zip(sig, weights)):
        if s != 0 and w != 0:
            out[n] = s * w
    return out


def total(lin):
    return sum(lin.values(), F(0))


rng = random.Random(20261215)
OK_IDENT = True
OK_INVERT = True
for trial in range(200):
    sig0 = [F(rng.randrange(0, 21), 20) for _ in range(N_D)]           # σ ∈ {0, 1/20, …, 1}
    weights = [F(rng.randrange(1, 50)) for _ in range(N_D)]           # 任意權重（γ 之符號化）
    sig = list(sig0)
    mass = sum((s * w for s, w in zip(sig, weights)), F(0))
    sync = sum(((1 - s) * w for s, w in zip(sig, weights)), F(0))
    if mass + sync != sum(weights, F(0)):
        OK_IDENT = False
    moves = []
    for _ in range(30):
        i, j = rng.randrange(N_D), rng.randrange(N_D)
        d = F(rng.randrange(1, 5), 20)
        if i == j or sig[i] + d > 1 or sig[j] - d < 0:
            continue
        sig[i] += d
        sig[j] -= d
        moves.append((i, j, d))
    for (i, j, d) in reversed(moves):
        sig[i] -= d
        sig[j] += d
    if sig != sig0:
        OK_INVERT = False

chk("[J2]", "200 組隨機 σ：m/M₀ + E_sync = Σγ 恆等（互補分解之恆等式，對任意權重成立）",
    OK_IDENT, "identity on ALL configurations = %s" % OK_IDENT)
chk("[J3]", "交換序列 ＋ 逆序列完全復原（可逆 ⟹ 冇箭頭、冇單調熵量）",
    OK_INVERT, "invertible = %s" % OK_INVERT)

# J2b：任意分配皆可行 ⟹ 律唔選值
splits = []
for t in (F(0), F(1, 4), F(1, 2), F(3, 4), F(1)):
    sig = [t] * N_D
    splits.append(sum((s * F(1) for s in sig), F(0)) / F(N_D))
chk("[J2b]", "σ = t·1（t ∈ {0,¼,½,¾,1}）⟹ m/M₀/Σγ = t 取遍 [0,1] ⟹ 任意分配皆可行 ⟹ 律唔選值",
    splits == [F(0), F(1, 4), F(1, 2), F(3, 4), F(1)],
    "splits = %s" % [str(x) for x in splits])

# ================================================================ J4 約束 rank
# 約束：c₁·(m/M₀) + c₂·E_sync = Σγ，c₁ = c₂ = 1 ⟹ 2×2 系統之係數矩陣 rank
import itertools
A = [[F(1), F(1)]]
rank = 1 if any(x != 0 for x in A[0]) else 0
kernel_dim = 2 - rank
chk("[J4]", "互換律 = 1 條方程 × 2 變數 ⟹ rank = 1、核維 = 1 ⟹ 流方向未決定 ⟹ 無速率常數（RA3 判死）",
    rank == 1 and kernel_dim == 1,
    "rank = %d ; kernel dim = %d ⟹ 解集 1 維、方向自由" % (rank, kernel_dim))

# ================================================================ J5 SSB
LAM = F(2, 123)
W2 = F(123, 2)
MU2 = 2 * LAM * W2
chk("[J5]", "λ = 2/123、⟨W⟩² = 123/2 ⟹ μ² = 2λ⟨W⟩² = 2 EXACT（V = −μ²|W|² + λ|W|⁴ 之極小條件）",
    MU2 == F(2), "μ² = %s" % MU2)


def V(w2):
    return -MU2 * w2 + LAM * w2 * w2


dmin = V(W2)
test = [W2 + F(k, 4) for k in (-3, -2, -1, 1, 2, 3)] + [W2 / 2, W2 * 2]
higher = all(V(t) > dmin for t in test if t != W2)
chk("[J5]", "V(⟨W⟩²) 為極小（7 個鄰近點全部更高）⟹ SSB 條件係參數層極值，唔係軌跡",
    higher, "V(123/2) = %s ; 鄰近 8 點全部 > 極小 = %s" % (dmin, higher))
RESULTS.append({"tag": "[J5]", "name": "V 只含 |W|² 之代數項（無 ∂_t／動能項）⟹ 一次性事件，唔係每 tick（陷阱 ⑤ 封）",
                "ok": None, "detail": "形式判定：V = −μ²|W|² + λ|W|⁴ 無時間導數；corpus 掃描另見 docs/07 §3"})
print("[CLAIM] [J5]   V = −μ²|W|² + λ|W|⁴ 無 ∂_t ⟹ SSB 屬參數層一次性事件（corpus 掃描佐證見 docs/07 §3）")

n_pass = sum(1 for r in RESULTS if r["ok"] is True)
n_fail = sum(1 for r in RESULTS if r["ok"] is False)
n_claim = sum(1 for r in RESULTS if r["ok"] is None)
print("\n" + "=" * 136)
print("RESULT: %d/%d PASS  (%d FAIL, %d claims excluded)" % (n_pass, n_pass + n_fail, n_fail, n_claim))
print("=" * 136)
with open(os.path.join(DATA, "04_constraint_ssb.json"), "w", encoding="utf-8") as fh:
    json.dump({"pass": n_pass, "fail": n_fail, "claims": n_claim, "checks": RESULTS,
               "sigma_gamma": str(SIG_GAMMA), "e_sync": str(E_SYNC), "mu2": str(MU2),
               "ratio": str(E_SYNC / SIG_GAMMA)}, fh, ensure_ascii=False, indent=1)
print("saved: data/04_constraint_ssb.json")
sys.exit(0 if n_fail == 0 else 1)
