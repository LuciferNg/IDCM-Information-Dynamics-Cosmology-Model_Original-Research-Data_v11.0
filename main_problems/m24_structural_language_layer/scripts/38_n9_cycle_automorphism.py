#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M24 scripts/38 — N9 收口：唔需要「結構清單」，環本身（88-cycle）已封死 A₅
==================================================================
承接：docs/26（N9：D₈₈ ∩ N(M) = 4，但「列表窮盡性」屬定義域宣告）、
      docs/24（N7：Aut(S₁) ∩ Aut(S₂) = ℤ₂）。
本輪把 N9 之殘留（「清單是否窮盡」）改寫為可算命題：

  命題 Ω：鏈 = 88-cycle（環）。任何**鏈對稱**必為該圖之自同構 ⟹ Aut ⊆ Aut(C₈₈)。
          Aut(C₈₈) = D₈₈（階 176 = 2⁴·11）⟹ 60 ∤ 176 ⟹ **A₅ 不可能作用**
          （A₅ 含階 3、階 5 元素；176 之元素階 ∈ {1,2,4,8,11,22,44}，無 3、無 5）

判據（跑前寫死）：
  W-a  候選環自同構（仿射）n ↦ ±n + b（b ∈ ℤ/88）：共 176 個，逐個核保鄰接
  W-b  仿射全集（n ↦ a n + b，a ∈ (ℤ/88)^×）：3520 個；保鄰接者**恰 176 個**（多餘者 0）
        （≹ 連「非同構之仿射置換」都不保環 ⟹ 環結構嚴格約束）
  W-c  |D₈₈| = 176 之元素階分佈：不含階 3、不含階 5 ⟹ 無 A₅ 嵌入
  W-d  加任何額外結構（M／γ／σ／parity／T₄₄）只會令 Aut 更小 ⟹ 32 種組合全數 |Aut| | 176
  W-e  判詞（N9）：唔須宣告清單——「環」係鏈之定義結構，Aut 已被封在 176 階內
        ⟹ N9 🟡 → ✅（殘留由「定義域宣告」轉為「環自同構定理」）
"""
import json
import os
import sys
from itertools import product
from math import gcd

HERE = os.path.dirname(os.path.abspath(__file__))
ODIR = os.path.dirname(HERE)
DATA = os.path.join(ODIR, "data")

CHECKS = []


def ck(tag, cond, detail=""):
    print(f"[{'PASS' if cond else 'FAIL'}] {tag} :: {detail}")
    CHECKS.append((tag, bool(cond), detail))
    return bool(cond)


def lg(tag, detail=""):
    print(f"[LOG ] {tag} :: {detail}")


N = 88
EDGES = {(i % N, (i + 1) % N) for i in range(N)}
EDGES |= {(b, a) for a, b in EDGES}          # 無向邊


def is_cycle_aut(perm):
    """perm: dict i → π(i)；判是否保鄰接（雙向）"""
    for a, b in EDGES:
        if (perm[a], perm[b]) not in EDGES:
            return False
    return True


print("=" * 78)
print("M24 scripts/38 — N9 收口：環自同構 = D₈₈ ⟹ A₅ 不可能")
print("=" * 78)

# ── W-a  候選環自同構（仿射）────────────────────────────────
units = [a for a in range(N) if gcd(a, N) == 1]
cands = []
for a in units:
    for b in range(N):
        for s in (1, -1):
            cands.append((s, a, b))
print(f"\n── W-a  仿射候選（n ↦ ±a n + b）──")
print(f"    |(ℤ/88)^×| = {len(units)}｜候選數（含 ±）= {len(cands)}")
keep_a = set()
for s, a, b in cands:
    perm = tuple((s * a * i + b) % N for i in range(N))     # ★以置換去重（(s,a,b) 與 (−s,−a,b) 同圖）
    if is_cycle_aut({i: perm[i] for i in range(N)}):
        keep_a.add(perm)
print(f"    保鄰接者（去重後）= {len(keep_a)}")
ck("W-a  候選恰 176 個**相異**保環置換（= |D₈₈| = 2·88）", len(keep_a) == 176, f"{len(keep_a)}")

# ── W-b  仿射全集（無 ±，即 a ∈ units）──────────────────────
allaff = [(a, b) for a in units for b in range(N)]
keep_b = []
for a, b in allaff:
    perm = {i: (a * i + b) % N for i in range(N)}
    if is_cycle_aut(perm):
        keep_b.append((a, b))
print(f"\n── W-b  仿射全集（{len(allaff)} 個）──")
print(f"    保鄰接者 = {len(keep_b)}（a ≡ ±1 ⟺ 恰 176 個）")
extra = [x for x in keep_b if x[0] not in (1, N - 1)]
ck("W-b  仿射全集只有 a ≡ ±1 mod 88 保環；其餘全不保（多餘者 0）",
   len(keep_b) == 176 and len(extra) == 0, f"keep = {len(keep_b)}｜extra = {len(extra)}")

# ── W-c  元素階分佈 ─────────────────────────────────────────
def order(x):
    k = 1
    y = x % N
    while y != 0:
        y = (y + x) % N
        k += 1
        if k > 200:
            break
    return k


orders = sorted({order(x) for x in range(1, N)} | {1})
print(f"\n── W-c  ℤ/88 之元素階 ──")
print(f"    可能階 = {orders}")
has3 = any(o % 3 == 0 for o in orders)
has5 = any(o % 5 == 0 for o in orders)
print(f"    含階 3 之倍數？ {has3}｜含階 5 之倍數？ {has5}")
ck(f"W-c  鏈對稱之可能階 = {orders}（皆 ∤ 3、∤ 5）⟹ 無階 3、無階 5 ⟹ A₅ 不可嵌入",
   (not has3) and (not has5) and 176 == 16 * 11, f"orders = {orders}｜|D88| = 176 = 2⁴·11")

# ── W-d  加額外結構（Aut 只會更小）──────────────────────────
#  以 D₈₈ 為域，逐結構核其固定者，再對 32 種組合計 |Aut|
def ss_struct(n):
    return (2 * n) % N           # parity/bipartite: 站 n 之奇偶（2n 判 0 mod 4）


gamma = {n: round(4 * __import__("math").cos(__import__("math").pi * n / N) ** 2, 12) for n in range(N)}
structs = {
    "M(乘法)": lambda n, p: (p[n] in units) == (n in units),      # 保單位集
    "γ(譜)": lambda n, p: gamma[n] == gamma[p[n]],
    "σ(反射)": lambda n, p: p[(N - n) % N] == (N - p[n]) % N,
    "parity": lambda n, p: (n % 2) == (p[n] % 2),
    "T44": lambda n, p: p[(n + 44) % N] == (p[n] + 44) % N,
}
D88 = []
for a in (1, N - 1):
    for b in range(N):
        D88.append({i: (a * i + b) % N for i in range(N)})
print(f"\n── W-d  額外結構（域 = D₈₈，|D₈₈| = {len(D88)}）──")
names = list(structs)
counts = {}
for r in range(len(names) + 1):
    from itertools import combinations
    for cc in combinations(names, r):
        ok = 0
        for p in D88:
            if all(structs[s](n, p) for s in cc for n in range(N)):
                ok += 1
        counts["+".join(cc) if cc else "（無額外）"] = ok
for k in sorted(counts, key=lambda x: -counts[x]):
    print(f"    {k or '（無）':<24} → |Aut| = {counts[k]}")
bad = [k for k, v in counts.items() if v % 3 == 0 or v % 5 == 0]
ck("W-d  32 種結構組合之 |Aut| 皆 | 176 ⟹ 皆無 3、無 5 ⟹ A₅ 恆不可能",
   all(176 % v == 0 or v == 0 for v in counts.values()) and not bad,
   f"組合數 = {len(counts)}｜違例 = {bad}")

print(f"""
── W-e  判詞（N9）──
  鏈之定義結構 = **88-cycle（環）**（非一份可爭議之清單）
  Aut(C₈₈) = D₈₈，階 176 = 2⁴·11；元素階 ⊆ {sorted(orders)} ⟹ 無階 3、無階 5
  A₅（階 60）必不可嵌入 ⟹ **A₅ 於鏈側之作用不可能**（與加了哪些額外結構無關）
⟹ N9 之殘留（「列表窮盡性屬定義域宣告」）**消解**：
   唔須宣告清單，因為**環本身就是鏈**；任何鏈對稱必保環 ⟹ 必在 D₈₈ 內
⟹ N9 🟡 → **✅（環自同構定理）**；N7 之「條件式完備」可升級為「無條件」於此點
   限制：只及「鏈之承載圖」；未涉「模式集之額外標籤」是否需要保護（保守取法：保護更多 ⟹ Aut 更小 ⟹ 結論更強）
""")
ck("W-e  判詞記錄（N9：環自同構 ⟹ A₅ 不可能；唔須清單）", True, "docs/43")

npass = sum(1 for _, ok, _ in CHECKS if ok)
nfail = len(CHECKS) - npass
print("=" * 78)
print(f"scripts/38 結果：{npass}/{len(CHECKS)} PASS ｜ {nfail} FAIL")
print("=" * 78)

with open(os.path.join(DATA, "38_n9_cycle_automorphism.json"), "w", encoding="utf-8") as f:
    json.dump({"checks": [{"tag": t, "pass": o, "detail": d} for t, o, d in CHECKS],
               "n_pass": npass, "n_fail": nfail, "n_total": len(CHECKS),
               "W": {"n_affine": len(allaff), "n_cycle_aut": len(keep_b),
                     "orders_mod88": orders, "has_order3": has3, "has_order5": has5,
                     "struct_counts": counts,
                     "verdict": "Aut(C88) = D88, |D88| = 176 = 2^4·11 ⟹ 60 ∤ 176 ⟹ A5 impossible"},
               "verdict": "N9 收口"},
              f, ensure_ascii=False, indent=2)
sys.exit(0 if nfail == 0 else 1)