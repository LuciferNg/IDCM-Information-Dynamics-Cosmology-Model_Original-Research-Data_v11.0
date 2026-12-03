#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M1 scripts/10_doc_index.py — 機器生成索引塊（受控區塊內重寫）

寫入：
  ① `01_problem_record.md` 之 `<!-- SCRIPTS:BEGIN -->…<!-- END -->` 塊：腳本清單（名／用途／產物）
  ② `README.md` 之 `<!-- DOCS:BEGIN -->…<!-- END -->` 塊：docs 清單（名／一句）
用途：令「腳本集對稱」「docs 索引」由機器維持，唔會人手漏更新（audit_chain ① 之來源）。
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS, DOCS, DATA = ROOT / "scripts", ROOT / "docs", ROOT / "data"

PURPOSE = {
    "00_layer_perturbation.py": ("五層擾動測試（R1）", "00_layer_perturbation.json"),
    "01_multiplicity_engine.py": ("ρ／多重性引擎（R2）", "01_multiplicity.json"),
    "02_mc_null.py": ("MC null 10⁷（R2）", "02_mc_null.json"),
    "03_canonical_form.py": ("正規形枚舉（R3）", "03_canonical.json"),
    "04_three_chain_presets.py": ("三鏈 preset 對照（R4）", "04_three_chain.json"),
    "05_doc_consistency.py": ("文檔↔數據逐數對帳", "—（stdout）"),
    "06_multiquantum.py": ("R6 跨量子不可識別", "06_multiquantum.json"),
    "07_downstream_propagation.py": ("下游影響重推 P1–P6", "07_downstream.json"),
    "08_handoff_adjudication.py": ("入站裁定所需獨立重算", "08_handoff_adjudication.json"),
    "11_residual_push.py": ("殘留攻堅 OA1–OA4", "11_residual_push.json"),
    "15_nq_capacity.py": ("R6：ε 有效帶與 n_q 容量下限", "20_nq_capacity.json"),
    "14_coverage_tail.py": ("coverage 尾段（k=9 精確／k≥10 不可行）", "19_coverage_tail.json"),
    "13_residual_push2.py": ("殘留攻堅 R4（重粒子／M0／ε）", "18_residual_push2.json"),
    "12_reference_values.py": ("參考值表（衍生純量落盤）", "16_reference_values.json"),
    "09_canon_table.py": ("正典數值表生成（docs/10）", "docs/10_canonical_values.md"),
    "10_doc_index.py": ("索引塊生成（本檔）", "01/README 索引塊"),
    "l1_reproducibility.py": ("L1 原樣可重現（每支兩跑）", "l1_reproducibility.json"),
    "l2_independent_verify.py": ("L2 獨立重推導", "l2_independent_verify.json"),
    "l3_doc_crosscheck.py": ("L3 文檔交叉核", "l3_doc_crosscheck.json"),
    "audit_chain.py": ("§3.1 六項核對＋斷鏈＋四件套", "audit_chain.json"),
}


def script_rows():
    rows = []
    for p in sorted(SCRIPTS.glob("*.py")):
        purpose, out = PURPOSE.get(p.name, ("（未登記用途：須補 PURPOSE 表）", "—"))
        shown = out if out.startswith(("docs/", "01/", "—")) else f"data/{out}"
        rows.append(f"| `scripts/{p.name}` | {purpose} | `{shown}` |")
    rows.append("| `scripts/run_chain.sh` | 全鏈 driver（L1→L2→L3→audit→數值） | `data/run_*.log` |")
    return rows


def docs_rows():
    rows = []
    for p in sorted(DOCS.glob("*.md")):
        first = ""
        for ln in p.read_text(encoding="utf-8").splitlines():
            if ln.startswith("# "):
                first = ln[2:].strip()
                break
        rows.append(f"| `docs/{p.name}` | {first} |")
    return rows


def replace_block(path, name, new_lines):
    txt = path.read_text(encoding="utf-8")
    beg, end = f"<!-- {name}:BEGIN -->", f"<!-- {name}:END -->"
    block = beg + "\n" + "\n".join(new_lines) + "\n" + end
    if beg in txt and end in txt:
        txt = re.sub(re.escape(beg) + r".*?" + re.escape(end), block, txt, flags=re.S)
    else:
        txt = txt.rstrip() + "\n\n" + block + "\n"
    path.write_text(txt, encoding="utf-8")
    return beg in txt


def main():
    pr = ROOT / "01_problem_record.md"
    rd = ROOT / "README.md"
    lines = ["| 腳本 | 用途 | 產物 |", "|:--|:--|:--|"] + script_rows()
    replace_block(pr, "SCRIPTS", lines)
    lines2 = ["| 文檔 | 標題 |", "|:--|:--|"] + docs_rows()
    replace_block(rd, "DOCS", lines2)
    print("index blocks refreshed:",
          json.dumps({"scripts": len(script_rows()) - 1, "docs": len(docs_rows())}, ensure_ascii=False))


if __name__ == "__main__":
    main()