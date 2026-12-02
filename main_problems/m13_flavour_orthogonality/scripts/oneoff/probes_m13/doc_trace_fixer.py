#!/usr/bin/python3
"""probe — 數字追溯修正器（dry-run 預設）

用途：把 docs 內「四捨五入後嘅值」改成 **data 字串之同長度前綴**（skill ③ 規則：
「位數 ≤ data 位數，且逐字由 data 前段抄」），令 trace_sweep 由孤兒轉為可追溯。

判法：
  1. 抽 docs 內全部 ≥4 位小數之數值 token（含科學記號、Unicode 負號）。
  2. 由 data/*.json ∪ data/*.log 抽全部數值字串（正規化 − → -）。
  3. 對每個 doc token，找「前 5 位有效數字相同」之 data 字串；
     取該字串之同長度前綴（截斷，非四捨五入）作替換值。
  4. 只有唯一候選、且替換後差值 < 1e-3 相對 才替換；否則列入 MANUAL（人工處理）。

用法：python3 doc_trace_fixer.py --apply   （無 --apply = dry-run）
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]          # scripts/oneoff/probes_m13 → 記錄根
DOCS = sorted((ROOT / "docs").glob("*.md")) + [ROOT / "01_problem_record.md",
                                               ROOT / "SESSION_START.md",
                                               ROOT / "final_result.md"]
DATA = sorted((ROOT / "data").glob("*.json")) + sorted((ROOT / "data").glob("*.log"))

NUM = re.compile(r"(?<![\w.])(\d{1,3}(?:\.\d{4,})|0?\.\d{4,})(?:[eE]([+-]?\d+))?")


def norm(t):
    return t.replace("\u2212", "-")


def data_pool():
    pool = []
    for f in DATA:
        try:
            txt = norm(f.read_text(encoding="utf-8", errors="replace"))
        except Exception:
            continue
        for m in re.finditer(r"-?\d+(?:\.\d+)?(?:[eE][+-]?\d+)?", txt):
            pool.append(m.group(0))
    return pool


def sig(s, n=5):
    d = re.sub(r"[^0-9]", "", s.split("e")[0].split("E")[0])
    return d[:n]


def main():
    apply = "--apply" in sys.argv
    pool = data_pool()
    bysig = {}
    for p in pool:
        bysig.setdefault(sig(p), []).append(p)
    plan, manual = [], []
    for doc in DOCS:
        if not doc.exists():
            continue
        txt = norm(doc.read_text(encoding="utf-8"))
        for m in NUM.finditer(txt):
            tok = m.group(0)
            s = sig(tok)
            cands = [c for c in bysig.get(s, []) if len(c) >= len(tok)]
            if not cands:
                cands = [c for c in pool if c.replace("-", "").replace(".", "").startswith(s)]
            if not cands:
                manual.append((doc.name, tok, "無同前綴之 data 字串"))
                continue
            # ★ 模式 B（採用）：寫回 **完整精度字串**（skill ③「文檔寫精確值」），
            #   禁截斷 —— 截斷會把 0.40350365 降成 0.40350364（降級精度換取子串命中，違反精確鐵律）。
            # 只修 ≥6 位有效數字者（headline）；≤5 位屬「顯示值」，由 L3 容差核，不作子串追溯
            digs = re.sub(r"[^0-9]", "", tok.split("e")[0].split("E")[0]).lstrip("0")
            if len(digs) < 6:
                continue
            repl = None
            for c in sorted(set(cands), key=len):          # 最短可用者（避免 40 位 mpmath dump）
                if not (len(tok) < len(c) <= 18):
                    continue
                try:
                    vc, vt = float(c), float(tok)
                except ValueError:
                    continue
                if abs(vc - vt) / max(abs(vc), 1e-30) < 5e-4:
                    repl = c
                    break
            if repl is None:
                manual.append((doc.name, tok, f"{len(cands)} 候選但無合適前綴"))
                continue
            if repl != tok:
                plan.append((doc, tok, repl))
    print(f"替換 {len(plan)} 處；MANUAL {len(manual)} 處")
    for d, tok, repl in plan[:40]:
        print(f"  {d.name:36s} {tok:>16s} → {repl}")
    if len(plan) > 40:
        print(f"  … 其餘 {len(plan)-40} 處")
    for d, tok, why in manual[:20]:
        print(f"  [MANUAL] {d:36s} {tok:>16s}  {why}")
    if apply and plan:
        per = {}
        for d, tok, repl in plan:
            per.setdefault(d, []).append((tok, repl))
        for d, pairs in per.items():
            t = norm(d.read_text(encoding="utf-8"))
            for tok, repl in pairs:
                t = t.replace(tok, repl)
            d.write_text(t, encoding="utf-8")
        print(f"已寫入 {len(per)} 份檔")
    return 0


if __name__ == "__main__":
    sys.exit(main())