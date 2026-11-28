#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M31 scripts/01 — S1/S3/S4 機械掃描（判準見 docs/01_criteria_frozen.md）

S1 三類量層級標註｜S3 三層 λ 搬字｜S4 γ_n 記法約定（/88 vs /90）
只讀 corpus，不寫任何他 M 檔案。
輸出：data/01_scan_layer_tags.json ｜ stdout 全量（tee 至 data/run_01_scan.log）
"""
import json
import os
import re
import sys

ROOT = "/home/wsl/Projects/IDCM-Original/IDCM-v11.0--Reality-Architecture"
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                   "data", "01_scan_layer_tags.json")

EXCLUDE_SUB = (".git/", "_backup/", "data/gap/")
EXCLUDE_SUFFIX = (".pre_patch", ".bak")

# ---------------- S1 ----------------
Q = {
    "PATH": [r"32\.9260", r"0\.329260", r"0\.32926(?!\d)", r"19[,\s]?242[,\s]?720", r"9296/28233"],
    "SIG": [r"0\.0278356689423883\d*", r"1162\s*/\s*41745", r"18[,]?592\s*/\s*667[,]?920"],
    "AGG": [r"[\[（(]\s*[−–-]\s*10\s*,\s*\+?\s*30\s*[\]）)]", r"17\s*[個个]\s*值", r"17\s*值"],
}
T = {
    "PATH": ["路徑層", "路徑加權", "路徑計數", "負權路徑", "負 w 路徑", "per-path", "逐路徑", "路徑數"],
    "SIG": ["簽名層", "逐簽名", "簽名域", "簽名", "667,920", "667920", "1162/41745"],
    "AGG": ["聚合層", "聚合量", "非規範", "元素層", "多路徑求和", "emb 歸一化"],
}

# ---------------- S3 ----------------
LAM_CTX = ["λ", "Lambda", "自耦合", "g₄", "耦合", "⟨W⟩", "μ²"]
FAM = {
    "C": [r"λ_C", r"(?<![\d/])2\s*/\s*123", r"0\.016260\d*", r"(?<![\d/])16\s*/\s*41", r"0\.39024390\d*",
          r"24\s*λ(?!_B)", r"g₄", r"61\.5", r"123\s*/\s*2"],
    "B": [r"λ_B", r"1\.4635254915624211362", r"1\.4635\d*", r"φ⁴\s*−\s*1", r"0\.68328157\d*",
          r"24\s*λ_B"],
    "P": [r"(?<![\d/])1\s*/\s*32", r"0\.03125", r"κ\s*/\s*2"],
}
FAM_TAG = ["λ_C", "λ_B", "標度層", "場值層", "能量預算層", "能量層", "M₀ 層",
           "不可互換", "重標度", "90.0068", "24λ_B", "包 A", "包 C", "κ_lat",
           "替代約定", "層級", "三層"]
P_CTX = ["λ", "κ", "標度", "M₀"]
C41_CTX = ["g₄", "24λ", "自耦合", "λ_C"]
OMEGA = ["Ω_DM", "Ω_Λ", "Ω_m", "41/60", "Ω_b"]

# ---------------- S4 ----------------
CONV90_NAME = ["/90", "Dirichlet", "觀測側", "L=90"]
CONV88_NAME = ["/88", "環鏈", "環側", "世界側", "C=88"]
CONV90_VAL = [r"π\s*n\s*/\s*90", r"n\s*π\s*/\s*90", r"820\.035\d*", r"0\.00487189948035\d*"]
CONV88_VAL = [r"π\s*n\s*/\s*88", r"n\s*π\s*/\s*88", r"784\.964\d*", r"0\.005095770779492917"]
GAM_CTX = ["γ", "sin", "Σγ", "span", "譜"]
SIG_SUM88 = r"Σγ\s*=\s*88(?:\.0)?"
SIG_SUM90 = r"Σγ\s*=\s*90(?:\.0)?"


SELF = "main_problems/m31_record_layer_audit/"
SELF_OUT = ("docs/02_scan_report.md", "docs/03_annotation_diffs.md")


def classify(path):
    if any(s in path for s in EXCLUDE_SUB):
        return "excluded"
    if path.startswith(SELF):
        return "excluded"          # 本 M 全目錄（判準必含 token 定義 ⟹ 自指；見 docs/01 §八①）
    base = os.path.basename(path)
    if any(s in base for s in EXCLUDE_SUFFIX):
        return "excluded"
    if base.endswith(".md"):
        return "md"
    if base.endswith(".py"):
        return "script"
    if base.endswith(".json") or base.endswith(".log"):
        return "artifact"
    return "other"


def blocks_of(lines):
    """return list of (start,end,heading_start,heading_text) for non-empty segments"""
    out = []
    n = len(lines)
    i = 0
    last_head = None
    while i < n:
        if lines[i].strip() == "":
            i += 1
            continue
        s = i
        while i < n and lines[i].strip() != "":
            if re.match(r"^#{1,4}\s", lines[i]):
                last_head = (i, lines[i].rstrip())
            i += 1
        e = i - 1
        out.append((s, e, last_head))
    return out


def block_for(blks, ln):
    for (s, e, h) in blks:
        if s <= ln <= e:
            return s, e, h
    return ln, ln, None


def window_text(lines, s, e, h):
    parts = []
    if h and h[0] < s:
        parts.append(lines[h[0]])
    parts.extend(lines[s:e + 1])
    return "\n".join(parts)


def hits_of(pattern_list, text):
    matched = []
    for p in pattern_list:
        for m in re.finditer(p, text):
            matched.append(m.group(0))
    return matched


def scan_file(path, rel, cls):
    with open(path, encoding="utf-8", errors="replace") as f:
        text = f.read()
    lines = text.split("\n")
    blks = blocks_of(lines)
    rows = {"s1": [], "s3": [], "s4": []}

    # ---------- S1 ----------
    for qi, pats in Q.items():
        for ln0, line in enumerate(lines):
            if not hits_of(pats, line):
                continue
            s, e, h = block_for(blks, ln0)
            wt = window_text(lines, s, e, h)
            tags = sorted({t for t in T[qi] if t in wt})
            corr = [c for c in ("更正", "附註", "非規範", "M31", "audit-only") if c in wt]
            rows["s1"].append({
                "class": cls, "file": rel, "line": ln0 + 1, "quant": qi,
                "tokens": sorted(set(hits_of(pats, line))),
                "line_text": line.rstrip(),
                "block_span": [s + 1, e + 1],
                "heading": (h[1] if h else None),
                "tags_found": tags,
                "correction_context": corr,
                "auto": "tagged" if tags else "untagged",
                "window": (wt[:900] if (not tags) else None),
            })

    # ---------- S3 ----------
    fam_hits = {"C": [], "B": [], "P": [], "AMBIG": []}
    for qi, pats in FAM.items():
        for ln0, line in enumerate(lines):
            found = hits_of(pats, line)
            if not found:
                continue
            s, e, h = block_for(blks, ln0)
            wt = window_text(lines, s, e, h)
            ctx = [c for c in (LAM_CTX if qi != "P" else P_CTX) if c in wt]
            if not ctx:
                fam_hits[qi].append({"file": rel, "line": ln0 + 1, "tokens": sorted(set(found)),
                                     "noise": True, "reason": "無 λ 上下文"})
                continue
            # 16/41 歧義消解（S3 §4.1）
            if qi == "C" and set(found) == {"16/41"} and not any(c in wt for c in C41_CTX):
                fam_hits["AMBIG"].append({"file": rel, "line": ln0 + 1, "tokens": ["16/41"],
                                          "block_head": (h[1] if h else None),
                                          "line_text": line.rstrip()})
                continue
            fam_hits[qi].append({"file": rel, "line": ln0 + 1, "tokens": sorted(set(found)),
                                 "noise": False, "ctx": ctx,
                                 "tags_found": sorted({t for t in FAM_TAG if t in wt}),
                                 "block_span": [s + 1, e + 1],
                                 "heading": (h[1] if h else None),
                                 "line_text": line.rstrip(),
                                 "window": wt})
    # 逐 block 聚合（跨層判死單位）
    aggr = {}
    for qi in ("C", "B", "P"):
        for hit in fam_hits[qi]:
            if hit.get("noise"):
                continue
            key = (hit["file"], tuple(hit.get("block_span", [hit["line"], hit["line"]])))
            d = aggr.setdefault(key, {"file": hit["file"], "block_span": hit["block_span"],
                                      "heading": hit.get("heading"), "fams": set(),
                                      "tags": set(), "lines": [], "tokens": set()})
            d["fams"].add(qi)
            d["tags"].update(hit.get("tags_found", []))
            d["lines"].append(hit["line"])
            d["tokens"].update(hit["tokens"])
    for key, d in aggr.items():
        wt = ""
        # recover window from any hit
        for qi in ("C", "B", "P"):
            for hit in fam_hits[qi]:
                if (hit.get("file"), tuple(hit.get("block_span", []))) == key and not hit.get("noise"):
                    wt = hit.get("window", "")
                    break
            if wt:
                break
        shared = ("16/41" in d["tokens"]) and any(o in wt for o in OMEGA)
        rows["s3"].append({
            "class": cls, "file": d["file"], "block_span": d["block_span"],
            "heading": d["heading"], "fams": sorted(d["fams"]),
            "lines": sorted(set(d["lines"])), "tokens": sorted(d["tokens"]),
            "fam_tags_found": sorted(d["tags"]),
            "shared_value_16_41": shared,
            "auto": ("FLAG-mixed" if (len(d["fams"]) >= 2 and not d["tags"])
                     else ("FLAG-shared" if shared else ("single-fam" if len(d["fams"]) == 1 else "mixed-tagged"))),
            "window": (wt[:1200] if (len(d["fams"]) >= 2 and not d["tags"]) or shared else None),
        })
    rows["s3_ambig"] = fam_hits["AMBIG"]
    rows["s3_noise"] = [x for qi in ("C", "B", "P") for x in fam_hits[qi] if x.get("noise")]

    # ---------- S4 ----------
    for ln0, line in enumerate(lines):
        toks = []
        named = []
        if re.search(r"/90\b", line):
            named.append("/90")
        if re.search(r"/88\b", line):
            named.append("/88")
        if "Dirichlet" in line:
            named.append("Dirichlet")
        if re.search(r"環鏈|環側|世界側", line):
            named.append("環鏈/環側")
        if re.search(r"觀測側|L=90", line):
            named.append("觀測側/L=90")
        if re.search(r"C=88", line):
            named.append("C=88")
        vals = []
        for p in CONV90_VAL:
            for m in re.finditer(p, line):
                vals.append(("90", m.group(0)))
        for p in CONV88_VAL:
            for m in re.finditer(p, line):
                vals.append(("88", m.group(0)))
        for m in re.finditer(SIG_SUM88, line):
            vals.append(("90", m.group(0)))   # Σγ=88 只成立於 /90 約定
        for m in re.finditer(SIG_SUM90, line):
            vals.append(("88", m.group(0)))   # Σγ=90 只成立於 /88 約定
        if not vals and not named:
            continue
        s, e, h = block_for(blks, ln0)
        wt = window_text(lines, s, e, h)
        gam = [c for c in GAM_CTX if c in wt]
        if not gam:
            continue
        blk_named = [x for x in (["/90"] if "/90" in wt else []) +
                     (["/88"] if "/88" in wt else []) +
                     (["Dirichlet"] if "Dirichlet" in wt else []) +
                     (["環鏈/環側"] if re.search(r"環鏈|環側|世界側", wt) else []) +
                     (["觀測側/L=90"] if re.search(r"觀測側|L=90", wt) else [])]
        conv90_vals = [(sd, tk) for sd, tk in vals if sd == "90"]
        canon_vals = [(sd, tk) for sd, tk in vals if sd == "88"]
        if named and not vals:
            auto = "named-hit"
        elif conv90_vals and not blk_named:
            auto = "untagged"          # /90 側數值未標約定 ⟹ 違規候選
        elif conv90_vals and blk_named:
            auto = "tagged"
        elif canon_vals:
            auto = "canon-value"        # canon（/88）側數值；Σγ=90 等，非違規
        else:
            auto = "named-hit"
        rows["s4"].append({
            "class": cls, "file": rel, "line": ln0 + 1,
            "named_tokens": sorted(set(named)),
            "value_tokens": vals,
            "heading": (h[1] if h else None),
            "block_span": [s + 1, e + 1],
            "block_named": sorted(set(blk_named)),
            "gam_ctx": gam,
            "line_text": line.rstrip(),
            "auto": auto,
            "window": (wt[:900] if auto == "untagged" else None),
        })
    return rows


def main():
    files = []
    for dirpath, dirnames, filenames in os.walk(ROOT):
        dirnames[:] = [d for d in dirnames if d not in (".git",)]
        for fn in filenames:
            p = os.path.join(dirpath, fn)
            rel = os.path.relpath(p, ROOT)
            files.append((rel, p, classify(rel)))
    files.sort()

    stats = {c: {"files": 0, "files_with_hits": 0} for c in ("md", "script", "artifact", "other", "excluded")}
    out = {"root": ROOT, "s1": [], "s3": [], "s3_ambig": [], "s3_noise": [], "s4": []}
    excl_hits = 0
    excl_files_hit = 0
    for rel, p, cls in files:
        stats[cls]["files"] += 1
        if cls == "excluded":
            try:
                txt = open(p, encoding="utf-8", errors="replace").read()
            except Exception:  # noqa
                continue
            n = 0
            for pats in list(Q.values()) + list(FAM.values()) + [CONV90_VAL, CONV88_VAL]:
                for pt in pats:
                    n += len(re.findall(pt, txt))
            excl_hits += n
            if n:
                excl_files_hit += 1
            continue
        try:
            rows = scan_file(p, rel, cls)
        except Exception as ex:  # noqa
            print("ERR", rel, ex, file=sys.stderr)
            continue
        n = sum(len(rows[k]) for k in ("s1", "s3", "s4"))
        if n or rows["s3_ambig"] or rows["s3_noise"]:
            stats[cls]["files_with_hits"] += 1
        for k in ("s1", "s3", "s3_ambig", "s3_noise", "s4"):
            out[k].extend(rows[k])

    # ---- summary ----
    def cnt(rows, cls, key="auto", val=None):
        return sum(1 for r in rows if r["class"] == cls and (val is None or r[key] == val))

    print("=" * 78)
    print("M31 S1/S3/S4 機械掃描 — corpus:", ROOT)
    print("=" * 78)
    for c in ("md", "script", "artifact", "other", "excluded"):
        print(f"files[{c:8s}] = {stats[c]['files']:4d}   files_with_hits = {stats[c]['files_with_hits']}")
    print(f"excluded: files_with_token_hits = {excl_files_hit}  token_hits = {excl_hits}  （非正典，不判）")
    out["excluded_stats"] = {"files_with_token_hits": excl_files_hit, "token_hits": excl_hits}
    print()
    print("--- S1 三類量（行級命中） ---")
    for q in ("PATH", "SIG", "AGG"):
        for c in ("md", "script", "artifact"):
            tot = sum(1 for r in out["s1"] if r["quant"] == q and r["class"] == c)
            unt = sum(1 for r in out["s1"] if r["quant"] == q and r["class"] == c and r["auto"] == "untagged")
            filesn = len({r["file"] for r in out["s1"] if r["quant"] == q and r["class"] == c})
            print(f"  {q:4s} {c:8s} hits={tot:3d} files={filesn:2d} untagged={unt:3d}")
    print()
    print("--- S3 三層 λ（block 級） ---")
    for c in ("md", "script", "artifact"):
        rows = [r for r in out["s3"] if r["class"] == c]
        f = {}
        for r in rows:
            f[r["auto"]] = f.get(r["auto"], 0) + 1
        print(f"  {c:8s} blocks={len(rows):3d} " + " ".join(f"{k}={v}" for k, v in sorted(f.items())))
    print(f"  s3 noise(無λ上下文,不計) = {len(out['s3_noise'])}")
    print(f"  s3 OBJ_AMBIG(16/41 非λ)  = {len(out['s3_ambig'])}")
    print()
    print("--- S4 γ 約定記法（行級） ---")
    for c in ("md", "script", "artifact"):
        rows = [r for r in out["s4"] if r["class"] == c]
        f = {}
        for r in rows:
            f[r["auto"]] = f.get(r["auto"], 0) + 1
        print(f"  {c:8s} hits={len(rows):3d} " + " ".join(f"{k}={v}" for k, v in sorted(f.items())))

    print()
    print("--- S1 untagged 清單（md 類，T1 判詞對象） ---")
    for r in out["s1"]:
        if r["class"] == "md" and r["auto"] == "untagged":
            print(f"  {r['file']}:{r['line']} [{r['quant']}] {r['tokens']} | {r['line_text'][:110]}")
    print()
    print("--- S3 FLAG 清單 ---")
    for r in out["s3"]:
        if r["auto"].startswith("FLAG"):
            print(f"  {r['file']}:{r['block_span']} {r['auto']} fams={r['fams']} toks={r['tokens'][:6]}")
    print()
    print("--- S4 untagged 清單 ---")
    for r in out["s4"]:
        if r["auto"] == "untagged":
            print(f"  {r['file']}:{r['line']} vals={r['value_tokens'][:3]} | {r['line_text'][:110]}")

    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    print()
    print("written:", OUT)
    print("TOTALS: s1=%d s3=%d s3_ambig=%d s3_noise=%d s4=%d"
          % (len(out["s1"]), len(out["s3"]), len(out["s3_ambig"]), len(out["s3_noise"]), len(out["s4"])))


if __name__ == "__main__":
    main()
