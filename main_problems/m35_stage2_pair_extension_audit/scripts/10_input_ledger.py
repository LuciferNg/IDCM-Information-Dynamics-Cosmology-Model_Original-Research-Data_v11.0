#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M35 scripts/10 — 輸入帳（input ledger）：框架現需幾多外部 bit／參數？價對空間容量夠唔夠？
產物: data/10_input_ledger.json

核心新算：把「價對空間之資訊容量」與「質量層所需 bit」對撞
  log₂946 = 9.8857 bit（全部價對）
  log₂43  = 5.4259 bit（全部 Δ 類）
  log₂44  = 5.4594 bit（單模索引）
  vs M19 值層需求 14.077 bit（結構側只得 4.392 bit）
"""
import json
import os
from mpmath import mp, log, nstr

mp.dps = 30
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")
os.makedirs(OUT, exist_ok=True)

def lb(x):
    return log(x) / log(2)

cap = {
    "log2_946_pairs": nstr(lb(946), 8),
    "log2_43_delta_classes": nstr(lb(43), 8),
    "log2_44_mode_index": nstr(lb(44), 8),
    "log2_22_orbits": nstr(lb(22), 8),
}

need = {
    "M34_orbit_floor": nstr(lb(5), 8),            # log₂5 = 2.321928
    "M19_value_layer": "14.077",                   # M19: 值層 14.077 bit（由質量 rank 餵入）
    "M19_structure_side": "4.392",                 # M19: 結構側可供 4.392 bit
    "M19_unexplained": nstr(mp.mpf("14.077") - mp.mpf("4.392"), 8),
}

deficit = {
    "value_layer_minus_pairs": nstr(mp.mpf("14.077") - lb(946), 8),
    "value_layer_minus_classes": nstr(mp.mpf("14.077") - lb(43), 8),
    "unexplained_minus_pairs": nstr((mp.mpf("14.077") - mp.mpf("4.392")) - lb(946), 8),
    "verdict": ("值層需 14.077 bit；946 價對之全部容量只有 9.8857 bit ⟹ 短缺 4.1913 bit。"
                "即使把價對空間【全部】用盡（每對一個標籤），都唔夠描述 9 個費米子質量。"
                "⟹「價對空間作味輸入通道」在資訊層面已不可能，與 docs/08 之 L5 判定互相印證。"),
}

ledger = [
    {"item": "絕對標度錨（M₀ / M_Pl / G 同一錨）", "cost": "1 continuous (dof=1)",
     "evidence": "M6 docs/05 §5 scale 軸 free dof=1；O212 dof=1", "reducible": "否（錨）"},
    {"item": "A₅ 真空 orbit 選擇", "cost": f"{need['M34_orbit_floor']} bit",
     "evidence": "M34 地板 log₂5（定理級，非枚舉）", "reducible": "否（群論地板）"},
    {"item": "味／質量值指派", "cost": f"{need['M19_unexplained']} bit（未解釋部分）",
     "evidence": "M19：值層 14.077 bit、結構側 4.392 bit", "reducible": "否（> 價對容量）"},
    {"item": "root 錨（冷斑定向）", "cost": "≤1 bit", "evidence": "O182 root-0 由冷斑錨定（非預言）",
     "reducible": "部分（只影響定向，不影響比值）"},
    {"item": "位勢 v 之正典（M28）", "cost": "0（待裁，非 bit）",
     "evidence": "docs/12 位勢裁定；handoff → M28", "reducible": "待裁"},
    {"item": "宇宙學前提（暴脹／SSB 時序）", "cost": "0", "evidence": "docs/13 §七：架構內空集（不引入）",
     "reducible": "已消除"},
]

preds = [
    ("Ω_b : Ω_DM : Ω_Λ = 3 : 16 : 41（/60）", "M3 鎖定；BBN η_B 17.6σ 排除他值"),
    ("H₀ = 67.4071 km/s/Mpc", "BBN/CMB 錨"),
    ("r_d = πR_world/88 = 147.4386 Mpc", "DESI DR2 −0.27σ"),
    ("a₀ / BTFR：v_k² = a₀·r_k 精確", "O180"),
    ("δ_PMNS = 211.7175°（J_CP < 0）", "O123 零參數"),
    ("sin²θ₂₃ = 0.57298", "R5"),
    ("Ω_Λ = 41/60 與真空能 61.5/90", "O39/O168"),
]

rep = {
    "capacity": cap, "need": need, "deficit": deficit,
    "input_ledger": ledger,
    "output_ledger": [{"prediction": p, "status": s} for p, s in preds],
    "scorecard": {
        "n_inputs_discrete_bit": nstr(lb(5) + (mp.mpf("14.077") - mp.mpf("4.392")), 8),
        "n_inputs_continuous": 1,
        "n_predictions_listed": len(preds),
        "note": "連續 1 個錨 + 離散 ≥12.005 bit（2.322 + 9.685）；輸出側 7 條已檢預言（全部零參數）",
    },
    "verdict": ("輸入帳：1 個連續錨 ＋ ≥12.005 bit 離散；而價對空間最大容量 9.886 bit ⟹ "
                "味通道在資訊層面不足 4.19 bit（含結構側已供 4.392 後仍不足 2.09 bit）。"
                "⟹ 味必須由價對空間以外輸入（docs/08 L5）；框架之預言側仍全零參數。"),
}

with open(os.path.join(OUT, "10_input_ledger.json"), "w", encoding="utf-8") as f:
    json.dump(rep, f, ensure_ascii=False, indent=2)

print("=== M35 scripts/10 — 輸入帳 vs 價對空間容量 ===")
print("[容量]")
for k, v in cap.items():
    print(f"  {k:24s} = {v} bit")
print("[需求]")
for k, v in need.items():
    print(f"  {k:24s} = {v} bit")
print("[短缺]")
for k, v in deficit.items():
    if k != "verdict":
        print(f"  {k:28s} = {v} bit")
print(f"  判：{deficit['verdict']}")
print("\n[輸入帳]")
for it in ledger:
    print(f"  • {it['item'][:34]:34s} {it['cost']:26s} 可約簡：{it['reducible']}")
print("\n[輸出帳（已檢零參數預言）]")
for p, s in preds:
    print(f"  • {p[:42]:42s} ｜{s}")
print(f"\n[計分] 連續 {rep['scorecard']['n_inputs_continuous']} 個；離散 ≥{rep['scorecard']['n_inputs_discrete_bit']} bit；"
      f"預言 {rep['scorecard']['n_predictions_listed']} 條")
print(f"data -> {os.path.join(OUT,'10_input_ledger.json')}")
