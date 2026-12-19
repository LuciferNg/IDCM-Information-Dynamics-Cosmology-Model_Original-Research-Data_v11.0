#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
M23 scripts/14 — 跨記錄引用之**可核性**登記（external citation ledger）

用途：本 M 文檔會引用**他 M** 之數值（例：M12 R37 之 `σ` 地板）。`trace_sweep` 只查本 M `data/`，
故跨記錄值必先「在其來源檔逐字核到」，再登記入 `data/16_external_citations.json`。

紀律（禁改 data 遷就）：
  * 本檔**不製造**任何數值 —— 只把「引用字串 ↔ 來源檔 ↔ 行號」登記，並即場在來源檔內核到；
  * 來源檔改動（字串消失）⟹ 本檔即 FAIL ⟹ 強迫回頭修文檔，而非改來源或改本檔。

預註冊判據：
  X1  每條引用字串須在其來源檔逐字出現（≥1 次）
  X2  登記表須含來源相對路徑與行號（可回溯）
  X3  同一字串不得對應多於一個來源（避免歧義）
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)                     # m23_readout_source_structure
PARENT = os.path.dirname(ROOT)                   # main_problems
DATA = os.path.join(ROOT, "data")

# (引用字串, 來源相對 main_problems 之路徑, 用途)
CITES = [
    ("0.010990675", "m12_cy3_flavour_operator/docs/53_r37_residual_push.md", "σ_ρd 地板 2σ_Σ/Ξ"),
    ("0.010991", "m12_cy3_flavour_operator/docs/53_r37_residual_push.md", "地板對定稿觸發器 0.005 之倍數"),
    ("2.189642", "m12_cy3_flavour_operator/docs/60_stage_closeout.md", "85/41 所需整數縮放 k ∉ ℤ"),
    ("87.58", "m20_third_factor_carrier/docs/11_sl3_closure.md", "M20 類內 R=0 比例"),
    ("−0.99635", "m20_third_factor_carrier/docs/08_sigma_r27_recompute.md", "corr(ρ_u,ρ_d)（M13 自報）"),
]

results = []


def chk(name, ok, detail=""):
    results.append((name, bool(ok)))
    print(("[PASS] " if ok else "[FAIL] ") + name + ("  " + detail if detail else ""))


print("=== M23 scripts/14 — 跨記錄引用可核性登記 ===")
table = {}
missing = []
seen = {}
for val, rel, use in CITES:
    p = os.path.join(PARENT, rel)
    if not os.path.isfile(p):
        missing.append((val, rel, "來源檔不存在"))
        continue
    lines = open(p, encoding="utf-8").read().splitlines()
    hits = [i + 1 for i, ln in enumerate(lines) if val in ln]
    if not hits:
        missing.append((val, rel, "字串不在來源檔"))
        continue
    seen.setdefault(val, set()).add(rel)
    table[val] = {"source": rel, "lines": hits, "use": use}

chk("X1  每條跨記錄引用字串在來源檔逐字核到", not missing,
    "核 %d 條 ｜ 未核到 = %s" % (len(CITES), missing[:3]))
chk("X2  登記表含來源路徑與行號（可回溯）",
    all(v["source"] and v["lines"] for v in table.values()),
    "已登 %d 條 ｜ 例：%s → %s L%s"
    % (len(table), "0.010990675", table.get("0.010990675", {}).get("source"),
       (table.get("0.010990675", {}).get("lines") or ["-"])[0]))
chk("X3  同一字串僅對應單一來源（無歧義）",
    all(len(s) == 1 for s in seen.values()),
    "多源字串 = %s" % [k for k, v in seen.items() if len(v) > 1])

out = {"note": "跨記錄引用登記；本檔不製造數值，只登記『字串 ↔ 來源 ↔ 行號』，並於執行時在來源檔核到",
       "citations": table,
       "own_checks": {"script": "14_cross_record_citations",
                      "n_pass": sum(1 for _, ok in results if ok),
                      "n_total": len(results), "n_fail": sum(1 for _, ok in results if not ok)}}
with open(os.path.join(DATA, "16_external_citations.json"), "w") as fh:
    json.dump(out, fh, indent=2, ensure_ascii=False)

npass = sum(1 for _, ok in results if ok)
print("")
print("──────────────────────────────────────────")
print("結果: %d/%d PASS" % (npass, len(results)))
print("──────────────────────────────────────────")
sys.exit(0 if npass == len(results) else 1)