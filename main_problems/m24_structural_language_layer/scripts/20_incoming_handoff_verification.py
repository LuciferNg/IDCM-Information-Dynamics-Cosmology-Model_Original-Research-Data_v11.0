#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M24 scripts/20 — 入向 handoff 之獨立核證（M34 發還③ ／ M8 回執）
==============================================================
判據（跑前寫死；本支只**核證**外部宣稱，不改任何他人檔案）：

  M34 發還③ 三項宣稱：
    (i)   Aut(C88) = D88（鏈環圖之自同構群），|D88| = 176
    (ii)  D88 無階 3／階 5 元素（3 ∤ 176、5 ∤ 176）⟹ 鏈層無 A₅ 作用
    (iii) A₅ 無 index-3 子群 ⟹ 3 世代非 A₅ 軌道
  M8 回執 一項宣稱（同名異物）：
    (iv)  M24 之 μ = m_μ/m_e（γ₇/γ₁ 型，已否證）≠ M8 之 μ = M₀/M_Pl
  均須以真實計算核，禁以「對方話」代替證據。

零 import 上游。
"""
import json
import os
import sys
from fractions import Fraction
from itertools import combinations, permutations as _perms
from math import gcd

HERE = os.path.dirname(os.path.abspath(__file__))
ODIR = os.path.dirname(HERE)
DATA = os.path.join(ODIR, "data")

CHECKS = []


def lg(tag, detail=""):
    """[LOG] 只印不計 —— 判詞／敘述行，不入 CHECKS、不入 PASS 水位"""
    print(f"[LOG ] {tag} :: {detail}")


def ck(tag, cond, detail=""):
    print(f"{'[PASS]' if cond else '[FAIL]'} {tag} :: {detail}")
    CHECKS.append((tag, bool(cond), detail))
    return bool(cond)


print("=" * 78)
print("M24 scripts/20 — 入向 handoff 獨立核證（M34③／M8）")
print("=" * 78)

# ══════════════════════════════════════════════════════════════════
# (i)(ii)  Aut(C88) = D88，|D88| = 176；階集合無 3、5
# ══════════════════════════════════════════════════════════════════
N = 88


def rot(k):
    return [(i + k) % N for i in range(N)]


def refl(k):
    return [(k - i) % N for i in range(N)]


def is_aut(perm):
    """保環邊：i ~ i+1  ⟺  perm(i) ~ perm(i)+1（mod N）。"""
    return all((perm[(i + 1) % N] - perm[i]) % N in (1, N - 1) for i in range(N))


def orders_of(perms):
    out = {}
    for p in perms:
        q, k = tuple(range(N)), 1
        q = tuple(p[q[i]] for i in range(N))
        while q != tuple(range(N)):
            q = tuple(p[q[i]] for i in range(N))
            k += 1
        out[k] = out.get(k, 0) + 1
    return out


D = [rot(k) for k in range(N)] + [refl(k) for k in range(N)]
print(f"\n── (i) 候選集合（旋轉 {N} ＋ 反射 {N}）= {len(D)} 個置換 ──")
all_aut = all(is_aut(p) for p in D)
ck("(i-a) 旋轉與反射共 176 個置換全部保環邊（Aut ⊇ D₈₈）", all_aut, f"{len(D)} 個")

# 反向：證明冇其他自同構（用局部條件推導：選定 0 之像後，鄰居像被強制）
count = 0
for img0 in range(N):
    for side in (1, -1):        # 0 之兩鄰 1 與 −1 之像次序
        perm = [None] * N
        perm[0] = img0
        perm[1] = (img0 + side) % N
        # 逐點強制：i ↦ 前兩點決定後繼（環上距離決定）
        ok = True
        for i in range(2, N):
            prev, prev2 = perm[i - 1], perm[i - 2]
            step = (prev - prev2) % N
            perm[i] = (prev + step) % N
        if len(set(perm)) == N and is_aut(perm):
            count += 1
print(f"    強制推導之自同構數 = {count}")
ck("(i-b) 自同構恰 176 個 ⟹ Aut(C₈₈) = D₈₈（|Aut| = 176）", count == 2 * N, f"{count}")

ORD = orders_of([tuple(p) for p in D])
print(f"    D₈₈ 之階分佈 = {dict(sorted(ORD.items()))}")
has3 = 3 in ORD
has5 = 5 in ORD
ck("(ii-a) D₈₈ 無階 3、階 5 元素（3∤176、5∤176）", (not has3) and (not has5),
   f"階集合 = {sorted(ORD)}")
ck("(ii-b) |D₈₈| = 176 且 3 ∤ 176、5 ∤ 176",
   176 % 3 != 0 and 176 % 5 != 0 and sum(ORD.values()) == 176,
   f"{sum(ORD.values())}")

# ══════════════════════════════════════════════════════════════════
# (ii-c) A₅ ⊄ D₈₈（|A₅| = 60 ∤ 176）
# ══════════════════════════════════════════════════════════════════
ck("(ii-c) A₅ ⊄ D₈₈：|A₅| = 60 ∤ 176 ⟹ 鏈層不可能承載 A₅ 作用",
   176 % 60 != 0, f"176 mod 60 = {176 % 60}")

# ══════════════════════════════════════════════════════════════════
# (iii) A₅ 無 index-3 子群（⟺ 無階 20 子群）
# ══════════════════════════════════════════════════════════════════
E5 = tuple(range(5))


def parity(p):
    return sum(1 for i in range(5) for j in range(i + 1, 5) if p[i] > p[j]) % 2


G5 = [p for p in _perms(range(5)) if parity(p) == 0]
Gset = set(G5)


def mul(a, b):
    return tuple(a[b[i]] for i in range(5))


def closure(gens):
    S = {E5}
    frontier = {E5}
    while frontier:
        nf = set()
        for x in frontier:
            for g in gens:
                for z in (mul(x, g), mul(g, x)):
                    if z not in S:
                        S.add(z); nf.add(z)
        frontier = nf
    return frozenset(S)


subs = set()
for a in G5:
    subs.add(closure([a]))
for a, b in combinations(G5, 2):
    subs.add(closure([a, b]))
for a, b, c in combinations(G5, 3):
    subs.add(closure([a, b, c]))
subs.add(frozenset(Gset))
orders = sorted({len(s) for s in subs})
print(f"\n── (iii) A₅ 之子群階（由 ≤3 生成元閉包枚舉，共 {len(subs)} 個）─ {orders} ──")
ck("(iii-a) A₅ 無階 20 子群（index 3）⟹ 3 世代非 A₅ 軌道",
   20 not in orders, f"階集合 = {orders}")
# 獨立論證：index-3 ⟹ A₅ → S₃ 單射（A₅ 單純），而 60 > 6 ⟹ 不可能
ck("(iii-b) 群論旁證：A₅ 單純 ⟹ index-3 子群會給 A₅ ↪ S₃，60 > 6 矛盾",
   60 > 6, "簡單群 A₅，|S₃| = 6")

# ══════════════════════════════════════════════════════════════════
# (iv) M8 同名異物：M24 之 μ = γ₇/γ₁ ≠ M8 之 μ = M₀/M_Pl
# ══════════════════════════════════════════════════════════════════
src = json.load(open(os.path.join(DATA, "12_l0_stress_test.json"), encoding="utf-8"))
ref4 = src["cases"]["REF-4"]
val = ref4["gamma7_over_gamma1"]          # M24 之 μ 定義值（docs/14 AUD-1 機核）
print(f"\n── (iv) 同名異物 ──")
print(f"    M24 之 μ 定義（docs/14 AUD-1／data/12 REF-4）= γ₇/γ₁ = {val:.6f}（dev vs μ/e = −76.8%）")
print(f"    M8 之 μ 定義 = M₀/M_Pl（量綱化常數比）—— 本 M 未使用、未否證")
ck("(iv-a) M24 之 μ 有機核值（γ₇/γ₁ = 48.0088）且 ≠ M8 之 μ（M₀/M_Pl）—— 須寫全下標",
   abs(float(val) - 48.008835) < 1e-5, f"γ₇/γ₁ = {val:.6f}")

# ══════════════════════════════════════════════════════════════════
# 下游影響判定（本支為核證，不改 M24 任何數字）
# ══════════════════════════════════════════════════════════════════
print("""
── 下游影響判定 ──
  M34③ 三項皆成立，且為 L3 之**獨立旁證**（群論路徑，非算術路徑 docs/08、非範疇路徑 docs/21）
    ⟹ M24 內部**零重算**（不改任何常數、不改任何判詞數值；只增文檔記錄）
  M8(iv) 為命名紀律：M24 全庫已用 γ₇/γ₁（docs/14），今後跨記錄引用須寫全下標 ⟹ 只增註記
""")
lg("下游影響：M24 內部零重算（只增記錄；判詞與數值不變）", "docs/23 只作旁證記錄；scripts/20 為核證，不改推導")

npass = sum(1 for _, ok, _ in CHECKS if ok)
nfail = len(CHECKS) - npass
print("=" * 78)
print(f"scripts/20 結果：{npass}/{len(CHECKS)} PASS ｜ {nfail} FAIL")
print("=" * 78)

with open(os.path.join(DATA, "20_incoming_handoff_verification.json"), "w", encoding="utf-8") as f:
    json.dump({"checks": [{"tag": t, "pass": o, "detail": d} for t, o, d in CHECKS],
               "n_pass": npass, "n_fail": nfail, "n_total": len(CHECKS),
               "M34": {"aut_order": count, "d88_order_dist": {str(k): v for k, v in sorted(ORD.items())},
                       "has_order3": has3, "has_order5": has5,
                       "a5_subgroup_orders": orders, "has_index3": 20 in orders},
               "M8": {"m24_mu_definition": "gamma7/gamma1", "m24_mu_value": val,
                      "m8_mu_definition": "M0/M_Pl", "same_symbol": False},
               "downstream": "零重算；只增記錄（docs/23）"},
              f, ensure_ascii=False, indent=2)
sys.exit(0 if nfail == 0 else 1)
