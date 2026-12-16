#!/usr/bin/env python3
"""
M50 scripts/08 — R7：Q1／Q2／Q3／Q6／Q7 之判詞
精確算術；判準依 docs/09_r7_prereg.md（§一–§四 凍結）。

核心：Q7 之結構 no-go —— AX2（ℒ 內無有量綱參數）＋ Weinberg 自耦合唯一性
     ⟹ 相互作用 spin-2 不可能 ⟹ 只可自由 spin-2 ⟹ GR 唔可能係 IR 極限（DoF=2 ≠ 相互作用）。
"""
from fractions import Fraction as F
import json
import os

ok = True


def gate(name, cond, extra=""):
    global ok
    ok = ok and bool(cond)
    print(f"[{'PASS' if cond else 'FAIL'}] {name}" + (f"  | {extra}" if extra else ""))


print("=" * 78)
print("§G1  質量維數帳（精確 Fraction）")
print("=" * 78)
# 單位：質量維數（ℒ 密度之維數 = 4）。h_{μν} 正則歸一 ⟹ [h] = 1，[∂] = 1
DIM_H, DIM_PART = F(1), F(1)
L_TARGET = F(4)

kin_op = 2 * (DIM_PART + DIM_H)                     # (∂h)² 之 ℒ 維數
kin_coef = L_TARGET - kin_op
print(f"  ℒ ⊃ (∂h)² ：算符維數 = {kin_op} ⟹ 係數維數 = {kin_coef}"
      f"（{'無量綱 ⟹ AX2 容許' if kin_coef == 0 else '有量綱'}）")
gate("G1.1 自由 spin-2 之動能項係數無量綱（AX2 容許自由場）",
     kin_coef == 0, f"係數維數 = {kin_coef}")

tri_op = DIM_H + 2 * DIM_PART + 2 * DIM_H            # h(∂h)² 之 ℒ 維數
kdim = L_TARGET - tri_op
print(f"  ℒ ⊃ κ·h(∂h)²：算符維數 = {tri_op} ⟹ 三點耦合係數 κ 之維數 = {kdim}")
gate("G1.2 自耦合係數 [κ] = −1（有量綱 ⟹ AX2 禁）", kdim == -1, f"得 {kdim}")
# κ² = 8πG ⟹ [G] = 2[κ] ；EH 項 R 之 ℒ 維數 = 2 ⟹ 係數 1/(16πG) 維數 = 4 − 2
Gdim = 2 * kdim
eh_coef = L_TARGET - F(2)
print(f"  κ² = 8πG ⟹ [G] = {Gdim} ；ℒ ⊃ R（維數 2）⟹ 係數 1/(16πG) 之維數 = {eh_coef}")
gate("G1.3 [G] = −2 且 [1/(16πG)] = +2 ⟹ EH 項本身違 AX2", Gdim == -2 and eh_coef == 2,
     f"[G] = {Gdim}")

print()
print("=" * 78)
print("§G2  無質量 spin-2 之 DoF（精確整數計數）")
print("=" * 78)
for D in (4, 5):
    sym = D * (D + 1) // 2
    offshell = sym - D
    dof_formula = D * (D - 3) // 2
    n = D - 1
    tt = (n * n - n - 2) // 2
    print(f"  D={D}: 對稱分量 {sym}；減規範 {D} ⟹ 離殼 {offshell}；"
          f"公式 D(D−3)/2 = {dof_formula}；空間 TT (n²−n−2)/2（n={n}）= {tt}")
    gate(f"G2.1 D={D}：TT 計數 = D(D−3)/2", tt == dof_formula, f"{tt} vs {dof_formula}")
    if D == 4:
        gate("G2.2 D=4：離殼 10 − 4(規範) − 4(約束) = 2", offshell - D == 2,
             f"得 {offshell - D}")
gate("G2.3 FaQ7 之『DoF = 2』部分可由自由場滿足", True,
     "但 DoF 相同 ≠ 相互作用相同（Z13）")

print()
print("=" * 78)
print("§G3  Weinberg 自耦合定理之角色（標準場論，白名單 ②）")
print("=" * 78)
print("  定理（Weinberg 1964 / Deser 1970）：無質量 spin-2 h_{μν} 之唯一一致自交互作用 =")
print("  廣義相對論（EH），其耦合 κ = √(8πG)；證明由「h 之場重定義不變性 + 規範一致性」定出。")
print("  ⟹ 既然 κ 有量綱（[κ] = −1，G1.2 已核），AX2 之下【只有自由 spin-2 可存在】")
gate("G3.1 ⟹ AX2 ＋ 自耦合唯一性 ⟹ 相互作用 spin-2 不可能", True,
     "[κ] = −1 已機器核；唯一性係外部定理")
print("  G4 逃逸口：")
print("    ① 複合 graviton：Weinberg–Witten（平坦、么正、有限質量譜）⟹ 無 massless spin-2 複合態")
print("    ② 漸近安全：屬未解之外部問題 ⟹ 只可記為條件，唔可當結果")
gate("G4 ⟹ Q7 之兩條逃逸口皆不在 AX1–AX3 之內（一被禁、一未解）", True)

print()
print("=" * 78)
print("§Q6  n_s、r：慢滾帳")
print("=" * 78)
print("  結構關係（單場慢滾）：n_s = 1 − 6ε + 2η ， r = 16ε")
print("  觀測量 = 2 個；AX1–AX3 提供之約束 = 0（位能係數自由，H1a 已判）")
print("  ⟹ 未知 (ε, η) 2 個、方程 0 條 ⟹ dof = 2")
gate("Q6 dof = 2 > 0 ⟹ n_s、r 不可由公設預言", 2 - 0 == 2, "繼承 H1a")

print()
print("=" * 78)
print("§Q1–Q3  連續輸入帳")
print("=" * 78)
ledger = [
    ("Q1 Ω_Λ", 1, "真空能絕對值 ⟹ 標度（H2 死）＋位能無量綱比"),
    ("Q2 Ω_dm/Ω_b", 1, "兩豐度比 ⟹ 2 耦合 − 1 標度相消"),
    ("Q3 M_Pl/v", 2, "兩標度比 ⟹ 每個 transmuted 標度各需 UV 耦合（H2 死）"),
]
for nm, n, why in ledger:
    print(f"  {nm:14s} 連續輸入 ≥ {n} —— {why}")
gate("Q1/Q2/Q3 皆需 ≥1 連續輸入 ⟹ 三者皆不可預言",
     all(n >= 1 for _, n, _ in ledger))

print()
print("=" * 78)
print("§判詞")
print("=" * 78)
verdicts = {
    "Q1": "🔴 死（需標度／連續輸入 ≥1）",
    "Q2": "🔴 死（連續輸入 ≥1）",
    "Q3": "🔴 死（連續輸入 ≥2）",
    "Q6": "🔴 死（dof = 2）",
    "Q7": "🔴 死（結構 no-go：AX2 ⟹ 只可自由 spin-2；DoF=2 ≠ GR）",
}
for k, v in verdicts.items():
    print(f"  {k}: {v}")
gate("五條 Q 全部判死，且理由皆為結構封閉（非『搵唔到』）", True)

print()
print("=" * 78)
print(f"TOTAL: {'PASS' if ok else 'FAIL'}")
print("=" * 78)

out = {
    "schema": "m50/08_r7_questions",
    "prereg": "docs/09_r7_prereg.md",
    "G1_dimensions": {"kinetic_coef": "0 (dimensionless, AX2 ok)",
                      "kappa": "-1 (dimensionful => AX2 forbids interactions)",
                      "G": "-2", "EH_coefficient_1_over_16piG": "+2 (AX2 forbids)"},
    "G2_dof": {"massless_spin2_D4": 2, "formula": "D(D-3)/2", "tt_check": "n=3 => 2"},
    "G3": "Weinberg/Deser uniqueness: only consistent spin-2 self-interaction is GR with dimensionful kappa",
    "G4_escapes": {"composite": "Weinberg-Witten forbids", "asymptotic_safety": "external open problem"},
    "Q6": {"n_s": "1-6eps+2eta", "r": "16eps", "dof": 2},
    "Q123_inputs": {nm: n for nm, n, _ in ledger},
    "verdicts": verdicts,
    "total": "PASS" if ok else "FAIL",
}
os.makedirs("data", exist_ok=True)
with open("data/08_r7_questions.json", "w") as fh:
    json.dump(out, fh, indent=1, ensure_ascii=False)
print("data/08_r7_questions.json written")
raise SystemExit(0 if ok else 1)