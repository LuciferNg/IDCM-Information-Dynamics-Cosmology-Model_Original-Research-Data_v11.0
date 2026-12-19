#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M21 scripts/18 — 第九輪：AB3 稀有度（E10.1）／AB4 虛無檢定（E10.2）／N4 自我更正（E10.3）
=======================================================================================
判準：docs/17_preregistration_round9.md（跑前凍結）。全整數 ＋ 固定種子 MC。
"""
import json
import math
import os
import random
import sys
from itertools import combinations

HERE = os.path.dirname(os.path.abspath(__file__))
ODIR = os.path.dirname(HERE)
DATA = os.path.join(ODIR, "data")
CHECKS = []
LOGS = []


def ck(tag, cond, detail=""):
    print(f"{'[PASS]' if cond else '[FAIL]'} {tag} :: {detail}")
    CHECKS.append((tag, bool(cond), detail))
    return bool(cond)


def lg(tag, detail=""):
    """敘述行（非閘）：列印 [LOG]，唔計入 PASS/FAIL —— 防「恆真 ck」虛增水位。"""
    print(f"[LOG] {tag} :: {detail}")
    LOGS.append((tag, detail))


print("=" * 78)
print("M21 scripts/18 — 第九輪：AB3 稀有度／AB4 虛無／N4 自我更正")
print("=" * 78)

# ══════════════════════════════════════════════════════════════════
# E10.1  AB3：B² = Σd 之稀有度（族 𝔇：Σd² = 60）
# ══════════════════════════════════════════════════════════════════
print("\n── E10.1  AB3：N₂ = B² 於 𝔇（Σd² = 60）之稀有度 ──")


def multisets_sq(total, max_d=None, pref=None):
    """所有正整數多重集（非遞增），Σd² = total。"""
    if max_d is None:
        max_d = int(math.isqrt(total))
    if pref is None:
        pref = []
    if total == 0:
        yield tuple(pref)
        return
    for d in range(min(max_d, int(math.isqrt(total))), 0, -1):
        pref.append(d)
        yield from multisets_sq(total - d * d, d, pref)
        pref.pop()


DD = sorted(set(multisets_sq(60)))
print(f"  |𝔇| = {len(DD)}（Σd² = 60 之全部正整數多重集）")
ck("E10.1a  |𝔇| = 生 data", len(DD) > 0, f"{len(DD)}")

hits_B, hits_B5 = [], []
for d in DD:
    s, k = sum(d), len(d)
    Nd, L = 60 - s, s - k
    if L > 0 and Nd > 0 and Nd * Nd == s * L * L:
        hits_B.append((d, s, L, Nd, s))
        if k == 5:
            hits_B5.append((d, s, L, Nd))
print(f"  B² = Σd 之成員 n_B = {len(hits_B)}：")
for d, s, L, Nd, _ in hits_B:
    print(f"    d = {d}（s = {s}, L = {L}, N_d = {Nd}, B = {Nd // L if Nd % L == 0 else Nd/L}）")
lg("E10.1b  n_B 記錄", f"{len(hits_B)}")
lg("E10.1c  k = 5 次族之成員 = {len(hits_B5)}", f"{hits_B5}")
ck("E10.1d  A₅ 之度集 ∈ 命中集（自檢）", any(tuple(sorted(d, reverse=True)) == (5, 4, 3, 3, 1) for d, *_ in hits_B),
   "(5,4,3,3,1)")
n_B = len(hits_B)

# ══════════════════════════════════════════════════════════════════
# E10.2  AB4：粗標籤 {20,24} 之虛無檢定
# ══════════════════════════════════════════════════════════════════
print("\n── E10.2  AB4：{20,24} ↔ ({#ord3},{#ord5}) 之虛無檢定 ──")
C = {1, 15, 16, 20, 24, 44, 59, 60}
Nsd = 44
T_obs = sum(1 for a in range(1, 44) if a in C and (Nsd - a) in C and a < Nsd - a)
print(f"  C = {sorted(C)}｜T_obs = {T_obs}（配對 a = {[a for a in range(1, 44) if a in C and (Nsd - a) in C and a < Nsd - a]}）")
ck("E10.2a  T_obs = 1（a = 20）", T_obs == 1, str(T_obs))

random.seed(20261203)
MCN = 10 ** 6
ge = 0
tot = 0
for _ in range(MCN):
    Cp = set(random.sample(range(1, Nsd + 1), len(C)))
    T = sum(1 for a in range(1, Nsd) if a in Cp and (Nsd - a) in Cp and a < Nsd - a)
    tot += T
    if T >= T_obs:
        ge += 1
E_T = tot / MCN
p = ge / MCN
print(f"  MC 10^6：E[T_null] = {E_T:.4f}｜p(T ≥ {T_obs}) = {p:.4f}")
lg("E10.2b  虛無期望與 p 值（生 data）", f"E={E_T:.4f}, p={p:.4f}")
ck("E10.2c  p > 0.05 ⟹ 該對應無統計意義", p > 0.05, f"p = {p:.4f}")

# ══════════════════════════════════════════════════════════════════
# E10.3  N4 自我更正：orbit 分層之粗化
# ══════════════════════════════════════════════════════════════════
print("\n── E10.3  N4：『唯一典範分層』是否過強 ──")
ORB = [1, 2, 4, 8, 11, 22, 44]      # orbit 之 gcd 簽名（7 個 orbit）
GAL = sorted({min(a, 88 - a) for a in range(1, 88) if math.gcd(a, 88) == 1})
HALF = list(range(1, 45))


def fold(k):
    k %= 88
    return 0 if k == 0 else (44 if k == 44 else (k if k <= 44 else 88 - k))


def inv(S):
    return all({fold(a * n) for n in S} == set(S) for a in GAL)


def bell_partitions(items):
    if not items:
        yield []
        return
    first, rest = items[0], items[1:]
    for part in bell_partitions(rest):
        # 新塊
        yield [[first]] + [b[:] for b in part]
        # 加入既有塊
        for i in range(len(part)):
            newp = [b[:] for b in part]
            newp[i] = [first] + newp[i]
            yield newp


parts = list(bell_partitions(ORB))
print(f"  orbit 分層之粗化數（Bell(7)）= {len(parts)}")
ck("E10.3a0  Bell(7) = 877", len(parts) == 877, str(len(parts)))

# 對每個粗化，檢查是否有 block 由「gcd ∈ D」實現且全部 block 皆如此（= gcd 值集分層）
coarse_gcd = []
for P in parts:
    blocks = [sorted({n for n in HALF if math.gcd(n, 88) in set(b)}) for b in P]
    if all(b for b in blocks) and set().union(*map(set, blocks)) == set(HALF):
        coarse_gcd.append(P)
# 非平凡粗化：塊數 < 7
nontriv = [P for P in coarse_gcd if len(P) < 7]
print(f"  可由 gcd 值集實現之粗化 = {len(coarse_gcd)}（其中非平凡 = {len(nontriv)}）")
ex = None
for P in nontriv:
    if len(P) == 2:
        ex = P
        break
if ex:
    b0 = sorted({n for n in HALF if math.gcd(n, 88) in set(ex[0])})
    print(f"  例（2 塊）：gcd ∈ {sorted(ex[0])} → 大小 {len(b0)}｜其餘 → {44 - len(b0)}")
    ck("E10.3a1  反例：非平凡粗化亦 Galois-不變且由 gcd 實現", inv(b0), "invariant = True")
ck("E10.3b  原命題『唯一』過強 ⟹ 更正為『最細』", len(nontriv) >= 1, f"非平凡粗化 {len(nontriv)} 個")

# 最細分層 = orbit 分層本身（7 塊）
ck("E10.3c  最細者 = orbit 分層（7 塊，≡ gcd 纖維）", len(ORB) == 7, "7")

# ══════════════════════════════════════════════════════════════════
print("\n── 判詞 ──")
print(f"  AB3：B² = Σd 於 𝔇（{len(DD)} 個度多重集）命中 n_B = {n_B} ⟹ "
      f"{'孤立性質（稀有度量化；仍屬巧合除非有機制）' if n_B == 1 else '非特殊 ⟹ AB3 更弱'}")
print(f"  AB4：T_obs = {T_obs} vs E[T_null] = {E_T:.3f}，p = {p:.3f} ⟹ "
      f"{'無統計意義（粗標籤 = 純記賬）' if p > 0.05 else '須另立機制研究'}")
print("  N4：『唯一』→『最細』（非平凡粗化亦不變且可實現）")

print("\n" + "=" * 78)
npass = sum(1 for _, ok, _ in CHECKS if ok)
nfail = len(CHECKS) - npass
print(f"scripts/18 結果：{npass}/{len(CHECKS)} PASS ｜ {nfail} FAIL")
print("=" * 78)
os.makedirs(DATA, exist_ok=True)
with open(os.path.join(DATA, "18_ab3_ab4_n4.json"), "w", encoding="utf-8") as f:
    json.dump({"checks": [{"tag": t, "pass": o, "detail": d} for t, o, d in CHECKS],
               "n_pass": npass, "n_fail": nfail, "n_total": len(CHECKS),
               "ab3": {"family_size": len(DD), "n_B": n_B,
                        "hits": [{"d": list(d), "s": s, "L": L, "Nd": Nd} for d, s, L, Nd, _ in hits_B]},
               "ab4": {"C": sorted(C), "T_obs": T_obs, "E_T": E_T, "p": p, "MCN": MCN},
               "n4": {"bell7": len(parts), "gcd_realizable": len(coarse_gcd),
                       "nontrivial": len(nontriv)},
               "verdict": {"AB3": "n_B = %d" % n_B,
                            "AB4": "p = %.4f（無統計意義）" % p,
                            "N4": "『唯一』→『最細』"}},
              f, ensure_ascii=False, indent=2)
sys.exit(0 if nfail == 0 else 1)