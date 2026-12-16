#!/usr/bin/env python3
"""
M50 scripts/35 — R34：h21 = 98 之橋 —— 系統性檢定（證偽優先）
問題：R25 發現 Σ_{i<j} d_i d_j = 98 = h21（O211 零輸入結果）。
      但單點吻合唔構成證據。判法：
  ① 若橋係【系統性】，則 h11 = 36 亦應可由同一族 A₅ 統計量給出
  ② 若 36 無自然來源 ⟹ 單點巧合 ⟹ 降級
  ③ 並算先驗密度：電池中有幾多個值落於目標窗 [30, 140]
判準依 docs/64_r34_prereg.md。
"""
from fractions import Fraction as Fr
import itertools
import json
import os

ok = True


def gate(name, cond, extra=""):
    global ok
    ok = ok and bool(cond)
    print(f"[{'PASS' if cond else 'FAIL'}] {name}" + (f"  | {extra}" if extra else ""))


LAB = ["1", "3", "3'", "4", "5"]
D = [1, 3, 3, 4, 5]
G = 60
CLASS_SIZES = [1, 15, 20, 12, 12]      # R29 機核
FIVE = 24                              # R29 機核（5-cycle 數）
THREE = 20                             # 3-cycles
DOUBLE = 15                            # double transpositions

print("=" * 86)
print("§Y1  電池：單量正典統計量（無序、單一運算；避免 R19 之複合飽和）")
print("=" * 86)
BAT = {
    "|G|": G,
    "|G|/2": G // 2,
    "r（irrep 數）": len(D),
    "Σd": sum(D),
    "Σd²": sum(d * d for d in D),
    "Σd³": sum(d ** 3 for d in D),
    "Σd(d−1)": sum(d * (d - 1) for d in D),
    "Σ(d−1)": sum(d - 1 for d in D),
    "Σ(d−1)²": sum((d - 1) ** 2 for d in D),
    "Σ_{i<j} d_i d_j": sum(D[i] * D[j] for i in range(5) for j in range(i + 1, 5)),
    "Σ_{i<j}(d_i+d_j)": sum(D[i] + D[j] for i in range(5) for j in range(i + 1, 5)),
    "Σ_{i≠j} d_i d_j": sum(D[i] * D[j] for i in range(5) for j in range(5) if i != j),
    "(max d)²": max(D) ** 2,
    "(max d)·Σd": max(D) * sum(D),
    "Π d_i": 1 * 3 * 3 * 4 * 5,
    "r·Σd": len(D) * sum(D),
    "(Σd)²": sum(D) ** 2,
    "#5-cycles": FIVE,
    "#3-cycles": THREE,
    "#double-transpositions": DOUBLE,
    "Σ|C|²": sum(c * c for c in CLASS_SIZES),
    "Σ_i d_i·d_i(d_i−1)": sum(d * d * (d - 1) for d in D),
    "Σd²/r": sum(d * d for d in D) // len(D),
}
for k, v in BAT.items():
    print(f"  {k:26s} = {v}")

print()
print("=" * 86)
print("§Y2  目標對撞（h11 = 36、h21 = 98、其和 = 134、Euler χ = −124）")
print("=" * 86)
TARGETS = {"h11": 36, "h21": 98, "h11+h21": 134}
for nm, t in TARGETS.items():
    hits = [k for k, v in BAT.items() if v == t]
    print(f"  {nm:10s} = {t:4d}   ← {'、'.join(hits) if hits else '【無命中】'}")
gate("Y2.1 h21 = 98 有命中（Σ_{i<j} d_i d_j）", any(v == 98 for v in BAT.values()))
gate("Y2.2 h11 = 36 【無單量命中】⟹ 橋唔係系統性", not any(v == 36 for v in BAT.values()))
print(f"  註：36 = {G} − {FIVE} = |G| − #5-cycle ⟹ 需【兩量相減】（複合），非單量")

print()
print("=" * 86)
print("§Y3  先驗密度：電池中有幾多值落於目標窗 [30, 140]")
print("=" * 86)
vals = sorted(set(BAT.values()))
inwin = [v for v in vals if 30 <= v <= 140]
print(f"  電池相異值（{len(vals)} 個）：{vals}")
print(f"  落於 [30, 140] 者：{inwin}（{len(inwin)} 個）")
p = (len(inwin) / len(vals)) ** 2
print(f"  ⟹ 兩個目標同時落窗之粗略先驗 ≈ ({len(inwin)}/{len(vals)})² = {p:.3f}")
gate("Y3.1 目標窗密度不低 ⟹ 單點命中證據力弱（先驗 ≥ 10%）",
     p >= 0.10, f"{p:.3f}（7/21 × 7/21）")

print()
print("=" * 86)
print("§Y4  判詞")
print("=" * 86)
print("  ① h21 = 98 有單量命中（Σ_{i<j} d_i d_j）—— 但該量係 (Σd, Σd²) = (16, 60) 之恆等函數")
print("     ⟹ 「98」實際只係「Σd = 16 且 Σd² = 60」之重述，與 R23 之 16 同級")
print("  ② h11 = 36 【無單量命中】（只可由 |G| − #5-cycle 之複合給出）")
print("     ⟹ 若 h11/h21 對應係系統性，則 36 亦應有自然來源 ⟹ 事實相反")
print("  ③ 先驗密度 ≈ {:.3f} ⟹ 單點吻合之證據力弱".format(p))
print("  ⟹ 【判：h21 = 98 之橋降級為 coincidence；且其結構源屬 O211 ⟹ 依紀律只可 register 發還】")
print("  ※ 敍述，不作 gate")

print()
print("=" * 86)
print(f"TOTAL: {'PASS' if ok else 'FAIL'}")
print("=" * 86)

out = {
    "schema": "m50/35_r34_h21_bridge_test",
    "prereg": "docs/64_r34_prereg.md",
    "battery": BAT,
    "targets": TARGETS,
    "h21_hits": [k for k, v in BAT.items() if v == 98],
    "h11_hits": [k for k, v in BAT.items() if v == 36],
    "window": {"range": [30, 140], "in": inwin, "n_distinct": len(vals), "prior_sq": p},
    "verdict": ("h21 = 98 has a single-quantity hit (sum of unordered pair products), but that quantity is an "
                "identity function of (Sum d, Sum d^2) = (16, 60), so '98' is merely a restatement of Sigma d = 16. "
                "h11 = 36 has NO single-quantity hit (only the composite |G| - #5cycles). If the h11/h21 correspondence "
                "were systematic, 36 should also have a natural origin. Prior density for the target window is about "
                f"{p:.2f}, so the single-point match is weak evidence: the bridge is downgraded to coincidence, and its "
                "structural source belongs to O211 (register handoff only, no derivation here)."),
    "total": "PASS" if ok else "FAIL",
}
os.makedirs("data", exist_ok=True)
with open("data/35_r34_h21_bridge_test.json", "w") as fh:
    json.dump(out, fh, indent=1, ensure_ascii=False)
print("data/35_r34_h21_bridge_test.json written")
raise SystemExit(0 if ok else 1)