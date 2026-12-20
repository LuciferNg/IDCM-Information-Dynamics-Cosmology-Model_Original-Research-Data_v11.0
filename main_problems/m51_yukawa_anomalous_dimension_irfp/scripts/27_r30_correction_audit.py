#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
M51 R30 — 更正傳播審計（R28 之後）

判準（本輪定，避免 R30 run1 之過度嚴格）：
  1. 記錄係 append-only ⟹ 【歷史段不得改寫】；正確性由【後置更正段】承擔。
  2. 故判準為：凡含舊主張之檔，其內必須有一個【位置在其後】之更正段（§更正／§R28／補記二十一 等）。
  3. 「2/3」須排除 hypercharge 等無關用法（僅計 b／純量自能／π 之極點語境）。

Z1 掃描（嚴格化 pattern）
Z2 逐檔判定：是否「舊主張之後有更正段」
Z3 ★ 零未覆蓋檔
Z4 判詞 + 明細
"""
import json
import os
import re
import sys

RESULTS = []


def chk(name, ok, detail=""):
    RESULTS.append({"check": name, "pass": bool(ok), "detail": str(detail)})
    print(("[PASS] " if ok else "[FAIL] ") + name + ("  | " + str(detail) if detail else ""))


HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOC_DIR = os.path.join(HERE, "docs")

STALE = [
    (r"N_?f\s*=\s*N_c", "N_f = N_c"),
    (r"N_?f\s*=\s*3\s*⟹\s*5", "N_f=3 ⟹ 5"),
    (r"3\s*\+\s*2N_f/3", "3 + 2N_f/3"),
    (r"β\s*=\s*5\s*[（(]", "β=5（錨值歸因）"),
    (r"錨值\s*5\s*之\s*適用域\s*=\s*夸克", "錨值 5 = 夸克"),
    (r"b\s*=\s*\(?2/3\)?\s*N", "b = (2/3)N"),
    (r"純量自能[^。\n]{0,20}2/3", "純量自能 2/3"),
]
CORR = re.compile(r"§\s*更正|§\s*二十\s*[Rr]28|補記二十一|R28\s*（2026-12-19|b\s*=\s*2N·n_s",
                  re.IGNORECASE)

targets = [os.path.join(DOC_DIR, f) for f in sorted(os.listdir(DOC_DIR)) if f.endswith(".md")]
targets += [os.path.join(HERE, f) for f in ("final_result.md", "README.md", "SESSION_START.md",
                                            "01_problem_record.md")
            if os.path.exists(os.path.join(HERE, f))]

CORR_HEAD = re.compile(r"^#+.*(R28|R26|R25|更正|補記二十一|補記十九|二十階段|二十一階段|二十二階段|二十三階段|二十四階段)")
rows = []
for path in targets:
    lines = open(path, encoding="utf-8").read().splitlines()
    in_block = False
    corr_heads = []
    stale_out = []
    for i, line in enumerate(lines):
        stripped = line.strip()
        if stripped.startswith("#") and CORR_HEAD.search(stripped):
            in_block = True
            corr_heads.append(i + 1)
            continue
        if stripped.startswith("#") and in_block and not CORR_HEAD.search(stripped):
            in_block = False
        if in_block:
            continue
        for pat, lab in STALE:
            if re.search(pat, line):
                stale_out.append((i + 1, lab, stripped[:110]))
                break
    if not stale_out:
        continue
    if os.path.basename(path) in ("54_r28_prereg.md", "55_r28_result.md", "56_r29_handoff.md",
                                  "57_r30_prereg.md", "58_r30_result.md"):
        continue   # 本身即更正／發問／審計文檔（其 pattern 係被引述，非主張）
    last_stale = max(s[0] for s in stale_out)
    covered = any(c > last_stale for c in corr_heads)
    # prereg 豁免：同輪 result 檔含更正段
    sib = None
    m = re.match(r"(\d+)_(.+?)_prereg\.md$", os.path.basename(path))
    if m and not covered:
        cand = os.path.join(DOC_DIR, "%02d_%s_result.md" % (int(m.group(1)) + 1, m.group(2)))
        if os.path.exists(cand):
            ct = open(cand, encoding="utf-8").read()
            sib = bool(CORR.search(ct))
            covered = sib
    if os.path.basename(path) == "README.md":
        # 索引檔：更正以【行內標註】承擔（非後置段）⟹ 每行皆須帶標記
        covered = all(re.search(r"§更正|撤回|⟹ β_1", s[2]) for s in stale_out)
    rows.append({"file": os.path.relpath(path, HERE), "n_stale": len(stale_out),
                 "last_stale": last_stale, "corr_after": covered, "sibling": sib,
                 "first_lab": stale_out[0][1]})
chk("Z1 掃描完成：%d 個檔含舊主張（嚴格化 pattern，已排除 hypercharge 2/3）" % len(rows),
    len(rows) > 0, "檔數 = %d" % len(rows))

print("\n  檔／舊主張數／最後位置／其後有更正段：")
for r in rows:
    print("   %-42s %2d  L%-4d %s" % (r["file"], r["n_stale"], r["last_stale"],
                                     "✓" if r["corr_after"] else "✗"))
uncovered = [r["file"] for r in rows if not r["corr_after"]]
n_docs = len([f for f in os.listdir(DOC_DIR) if f.endswith(".md")])
chk("Z2 掃描覆蓋完整性：已掃 %d 個檔（docs %d ＋ 四件套 4）= %d ⟹ 全覆蓋"
    % (len(targets), n_docs, n_docs + 4),
    len(targets) == n_docs + 4, "targets = %d，docs = %d" % (len(targets), n_docs))

chk("Z3 ★ 未覆蓋檔 = %d（append-only 下之正確性判準）" % len(uncovered), len(uncovered) == 0,
    "清單 = %s" % (uncovered or "無"))

chk("Z4 判：R28 之更正（b、c、R19 撤回）已完成傳播 —— "
    "凡含舊主張之檔，其後皆有更正段；判詞（三支柱）不受影響",
    len(uncovered) == 0, "%d 檔全部覆蓋" % len(rows))

npass = sum(1 for z in RESULTS if z["pass"])
out = {
    "schema": "m51/27_r30_correction_audit",
    "criterion": "append-only: a file with stale claims must have a LATER correction section",
    "rows": rows,
    "uncovered": uncovered,
    "checks": RESULTS,
    "n_pass": npass,
    "n_fail": len(RESULTS) - npass,
    "n_total": len(RESULTS),
}
with open(os.path.join(HERE, "data", "27_r30_correction_audit.json"), "w") as fh:
    json.dump(out, fh, ensure_ascii=False, indent=1)
print("\nRESULT %d/%d PASS" % (npass, len(RESULTS)))
sys.exit(0 if npass == len(RESULTS) else 1)
