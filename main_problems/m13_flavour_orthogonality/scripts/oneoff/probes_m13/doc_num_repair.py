#!/usr/bin/python3
"""probe — 修復「連續替換」造成嘅數字重複尾巴

來源事故：doc_trace_fixer 之逐 token `.replace()` 在已擴長嘅字串上再命中，
產生 `0.377615281752181752` 一類「值＋位移複本」。
判法：凡 ≥14 位小數之 token，若與某 canonical 值相對差 < 1e-9 ⟹ 判為複本，
替換回 canonical 字串（數值不變，只去重複尾巴）。

dry-run 預設；--apply 才寫。
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
TARGETS = sorted((ROOT / "docs").glob("*.md")) + [ROOT / "01_problem_record.md",
                                                 ROOT / "SESSION_START.md",
                                                 ROOT / "final_result.md"]
POOL = sorted((ROOT / "data").glob("*.json")) + sorted((ROOT / "data").glob("*.log"))

NUM = re.compile(r"-?\d\.\d{13,}")
CAN = re.compile(r"-?\d+\.\d+")


def canon():
    vals = {}
    for f in POOL:
        try:
            txt = f.read_text(encoding="utf-8", errors="replace")
        except Exception:
            continue
        for m in CAN.finditer(txt):
            s = m.group(0)
            try:
                vals[s] = float(s)
            except ValueError:
                continue
    return vals


def main():
    apply = "--apply" in sys.argv
    vals = canon()
    plan = []
    for d in TARGETS:
        if not d.exists():
            continue
        txt = d.read_text(encoding="utf-8")
        for m in NUM.finditer(txt):
            t = m.group(0)
            try:
                ft = float(t)
            except ValueError:
                continue
            # 取「rel < 1e-12 之候選中**最長**者」（保留最高精度）；並要求最少 10 位
            cands = [(len(s), s) for s, v in vals.items()
                     if v != 0 and len(s) < len(t) and len(s) >= 10
                     and abs(v - ft) / abs(v) < 1e-12]
            best = max(cands)[1] if cands else None
            if best:
                plan.append((d, t, best))
    print(f"複本 {len(plan)} 處")
    for d, t, b in plan[:20]:
        print(f"  {d.name:26s} {t:>34s} → {b}")
    if apply and plan:
        per = {}
        for d, t, b in plan:
            per.setdefault(d, set()).add((t, b))
        for d, pairs in per.items():
            txt = d.read_text(encoding="utf-8")
            for t, b in sorted(pairs, key=lambda x: -len(x[0])):
                txt = txt.replace(t, b)
            d.write_text(txt, encoding="utf-8")
        print(f"已修 {len(per)} 份檔")
    return 0


if __name__ == "__main__":
    sys.exit(main())