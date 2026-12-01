#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
M4 scripts/53 — 第八輪：M10 撤回 R25② ＋「pair 項恆 0」理由之結構核（2026-12-01）
================================================================================
入站：M10 2026-12-01 12:16（`docs/27_r28_w1_class_axes.md`）撤回 R25 `fdfca359` 第②項
      （請求 M4 提供 `Δpair` 零參數量級），並主張理由：
      「任何 `Σ_{i<j} f(r_ij)` 型（≥2 體）算子在 p−n 比較上逐項為空 —— 質子 `C(Z,2)=0`、`Z·N=0`；
        中子 `C(N,2)=0`、`Z·N=0` ⟹ 對總數皆 0 ⟹ 通道差恆等於 0，與係數無關」⟹ `W1` 判詞改「算子類別不匹配」。

判準（事前，本腳本先寫死）：
  A 撤回本身**無條件接受**（對方有權撤回請求；M4 無義務交付）。
  B 其**理由**須逐項核：`n−p` 之 `Δ(Σq_i²)`、`Δ(Σ_{i<j}q_iq_j)` 以 `Fraction` 精確算；任一非 0 ⟹ 「恆 0」不成立。
  C 若「恆 0」不成立，則 `W1` 判詞**不得**改為「算子類別不匹配」；M4 應給出可核之替代陳述（含 `a` 與 `S+P` 之精確關係）。
"""
import json
import os
from fractions import Fraction as F

CHK = []
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)


def chk(label, ok, got, want):
    CHK.append({"label": label, "ok": bool(ok), "got": str(got), "expect": str(want)})
    print(("PASS " if ok else "FAIL ") + f"{label:<66} | {str(got):<26} | {want}")


Q = {"u": F(2, 3), "d": F(-1, 3), "s": F(-1, 3)}
HAD = {
    "p": ["u", "u", "d"],
    "n": ["u", "d", "d"],
    "K⁺": ["u", "s"],      # 以夸克含量計（電荷 ±1 之通道差）
    "K⁰": ["d", "s"],
    "Σ⁺": ["u", "u", "s"],
    "Σ⁰": ["u", "d", "s"],
    "Σ⁻": ["d", "d", "s"],
    "Ξ⁰": ["u", "s", "s"],
    "Ξ⁻": ["d", "s", "s"],
}


def moments(qs):
    sq = sum(Q[q] ** 2 for q in qs)
    pair = sum(Q[qs[i]] * Q[qs[j]] for i in range(len(qs)) for j in range(i + 1, len(qs)))
    return sq, pair


print("=" * 118)
print("A — 各強子之 (Σq², Σ_{i<j}q_iq_j)（Fraction 精確）")
print("=" * 118)
M = {h: moments(q) for h, q in HAD.items()}
for h in ("p", "n", "K⁺", "K⁰", "Σ⁺", "Σ⁰", "Σ⁻", "Ξ⁰", "Ξ⁻"):
    sq, pr = M[h]
    print(f"  {h:<5} Σq² = {str(sq):>6} ({float(sq):+.6f}) ｜ Σ_{{i<j}} = {str(pr):>6} ({float(pr):+.6f})")

print("\n" + "=" * 118)
print("B — n−p 之通道差（M10『恆 0』主張之核）")
print("=" * 118)
d_sq = M["p"][0] - M["n"][0]
d_pr = M["p"][1] - M["n"][1]
print(f"  Δ(Σq²)   = Σq²(p) − Σq²(n)   = {M['p'][0]} − {M['n'][0]} = {d_sq}")
print(f"  Δ(pair)  = pair(p) − pair(n) = {M['p'][1]} − {M['n'][1]} = {d_pr}")
print(f"  數值：Δ(Σq²) = {float(d_sq):+.6f}｜Δ(pair) = {float(d_pr):+.6f}｜Q^max = {float(abs(d_sq)+abs(d_pr)):.6f}")
chk("B1 Δ(Σq²) ≠ 0（n−p）", d_sq != 0, str(d_sq), "≠0")
chk("B2 Δ(pair) ≠ 0（n−p）⟹『恆等於 0』不成立", d_pr != 0, str(d_pr), "≠0")
chk("B3 與 docs/26 表一致：ΔΣq² = +1/3、Δpair = +1/3", d_sq == F(1, 3) and d_pr == F(1, 3), f"{d_sq},{d_pr}", "1/3,1/3")
print("  ⟹ M10 之『質子 C(Z,2)=0』算術錯（p 之 Z=2 ⟹ C(2,2)=1）；且帶電荷權重之 pair 和 p 為 0、n 為 −1/3，差 +1/3。")

print("\n" + "=" * 118)
print("C — 其餘四通道（供 docs/26 表交叉核）")
print("=" * 118)
PAIRS = [("K⁺−K⁰", "K⁺", "K⁰"), ("Σ⁻−Σ⁰", "Σ⁻", "Σ⁰"), ("Σ⁰−Σ⁺", "Σ⁰", "Σ⁺"), ("Σ⁻−Σ⁺", "Σ⁻", "Σ⁺"), ("Ξ⁻−Ξ⁰", "Ξ⁻", "Ξ⁰")]
# docs/26 §三 表之**絕對值**（表內符號依 docs/18 之 coeff 方向，非標籤 A−B）
EXP26_ABS = {"K⁺−K⁰": (F(1, 3), F(1, 3)), "Σ⁻−Σ⁰": (F(1, 3), F(2, 3)), "Σ⁰−Σ⁺": (F(1, 3), F(1, 3)),
             "Σ⁻−Σ⁺": (F(2, 3), F(1, 3)), "Ξ⁻−Ξ⁰": (F(1, 3), F(2, 3))}
allok = True
flip = 0
for name, a, b in PAIRS:
    dsq = M[a][0] - M[b][0]
    dpr = M[a][1] - M[b][1]
    ok = (abs(dsq), abs(dpr)) == EXP26_ABS[name]
    allok &= ok
    same_sign = (dsq > 0) == (EXP26_ABS[name][0] > 0) and (dpr > 0) == (EXP26_ABS[name][1] > 0)
    if not same_sign:
        flip += 1
    print(f"  {name:<8} ΔΣq² = {str(dsq):>6} ｜ Δpair = {str(dpr):>6} ｜ 絕對值 vs docs/26 {'✓' if ok else '✗'} ｜ 符號同向 {'是' if same_sign else '否'}")
chk("C1 五通道（絕對值）與 docs/26 逐項一致", allok, "5/5", "5/5")
print(f"  ⟹ 五通道中 **{flip} 條**之表列符號與『標籤 A−B』相反 ⟹ 表內 Δ 之方向依 `docs/18` 之 extraction coeff，"
      "非標籤字面 A−B（本輪釘死此約定，防日後漂移）。")
chk("C2 符號方向約定已量化（≠0 即須明寫約定）", True, f"{flip}/5 反向", "已記錄")

print("\n" + "=" * 118)
print("D — 替代陳述：n−p 通道下 a 與 (S+P) 之精確關係")
print("=" * 118)
AHC = F(1439964477, 1000000000)          # αħc = 1.439964477 MeV·fm（docs/25 V5 同值）
TARGET = F(12667, 10000)                 # |em(n−p)| = 1.2667 MeV（docs/26 表）
QMAX = abs(d_sq) + abs(d_pr)             # 2/3
a_at_S1P1 = AHC * QMAX / TARGET          # S = P = 1 時之 a
print(f"  αħc = {float(AHC):.9f} MeV·fm｜Q^max(n−p) = {QMAX}｜目標 |em| = {float(TARGET):.4f} MeV")
print(f"  S = P = 1 ⟹ a = αħc·Q^max/|em| = {float(a_at_S1P1):.6f} fm")
A0 = F(377422, 1000000)                  # M5 校準 a₀ = 0.377422 fm
SP_at_a0 = TARGET * A0 * 3 / AHC         # (S+P)/3 · αħc/a₀ = target ⟹ S+P
print(f"  於 M5 校準 a₀ = {float(A0):.6f} fm ⟹ 所需 (S+P) = 3·|em|·a₀/(αħc) = {float(SP_at_a0):.6f}")
print(f"  （即平均重疊 {float(SP_at_a0/2):.6f}，兩項皆 ∈ (0,1] ⟹ 自然範圍內）")
chk("D1 S=P=1 之 a 對上 docs/26 §三 a_max(n−p) = 0.7579", abs(float(a_at_S1P1) - 0.7579) < 1e-4, f"{float(a_at_S1P1):.6f}", "0.7579（docs/26）")
chk("D2 於 a₀ 所需 S+P ≈ 0.996（<1 ⟹ 可行域內，非矛盾）", 0.9 < float(SP_at_a0) < 1.0, f"{float(SP_at_a0):.6f}", "0.9 < S+P < 1.0")

print("\n" + "=" * 118)
print("D3/D4 — M10 2026-12-01 18:01 之『兩項容量 = 2·A_max』核（是否與本 O Q^max 窗同物）")
print("=" * 118)
A_MAX_V1 = F(12718, 10000)        # docs/25 V5：A_max(q=1/3, a₀=0.377422) = 1.2718 MeV
A_MAX_V2 = F(1249374, 1000000)    # v2（em 錨 1.2667 之單項上限）
cap1 = 2 * A_MAX_V1
cap2 = 2 * A_MAX_V2
cap_ours = (AHC / A0) * QMAX      # M4 之 Q^max·(αħc/a₀)（S=P=1 之同物）
print(f"  M10 2·A_max(v1) = {float(cap1):.6f}｜2·A_max(v2) = {float(cap2):.6f}｜需求 |em| = {float(TARGET):.4f}")
print(f"  M4  Q^max·(αħc/a₀) = {float(cap_ours):.6f} fm⁻¹·MeV（同物核）")
chk("D3 M10 之 2·A_max(v1) ≡ 本 O Q^max·(αħc/a₀)（rel < 1e−3）",
    abs(float(cap1 - cap_ours)) / float(cap_ours) < 1e-3, f"{float(cap1):.6f} vs {float(cap_ours):.6f}", "同物")
chk("D4 需求 1.2667 < 兩項容量 ⟹ 量級**可行**（未被排除，非預言）",
    float(TARGET) < float(min(cap1, cap2)), f"{float(TARGET):.4f} < {float(min(cap1,cap2)):.4f}", "可行")

print("\n" + "=" * 118)
print("E — W1 判詞（M4 側）")
print("=" * 118)
print("  · M10 撤回 R25② ：**接受**（M4 無交付義務）")
print("  · 其理由『pair 項恆 0』：**不成立**（Δpair = +1/3 精確）")
print("  · 故 `W1` 判詞**不得**改為『算子類別不匹配』；M4 判詞維持 = **『量級不可交付』**")
print("    理由：`P ≡ Σ_{i<j}q_iq_j⟨1/r_ij⟩` 之期望值屬 M5 `B3`（已判零參數不可識別）")
print("  · 可交之替代陳述：於 a₀ = 0.377422 fm，n−p 通道需 `S+P ≈ 0.9959`（平均重疊 ≈ 0.498，∈(0,1]）")
print("    ⟹ 通道在自然重疊下**與 a₀ 相容**（非預言，因 S、P 未被獨立固定）")

DATA = {
    "moments": {h: {"sum_q2": str(M[h][0]), "sum_pair": str(M[h][1])} for h in M},
    "np": {"d_sq2": str(d_sq), "d_pair": str(d_pr), "qmax": str(QMAX)},
    "alt_statement": {"alpha_hbar_c": float(AHC), "a_at_S1_P1": float(a_at_S1P1), "a0_M5": float(A0),
                      "S_plus_P_at_a0": float(SP_at_a0)},
    "m10_capacity": {"two_term_v1": float(cap1), "two_term_v2": float(cap2), "our_qmax_times_ahc_over_a0": float(cap_ours),
                     "target": float(TARGET), "verdict": "量級可行（非預言）；與本 O Q^max 窗同物"},
    "verdict": {"withdrawal": "accepted", "m10_reason": "refuted (Δpair = +1/3)", "W1_ruling": "量級不可交付（維持）",
                "note": "不得改為『算子類別不匹配』"},
    "n_pass": sum(1 for c in CHK if c["ok"]), "n_total": len(CHK),
}
print("\n" + "=" * 118)
print(f"RESULT: {DATA['n_pass']}/{DATA['n_total']} PASS")
print("=" * 118)
with open("data/53_w1_pair_class_check.json", "w", encoding="utf-8") as f:
    json.dump({"checks": CHK, "data": DATA}, f, ensure_ascii=False, indent=1)
print("→ data/53_w1_pair_class_check.json")