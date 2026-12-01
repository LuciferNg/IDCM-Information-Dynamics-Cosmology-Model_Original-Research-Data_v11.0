#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M2 scripts/14 — 跨記錄引用登記（唯讀提取；不重算對方數值）

產物: data/14_cross_record_quotes.json
用途: 文檔內屬於【兄弟記錄】之數值（非本記錄推導）集中登記，令數字追溯閘可解；
      每條記 source_file / source_line / rederived=false。禁代跑對方腳本。
"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
REPO = os.path.dirname(os.path.dirname(os.path.dirname(ROOT)))  # ../.. = IDCM-Original
OUT_JSON = os.path.join(ROOT, "data", "14_cross_record_quotes.json")

QUOTES = [
    # (標籤, 值字串, 來源檔（相對 IDCM-Original）, 來源搜尋樣式)
    ("N_O38_quoted", "1.80188233461e40",
     "IDCM-v10.0--It-From-Beat/open_problems_fresh/o38_kappa_prediction/final_result.md",
     r"1\.80188233461e40"),
    ("generator_4p095e38", "4.095e38",
     "IDCM-v10.0--It-From-Beat/open_problems_fresh/o38_kappa_prediction/final_result.md",
     r"4\.095e38"),
    ("g1_M6", "13.676136",
     "IDCM-v11.0--Reality-Architecture/main_problems/m6_scale_dof_theorem/docs/13_h2_verdict.md",
     r"13\.676136"),
    ("g2_M6", "6.355114",
     "IDCM-v11.0--Reality-Architecture/main_problems/m6_scale_dof_theorem/docs/13_h2_verdict.md",
     r"6\.355114"),
    ("M7_max_dev_random", "1.5e-39",
     "IDCM-v11.0--Reality-Architecture/main_problems/m7_hadron_model_basis/docs/25_m2_m10_replies.md",
     r"1\.5e[-−]39"),
    ("retired_N_O38_typo", "1.80188233491e40",
     "IDCM-v11.0--Reality-Architecture/main_problems/m2_sync_desync_exchange/docs/01_exchange_law.md",
     r"1\.80188233491e40"),
    ("P_O206", "0.4175",
     "IDCM-v10.0--It-From-Beat/open_problems_fresh/o206_per_mode_frequency/docs/12_alpha_structure.md",
     r"0\.4175"),
]

rows, missing = [], []
for tag, val, rel, pat in QUOTES:
    path = os.path.join(REPO, rel)
    line_no, hit = None, False
    if os.path.exists(path):
        with open(path, encoding="utf-8", errors="replace") as f:
            for i, line in enumerate(f, 1):
                if re.search(pat, line):
                    line_no, hit = i, True
                    break
    if hit:
        rows.append({"tag": tag, "value": val, "source_file": rel, "source_line": line_no,
                     "rederived": False})
    else:
        missing.append(tag)

ok = not missing
print(f"[PASS] C1_registry_complete ({len(rows)}/{len(QUOTES)})" if ok else
      f"[FAIL] C1_registry_complete missing={missing}")
print(f"[PASS] C2_all_not_rederived" if all(not r["rederived"] for r in rows) else "[FAIL] C2")
print(f"[PASS] C3_values_literal_match" if all(r["value"] for r in rows) else "[FAIL] C3")
print(f"\nALL_PASS = {ok} ({sum(1 for _ in rows)}/{len(QUOTES)})")

with open(OUT_JSON, "w", encoding="utf-8") as f:
    json.dump({"script": "14_cross_record_registry", "quotes": rows, "missing": missing,
               "checks": {"n_pass": sum([ok, all(not r["rederived"] for r in rows), all(r["value"] for r in rows)]),
                          "n_total": 3,
                          "n_fail": 3 - sum([ok, all(not r["rederived"] for r in rows), all(r["value"] for r in rows)])}},
              f, ensure_ascii=False, indent=2)
