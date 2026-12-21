#!/usr/bin/env python3
"""全域撤回／判死台賬（收尾審計）—— data/65_supersession_ledger.json

目的
    M1 已歷多次撤回與修正。此支以機器掃描 docs/*.md，列出所有**已被取代**之表述在何處出現，
    並分類：
      · history  —— 落於原節（append-only 允許），且同檔已有對應更正附註
      · drift    —— 落於**另一份**文件、而該文件無對應更正附註 ⟹ 須修（forward reference 污染）
    判定為 drift 者逐項列出，交人手裁（本支不自動改檔）。

台賬項（token, 取代日, 正典位置）
"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE) if os.path.basename(HERE) == "oneoff" else HERE
if not os.path.isdir(os.path.join(ROOT, "data")):
    ROOT = os.path.dirname(ROOT)
DOCS = os.path.join(ROOT, "docs")

ITEMS = [
    {"id": "S1a", "token": "0.082739837", "what": "ΔH₀（b）作為物理量", "superseded": "2026-12-22",
     "canon": ["37_unit_identity_and_external_compat.md", "54_inbound_round5_n0_consensus.md"],
     "note_marker": "附註二（2026-12-22"},
    {"id": "S1b", "token": "0.0011107922", "what": "ΔH₀（t）作為物理量", "superseded": "2026-12-22",
     "canon": ["37_unit_identity_and_external_compat.md", "54_inbound_round5_n0_consensus.md"],
     "note_marker": "附註二（2026-12-22"},
    {"id": "S2", "token": "1.32 倍", "what": "「窗比 σ(H₀)/H₀ 更緊 1.32 倍」跨範疇比較", "superseded": "2026-12-22",
     "canon": ["37_unit_identity_and_external_compat.md", "54_inbound_round5_n0_consensus.md"],
     "note_marker": "附註二（2026-12-22"},
    {"id": "S3", "token": "層級不同", "what": "n(M₀) 之「兩層並存／層級不同」措辭", "superseded": "2026-12-22",
     "canon": ["45_inbound_round4_m19_m5_m8_m30.md", "54_inbound_round5_n0_consensus.md"],
     "note_marker": "附註一（2026-12-22"},
    {"id": "S4a", "token": "2, 5, 31", "what": "s 之舊見證（非 lex 最小）", "superseded": "2026-12-22",
     "canon": ["03_canonical_form.md"], "note_marker": "附註三（2026-12-22"},
    {"id": "S4b", "token": "24..32, 34..37", "what": "τ 之舊見證（非 lex 最小）", "superseded": "2026-12-22",
     "canon": ["03_canonical_form.md"], "note_marker": "附註三（2026-12-22"},
    {"id": "S4c", "token": "23, 25, 30, 33..36", "what": "c 之舊見證（非 lex 最小）", "superseded": "2026-12-22",
     "canon": ["03_canonical_form.md"], "note_marker": "附註三（2026-12-22"},
    {"id": "S5a", "token": "0.0007610093", "what": "s 之舊 dev", "superseded": "2026-12-22",
     "canon": ["03_canonical_form.md"], "note_marker": "附註三（2026-12-22"},
    {"id": "S5b", "token": "0.00096471916", "what": "τ 之舊 dev", "superseded": "2026-12-22",
     "canon": ["03_canonical_form.md"], "note_marker": "附註三（2026-12-22"},
    {"id": "S5c", "token": "0.00099999537", "what": "c 之舊 dev", "superseded": "2026-12-22",
     "canon": ["03_canonical_form.md"], "note_marker": "附註三（2026-12-22"},
    {"id": "S6", "token": "R7¹²-a", "what": "R7¹²-a 之狀態（🟡 條件式 → ✅ 判結）", "superseded": "2026-12-22",
     "canon": ["54_inbound_round5_n0_consensus.md", "12_open_problems_inventory.md"],
     "note_marker": "判結"},
]

CANON_DOCS = {"54_inbound_round5_n0_consensus.md", "55_canonical_form_audit.md",
              "56_canonical_order_adjudication.md"}
# docs/57 已裁決為「歷史快照」之檔（不再計為 drift）
ADJUDICATED_SNAPSHOT = {
    "36_scale_grid_zero_residual.md", "47_full_k_exactness_and_floors.md",
    "49_density_heuristic_refuted.md", "50_separation_bound.md",
    "51_trace_selection_rule.md", "53_even_minimality_proof.md",
}
files = sorted(f for f in os.listdir(DOCS) if f.endswith(".md"))
texts = {f: open(os.path.join(DOCS, f), encoding="utf-8").read() for f in files}

rows, drift = [], []
for it in ITEMS:
    for f in files:
        t = texts[f]
        for m in re.finditer(re.escape(it["token"]), t):
            line = t.count("\n", 0, m.start()) + 1
            # 更正附註之起始行
            npos = t.find(it["note_marker"])
            nline = t.count("\n", 0, npos) + 1 if npos >= 0 else None
            ltxt = t.splitlines()[line - 1]
            KW = ("撤回", "作廢", "判結", "已死", "判死", "更正", "退", "→", "舊", "原值", "原稱")
            if f in CANON_DOCS:
                cls = "canonical(更正文件本身)"
            elif nline is not None and line >= nline:
                cls = "history(附註內)"
            elif nline is not None and line < nline:
                cls = "history(原節，同檔有更正)"
            elif any(k in ltxt for k in KW):
                cls = "history(該行屬更正語境)"
            elif any(k in t for k in ("撤回", "作廢")):
                cls = "history(同檔另有更正段)"
            elif f in ADJUDICATED_SNAPSHOT:
                cls = "history(歷史快照——docs/57 裁決)"
            else:
                cls = "DRIFT"
                drift.append({"item": it["id"], "token": it["token"], "file": f, "line": line,
                              "what": it["what"],
                              "ctx": t.splitlines()[line - 1][:120]})
            rows.append({"item": it["id"], "token": it["token"], "file": f, "line": line, "class": cls})

print(f"[INFO] 掃 {len(files)} 份 docs，{len(ITEMS)} 個台賬項，命中 {len(rows)} 處")
for d in drift:
    print(f"  [DRIFT] {d['item']} {d['token']} @ {d['file']}:{d['line']}  {d['ctx'][:80]}")

out = {
    "kind": "supersession_ledger",
    "purpose": "全域撤回／判死台賬：已被取代之表述出現位置與分類（history／DRIFT）",
    "items": ITEMS,
    "hits": rows,
    "drift": drift,
    "n_files": len(files),
    "n_items": len(ITEMS),
    "n_hits": len(rows),
    "n_drift": len(drift),
}
with open(os.path.join(ROOT, "data", "65_supersession_ledger.json"), "w", encoding="utf-8") as fh:
    json.dump(out, fh, ensure_ascii=False, indent=1)
print(f"RESULT drift = {len(drift)}")
raise SystemExit(0)
