#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M31 scripts/20 — S18：符號多義普查（搵下一條 `N_d = 88` 式地雷）

動機：S15／S16 證實 `N_d` 一符號兩義（44 vs 88）。本輪對其他結構常數做同型普查：
      同一符號在 corpus 內被賦過幾多個不同數值？分佈如何？邊個係正典？

方法：以【賦值式】`SYM = 值` 抽取（不用共現，避免文法誤配），
      按（符號 × 值 × 記錄）統計；≥2 個不同值者列為【候選多義】。
      之後人手判定：① 真缺陷（同一物件兩值）② 合法雙載體（環鏈／Dirichlet）③ 上下文不同屬正常

輸出：data/20_s18_polysemy.json｜data/20_s18_history.jsonl
"""
import collections
import datetime
import json
import os
import re

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.join("/home/wsl/Projects/IDCM-Original", "IDCM-v11.0--Reality-Architecture")
SELF = "main_problems/m31_record_layer_audit/"

# 符號 → (賦值式 pattern, 正典說明)
SYMS = [
    ("B",       r"(?<![A-Za-z0-9_])B\s*[=＝]\s*(\d+)", "4（分支數）"),
    ("N",       r"(?<![A-Za-z0-9_])N\s*[=＝]\s*(\d+)", "88（鏈長）"),
    ("N_d",     r"(?<![A-Za-z0-9_])N_?d\s*[=＝]\s*(\d+)", "44（半維度；88 = N）"),
    ("N_gen",   r"N_?gen\s*[=＝]\s*(\d+)", "3"),
    ("N_q",     r"N_?q\s*[=＝]\s*(\d+)", "3"),
    ("L9",      r"L9\s*[=＝]\s*(\d+)", "76"),
    ("L7",      r"L7\s*[=＝]\s*(\d+)", "29"),
    ("h11",     r"h11\s*[=＝]\s*(\d+)", "36"),
    ("h21",     r"h21\s*[=＝]\s*(\d+)", "98"),
    ("Sigma_gamma", r"(?:Σγ|Σ_gamma|Sigma_gamma)\s*[=＝]\s*(\d+)", "90"),
    ("Sigma_gamma_odd", r"Σγ_?odd\s*[=＝]\s*(\d+)", "44"),
    ("gamma_max", r"γ_?max\s*[=＝]\s*(\d+(?:\.\d+)?)", "4"),
]


# v2：只掃 .md（prose），並排除【已標記之替代分支／反事實】——
# 語料以「賦值」列舉假設 ⟹ 未排除者會把「N_d=45 失敗 8/8」型正確用法當缺陷
LABELED = re.compile(r"若|失敗|撤回|判別力|候選|fork|分支|反事實|對照|檢定|替代|假設|"
                     r"χ²|σ|⟹|→|vs|對比|作廢|禁|不成立|已排除|死")


def main():
    data = collections.defaultdict(lambda: collections.defaultdict(lambda: collections.Counter()))
    ex = collections.defaultdict(lambda: collections.defaultdict(list))
    nfiles = 0
    for dp, dn, fn in os.walk(ROOT):
        dn[:] = [d for d in dn if d not in (".git", "_backup")]
        for f in fn:
            if not (f.endswith(".md") or f.endswith(".py")):
                continue
            p = os.path.join(dp, f)
            rel = os.path.relpath(p, ROOT)
            if rel.startswith(SELF):
                continue
            nfiles += 1
            try:
                lines = open(p, encoding="utf-8", errors="replace").read().split("\n")
            except OSError:
                continue
            rec = rel.split("/")[1] if rel.startswith("main_problems/") else "ROOT"
            if not f.endswith(".md"):
                continue
            for i, ln in enumerate(lines):
                if LABELED.search(ln):
                    continue
                for name, pat, _canon in SYMS:
                    for m in re.finditer(pat, ln):
                        v = m.group(1)
                        data[name][v][rec] += 1
                        if len(ex[name][v]) < 3:
                            ex[name][v].append(f"{rel}:{i + 1}")
    print("=" * 80)
    print("M31 S18 — 符號多義普查（賦值式）")
    print("=" * 80)
    print(f"掃描檔 = {nfiles}\n")
    out = {}
    flags = []
    for name, _pat, canon in SYMS:
        vals = data[name]
        if not vals:
            print(f"{name:16s} —（無賦值式命中）")
            continue
        tot = sum(sum(c.values()) for c in vals.values())
        print(f"{name:16s} 正典 {canon:26s} 不同值 = {len(vals)}｜總命中 {tot}")
        for v, recs in sorted(vals.items(), key=lambda kv: -sum(kv[1].values())):
            n = sum(recs.values())
            top = ", ".join(f"{r}:{c}" for r, c in recs.most_common(4))
            print(f"    {v:>10s} ×{n:<4d} 〔{top}〕  例: {ex[name][v][0] if ex[name][v] else '—'}")
        out[name] = {"canon": canon, "n_values": len(vals),
                     "values": {v: dict(c) for v, c in vals.items()},
                     "examples": {v: e for v, e in ex[name].items()}}
        if len(vals) >= 2:
            flags.append((name, canon, sorted(vals, key=lambda v: -sum(vals[v].values()))))
    print("\n候選多義（≥2 值）:", [f[0] for f in flags])
    json.dump({"files": nfiles, "syms": out,
               "polysemous": [{"sym": a, "canon": b, "values": c} for a, b, c in flags]},
              open(os.path.join(HERE, "data", "20_s18_polysemy.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    with open(os.path.join(HERE, "data", "20_s18_history.jsonl"), "a", encoding="utf-8") as fh:
        fh.write(json.dumps({"ts": datetime.datetime.now().astimezone().isoformat(timespec="seconds"),
                             "files": nfiles, "polysemous": [f[0] for f in flags]},
                            ensure_ascii=False) + "\n")
    print("\nwritten: data/20_s18_polysemy.json")


if __name__ == "__main__":
    main()