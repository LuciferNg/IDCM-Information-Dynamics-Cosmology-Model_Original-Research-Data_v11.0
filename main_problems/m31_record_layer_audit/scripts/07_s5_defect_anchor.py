#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M31 scripts/07 — S5：M₀ defect-anchor 標註掃描（M30 note 2026-11-30 提議之審計規則）

規則（M30 → M31 note；調律者 2026-11-28 慣例）：
  M₀ = defect anchor（理論缺陷／未閉合），非 axiom ⟹
  ① 含 M₀ 之量在「零參數／零自由參數」宣稱中必須扣 1 defect anchor（不得稱零參數）
  ② 引力／真空側 = 0-anchor
本腳本只做機械掃描（block = 連續非空行 ∪ 最近標題），逐命中記窗口；
裁定屬 M31 docs/04（人工）。

輸出：data/07_s5_defect_anchor.json
"""
import json
import os
import re

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = "/home/wsl/Projects/IDCM-Original/IDCM-v11.0--Reality-Architecture"
OUT = os.path.join(HERE, "data", "07_s5_defect_anchor.json")
SELF = "main_problems/m31_record_layer_audit/"
EXCL = (".git/", "_backup/", "data/gap/")

PAT_ZP = re.compile(r"零參數|零自由參數|零新參數|zero-parameter|0 參數|無自由參數")
PAT_M0 = re.compile(r"M₀|M0|M_0|N_O38|M_Pl\s*/\s*M₀")
TAG_ANCHOR = ["defect anchor", "defect-anchor", "缺陷錨", "缺陷標註", "扣 1", "−1 anchor",
              "-1 anchor", "1 defect", "非 axiom", "非公設"]


NEG = ("非", "不", "禁", "違", "無", "放行", "豁免", "缺口", "類", "族", "化")
NEG_BEFORE = ("不主張", "不能說", "不得稱", "不宜寫", "禁", "防")


def claimed_zp(line: str) -> bool:
    """回 True 僅當該行存在「宣稱式」零參數（排否定式／術語式）。"""
    for m in PAT_ZP.finditer(line):
        i, j = m.start(), m.end()
        if j < len(line) and line[j] in "類族化":      # 零參數類/族/化 = 判詞術語
            continue
        win = line[max(0, i - 14):min(len(line), j + 8)]
        if any(n in win for n in NEG):
            continue
        if any(b in line[max(0, i - 10):i] for b in NEG_BEFORE):
            continue
        return True
    return False


def blocks(lines):
    out, s = [], None
    head = None
    for i, l in enumerate(lines):
        if re.match(r"^#{1,4}\s", l):
            head = l.rstrip()
        if l.strip() == "":
            if s is not None:
                out.append((s, i - 1, head))
                s = None
        elif s is None:
            s = i
    if s is not None:
        out.append((s, len(lines) - 1, head))
    return out


def main():
    hits = []
    nfiles = 0
    for dp, dn, fn in os.walk(ROOT):
        dn[:] = [d for d in dn if not any(x in os.path.join(dp, d) + "/" for x in EXCL)]
        for f in fn:
            if not f.endswith(".md"):
                continue
            rel = os.path.relpath(os.path.join(dp, f), ROOT)
            if rel.startswith(SELF):
                continue
            p = os.path.join(dp, f)
            txt = open(p, encoding="utf-8", errors="replace").read()
            lines = txt.split("\n")
            any_hit = False
            for (a, b, head) in blocks(lines):
                blk = "\n".join(lines[a:b + 1])
                strict_lines = [i + 1 for i in range(a, b + 1)
                                if claimed_zp(lines[i]) and PAT_M0.search(lines[i])]
                weak = False
                if not strict_lines:
                    # 鄰行（±1）判定：避免大表 block 假陽性，但仍捕捉「宣稱句→數字行」之相鄰寫法
                    for i in range(a, b + 1):
                        win = "\n".join(lines[max(a, i - 1):min(b, i + 1) + 1])
                        if PAT_ZP.search(win) and PAT_M0.search(win):
                            weak = True
                            break
                # weak 細分（N1）：表列跨行 = FP；code fence 內相鄰（≤8 行）= 候選；prose 相鄰 = 候選
                weak_kind, weak_cand = None, None
                if not strict_lines and weak:
                    zl = [i for i in range(a, b + 1) if claimed_zp(lines[i])]
                    ml = [i for i in range(a, b + 1) if PAT_M0.search(lines[i])]
                    pairs = [(z, m) for z in zl for m in ml if abs(z - m) <= 1]
                    if not pairs:
                        continue
                    z, m = pairs[0]
                    is_table = lines[z].lstrip().startswith("|") or lines[m].lstrip().startswith("|")
                    # code fence 判定：向前數 ``` 之奇偶
                    fences = sum(1 for j in range(0, z) if lines[j].lstrip().startswith("```")) % 2
                    in_code = fences == 1
                    short_code = in_code and (b - a) <= 8
                    weak_kind = "table" if is_table else ("code-short" if short_code else ("code-long" if in_code else "prose"))
                    weak_cand = weak_kind in ("code-short", "prose")
                    if not weak_cand:
                        continue
                if not strict_lines and not weak:
                    continue
                any_hit = True
                hits.append({
                    "file": rel, "block": [a + 1, b + 1], "heading": head,
                    "strict": bool(strict_lines), "strict_lines": strict_lines,
                    "weak_kind": weak_kind, "weak_candidate": weak_cand,
                    "anchor_tags": [t for t in TAG_ANCHOR if t in blk],
                    "zp_tokens": sorted(set(PAT_ZP.findall(blk))),
                    "m0_count": len(PAT_M0.findall(blk)),
                    "window": blk[:1200],
                })
            if any_hit:
                nfiles += 1

    tagged = sum(1 for h in hits if h["anchor_tags"])
    strict = [h for h in hits if h.get("strict")]
    weak = [h for h in hits if not h.get("strict")]
    print("=" * 78)
    print("M31 S5 — 零參數宣稱 ∧ M₀ 引用（defect-anchor 標註掃描）")
    print("=" * 78)
    print(f"block 命中 = {len(hits)}｜檔數 = {nfiles}｜已帶 anchor 標註 = {tagged}｜未標 = {len(hits) - tagged}")
    import collections as _c
    wk = _c.Counter(h.get("weak_kind") for h in weak)
    print(f"  strict（同句）= {len(strict)}｜weak（鄰行）= {len(weak)}  細分 {dict(wk)}")
    cand = [h for h in hits if h.get("weak_candidate")]
    print(f"  weak 候選（code-short／prose）= {len(cand)}")
    from collections import Counter
    c = Counter(h["file"].split("/")[1] if "/" in h["file"] else "ROOT" for h in hits)
    print("按記錄分佈：")
    for k, v in c.most_common(30):
        print(f"  {v:3d}  {k}")
    print()
    print("未標（候選違規）前 25 行：")
    n = 0
    for h in hits:
        if h["anchor_tags"]:
            continue
        print(f"  {h['file']}:{h['block'][0]}-{h['block'][1]}  zp={h['zp_tokens'][:2]}  M₀×{h['m0_count']}")
        print(f"      {(h['window'].split(chr(10))[0])[:110]}")
        n += 1
        if n >= 25:
            break
    out = {"rule": "M₀ = defect anchor；含 M₀ 之量禁稱『零參數』；引力／真空側 0-anchor",
           "hits": hits,
           "summary": {"blocks": len(hits), "files": nfiles,
                       "weak_candidates": len([h for h in hits if h.get("weak_candidate")]),
                       "tagged": tagged, "untagged": len(hits) - tagged,
                       "strict": len(strict), "weak": len(weak),
                       "by_pid": dict(c)}}
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    print()
    print("written:", OUT)


if __name__ == "__main__":
    main()
