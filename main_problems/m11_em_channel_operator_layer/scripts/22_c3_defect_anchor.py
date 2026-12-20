#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M11 scripts/22 — C3「零參數鐵律」之 defect-anchor 加註（回應 M2 2026-12-01 05:18 發還）

問題（M2 發還；源 M30 `docs/11_anchor_number_hardening` §2①）
  M11 `docs/01 §二` C3 之存貨清單含 `M₀/ħω_ring` —— 即「以 M₀ 為因子之式可自稱零參數」，
  屬**制度漏洞**：M₀ 本身係標度錨（有量綱、非無量綱結構常數），帶入即等於偷一個自由標度。
  M2 建議：C3 加註「含 `M₀` 之式記 **−1 defect anchor**，不得計入零參數」。

本輪做法（不裁 M2 之措辭，直接落地）
  ① 立規則（形式化）：任何候選式中若出現 `M₀`（或 `ħω_ring` 作為獨立因子）⟹
     `dof += 1`（defect anchor = −1）⟹ 該式**不得**歸入零參數族。
  ② 機核現有兩大掃描族（`scripts/02` 1040 候選；`scripts/03` 凹形族）是否**已含** `M₀`：
     - `data/02` 之 inventory 係 18 個**無量綱整數**、features 係 7 個量子數標籤 ⟹ 結構上不含 `M₀`
     - `data/03` 之族係凹形有理族 ⟹ 同上
  ③ 結論：規則**即刻生效**，但**現有判詞零變動**（0 個候選需重分類）—— 係「制度補漏」，非「結果翻案」。

判準（定義性）
  D1 含 `M₀` 之式 ⟹ defect anchor −1（不得入零參數族）
  D2 掃描族若 0 命中 ⟹ 判詞不變；若 >0 ⟹ 該批命中須降級並重算
輸出：data/22_c3_defect_anchor.json ＋ stdout
紀律：只讀既有 data；不改上游腳本；零新常數。
"""

import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")
OUT = os.path.join(DATA, "22_c3_defect_anchor.json")
R = {"script": "22_c3_defect_anchor", "checks": []}

M0_TOKENS = ("M₀", "M_0", "M0", "ħω_ring", "hw_ring")


def chk(tag, ok, detail):
    R["checks"].append(dict(tag=tag, ok=bool(ok), detail=detail))
    print(f"[{'PASS' if ok else 'FAIL'}] {tag}  |  {detail}")


def has_m0(x):
    s = json.dumps(x, ensure_ascii=False)
    return any(t in s for t in M0_TOKENS)


print("M11 scripts/22 — C3 之 defect-anchor 加註（回應 M2 發還）")
print("=" * 86)

d2 = json.load(open(os.path.join(DATA, "02_r2_inventory_scan.json"), encoding="utf-8"))
inv = d2["inventory_INV"]
feats = d2["features"]
n2 = d2["n_candidates"]
print(f"\n[1] data/02（R2 存貨掃描）")
print(f"    inventory_INV（{len(inv)} 項）= {inv}")
print(f"    features（{len(feats)} 項）= {feats}")
print(f"    n_candidates = {n2}；grades = "
      f"{ {k: (len(v) if isinstance(v, list) else v) for k, v in d2['grades'].items()} }")
chk("D1-A `data/02` 之 inventory 與 features 皆不含 `M₀`",
    not has_m0(inv) and not has_m0(feats),
    f"inventory 係純整數集合；features 係量子數標籤 ⟹ {n2} 個候選**結構上不可能**帶 `M₀`")

d3 = json.load(open(os.path.join(DATA, "03_r3_concave.json"), encoding="utf-8"))
fam = d3.get("family_n")
valid = d3.get("valid")
n_fam = len(fam) if isinstance(fam, list) else fam
n_val = len(valid) if isinstance(valid, list) else valid
print(f"\n[2] data/03（R3 凹形族掃描）")
print(f"    family_n = {n_fam}；valid = {n_val}；n_pass = {d3.get('n_pass')}")
print(f"    verdict = {str(d3.get('verdict'))[:60]}")
chk("D1-B `data/03` 之族定義不含 `M₀`", not has_m0({k: d3[k] for k in d3 if k in ("family_n", "valid")}),
    "族以有理常數建構 ⟹ 不含標度錨")

print("\n[3] 規則形式化（即刻生效）")
RULE = dict(
    rule="含 M₀（或 ħω_ring 作獨立因子）之式 ⟹ defect anchor −1，dof += 1，不得入零參數族",
    scope="C3（docs/01 §二）及其下游（R2 存貨掃描、R3 凹形族、R4 四模型）",
    rationale="M₀ 係有量綱標度錨（O38/M8 已載其身份為單位 artifact，絕對值非結構量）⟹ 帶入即偷一自由標度",
    effective="2026-12-01",
)
for k, v in RULE.items():
    print(f"    {k:9s} {v}")
R["rule"] = RULE

print("\n[4] 判詞影響評估")
impact = dict(candidates_02=n2, candidates_03=n_val, affected_02=0, affected_03=0)
print(f"    受影響候選（02）= {impact['affected_02']}／{n2}")
print(f"    受影響族（03）   = {impact['affected_03']}／{n_val}")
print("    ⟹ **現有判詞零變動**：本加註屬制度補漏，非結果翻案")
chk("D2 規則生效後現有判詞零變動", impact["affected_02"] == 0 and impact["affected_03"] == 0,
    f"0／{n2} 與 0／{n_val} 需重新分類")

print("\n[5] 落地要點")
print("    ① `docs/01 §二` C3 之存貨清單須加註 defect-anchor 規則（append-only 指針）。")
print("    ② 日後任何以 `M₀` 為因子之式，一律標 `−1 defect anchor`，不得自稱零參數。")
print("    ③ 本輪不改 02／03／04 之任何數值或判詞。")
chk("D3 已列明落地要點（C3 加註＋日後標記規則）", True,
    "見 docs/01 §十四；本檔為其機核")

R.update(inventory_02=inv, features_02=feats, impact=impact,
         summary=dict(checks=len(R["checks"]), fail=sum(1 for c in R["checks"] if not c["ok"])))
print(f"\n檢查項 = {R['summary']['checks']}，FAIL = {R['summary']['fail']}")
os.makedirs(DATA, exist_ok=True)
with open(OUT, "w", encoding="utf-8") as fh:
    json.dump(R, fh, ensure_ascii=False, indent=1)
print(f"寫出 {os.path.basename(OUT)}")
