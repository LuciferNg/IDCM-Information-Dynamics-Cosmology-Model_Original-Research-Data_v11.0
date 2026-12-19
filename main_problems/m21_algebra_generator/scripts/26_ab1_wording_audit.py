#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M21 scripts/26 — 第二十輪：AB1 措辭更正之機核（36 於 deg 3 係**零選擇**之單一典範塊）
=====================================================================================
入站：M24 → M21（2026-12-04T02:22），指本 O「36 無 canonical 讀法」過強。
判準（跑前寫死於本 docstring）：
  E18.1  逐 k（1..6）計「等於 36 之 canonical 單塊」之**個數**（Λ^k、Sym^k）
         ⟹ 若 k = 3 之個數 = 1 ⟹ 36 於 deg 3 係唯一塊、**零選擇** ⟹ M24 之反例成立
  E18.2  同法計「等於 98 之單塊」之個數 ⟹ 全 0（已知）
  E18.3  k = 4 之 36 個數 > 1 ⟹ deg 4 非零選擇（與 deg 3 區分）
  E18.4  98 於 deg 3 之免選擇候選數 = 0 ⟹ L1 瓶頸在 98 側（M24 ❸ 之前半）
  E18.5  本 O 原措辭「選別必然存在」之適用範圍：僅 deg 2（9 讀法），不含 deg 3
產物: data/26_ab1_wording_audit.json
"""
import json
import os
import sys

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
    print(f"[LOG] {tag} :: {detail}")
    LOGS.append((tag, detail))


print("=" * 78)
print("M21 scripts/26 — AB1 措辭更正機核（36 @ deg 3 零選擇）")
print("=" * 78)

DEG = {"1": 1, "3": 3, "3p": 3, "4": 4, "5": 5}
D = list(DEG.values())
KEYS = list(DEG)


def binom(n, r):
    if r < 0 or n < 0 or r > n:
        return 0
    out = 1
    for i in range(r):
        out = out * (n - i) // (i + 1)
    return out


def multi(n, r):
    if r < 0 or n < 0:
        return 0
    if r == 0:
        return 1
    return binom(n + r - 1, r)


def blocks(k, kind):
    """回傳 (維數, 對應子集) 之列表；只計維數 > 0（零維塊剔除）。"""
    out = []
    for a in comps(k):
        v, sub = 1, []
        for key, d, ai in zip(KEYS, D, a):
            v *= binom(d, ai) if kind == "Λ" else multi(d, ai)
            if ai > 0:
                sub.append((key, ai))
        if v > 0:
            out.append((v, tuple(sub)))
    return out


def comps(k, parts=5):
    if parts == 1:
        yield (k,)
        return
    for a in range(k + 1):
        for rest in comps(k - a, parts - 1):
            yield (a,) + rest


KMAX = 6
c36 = {}
c98 = {}
for kind in ("Λ", "Sym"):
    for k in range(1, KMAX + 1):
        B = blocks(k, kind)
        n36 = [(v, s) for v, s in B if v == 36]
        n98 = [(v, s) for v, s in B if v == 98]
        c36[(kind, k)] = n36
        c98[(kind, k)] = n98
        print(f"  {kind}^{k}: 塊 {len(B)}｜=36 之塊 {len(n36)} {[s for _, s in n36]}｜=98 之塊 {len(n98)}")

ck("E18.1  36 於 k = 3 之 canonical 單塊數 = 1（Λ³ 與 Sym³ 各一）⟹ **零選擇**",
   len(c36[("Λ", 3)]) == 1 and len(c36[("Sym", 3)]) == 1,
   f"Λ³ {[s for _, s in c36[('Λ', 3)]]}｜Sym³ {[s for _, s in c36[('Sym', 3)]]}")
ck("E18.2  98 於 k = 1..6 之 canonical 單塊數全 = 0",
   all(len(c98[(kind, k)]) == 0 for kind in ("Λ", "Sym") for k in range(1, KMAX + 1)),
   str({f"{kind}{k}": len(c98[(kind, k)]) for kind in ("Λ", "Sym") for k in range(1, KMAX + 1)}))
ck("E18.3  36 於 k = 4 之單塊數 = 3 > 1 ⟹ deg 4 非零選擇（與 deg 3 區分）",
   len(c36[("Λ", 4)]) == 3, f"{[s for _, s in c36[('Λ', 4)]]}")
ck("E18.4  98 於 deg 3 之**免選擇**候選數 = 0 ⟹ L1 瓶頸在 98 側",
   len(c98[("Λ", 3)]) == 0 and len(c98[("Sym", 3)]) == 0, "0")
lg("E18.5  原措辭適用範圍", "「選別必然存在」只適用 deg 2（9 條讀法，須選）；deg 3 有唯一塊 ⟹ 零選擇（措辭須收窄）")

print("\n── 更正後之精確表述 ──")
print("  36：deg 2（h11 之正確次數）**無** canonical 塊（9 條讀法皆須選）；")
print("      deg 3 **有唯一** canonical 塊 V₃⊗V₃′⊗V₄ = 3·3·4（零選擇）—— 但次數與 H^{1,1} 不符；")
print("      deg 4 有三塊（非零選擇）。")
print("  98：deg 2 零選擇（Λ²／Sym² 之 off-diagonal 群層）；deg 3 免選擇候選 = 0。")

print("\n" + "=" * 78)
npass = sum(1 for _, ok, _ in CHECKS if ok)
nfail = len(CHECKS) - npass
print(f"scripts/26 結果：{npass}/{len(CHECKS)} PASS ｜ {nfail} FAIL")
print("=" * 78)
os.makedirs(DATA, exist_ok=True)
with open(os.path.join(DATA, "26_ab1_wording_audit.json"), "w", encoding="utf-8") as f:
    json.dump({"checks": [{"tag": t, "pass": o, "detail": d} for t, o, d in CHECKS],
               "n_pass": npass, "n_fail": nfail, "n_total": len(CHECKS),
               "blocks36": {f"{kind}{k}": [list(s) for _, s in v] for (kind, k), v in c36.items()},
               "blocks98_count": {f"{kind}{k}": len(v) for (kind, k), v in c98.items()},
               "verdict": {"AB1_wording": "36 於 deg 3 係唯 zero-choice 單塊 ⟹ 原「選別必然存在」須限於 deg 2",
                           "M24_refutation": "成立（36 = dim(V₃⊗V₃′⊗V₄) = 3·3·4 為 Λ³／Sym³ 之典範單塊）",
                           "bottleneck": "98 側（deg 3 免選擇候選 = 0）"}},
              f, ensure_ascii=False, indent=2)
sys.exit(0 if nfail == 0 else 1)