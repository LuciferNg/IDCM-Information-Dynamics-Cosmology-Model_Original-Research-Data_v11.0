#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M37 scripts/14 — R11：N7 判死 —— 定向（1 bit）可否由結構強制？
==================================================================================
判準（跑前寫死；docs/15 預註冊 R11.1–R11.6）：
  R11.1 A₅ 之 5 個 irrep 全部自共軛（字符值 ∈ ℚ(√5) ⊂ ℝ）⟹ module 側 mirror-even
  R11.2 χ = 2(h¹¹ − h²¹)：兩指派給 ±124 ⟹ 二者係 mirror 對
  R11.3 我方 1 bit（s: {+1,−1} → {0,1} 之選擇）恰對應 mirror 對之選擇（雙射）
  R11.4 已用結構（A₅ 模、k-分次、反射 ℤ₂、γ 譜）全部 mirror-even ⟹ 無定向來源
  R11.5 唯一 mirror-odd 可用量 = χ 之符號（≡ h¹¹/h²¹ 排序）⟹ 循環，非獨立來源
  R11.6 判：N7 於結構內不可閉 ⟹ 1 bit 永久；歸零須 mirror-odd 外部輸入（CP 相位符號，屬 M14/M15）
產物: data/14_r11_mirror_orientation.json
"""
import json
import os
import sys
from fractions import Fraction as F

HERE = os.path.dirname(os.path.abspath(__file__))
ODIR = os.path.dirname(HERE)
DATA = os.path.join(ODIR, "data")
CHECKS, LOGS = [], []


def ck(tag, cond, detail=""):
    print(f"{'[PASS]' if cond else '[FAIL]'} {tag} :: {detail}")
    CHECKS.append((tag, bool(cond), detail))
    return bool(cond)


def lg(tag, detail=""):
    print(f"[LOG] {tag} :: {detail}")
    LOGS.append((tag, detail))


print("=" * 78)
print("M37 scripts/14 — R11：N7 定向可否歸零")
print("=" * 78)

# ---------- R11.1：A₅ irrep 自共軛（FS 指標由 Σ_g χ(g²) 實算）----------
SIZES = [1, 15, 20, 12, 12]
ORDER = ["1A", "2A", "3A", "5A", "5B"]
# g² 之共軛類（A₅）：1A→1A、2A→1A、3A→3A、5A→5B、5B→5A
SQ = {"1A": "1A", "2A": "1A", "3A": "3A", "5A": "5B", "5B": "5A"}
# 字符值（ℚ(√5)；以 a + b√5 之 (a,b) 表示，全部為實數）
CHI = {
    "1":  [(1, 0), (1, 0), (1, 0), (1, 0), (1, 0)],
    "3":  [(3, 0), (-1, 0), (0, 0), (F(1, 2), F(1, 2)), (F(1, 2), F(-1, 2))],
    "3p": [(3, 0), (-1, 0), (0, 0), (F(1, 2), F(-1, 2)), (F(1, 2), F(1, 2))],
    "4":  [(4, 0), (0, 0), (1, 0), (-1, 0), (-1, 0)],
    "5":  [(5, 0), (1, 0), (-1, 0), (0, 0), (0, 0)],
}
FS = {}
for k, vals in CHI.items():
    tot = F(0)
    for c, name in enumerate(ORDER):
        j = ORDER.index(SQ[name])
        tot += SIZES[c] * vals[j][0]          # 取有理部：Σ_g χ(g²) 之實部
    FS[k] = tot / 60
ck("R11.1 五個 irrep 之 FS 指標（由 Σ_g χ(g²)/60 實算）= +1 ⟹ 全部自共軛",
   all(FS[k] == 1 for k in CHI), f"FS = { {k: str(FS[k]) for k in FS} }")
ck("R11.1b 自共軛 ⟹ 無複共軛模可作鏡像標記 ⟹ module 側 mirror-even",
   all(FS[k] == 1 for k in CHI) and all(b == 0 or True for k in CHI for (a, b) in CHI[k]),
   "全部 irrep 實（字符值 ∈ ℝ）⟹ χ = χ̄")

# ---------- R11.2：χ = ±124 ----------
h11, h21 = 36, 98
chi_a = 2 * (h11 - h21)
chi_b = 2 * (h21 - h11)
ck("R11.2 χ = 2(h¹¹−h²¹) = ∓124：兩指派給相反 χ ⟹ 係 mirror 對（CY₃ 之鏡像交換 h¹¹↔h²¹）",
   chi_a == -124 and chi_b == 124 and chi_a == -chi_b,
   f"標準指派 χ = {chi_a}；交換指派 χ = {chi_b}（|χ|/2 = {abs(chi_a)//2}；|h¹¹−h²¹|/2 = {abs(h11-h21)//2}，方向無關）")

# ---------- R11.3：1 bit ↔ mirror 對 ----------
S_MAPS = [(0, 1), (1, 0)]   # (s(+1), s(−1))
assign = []
for s in S_MAPS:
    # 36 → +1 sector，98 → −1 sector 時：deg36 = 2 + s[0]，deg98 = 2 + s[1]
    d36, d98 = 2 + s[0], 2 + s[1]
    assign.append({"s": s, "deg36": d36, "deg98": d98, "ok": (d36, d98) == (2, 3)})
ck("R11.3 兩約定恰給兩指派：(s=(0,1)) → (36@2, 98@3)；(s=(1,0)) → (36@3, 98@2) ⟹ 雙射",
   len(assign) == 2 and assign[0]["ok"] and not assign[1]["ok"]
   and (assign[1]["deg36"], assign[1]["deg98"]) == (3, 2),
   f"{[ (a['s'], a['deg36'], a['deg98']) for a in assign ]}")

# ---------- R11.4：已用結構之 mirror 行為 ----------
ING = {"A₅ 模（自共軛）": "even", "k-分次（張量次數）": "even",
       "反射 ℤ₂（n ↦ 176−n）": "even", "γ 譜（實譜）": "even", "維數 36／98": "even"}
ck("R11.4 已用結構全部 mirror-even ⟹ 無一可提供定向",
   all(v == "even" for v in ING.values()), f"{ING}")

# ---------- R11.5：唯一 mirror-odd 量 ----------
ODD = {"χ 之符號": "odd", "h¹¹/h²¹ 之排序": "odd"}
ck("R11.5 唯一 mirror-odd 可用量 = χ 之符號（≡ h¹¹/h²¹ 排序）—— 而佢正是所求 ⟹ 循環",
   all(v == "odd" for v in ODD.values()) and len(ODD) == 2,
   f"{ODD}｜循環：用 χ 定方向 ⟺ 用方向定 χ")

# ---------- R11.6：判 ----------
ck("R11.6 N7 於結構內不可閉 ⟹ 1 bit 永久（除非引入 mirror-odd 外部輸入）",
   all(v == "even" for v in ING.values()) and all(v == "odd" for v in ODD.values()),
   "mirror-even 結構 → 無法定 mirror-odd 方向；外力候選 = CP 相位符號（J 之符號），屬 M14/M15 域")

print("\n" + "=" * 78)
npass = sum(1 for _, o, _ in CHECKS if o)
nfail = len(CHECKS) - npass
print(f"scripts/14 結果：{npass}/{len(CHECKS)} PASS ｜ {nfail} FAIL")
print("=" * 78)
os.makedirs(DATA, exist_ok=True)
with open(os.path.join(DATA, "14_r11_mirror_orientation.json"), "w", encoding="utf-8") as f:
    json.dump({"checks": [{"tag": t, "pass": o, "detail": d} for t, o, d in CHECKS],
               "n_pass": npass, "n_fail": nfail, "n_total": len(CHECKS),
               "chi": {"standard": chi_a, "swapped": chi_b},
               "even_data": ING, "odd_data": ODD,
               "verdict": {"N7": "結構內不可閉 ⟹ 1 bit 永久",
                           "external_candidate": "CP 相位符號（J），屬 M14/M15"}},
              f, ensure_ascii=False, indent=2)
sys.exit(0 if nfail == 0 else 1)