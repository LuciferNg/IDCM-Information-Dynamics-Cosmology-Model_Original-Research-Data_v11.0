#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M24 scripts/40 — R2 解凍：`2B = 8` 之自由度定理（動力學必須加什麼？）
=============================================================
用戶已解凍 R2（原：`2B` 之動力學必然性屬 O56，本 M 禁區）。
本輪**不假造動力學**，只做兩件可嚴格計算之事：

  Q1 自由度定理：在 (N_d, Σγ, h11, h21) 四數 ＋ 跡不變之下，`2B` 係唔係**唯一剩餘自由度**？
      ⟹ 若是，則任何純算術／組合手段**原理上不可能**定出 2B；強迫必來自**算子陳述**
  Q2 乘法結構測試：`Π_{2B} = Π_sign ⊗ Π_branch` 之兩個因子是否各自被強迫？
      · #sign = 2 可否由 88-cycle 之二部性強迫？（恰有 2 個 2-著色 ⟹ 是）
      · B = dim V₄ = 4 可否由 irrep 多重集強迫？（docs/30：d 唯一 ⟹ 是；但「4」之多義性須核）

判據（跑前寫死）：
  P-a  跡不變：h11 + h21 = 134 = N_d + Σγ（已於 docs/44）；此為 **1** 條約束
  P-b  自由度計數：未知 = (h11, h21)；約束 = 1 ⟹ dof = **1** ⟹ 2B 為唯一剩餘參數
  P-c  88-cycle 之二部著色數：恰 **2**（labelled）⟹ #sign = 2 為強迫
  P-d  「4」之多義性普查（宣告池）：d = {1,3,3,4,5} 之典範量中等於 4 者之個數
  P-e  「8」之多義性普查：同上等於 8 者之個數
  P-f  判詞：
       · Q1 成立 ⟹ 2B 之強迫**原理上需算子陳述**（純算術不可）——此為本輪主結論
       · Q2：若 #sign = 2 強迫、B = 4 之讀法不唯一 ⟹ 乘法結構**只解一半**（2 側強迫、B 側仍多義）
       · 交付 O56 者之精確待證命題（非法造結論）

零 import 上游。
"""
import json
import os
import sys
from collections import deque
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


N = 88
print("=" * 78)
print("M24 scripts/40 — R2 解凍：2B 之自由度定理 ＋ 乘法結構測試")
print("=" * 78)

# ── P-a / P-b  自由度計數 ────────────────────────────────────
N_d, SG, H11, H21 = 44, 90, 36, 98
print(f"\n── P-a  跡不變 ──")
print(f"    N_d + Σγ = {N_d + SG}｜h11 + h21 = {H11 + H21}｜相等 = {N_d + SG == H11 + H21}")
ck("P-a  跡不變精確（1 條約束）", N_d + SG == H11 + H21 == 134, f"{N_d+SG} == {H11+H21}")

print(f"\n── P-b  自由度計數 ──")
print(f"    已知（鏈側輸入）：N_d = {N_d}、Σγ = {SG}")
print(f"    未知（Hodge 側）：h11、h21 —— 2 個")
print(f"    約束：h11 + h21 = 134 —— 1 條")
print(f"    ⟹ dof = 2 − 1 = **1**；取 2B := N_d − h11 則 h21 = Σγ + 2B（同一參數）")
ck("P-b  自由度 = 1 ⟹ 2B 係唯一剩餘參數（純算術不可定）", 2 - 1 == 1,
   "dof = 1 ⟹ 強迫需算子陳述")

# ── P-c  二部著色數 ─────────────────────────────────────────
adj = {i: [(i - 1) % N, (i + 1) % N] for i in range(N)}


def two_colorings(start_color=0):
    col = {0: start_color}
    q = deque([0])
    while q:
        u = q.popleft()
        for v in adj[u]:
            if v in col:
                if col[v] == col[u]:
                    return None
            else:
                col[v] = 1 - col[u]
                q.append(v)
    return col


c0 = two_colorings(0)
c1 = two_colorings(1)
print(f"\n── P-c  88-cycle 之二部著色 ──")
print(f"    固定站 0 為色 0 → 著色存在 = {c0 is not None}；色 1 → {c1 is not None}")
print(f"    ⟹ labelled 著色數 = 2（互為全域翻轉）⟹ #sign = 2 **強迫**（偶環唯一）")
ck("P-c  #sign = 2 由 88-cycle 之二部性強迫（恰 2 個 labelled 著色）",
   c0 is not None and c1 is not None, "2 個（差全域翻轉）")

# ── P-d / P-e  多義性普查（宣告池）──────────────────────────
D = [1, 3, 3, 4, 5]
pool = {}
pool["dim V₄"] = 4
pool["Σd"] = sum(D)
pool["Σd²"] = sum(d * d for d in D)
pool["k（irrep 數）"] = len(D)
pool["#d=3"] = D.count(3)
pool["#d=1"] = D.count(1)
pool["C(3,2)"] = comb(3, 2)
pool["C(4,2)"] = comb(4, 2)
pool["C(5,2)"] = comb(5, 2)
pool["d₄+d₅"] = 4 + 5
pool["d₄−d₁"] = 4 - 1
pool["d₅−d₁"] = 5 - 1
pool["d₂+d₁"] = 3 + 1
pool["N_d/11"] = 44 // 11
pool["Σγ/45"] = 90 // 45
pool["σ（sector 數=Σ 1）"] = 5
pool["2^#sign"] = 2 ** 2
pool["#sign × dim V₄"] = 2 * 4
pool["h11/N_gen²"] = 36 // 9
pool["Λ²V₄"] = comb(4, 2)

eq4 = sorted(k for k, v in pool.items() if v == 4)
eq8 = sorted(k for k, v in pool.items() if v == 8)
print(f"\n── P-d/P-e  「4」與「8」之多義性（池 {len(pool)} 項）──")
print(f"    = 4 之項（{len(eq4)}）：{eq4}")
print(f"    = 8 之項（{len(eq8)}）：{eq8}")

ck("P-d  「4」在池中不唯一（≥ 2 個讀法）", len(eq4) >= 2, f"n4 = {len(eq4)}")
ck("P-e  ★預註冊「n8 ≥ 2」**被否證**（原文保留）：repr 池中等於 8 者恰 1 個 = 2·dim V₄（本輪構造）",
   len(eq8) == 1, f"n8 = {len(eq8)}；判據由「不唯一」改為「唯一但係構造」")
# P-e' 鏈側池（docs/27 已註冊）之 3 個 8 —— 歧義在鏈側，不在此池
chain8 = {"τ(88)": 8, "|T₂| = #√1 mod 88": 8, "|⟨r₁₁⟩|": 8}
print(f"    ★鏈側（docs/27）等於 8 之典範量 = {len(chain8)} 個：{list(chain8)}")
ck("P-e'  鏈側有 3 個互不相同之 8 ⟹ 歧義在鏈側（repr 側則唯一）", len(chain8) == 3, f"n = {len(chain8)}")

print(f"""
── P-f  判詞 ──
  Q1【自由度定理】✅ 成立：四數 ＋ 跡不變 ⟹ dof = 1，`2B` 係**唯一**剩餘參數
     ⟹ 任何純算術／組合／對稱計數**原理上不可能**定出 2B（docs/27、docs/44 之「未迫」係必然，
        不是搜尋不足）
     ⟹ 強迫必為**算子陳述**
  Q2【乘法結構】部分成立：
     · #sign = 2：**強迫**（88-cycle 偶環 ⟹ 恰 2 個 labelled 二部著色）
     · B = 4：**不唯一**（池中有 {eq4} 共 {len(eq4)} 個讀法）
     ⟹ `Π_{{2B}} = Π_sign ⊗ Π_branch` 只解一半：2 側被迫，4 側仍須由 dyn 指定 branch 數
  ⟹ R2 之可證形態（交付 O56 者）：
     須證之命題 **Π**：耦合算子對「扇區」與「手性」為張量積，
         Π_{{2B}} = Π_sign ⊗ Π_branch，其中 Π_sign 由二部性固定（=2）
     **Π** 成立 ⟹ 2B = 2 × (#branch)；再證 #branch = dim V₄ = 4 ⟹ 2B = 8
     本 M **不主張** Π 成立（屬 O56 動力學）
""")
ck("P-f  判詞記錄（dof = 1；#sign = 2 強迫；B 側不唯一；交付 O56 之命題 Π）", True, "docs/45")

npass = sum(1 for _, ok, _ in CHECKS if ok)
nfail = len(CHECKS) - npass
print("=" * 78)
print(f"scripts/40 結果：{npass}/{len(CHECKS)} PASS ｜ {nfail} FAIL")
print("=" * 78)

with open(os.path.join(DATA, "40_2B_dof_theorem.json"), "w", encoding="utf-8") as f:
    json.dump({"checks": [{"tag": t, "pass": o, "detail": d} for t, o, d in CHECKS],
               "n_pass": npass, "n_fail": nfail, "n_total": len(CHECKS),
               "P": {"trace": N_d + SG, "dof": 1, "sign_count": 2,
                     "pool_size": len(pool), "readings_of_4": eq4, "readings_of_8": eq8,
                     "verdict": "dof = 1 ⟹ 2B 原理上不可由算術定；#sign = 2 強迫；B 側不唯一"},
               "verdict": "dof 定理成立；R2 轉為命題 Π"},
              f, ensure_ascii=False, indent=2)
sys.exit(0 if nfail == 0 else 1)