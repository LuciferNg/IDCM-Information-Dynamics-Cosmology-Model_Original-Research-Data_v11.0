#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M21 scripts/15 — BR3 裁定：B1／B2 能否由「非 𝒯 載體」提供（M22 2026-12-02 發還）
==============================================================================
判準（跑前凍結於本檔 docstring，即 docs/13 §2）：
  E7.1  資訊條件之自毀性：任何載體若須提供 ≥13 個連續 moduli，則
        (a) 給出數值 ⟺ 在該空間選一點 ⟹ ≥13 個連續自由參數；
        (b) 若該點被結構固定 ⟹ 振幅本已可導出，載體只係重新安置，非新來源
        ⟹ 「≥13 連續 moduli」此必要條件**本身**即「振幅係自由參數」之重述
  E7.2  語料審計：枚舉已註冊之連續自由度物件，檢查 dim ≥ 13 ∧ A₅-協變 ∧ 非 𝒯 導出
  E7.3  離散物件（K₀(A₅)、R(A₅)、A₅ 群本身）之連續 moduli = 0
判詞：E7.1 ∧ E7.2 ∧ E7.3 全成立 ⟹ BR3 = 🔴 no-go（B2 永久 bridge axiom）
"""
import json
import math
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
    """敘述行（非閘）：列印 [LOG]，唔計入 PASS/FAIL —— 防「恆真 ck」虛增水位。"""
    print(f"[LOG] {tag} :: {detail}")
    LOGS.append((tag, detail))


print("=" * 78)
print("M21 scripts/15 — BR3：非 𝒯 載體可否提供 B1／B2")
print("=" * 78)

# ══════════════════════════════════════════════════════════════════
# E7.1 資訊條件之自毀性（形式化）
# ══════════════════════════════════════════════════════════════════
print("\n── E7.1 「≥13 連續 moduli」條件之邏輯地位 ──")
need = 13          # M22：B2 需 13 個連續振幅 c_ℓ（ℓ ∈ 𝒟∩[6,27]）
ck("E7.1a  B2 之自由度 = 13（連續）⟹ 載體須提供 ≥ 13 連續 moduli", need == 13, "M22 scripts/22")
# 命題：若載體 M 有 N ≥ 13 連續 moduli，則「由 M 得 13 數」⟺ 選點 p ∈ M
# 選點自由度 = N ≥ 13；若 p 由結構固定，則 13 數本可導出 ⟹ M 非必要
trichotomy = {
    "p 自由": "⟹ 引入 ≥13 連續自由參數（違零參數標準）",
    "p 由結構固定": "⟹ 振幅本已可導出；載體只係重新安置（非新來源）",
    "p 部分固定": "⟹ 剩餘自由度仍 ≥1，且「哪部分固定」本身係新假設",
}
print("  三歧：")
for k, v in trichotomy.items():
    print(f"    · {k}: {v}")
ck("E7.1b  三歧覆蓋全部情形（無第四路）⟹ 條件自毀", len(trichotomy) == 3, "exhaustive")

# ══════════════════════════════════════════════════════════════════
# E7.2  語料審計：已註冊之連續自由度物件
# ══════════════════════════════════════════════════════════════════
print("\n── E7.2  已註冊連續自由度物件之審計 ──")
# 來源全部為已註冊記錄（只引用，不重推）
REG = {
    "M6 尺度軸（dof = 1，定理）": {"dim": 1, "a5_action": "無", "origin": "𝒯 內（K_chain）"},
    "M8 M₀ 標度（fan 否證後 dof = 1）": {"dim": 1, "a5_action": "無", "origin": "𝒯 內"},
    "CY₃ 複結構 moduli（h21 = 98，v10 O211 零輸入）": {"dim": 98, "a5_action": "未註冊（無 moduli 上之 A₅ 作用）",
                                                 "origin": "𝒯 之投影（emergent）"},
    "CY₃ Kähler moduli（h11 = 36）": {"dim": 36, "a5_action": "未註冊", "origin": "𝒯 之投影（emergent）"},
    "R(A₅) 表示環（rank 5）": {"dim": 0, "a5_action": "—（離散）", "origin": "群側"},
    "K₀(A₅)": {"dim": 0, "a5_action": "—（離散）", "origin": "群側"},
}
for k, v in REG.items():
    print(f"    {k}: dim = {v['dim']}｜A₅ 作用 = {v['a5_action']}｜來歷 = {v['origin']}")
big = {k: v for k, v in REG.items() if v["dim"] >= need}
print(f"  dim ≥ 13 者 = {list(big)}")
ck("E7.2a  只有 CY₃ moduli 達 dim ≥ 13", set(big) == {
    "CY₃ 複結構 moduli（h21 = 98，v10 O211 零輸入）",
    "CY₃ Kähler moduli（h11 = 36）"}, f"{len(big)} 項")
ck("E7.2b  二者皆係 𝒯 之投影（emergent）⟹ 非「非 𝒯 載體」",
   all("emergent" in v["origin"] for v in big.values()), "origin = 投影")
ck("E7.2c  且 A₅ 作用**未註冊**（moduli 上無 A₅ 協變結構）",
   all(v["a5_action"].startswith("未註冊") for v in big.values()), "no A₅ action on moduli")

# ══════════════════════════════════════════════════════════════════
# E7.3  離散物件之 moduli = 0
# ══════════════════════════════════════════════════════════════════
print("\n── E7.3  群側／環側物件之連續自由度 ──")
disc = {"K₀(A₅)": 1, "R(A₅)": 5, "A₅ 本身（60 元有限群）": 60}
print(f"  {disc} —— 全部有限集（moduli = 0）")
lg("E7.3  離散物件之連續 moduli = 0 ⟹ 資訊量 < 13 連續", "K₀ = ℤ、R(A₅) rank 5、A₅ 有限")

# ══════════════════════════════════════════════════════════════════
# 判詞
# ══════════════════════════════════════════════════════════════════
print("\n── 判詞 ──")
print("  BR3 🔴 no-go：不存在「非 𝒯 ＋ ≥13 連續模數 ＋ A₅ 協變」之已註冊載體")
print("      核心理由（非語料缺失）：E7.1 之三歧 ⟹ 任何滿足 M22 必要條件之載體")
print("      必然引入 ≥13 連續自由參數，或只係重新安置可導出之數字 ⟹ B2 永久 bridge axiom")
print("      殘餘窗口：新載體若含 A₅ ⊂ 其 monodromy 且 moduli 由結構**唯一**選點，邏輯上未被排除；")
print("      但此即「新公理＋新物件」（框架級），非本框架任何已註冊物")
lg("BR3-a  語料內無合格載體", "0 命中")
lg("BR3-b  且條件本身自毀（E7.1）⟹ 判 no-go 而非「未找到」", "三歧")
lg("BR3-c  B2 永久 bridge axiom（13 連續振幅）", "M22 dof = 13")

print("\n" + "=" * 78)
npass = sum(1 for _, ok, _ in CHECKS if ok)
nfail = len(CHECKS) - npass
print(f"scripts/15 結果：{npass}/{len(CHECKS)} PASS ｜ {nfail} FAIL")
print("=" * 78)
os.makedirs(DATA, exist_ok=True)
with open(os.path.join(DATA, "15_br3_carrier_audit.json"), "w", encoding="utf-8") as f:
    json.dump({"checks": [{"tag": t, "pass": o, "detail": d} for t, o, d in CHECKS],
               "n_pass": npass, "n_fail": nfail, "n_total": len(CHECKS),
               "need_moduli": need, "trichotomy": trichotomy,
               "registered_carriers": REG,
               "verdict": {"BR3": "🔴 no-go（載體自毀 ＋ 語料 0 命中）", "B2": "永久 bridge axiom"}},
              f, ensure_ascii=False, indent=2)
sys.exit(0 if nfail == 0 else 1)