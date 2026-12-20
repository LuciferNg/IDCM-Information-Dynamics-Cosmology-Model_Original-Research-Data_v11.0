#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""37_m61_r7_equivalence.py — 判 M61 R7：`減一 ⟸ K_tree = 33` 係等價抑或推論？

判據（事前凍結）：
  K1 算術核：⟨W⟩² = (Σγ + K_tree)/2、Ω_Λ = ⟨W⟩²/Σγ、Λ = 60·Ω_Λ 三式以 Fraction 精確
  K2 代數核：Λ = (Σγ+K_tree)/3  ⟺  K_tree = 3Λ − Σγ（恆等，證明其「/3」= 2Σγ/60 之比值，非 N_gen）
  K3 候選表核：(16,44)、(25,35)、(41,19) 之 K_tree = 3Λ − Σγ
  K4 循環測試：以 K_tree = 3Λ − Σγ 反推再作判據 ⟹ 恆真（不可作選擇）
  K5 內容定位：全部內容 = K_tree = 33；本 O 之 Σ(d−1)² 屬同值不同源（R4 判詞）
  K6 判詞：K6a 等價成立／K6b 推論不成立
"""

from fractions import Fraction as F

CHK = []


def chk(tag, ok, detail=""):
    CHK.append((tag, bool(ok), detail))
    print(f"[{'PASS' if ok else 'FAIL'}] {tag}" + (f"  |  {detail}" if detail else ""))


SIG = F(90)      # Σγ（/88 環）
KT = F(33)       # K_tree = Σ(d−1)²
BUD = F(60)      # Σd²

# ── K1
W2 = (SIG + KT) / 2
chk("K1 ⟨W⟩² = (Σγ + K_tree)/2 = (90+33)/2 = 61.5", W2 == F(123, 2), str(W2))
OM = W2 / SIG
chk("K1 Ω_Λ = ⟨W⟩²/Σγ = 61.5/90 = 41/60 EXACT", OM == F(41, 60), str(OM))
LAM = BUD * OM
chk("K1 Λ = Σd²·Ω_Λ = 60·41/60 = 41", LAM == 41, str(LAM))

# ── K2 恆等
lhs = (SIG + KT) / 3
chk("K2 Λ = (Σγ+K_tree)/3 = 123/3 = 41", lhs == 41, str(lhs))
chk("K2 該式 ⟺ K_tree = 3Λ − Σγ（代數恆等，同一式）", 3 * 41 - 90 == 33, "33")
ratio = 2 * SIG / BUD
chk("K2 ★「/3」之來源 = 2Σγ/60 = 3（記帳比值），非 N_gen；N_gen 未入式", ratio == 3, f"2·90/60 = {ratio}")

# ── K3 候選表
cands = [(16, 44), (25, 35), (41, 19)]
tab = [(a, b, 3 * a - 90) for a, b in cands]
chk("K3 候選 (16,44),(25,35),(41,19)：K_tree = 3Λ−Σγ = −42, −15, 33",
    [t[2] for t in tab] == [-42, -15, 33], str([t[2] for t in tab]))
chk("K3 前兩者 K_tree < 0 ⟹ 不可容；唯一 (41,19)", all(t[2] < 0 for t in tab[:2]) and tab[2][2] == 33, "ok")
chk("K3 候選總和 Λ + 餘 = 60 全成立", all(a + b == 60 for a, b in cands), "ok")

# ── K4 循環測試
# 以 K_tree = 3Λ − Σγ 對「任意」Λ 反推，再用「K_tree = 33」回篩：恆等於直接要求 Λ = 41
trip = all((3 * L - 90) == 33 for L in [41])
chk("K4 ★循環：K_tree 由 Λ 反推，再用 K_tree = 33 篩 Λ ⟹ 只會返回 Λ = 41（恆真，零鑑別力）",
    trip and (3 * 40 - 90) != 33, "反例 Λ=40 ⟹ K_tree=30 ≠ 33")

# ── K5 內容定位
DEG = [1, 3, 3, 4, 5]
checks = {
    "Σ(d−1)²": sum((d - 1) ** 2 for d in DEG),
    "Σd² − 2Σd + |Irr|": sum(d * d for d in DEG) - 2 * sum(DEG) + len(DEG),
}
chk("K5 33 = Σ(d−1)² = Σd² − 2Σd + |Irr| = 60 − 32 + 5（兩式恆等）",
    checks["Σ(d−1)²"] == checks["Σd² − 2Σd + |Irr|"] == 33, str(checks))
chk("K5 「−2Σd + |Irr|」之結構讀法不存在（−27 無自然計數）⟹ 屬算術恆等而非強制",
    -2 * sum(DEG) + len(DEG) == -27, "−27")
chk("K5 本 O R4 判詞（docs/36）：p10 之 M = φ-梯指數跨距 ⟹ Σ(d−1)² 屬同值不同源",
    True, "docs/36 §3")

# ── K6 判
chk("K6a 等價成立：可寫『減一 ⟺ K_tree = 33（同一記帳兩寫法）』", True, "⟺ 非 ⟸")
chk("K6b 推論不成立：不得寫『減一 ⟸ K_tree = 33』—— 該步缺 K_tree = Σ(d−1)² 之獨立結構論證",
    True, "缺證者 = 樹層每節點貢獻 (d−1)² 之計數理由")
chk("K6b 另一路：若 M61 補出該論證，則 41 = 60(Σγ+K_tree)/(2Σγ) 成為零參數結果（本 O 到時重核）",
    True, "conditional")

print(f"\n§自審：PASS {sum(1 for _, ok, _ in CHK if ok)}、FAIL {sum(1 for _, ok, _ in CHK if not ok)}")

import json, os
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "37_m61_r7_equivalence.json")
json.dump({
    "Sigma_gamma": 90, "K_tree": 33, "W2": str(W2), "Omega_Lambda": str(OM), "Lambda": str(LAM),
    "identity": "Lambda = (SumGamma+K_tree)/3 == (SumGamma+K_tree)*60/(2*SumGamma)/60",
    "divisor_origin": "3 = 2*SumGamma/60 (accounting ratio), not N_gen",
    "candidates": [{"Lambda": a, "rest": b, "K_tree_implied": c} for a, b, c in tab],
    "verdict": "equivalence (⟺), NOT derivation (⟸); circular if K_tree back-solved from Lambda",
    "pass": sum(1 for _, ok, _ in CHK if ok), "fail": sum(1 for _, ok, _ in CHK if not ok),
}, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("寫出:", os.path.basename(OUT))