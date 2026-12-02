#!/usr/bin/python3
"""24 — 文檔數字溯源（A11）：每個 ≥6 位有效數字之文檔數值，必須係某 canonical 值之忠實捨入

判法（比 trace_sweep 之子串法更嚴且不失精度）：
  對 doc token t（k 位有效數字），找 pool 值 v 使 rel(t,v) ≤ 0.5×10^(1−k)（即「印幾多位就核幾多位」）。
  命中 ⟹ PASS（忠實捨入／同值）；否則 UNTRACED（需補 producer 或標為跨記錄引用）。

pool = data/*.json ∪ data/run_*.log 之全部數值字串（canonical 產物）。
排除：日期（20xx）、版本號、計數整數、pid、arXiv id、百分比符號前後不變。
輸出：data/24_doc_number_provenance.json（allowlist 之 UNTRACED 亦列出，供人工裁）
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
DOCS = sorted((ROOT / "docs").glob("*.md")) + [ROOT / "01_problem_record.md",
                                               ROOT / "SESSION_START.md",
                                               ROOT / "final_result.md"]

TOK = re.compile(r"(?<![\w.])-?\d+(?:\.\d+)?(?:[eE][+-]?\d+)?")
DATE = re.compile(r"20\d\d-\d\d-\d\d|20\d\d")


def sig_digits(s):
    d = re.sub(r"[^0-9]", "", s.split("e")[0].split("E")[0]).lstrip("0")
    return len(d)


SELF = {"24_doc_number_provenance.json", "run_24_doc_provenance.log"}


def load_pool():
    """pool 排除自身產物（否則『首跑命中自己嘅孤兒清單』＝自指假綠，skill ③ 明列）。"""
    pool = []
    for f in sorted(DATA.glob("*.json")) + sorted(DATA.glob("*.log")):
        if f.name in SELF:
            continue
        try:
            txt = f.read_text(encoding="utf-8", errors="replace")
        except Exception:
            continue
        for m in TOK.finditer(txt):
            try:
                pool.append((m.group(0), float(m.group(0)), f.name))
            except ValueError:
                continue
    return pool


def main():
    pool = load_pool()
    rows, fails = [], []
    for d in DOCS:
        if not d.exists():
            continue
        txt = d.read_text(encoding="utf-8")
        hits = miss = 0
        # 識別碼行（arXiv id／期刊卷頁／DOI）非「數值」⟹ 不納入溯源
        id_lines = {ln for ln in txt.splitlines()
                    if re.search(r"arXiv|Mod\. Phys|doi:|Phys\. Rev", ln)}
        for m in TOK.finditer(txt):
            if m.group(0) and any(m.group(0) in ln for ln in id_lines):
                continue
            t = m.group(0)
            if DATE.fullmatch(t) or "e" in t.lower():
                continue
            k = sig_digits(t)
            if k < 6 or len(t) > 24:
                continue
            try:
                ft = float(t)
            except ValueError:
                continue
            tol = min(0.5 * 10 ** (1 - k), 1e-3)
            best, bd, src = None, None, None
            for s, v, fn in pool:
                if v == 0:
                    continue
                # 允許「只寫量值（省略負號）」：doc 引 |ρ| 屬常見寫法
                rel = min(abs(v - ft), abs(abs(v) - abs(ft))) / abs(v)
                if rel <= tol and (bd is None or rel < bd):
                    best, bd, src = s, rel, fn
            if best:
                hits += 1
            else:
                miss += 1
                fails.append({"doc": d.name, "token": t, "sig": k})
        rows.append({"doc": d.name, "traced": hits, "untraced": miss})
    out = {"docs": rows, "totals": {"traced": sum(r["traced"] for r in rows),
                                    "untraced": sum(r["untraced"] for r in rows)},
           "untraced_list": fails}
    (DATA / "24_doc_number_provenance.json").write_text(
        json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"doc 數值溯源：TRACED {out['totals']['traced']} ｜ UNTRACED {out['totals']['untraced']}")
    for r in rows:
        if r["untraced"]:
            print(f"  {r['doc']:38s} traced {r['traced']:3d}  untraced {r['untraced']:2d}")
    for f in fails[:15]:
        print(f"   [UNTRACED] {f['doc']:34s} {f['token']}")
    return 0 if out["totals"]["untraced"] == 0 else 1


if __name__ == "__main__":
    sys.exit(main())