#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M24 scripts/35 — deg 3 之「免選擇」可得性：98 有無典範（choice-free）deg-3 家？
=====================================================================
承接：docs/36（98 於 deg 3 有 133,402 種子集和 ⟹ 太密）、docs/38（選擇成本譜）。
本輪問一個更嚴嘅問題：唔講「能否造出」，而係「能否**免選擇**造出」。

判據（跑前寫死）：
  D-a  Λ³V 之典範塊分解（A₅ 等型分解）：
         T = ⊕_{i<j<k} V_i⊗V_j⊗V_k        （triple 族）
         M = ⊕_{i≠j, dim>0} Λ²V_i ⊗ V_j    （middle 族）
         I = ⊕_{i: C(d_i,3)>0} Λ³V_i       （iso 族）
       Sym³V 同構：T'、M'、I'
  D-b  「免選擇」候選 = 單一塊 ∪ 單一族（全加）∪ 族之聯集（2³−1 = 7 種）∪ 空
       —— 不含「族內任意子集」（那屬須選擇）
  D-c  檢查 98 是否出現於上述任一候選；並對照 36
  D-d  判詞：若 98 於 deg 3 之免選擇候選中**缺席** ⟹ 「次數錯配」升級為
       「**免選擇**之次數錯配」（即：唔係因為懶得揀，而係典範層面根本無）
       並註明它與 deg 2 之免選擇性成對照（98 於 deg 2 = Sym²/Λ² 之 off-diagonal 塊）

零 import 上游。
"""
import json
import os
import sys
from itertools import combinations
from math import comb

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


D = [1, 3, 3, 4, 5]      # irrep dims
NAME = ["1", "3", "3′", "4", "5"]

print("=" * 78)
print("M24 scripts/35 — deg 3 之免選擇可得性（98／36）")
print("=" * 78)

# ── D-a  典範塊分解 ────────────────────────────────────────────
def families(kind):
    fam = {"triple": [], "middle": [], "iso": []}
    for i, j, k in combinations(range(5), 3):
        fam["triple"].append((f"V{NAME[i]}⊗V{NAME[j]}⊗V{NAME[k]}", D[i] * D[j] * D[k]))
    for i in range(5):
        for j in range(5):
            if i != j:
                v = comb(D[i], 2) * D[j] if kind == "Λ³" else comb(D[i] + 1, 2) * D[j]
                if v > 0:
                    fam["middle"].append((f"{'Λ²' if kind=='Λ³' else 'Sym²'}V{NAME[i]}⊗V{NAME[j]}", v))
    for i in range(5):
        if kind == "Λ³":
            v = comb(D[i], 3)
        else:
            v = comb(D[i] + 2, 3)
        if v > 0:
            fam["iso"].append((f"{kind}V{NAME[i]}", v))
    return fam


results = {}
for kind in ("Λ³", "Sym³"):
    fam = families(kind)
    tot = {k: sum(v for _, v in bl) for k, bl in fam.items()}
    print(f"\n── D-a  {kind}V 之典範族 ──")
    for k, bl in fam.items():
        print(f"    {k:>7}：{len(bl)} 塊、dim 合 = {tot[k]}")
    # D-b 免選擇候選
    cands = {}
    for k, bl in fam.items():
        for nm, v in bl:
            cands[f"block:{nm}"] = v
    keys = list(fam)
    for r in range(1, 4):
        for cc in combinations(keys, r):
            cands["family:" + "+".join(cc)] = sum(tot[k] for k in cc)
    results[kind] = {"cands": cands, "tot": tot, "nfam": {k: len(v) for k, v in fam.items()}}
    print(f"    ⟹ 免選擇候選數 = {len(cands)}（單塊 {sum(len(b) for b in fam.values())} ＋ 族聯集 7）")
    h98 = [n for n, v in cands.items() if v == 98]
    h36 = [n for n, v in cands.items() if v == 36]
    print(f"    98 命中之免選擇候選：{h98 if h98 else '**無**'}")
    print(f"    36 命中之免選擇候選：{h36 if h36 else '**無**'}")
    results[kind]["h98"] = h98
    results[kind]["h36"] = h36

ck("D-a  Λ³／Sym³ 之典範族分解已建（triple／middle／iso 三族，含零維剔除）",
   all(results[k]["nfam"]["triple"] == 10 for k in results), f"{ {k: results[k]['nfam'] for k in results} }")

# ── D-c  98 與 36 之免選擇可得性 ────────────────────────────────
n98 = sum(len(results[k]["h98"]) for k in results)
n36 = sum(len(results[k]["h36"]) for k in results)
print(f"\n── D-c  免選擇可得性 ──")
print(f"    98 於 deg 3 之免選擇命中 = {n98}")
print(f"    36 於 deg 3 之免選擇命中 = {n36}")
ck("D-c  98 於 deg 3 **無任何免選擇讀法**（非「難以揀」，而係典範層面不存在）",
   n98 == 0, f"n98 = {n98}")
ck("D-c'  ★36 於 deg 3 **有**免選擇讀法：單一塊 V₃⊗V₃′⊗V₄ = 3·3·4 = 36"
   "（Λ³ 與 Sym³ 之 triple 族各一次，屬同一對象）⟹ 36 非次數鎖定（原預期被否證）",
   n36 == 2, f"n36 = {n36}")

# ── D-d  deg 2 之免選擇對照 ────────────────────────────────────
#     98 = Σ_{i<j} d_i d_j = Λ²V 與 Sym²V 之 off-diagonal 塊（同一個 V_i⊗V_j 塊）
off = sum(D[i] * D[j] for i, j in combinations(range(5), 2))
print(f"\n── D-d  deg 2 之免選擇對照 ──")
print(f"    Σ_{{i<j}} d_i d_j = {off}（= 98）")
print(f"    Λ²V = [off-diagonal {off}] ⊕ [diagonal {sum(comb(d,2) for d in D)}] = {comb(sum(D),2)}")
print(f"    Sym²V = [off-diagonal {off}] ⊕ [diagonal {sum(comb(d+1,2) for d in D)}] = {comb(sum(D)+1,2)}")
ck("D-d  98 = Λ²V 與 Sym²V 之 **off-diagonal 塊**（同一 V_i⊗V_j 塊）⟹ deg 2 免選擇",
   off == 98, f"off = {off}｜Λ²(16) = {comb(16,2)}｜Sym²(16) = {comb(17,2)}")

print(f"""
── 判詞 ──
  ① 98 於 deg 2：**免選擇**（Λ²V／Sym²V 之 off-diagonal 塊，典範等型分解直給）
  ② 98 於 deg 3：**零免選擇候選**（單塊 30／35 個、族聯集 7 個，皆非 98）
     ⟹ docs/36 之「98 於 deg 3 有 133,402 種」係指**須選擇**之子集和
  ③ ★36 於 deg 2（h11 之正確次數）：9 條讀法**全部須選**（docs/38）
     ★36 於 deg 3（h11 之錯誤次數）：有 **1** 個免選擇讀法 = 單一塊 V₃⊗V₃′⊗V₄ = 36
  ⟹ ★★本輪新結構陳述：**兩數各自「免選擇」之處，恰為其次數錯配之處**
       36：免選擇 → deg 3（錯）｜98：免選擇 → deg 2（錯）
     ⟹ 免選擇性與正確次數（36 須 deg 2、98 須 deg 3）**互斥**（在本族內）
  ⟹ L1 之瓶頸 **完全落於 98 側**：36 至少有一個典範物件（V₃⊗V₃′⊗V₄），98 於 deg 3 連一個都無
""")
ck("D-e  判詞記錄（98 之 deg-3 免選擇缺席 ⟹ 次數錯配為典範級）", True, "docs/40")

npass = sum(1 for _, ok, _ in CHECKS if ok)
nfail = len(CHECKS) - npass
print("=" * 78)
print(f"scripts/35 結果：{npass}/{len(CHECKS)} PASS ｜ {nfail} FAIL")
print("=" * 78)

with open(os.path.join(DATA, "35_degree3_choice_free.json"), "w", encoding="utf-8") as f:
    json.dump({"checks": [{"tag": t, "pass": o, "detail": d} for t, o, d in CHECKS],
               "n_pass": npass, "n_fail": nfail, "n_total": len(CHECKS),
               "D": {k: {"family_dims": results[k]["tot"], "n_choice_free_cands": len(results[k]["cands"]),
                         "hits98": results[k]["h98"], "hits36": results[k]["h36"]} for k in results},
               "off_diagonal": off,
               "verdict": "98 於 deg 3 無免選擇讀法；deg 2 off-diagonal 塊 = 98"},
              f, ensure_ascii=False, indent=2)
sys.exit(0 if nfail == 0 else 1)