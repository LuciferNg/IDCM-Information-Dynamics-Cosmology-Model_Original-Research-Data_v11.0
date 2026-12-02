#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""05 — provenance 掃描：corpus 內「dim 40」型字串之出處、角色分類與源頭自洽性

判準（跑前寫死）：
  G1 鎖定宣告源 ≥1 檔:行（宣告 40 = φ(176)/2，非引用）
  G2 源頭自相矛盾：源頭 script 之【實際輸出】與其 header 宣告不同（header 40／輸出 20）
  G3 全 corpus 之資料檔（json/log/out）中，【不存在】「dim(m=88) 之計算值 = 40」
     （現有命中須逐條歸類為 δ 計數／標籤字串／索引快照，而非維數計算值）
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_DATA = os.path.join(HERE, "data")
REPO = "/home/wsl/Projects/IDCM-Original/IDCM-v11.0--Reality-Architecture"
OWN = HERE

PAT = re.compile(r"(dim\s*=?\s*40|dim40|φ\(176\)\s*/\s*2|phi\(176\)\s*/\s*2)")
ORIGIN_M3 = "main_problems/m3_omega_ratio_lock/scripts/09_round9_gamma1_identity.py"
M3_OUT = "main_problems/m3_omega_ratio_lock/data/09_round9.out"
TEXT_EXT = {".md", ".py", ".sh", ".txt"}
DATA_EXT = {".json", ".log", ".out", ".csv"}

print("=" * 78)
print("M32/05 — provenance 掃描（40 之全部出處 ＋ 源頭自洽性）")
print("=" * 78)

hits = []
for root, _dirs, files in os.walk(REPO):
    for fn in files:
        if fn.startswith(".") or "__pycache__" in root:
            continue
        ext = os.path.splitext(fn)[1].lower()
        if ext not in TEXT_EXT | DATA_EXT:
            continue
        path = os.path.join(root, fn)
        if path.startswith(OWN):
            continue
        try:
            with open(path, encoding="utf-8", errors="replace") as fh:
                for i, line in enumerate(fh, 1):
                    if PAT.search(line):
                        hits.append({"file": os.path.relpath(path, REPO), "line": i,
                                     "ext": ext, "text": line.strip()[:300]})
        except OSError:
            continue


def classify(h):
    # 路徑名假陽性：命中僅來自目錄名 m32_r14_dim40（他記錄之 log／清單列檔名）
    txt2 = h["text"].replace("m32_r14_dim40_provenance", "").replace("m32_r14_dim40", "")
    if not PAT.search(txt2):
        return "路徑名假陽性（m32_r14_dim40 目錄名，非維數值）"
    if h["ext"] in DATA_EXT:
        t = h["text"]
        if "dim40 = 28" in t or '"ref_m88_dim40"' in t:
            return "δ 計數之標籤字串（非維數計算值）"
        if re.search(r"φ\(176\)\s*/\s*2\s*=\s*40|deg\s*@?176\s*=\s*40|φ\(176\)\s*/\s*2\s*（|e₁40", t):
            return "176 鏈之 40（正確陳述）"
        if re.search(r'"dim40_hits"\s*:\s*0', t):
            return "零計數鍵（非宣告）"
        if re.search(r"已開\s*M32|上界", t) and "dim 40" in t:
            return "矛盾引述（記錄本 M 已開，非宣告值）"
        if "m31_record" in h["file"] or "scan_layer_tags" in h["file"]:
            return "M31 索引快照（轉錄）"
        if "dim = φ(176)/2" in t:
            return "轉錄宣告源"
        return "其他資料命中（須人工核）"
    t = h["text"]
    if h["file"] == ORIGIN_M3:
        return "★宣告源（M3 script header，原創）"
    if re.search(r"φ\(176\)\s*/\s*2|phi\(176\)\s*/\s*2|dim\s*=\s*φ\(176\)", t):
        return "下游宣告／轉抄（M14）"
    return "下游引用／摘要"


for h in hits:
    h["role"] = classify(h)

origins = [h for h in hits if h["role"].startswith("★宣告源")]
downstream = [h for h in hits if h["role"].startswith("下游宣告")]
quoted = [h for h in hits if h["role"].startswith("下游引用")]
data_hits = [h for h in hits if h["ext"] in DATA_EXT]

print(f"  總命中 {len(hits)} 條（排除本 M32 記錄自身）")
print(f"    ├ 原創宣告源 : {len(origins)}")
print(f"    ├ 下游宣告   : {len(downstream)}")
print(f"    ├ 下游引用   : {len(quoted)}")
print(f"    └ 資料檔     : {len(data_hits)}")
print("-" * 78)
for label, group in (("【原創宣告源】", origins), ("【下游宣告】", downstream), ("【資料檔命中】", data_hits)):
    print("  " + label)
    if not group:
        print("    （無）")
    for h in group:
        print(f"    {h['file']}:{h['line']}  ⌊{h['role']}⌋")
        print(f"        {h['text'][:180]}")
    print("-" * 78)

# 源頭自洽性：M3 輸出之實際 deg
m3_lines = []
with open(os.path.join(REPO, M3_OUT), encoding="utf-8", errors="replace") as fh:
    m3_lines = fh.readlines()
m3_deg = [ln.strip() for ln in m3_lines if "φ(88)" in ln or "共軛數" in ln or "deg q" in ln]
print("  【源頭 script 之實際輸出】（M3 data/09_round9.out）")
for ln in m3_deg:
    print("    " + ln)
print("-" * 78)

fail = 0
res = {"hits": hits, "origin": origins, "downstream": downstream,
       "quoted": quoted, "data_hits": data_hits, "m3_output_lines": m3_deg, "gates": []}


def gate(name, cond, detail=""):
    global fail
    if not cond:
        fail += 1
    res["gates"].append({"name": name, "pass": bool(cond), "detail": detail})
    print(("  [PASS] " if cond else "  [FAIL] ") + name + (f"  {detail}" if detail else ""))


gate("G1 鎖定原創宣告源 ≥1 檔:行", bool(origins), f"{len(origins)} 條")
gate("G2 源頭自相矛盾（header 40／輸出 20）",
     any("φ(88) = 40" in ln and "deg(α) = 20" in ln for ln in m3_deg)
     and any("共軛數 = 20" in ln for ln in m3_deg),
     "M3 §5 輸出 deg = 20 = φ(88)/2；header §5 宣告 φ(176)/2 = 40")
no_computed = [h for h in data_hits if h["role"] == "其他資料命中（須人工核）"]
gate("G3 無資料檔記錄 dim(m=88) 之計算值 40", not no_computed,
     f"未歸類資料命中 {len(no_computed)} 條；其餘皆 δ 標籤／索引快照")

res["gate_fail"] = fail
with open(os.path.join(OUT_DATA, "05_provenance_scan.json"), "w", encoding="utf-8") as fh:
    json.dump(res, fh, ensure_ascii=False, indent=1)
print(f"  data/05_provenance_scan.json ｜ FAIL = {fail}")
sys.exit(0 if fail == 0 else 1)
