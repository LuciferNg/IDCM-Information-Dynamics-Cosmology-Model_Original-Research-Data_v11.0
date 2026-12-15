#!/usr/bin/env /usr/bin/python3
# -*- coding: utf-8 -*-
"""M56 / GA2 — 歸屬索引：v10 未閉合項 在 v11 corpus 之出現位置

輸入：data/01_register_snapshot.json（GA1 產物）
掃描：v11.0/main_problems/m*/ 內全部 .md / .py（唯讀；跳過 data/ 與 logs/）
判據：pid 字面出現（(?<![A-Za-z0-9])TOKEN(?![0-9])），逐檔記次數
輸出：data/02_attribution.json + stdout 摘要（構成 GL1 之機器層，判斷層在 docs/03）

本腳本只做「指針」：出現 ≠ 已承接。歸屬判定必須另讀該 M 之 §一／§八（GA2 第二步）。
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
V11 = "/home/wsl/Projects/IDCM-Original/IDCM-v11.0--Reality-Architecture"
MP = os.path.join(V11, "main_problems")
SNAP = os.path.join(ROOT, "data", "01_register_snapshot.json")
OUT = os.path.join(ROOT, "data", "02_attribution.json")

TEXT_EXT = (".md", ".py", ".json", ".txt")
SKIP_DIRS = {"data", "logs", "__pycache__", ".git"}
MAX_BYTES = 3_000_000


def m_verdicts(snap):
    out = {}
    for p in snap["problems"]:
        pid = p["pid"]
        if re.fullmatch(r"M\d+", pid):
            out[pid] = {"state": p["state"], "verdict": p["verdict"],
                        "title": (p["title"] or "")[:100]}
    return out


def m_of_path(path):
    rel = os.path.relpath(path, MP)
    seg = rel.split(os.sep)[0]
    mm = re.match(r"m(\d+)_", seg)
    return ("M" + mm.group(1)) if mm else seg


def build_pattern(token):
    # token 例如 O222/B2 或 O120 或 P4
    esc = re.escape(token)
    return re.compile(r"(?<![A-Za-z0-9])" + esc + r"(?![0-9])")


def main():
    snap = json.load(open(SNAP, encoding="utf-8"))
    targets = [p for p in snap["problems"]
               if p["version"] == "v10.0" and p["state"] in ("open", "partial")]
    mver = m_verdicts(snap)
    print("M56/GA2 — 歸屬索引（v10 未閉合 %d 項 × v11 corpus）" % len(targets))

    # 預編 regex（長 token 先行，避免 O222 食 O222/B2）
    pats = {}
    for p in targets:
        pats[p["pid"]] = build_pattern(p["pid"])
        if "/" not in p["pid"]:
            pats[p["pid"]] = build_pattern(p["pid"])

    hits = {p["pid"]: {} for p in targets}
    files_scanned = 0
    bytes_scanned = 0
    for dirpath, dirnames, filenames in os.walk(MP):
        dirnames[:] = sorted(d for d in dirnames if d not in SKIP_DIRS)
        for fn in sorted(filenames):
            if not fn.endswith(TEXT_EXT):
                continue
            path = os.path.join(dirpath, fn)
            try:
                if os.path.getsize(path) > MAX_BYTES:
                    continue
                txt = open(path, encoding="utf-8", errors="replace").read()
            except OSError:
                continue
            files_scanned += 1
            bytes_scanned += len(txt)
            slug = m_of_path(path)
            rel = os.path.relpath(path, V11)
            for pid, rx in pats.items():
                n = len(rx.findall(txt))
                if n:
                    d = hits[pid]
                    cur = d.get(slug)
                    if cur is None:
                        d[slug] = {"n": n, "files": [rel]}
                    else:
                        cur["n"] += n
                        cur["files"].append(rel)

    rows = []
    for p in targets:
        d = hits[p["pid"]]
        # 「已判死之 M」之出現 = 最強歸屬信號
        dead = sorted([k for k in d if mver.get(k, {}).get("verdict") in ("negative", "falsified")])
        live = sorted([k for k in d if k not in dead])
        tot = sum(v["n"] for v in d.values())
        rows.append({
            "pid": p["pid"], "state": p["state"], "verdict": p["verdict"],
            "title": (p["title"] or "")[:100],
            "mentions": tot,
            "by_m": {k: d[k]["n"] for k in sorted(d)},
            "dead_m": dead, "live_m": live,
            "top_files": sorted([f for v in d.values() for f in v["files"]])[:6],
        })

    rows.sort(key=lambda r: (-r["mentions"], r["pid"]))
    orphan = [r["pid"] for r in rows if r["mentions"] == 0]
    print("掃描：%d 檔／%.1f MB｜目標 %d" % (files_scanned, bytes_scanned / 1e6, len(rows)))
    print()
    print("== 分佈 ==")
    buckets = {"0（無主）": 0, "1–4": 0, "5–19": 0, "20+": 0}
    for r in rows:
        n = r["mentions"]
        k = "0（無主）" if n == 0 else "1–4" if n < 5 else "5–19" if n < 20 else "20+"
        buckets[k] += 1
    for k in ("0（無主）", "1–4", "5–19", "20+"):
        print("  %-8s %d" % (k, buckets[k]))
    print()
    print("== 高歸屬（20+ 提及；前 30）==")
    for r in rows[:30]:
        print("  %-14s %-8s n=%-4d dead=%-12s live=%s"
              % (r["pid"], r["state"], r["mentions"],
                 ",".join(r["dead_m"][:3]) or "-", ",".join(r["live_m"][:4]) or "-"))
    print()
    print("== 無主（v11 corpus 零提及）= %d ==" % len(orphan))
    print("  " + " ".join(orphan))
    print()

    payload = {
        "scanned": {"files": files_scanned, "bytes": bytes_scanned, "root": MP},
        "targets": len(rows),
        "orphan": orphan,
        "buckets": buckets,
        "rows": rows,
        "m_verdicts": mver,
    }
    with open(OUT, "w", encoding="utf-8") as fh:
        json.dump(payload, fh, ensure_ascii=False, indent=1)
    print("data → %s" % OUT)
    return 0


if __name__ == "__main__":
    sys.exit(main())
