#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M31 scripts/08 — S4b／S6／S5b（本輪 handoff 三項）

S4b  M14 γ 除數普查（/90 vs /88）：回應 M27 handoff（2026-11-30 11:53）
      · 逐檔計數（docs／scripts），並標出「同檔雙約定」
      · 判準：/90 屬 Dirichlet Z₉₀（M14 四腿頂點本身；Σγ=88）；
              /88 屬環鏈（v11 正典；Σγ=90）⟹ 兩者**不可互換**（§四十九 no-go）
              「舊記法」= 錯誤措辭（/90 非被取代，而係另一鏈）
S6   E_kchain 慣例普查（A bare／B CY₃=134／C CY₃=135）：回應 M25 handoff(b)
      · A 正典 6417006508.57｜B 6871728281.25｜C 6875364116.32（M8 docs/18）
      · 命中 B／C 之 block 須標「convention variant」
S5b  defect-anchor 重掃（M30 docs/07 §4 規格完整 token）：回應 M25 handoff(a)

輸出：data/08_handoff_scans.json
"""
import json
import os
import re

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = "/home/wsl/Projects/IDCM-Original/IDCM-v11.0--Reality-Architecture"
OUT = os.path.join(HERE, "data", "08_handoff_scans.json")
SELF = "main_problems/m31_record_layer_audit/"
M14 = f"{ROOT}/main_problems/m14_uds_assignment"

RE_D90 = re.compile(r"/\s*90\b|÷\s*90|π\s*n\s*/\s*90|n\s*π\s*/\s*90|Z₉₀|Z_90")
RE_D88 = re.compile(r"/\s*88\b|÷\s*88|π\s*n\s*/\s*88|n\s*π\s*/\s*88|Z₈₈|Z_88")
RE_EK = re.compile(r"E_?kchain|E₀|E0|√\s*\(\s*M_Pl|M_Pl\s*·\s*ħω|ħω_ring\s*\)")
EK_VALS = {  # M8 docs/18 §1
    "A": ["6417006508.57", "6.4170065086e9", "6417006419", "6.417006419e9", "4.347964181"],
    "B": ["6871728281.25", "6871728281", "6.871728e9", "4.060247045"],
    "C": ["6875364116.32", "6875364116", "6.875364116e9", "4.05809990195382"],
}
EK_TAG = ["convention variant", "convention-variant", "慣例變體", "變體", "variant",
          "敏感度", "sensitivity", "非正典", "B↔C", "134/2025", "135/2025"]
RE_ZP = re.compile(r"零參數|零自由參數|零新參數|zero-parameter|無自由參數")
RE_M0 = re.compile(r"M₀|M0|M_0|N_O38|M_Pl\s*/\s*M₀|M₀\s*/\s*ħω")
ANCHOR_TAGS = ["defect anchor", "defect-anchor", "缺陷錨", "−1 defect", "-1 defect",
               "0-anchor", "1 defect", "M₀ 校準", "非 axiom", "非公設"]


def read(p):
    with open(p, encoding="utf-8", errors="replace") as f:
        return f.read()


def blocks(lines):
    out, s, head = [], None, None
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


def s4b():
    rows = []
    for dp, dn, fn in os.walk(M14):
        for f in fn:
            if not (f.endswith(".md") or f.endswith(".py")):
                continue
            p = os.path.join(dp, f)
            rel = os.path.relpath(p, M14)
            txt = read(p)
            n90 = len(RE_D90.findall(txt))
            n88 = len(RE_D88.findall(txt))
            if n90 + n88 == 0:
                continue
            rows.append({"file": rel, "d90": n90, "d88": n88,
                         "verdict": ("mixed" if n90 and n88 else ("d90" if n90 else "d88"))})
    rows.sort(key=lambda r: -(r["d90"] + r["d88"]))
    mixed = [r for r in rows if r["verdict"] == "mixed"]
    print("── S4b M14 γ 除數普查 ──")
    print(f"檔數（有 γ 記法）= {len(rows)}｜全 /90 = {sum(1 for r in rows if r['verdict']=='d90')}"
          f"｜全 /88 = {sum(1 for r in rows if r['verdict']=='d88')}｜混合 = {len(mixed)}")
    for r in rows[:10]:
        print(f"   {r['verdict']:5s} d90={r['d90']:4d} d88={r['d88']:3d}  {r['file']}")
    if mixed:
        print("   混合檔：")
        for r in mixed:
            print(f"     d90={r['d90']:4d} d88={r['d88']:3d}  {r['file']}")
    # docs/49 逐節
    d49 = read(f"{M14}/docs/49_final_push.md")
    sec = []
    cur = None
    for l in d49.split("\n"):
        m = re.match(r"^## (§[^\s]+.*)$", l)
        if m:
            cur = {"head": m.group(1)[:60], "d90": 0, "d88": 0}
            sec.append(cur)
        if cur is not None:
            cur["d90"] += len(RE_D90.findall(l))
            cur["d88"] += len(RE_D88.findall(l))
    print("   docs/49 逐節（d90,d88）：")
    for s in sec:
        if s["d90"] or s["d88"]:
            print(f"     ({s['d90']:2d},{s['d88']:2d})  {s['head']}")
    return {"files": rows, "docs49_sections": sec}


def s6():
    hits = []
    nfiles = 0
    for dp, dn, fn in os.walk(ROOT):
        dn[:] = [d for d in dn if d not in (".git", "_backup", "gap")]
        for f in fn:
            if not f.endswith(".md"):
                continue
            p = os.path.join(dp, f)
            rel = os.path.relpath(p, ROOT)
            if rel.startswith(SELF):
                continue
            lines = read(p).split("\n")
            any_hit = False
            for (a, b, head) in blocks(lines):
                blk = "\n".join(lines[a:b + 1])
                if not RE_EK.search(blk):
                    continue
                fams = sorted({k for k, vals in EK_VALS.items()
                               if any(v in blk for v in vals)})
                if not fams:
                    continue
                any_hit = True
                hits.append({"file": rel, "block": [a + 1, b + 1], "heading": head,
                             "families": fams,
                             "tags": [t for t in EK_TAG if t in blk],
                             "window": blk[:800]})
            if any_hit:
                nfiles += 1
    print()
    print("── S6 E_kchain 慣例普查 ──")
    print(f"block 命中 = {len(hits)}｜檔數 = {nfiles}")
    from collections import Counter
    c = Counter(tuple(h["families"]) for h in hits)
    for k, v in c.most_common():
        print(f"   {v:3d}  族 {k}")
    bad = [h for h in hits if any(f in ("B", "C") for f in h["families"]) and not h["tags"]]
    print(f"   B／C 未標 variant = {len(bad)}")
    for h in bad[:20]:
        print(f"     {h['file']}:{h['block'][0]}-{h['block'][1]}  fam={h['families']}")
        print(f"        {h['window'].split(chr(10))[0][:110]}")
    return {"hits": hits, "untagged_BC": bad}


def s5b():
    hits, nfiles = [], 0
    for dp, dn, fn in os.walk(ROOT):
        dn[:] = [d for d in dn if d not in (".git", "_backup", "gap")]
        for f in fn:
            if not f.endswith(".md"):
                continue
            p = os.path.join(dp, f)
            rel = os.path.relpath(p, ROOT)
            if rel.startswith(SELF):
                continue
            lines = read(p).split("\n")
            any_hit = False
            for (a, b, head) in blocks(lines):
                strict = [i + 1 for i in range(a, b + 1)
                          if RE_ZP.search(lines[i]) and RE_M0.search(lines[i])]
                if not strict:
                    continue
                blk = "\n".join(lines[a:b + 1])
                any_hit = True
                hits.append({"file": rel, "block": [a + 1, b + 1], "heading": head,
                             "strict_lines": strict,
                             "tags": [t for t in ANCHOR_TAGS if t in blk]})
            if any_hit:
                nfiles += 1
    tagged = sum(1 for h in hits if h["tags"])
    print()
    print("── S5b defect-anchor（M30 §4 規格；含 N_O38／M_Pl/M₀ 變體）──")
    print(f"block = {len(hits)}｜檔數 = {nfiles}｜已標 = {tagged}｜未標 = {len(hits)-tagged}")
    unt = [h for h in hits if not h["tags"]]
    from collections import Counter
    print("   未標按記錄：", dict(Counter(h["file"].split("/")[1] if "/" in h["file"] else "ROOT"
                                     for h in unt)))
    return {"hits": hits, "tagged": tagged, "untagged": len(hits) - tagged}


def main():
    out = {"s4b": s4b(), "s6": s6(), "s5b": s5b()}
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    print()
    print("written:", OUT)


if __name__ == "__main__":
    main()