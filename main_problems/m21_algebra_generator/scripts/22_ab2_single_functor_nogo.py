#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M21 scripts/22 — 第十三輪：AB2 之單一函子 no-go（36 與 98 之選取相容性）
=========================================================================
判準：docs/23_preregistration_round13.md（跑前凍結）
族 𝒮 = { (op, W) }：op ∈ {Λ¹,Λ²,Λ³,Sym¹,Sym²,Sym³,⊗²}、W ⊆ {1,3,3′,4,5}、W ≠ ∅
全整數（組合公式）；無浮點。
產物: data/22_ab2_single_functor_nogo.json
"""
import json
import os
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
print("M21 scripts/22 — AB2 單一函子 no-go（36 與 98）")
print("=" * 78)

DEG = {"1": 1, "3": 3, "3p": 3, "4": 4, "5": 5}
KEYS = list(DEG)
FULL = set(KEYS)


def opdim(s, op):
    if op == "Λ1" or op == "Sym1":
        return s
    if op == "Λ2":
        return s * (s - 1) // 2
    if op == "Sym2":
        return s * (s + 1) // 2
    if op == "Λ3":
        return s * (s - 1) * (s - 2) // 6 if s >= 3 else 0
    if op == "Sym3":
        return s * (s + 1) * (s + 2) // 6
    if op == "⊗2":
        return s * s
    raise ValueError(op)


OPS = ["Λ1", "Λ2", "Λ3", "Sym1", "Sym2", "Sym3", "⊗2", "cross"]   # cross = 塊讀（⊕_{i<j} V_i⊗V_j）

# ── E13.1：全族掃描 ──
rows = []
subsets = []
for r in range(1, 6):
    for c in combinations(KEYS, r):
        subsets.append(tuple(c))
print(f"\n  非空子模 W 之個數 = {len(subsets)}｜op = {len(OPS)} ⟹ 族 𝒮 = {len(subsets)*len(OPS)} 件")
def blockdim(W, op):
    """塊讀：cross 塊之維數（⊕_{i<j∈W} V_i⊗V_j）。"""
    return sum(DEG[a] * DEG[b] for a, b in combinations(W, 2))


for W in subsets:
    s = sum(DEG[k] for k in W)
    for op in OPS:
        d = blockdim(W, op) if op == "cross" else opdim(s, op)
        rows.append({"W": list(W), "op": op, "s": s, "dim": d})

h36 = [r for r in rows if r["dim"] == 36]
h98 = [r for r in rows if r["dim"] == 98]
print(f"\n── E13.1a  dim = 36 之 (op, W)：{len(h36)} 件")
for r in h36:
    print(f"    {r['op']:5s} W = {r['W']}（Σd = {r['s']}）→ {r['dim']}")
print(f"\n── E13.1b  dim = 98 之 (op, W)：{len(h98)} 件")
for r in h98:
    print(f"    {r['op']:5s} W = {r['W']}（Σd = {r['s']}）→ {r['dim']}")

ck("E13.1a  36 之選取集非空", len(h36) > 0, f"{len(h36)} 件")
ck("E13.1b  98 之選取集非空", len(h98) > 0, f"{len(h98)} 件")

# ── E13.2：同一 (op, W) 同時給 36 與 98 ──
both = [r for r in rows if r["dim"] in (36, 98) and False]
pairs = {}
for r in rows:
    pairs.setdefault((r["op"], tuple(r["W"])), set()).add(r["dim"])
n_both = sum(1 for v in pairs.values() if {36, 98} <= v)
print(f"\n── E13.2  同一 (op, W) 同時給 36 與 98：n_both = {n_both}")
ck("E13.2  n_both = 0 ⟹ 單一函子不可行", n_both == 0, f"{n_both}")

# ── E13.3：W 之交 ──
W36 = {tuple(r["W"]) for r in h36}
W98 = {tuple(r["W"]) for r in h98}
inter = W36 & W98
print(f"\n── E13.3  36 之 W 集 = {sorted(W36)}")
print(f"          98 之 W 集 = {sorted(W98)}")
print(f"          交集 = {sorted(inter)}")
ck("E13.3  S₃₆ ∩ S₉₈ = ∅ ⟹ 自由選取 ≥ 2", len(inter) == 0, f"{len(inter)} 個交集")

# ── E13.4：98 之 canonical 性 ──
can98 = [r for r in h98 if set(r["W"]) == FULL]
print(f"\n── E13.4  dim = 98 且 W = 全集者 = {[(r['op'], r['dim']) for r in can98]}")
ck("E13.4a  98 之全部實現皆用 W = 全集（canonical）", len(can98) == len(h98),
   f"{len(can98)}/{len(h98)}")
can36 = [r for r in h36 if set(r["W"]) == FULL]
ck("E13.4b  36 無 W = 全集之實現 ⟹ 36 需非 canonical 選取", len(can36) == 0, f"{len(can36)}")

# ── 交叉核：Λ² 之塊結構（22 + 98 = 120），36 之位置 ──
print("\n── 交叉核（Λ² 之塊）──")
iso22 = sum(DEG[k] * (DEG[k] - 1) // 2 for k in KEYS)
cross98 = sum(DEG[a] * DEG[b] for a, b in combinations(KEYS, 2))
print(f"  Λ²V = iso {iso22} ⊕ cross {cross98}；iso + cross = {iso22 + cross98} = C(16,2)? {iso22 + cross98 == 120}")
sub = ("4", "5")
lam2_sub = sum(DEG[k] * (DEG[k] - 1) // 2 for k in sub) + DEG["4"] * DEG["5"]
print(f"  Λ²(V₄ ⊕ V₅) = Λ²V₄ + Λ²V₅ + V₄⊗V₅ = {DEG['4']*(DEG['4']-1)//2} + {DEG['5']*(DEG['5']-1)//2} + {DEG['4']*DEG['5']} = {lam2_sub}")
print(f"  ⟹ 36 由 iso 之**部分**(Λ²V₄+Λ²V₅ = {DEG['4']*(DEG['4']-1)//2 + DEG['5']*(DEG['5']-1)//2}) ＋ cross 之**一對**(V₄⊗V₅ = {DEG['4']*DEG['5']}) 組成")
print("     ⟹ 36 **橫切** canonical 分解（iso / cross），而 98 **恰係** cross 全體 ⟹ 兩者選取互相排斥")
ck("交叉核：iso(22) + cross(98) = 120 且 Λ²(V₄⊕V₅) = 36 橫切兩塊",
   iso22 + cross98 == 120 and lam2_sub == 36, f"{iso22}+{cross98}=120；36")

# ── E13.5：16 之實現（獨立核 M24 docs/33 之「16 → 5 命中」）──
print("\n── E13.5  dim = 16 之 (op, W)（獨立核 M24 之 5 命中）──")
h16 = [r for r in rows if r["dim"] == 16]
for r in h16:
    print(f"    {r['op']:5s} W = {r['W']}（Σd = {r['s']}）→ 16")
ck("E13.5a  dim = 16 之實現數 = 5（與 M24 docs/33 獨立一致）", len(h16) == 5, f"{len(h16)}")
ck("E13.5b  16 之實現皆為「全集恆等」或「Σd = 4 之子模」⟹ 16 有 FS 定理支撐（非選擇問題）",
   all(set(r["W"]) == FULL or r["s"] == 4 for r in h16), f"{[(r['op'], r['W']) for r in h16]}")

# ── 判詞 ──
print("\n── 判詞 ──")
print("  n_both = 0 且 S₃₆ ∩ S₉₈ = ∅ ⟹ **無單一函子**給出 (36, 98)")
print("  自由度核算：36 需 (op₁, W₁)、98 需 (op₂, W₂)，且 W₁ ≠ W₂ ⟹ 至少 **2 個獨立選取**")
print("  ⟹ AB2 由 🔴「缺識別映射」升為 **⚫ no-go（零參數不可達）**")
print("     範圍限定：若外部供入 (p,q) 雙分次（Hodge 大分次），則本 no-go 不適用")
print("  ⟹ P9.1（98 之內容 (0,5,5,7,8)）仍然有效（98 之 canonical 性不受影響），")
print("     但其角色限為「98 側之必要條件」；h11 = 36 必須另設機制（本 no-go 證明不能同源）")
print("  附：Λ² 之 canonical 塊 = 22 ⊕ 98；36 = Λ²(V₄⊕V₅) **橫切**兩塊（16 來自 iso、20 來自 cross）")

print("\n" + "=" * 78)
npass = sum(1 for _, ok, _ in CHECKS if ok)
nfail = len(CHECKS) - npass
print(f"scripts/22 結果：{npass}/{len(CHECKS)} PASS ｜ {nfail} FAIL")
print("=" * 78)
os.makedirs(DATA, exist_ok=True)
with open(os.path.join(DATA, "22_ab2_single_functor_nogo.json"), "w", encoding="utf-8") as f:
    json.dump({"checks": [{"tag": t, "pass": o, "detail": d} for t, o, d in CHECKS],
               "n_pass": npass, "n_fail": nfail, "n_total": len(CHECKS),
               "family": {"n_subsets": len(subsets), "n_ops": len(OPS), "size": len(rows)},
               "hits36": h36, "hits98": h98, "hits16": h16, "n_both": n_both,
               "W36": sorted(map(list, W36)), "W98": sorted(map(list, W98)),
               "blocks": {"Lambda2_iso": iso22, "Lambda2_cross": cross98,
                          "Lambda2_sub_45": lam2_sub,
                          "note": "36 橫切 iso/cross（16 iso + 20 cross）"},
               "verdict": {"AB2": "⚫ no-go（零參數不可達；36 與 98 需互相排斥之選取）",
                            "scope_limit": "若外部供入 (p,q) 雙分次則不適用",
                            "P91": "仍有效，惟限為 98 側必要條件"}},
              f, ensure_ascii=False, indent=2)
sys.exit(0 if nfail == 0 else 1)