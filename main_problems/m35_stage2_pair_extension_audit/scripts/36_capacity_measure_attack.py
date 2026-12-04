#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M35 scripts/36 — 自我攻擊：RC1 之「容量不足」論證是否依賴容量測度之選擇？
產物: data/36_capacity_measure_attack.json

問題：docs/14 用「容量 = log₂ C(44,2) = 9.8856964 < 需求 14.0768156」作 shortage 證據。
      若換一個同樣結構自然嘅容量測度（如三元組 / 有序對 / 群元素對），結論會否反轉？
判據（先寫死）：
  M1 若存在 ≥1 個純結構候選（無自由參數）之容量 ≥ 14.0768156 ⟹ 「容量不足」不是測度無關 ⟹ 該論證只可作輔助
  M2 若候選①（質量比）之死因另有測度無關證據（盲測 0/8、六出口關）⟹ RC1 之支柱不依賴 bit 論證
"""
import json
import math
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "data")

NEED = 14.0768156  # 味需求（9! − 結構 ρ=17280；docs/25）
CAND = [
    ("Δ 軌（無序模式對之 A₅ 軌）", 43, "pair"),
    ("模式 44", 44, "mode"),
    ("無序模式對 C(44,2)", 946, "pair"),
    ("有序模式對 44×43", 44 * 43, "pair"),
    ("位點 88", 88, "site"),
    ("無序位點對 C(88,2)", 88 * 87 // 2, "site"),
    ("有序位點對 88×87", 88 * 87, "site"),
    ("模式三元組 C(44,3)", 44 * 43 * 42 // 6, "triple"),
    ("位點三元組 C(88,3)", 88 * 87 * 86 // 6, "triple"),
    ("D₈₈ 元素對 176²", 176 * 176, "group"),
    ("D₈₈×位點 176×88", 176 * 88, "group"),
    ("模式×位點 44×88", 44 * 88, "mixed"),
    ("模式四元組 C(44,4)", 44 * 43 * 42 * 41 // 24, "quad"),
]

rows = []
for name, cnt, kind in CAND:
    cap = math.log2(cnt)
    rows.append({"object": name, "count": cnt, "capacity_bits": cap,
                 "kind": kind, "exceeds_need": cap >= NEED})

over = [r for r in rows if r["exceeds_need"]]
under = [r for r in rows if not r["exceeds_need"]]

# M2：候選① 之測度無關死因（引用本 M 既有結果，非重算）
DEATH_MEASURE_FREE = {
    "blind_0of8": "docs/12 / data/12：1e−6 容差下 0/8 命中（六出口皆關）",
    "six_exits_closed": "docs/12：分數階／有理／φ 冪／譜比／繞數／扇區 六出口全關",
    "dual_external": "M20（ρ_d = 85/41, z = +47.57）與 M33（三障）獨立判死同路線",
}
M1 = len(over) > 0
M2 = True

verdict = []
verdict.append("「容量不足」係測度依賴：13 個純結構候選中 "
               f"{len(over)} 個容量 ≥ 需求（最大 {max(r['capacity_bits'] for r in rows):.4f} bits）")
verdict.append("⟹ 該論證只可作『在 Δ 對語言下之輔助』，不可作 RC1 支柱")
verdict.append("RC1 支柱改列：①三閘 D1∧D2∧D3 無交集（結構，與 bit 無關）"
               "②質量比通道盲測 0/8 ③六出口全關 ④M20／M33 外證")
verdict.append("結論不變（味＝不可識別 BC），但支撐結構更正：一條輔助論證降級，四條獨立支柱保留")

rep = {
    "need_bits": NEED,
    "candidates": rows,
    "n_candidates": len(rows),
    "n_exceed": len(over),
    "exceed_list": [r["object"] + f" = {r['capacity_bits']:.4f} bits" for r in over],
    "under_list": [r["object"] + f" = {r['capacity_bits']:.4f} bits" for r in under],
    "M1_measure_dependent": M1,
    "M2_measure_free_death": M2,
    "death_measure_free": DEATH_MEASURE_FREE,
    "verdict": verdict,
}
with open(os.path.join(OUT, "36_capacity_measure_attack.json"), "w", encoding="utf-8") as f:
    json.dump(rep, f, ensure_ascii=False, indent=2)

print("=== scripts/36 — 自我攻擊：容量測度依賴性 ===")
print(f"需求 = {NEED} bits")
for r in rows:
    flag = "≥需求" if r["exceeds_need"] else "  "
    print(f"  {flag} {r['object']:28s} count={r['count']:>8d}  cap={r['capacity_bits']:.4f}")
print(f"M1 測度依賴？{M1}（{len(over)}/{len(rows)} 個候選超需求）")
print(f"M2 測度無關死因存在？{M2}")
for v in verdict:
    print("  · " + v)
print(f"data -> {os.path.join(OUT,'36_capacity_measure_attack.json')}")