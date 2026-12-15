#!/usr/bin/env /usr/bin/python3
# -*- coding: utf-8 -*-
"""M56 / GL4 — 陳舊界線清查（v10 corpus 之觀測限制 vs 當前權威值）

方法：逐條「權威值替換表」（每列附權威來源與日期，與 01_problem_record §三 G2–G6 同源），
對 v10 全樹 .md/.py/.tex/.txt 逐檔掃描，記命中檔數與樣本位置。
只報「命中」；唔改任何 v10 檔（本 M 無寫入權，且版本方向禁止）。

輸出：data/08_stale.json；stdout：每條命中數＋樣本（前 3 檔）。
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
V10 = "/home/wsl/Projects/IDCM-Original/IDCM-v10.0--It-From-Beat"
OUT = os.path.join(ROOT, "data", "08_stale.json")

TEXT_EXT = (".md", ".py", ".tex", ".txt", ".json", ".csv")
SKIP = {"data", "logs", "__pycache__", ".git", "backups", "figures", "plots"}
MAXB = 4_000_000

# 每列：(代號, 正則, 陳舊內容, 當前權威值, 來源, 日期, 判態)
TABLE = [
 ("SL1", r"0\.072\s*eV|Σm\s*[<＜]\s*0\.072|< 0\.072",
  "DESI Σmν < 0.072 eV", "DESI DR2 < 0.064 eV（w0wa < 0.16 eV）",
  "G2（2026-12-14 實查）", "2026-12-14", "陳舊"),
 ("SL2", r"CMB[\-\s]?S4",
  "CMB-S4 為活路", "CMB-S4 2025-07-09 起 DOE/NSF 不再支持、項目終止",
  "G5（官方公告）", "2025-07-09", "已死路線"),
 ("SL3", r"LiteBIRD",
  "LiteBIRD 2030s 發射", "JAXA 延至 FY2036",
  "G5（JAXA 2026-01 公告）", "2026-01", "延期"),
 ("SL4", r"73\.04|72\.4\s*±|H0\s*=\s*72|H₀\s*=\s*72",
  "H₀ ≈ 72–73（SH0ES 支）", "TDCOSMO 2026 H₀=71.1⁺²·⁴₋₂·₃（獨立於階梯）；IDCM 71.157 支 −0.02σ",
  "G3（arXiv:2610.14881）", "2026-10-10", "須更新"),
 ("SL5", r"HL[\-\s]?LHC|FCC[\-\s]?ee",
  "HL-LHC／FCC-ee 觸發器", "LHC Run 3 於 2026-06-29 結束；Run 4 要 2028",
  "G5（CERN）", "2026-06-29", "凍結≥18月"),
 ("SL6", r"m_\{?ββ\}?|0νββ|neutrinoless",
  "0νββ 靈敏度當可判", "LEGEND-200 61 kg·yr＋KamLAND-Zen 2.1 ton·yr ⟹ 比 IDCM 帶 [5.94,22.88] meV 仍差 1–2 量級",
  "G4（PRL 136,022701）", "2026-01-16", "未達精度"),
 ("SL7", r"Gaia\s*DR3|Gaia\s*EDR3",
  "Gaia DR3/EDR3 為最新", "Gaia DR4 於 2026-12-02 開放（O186 已於 12-05 消化）",
  "G3（ESA）", "2026-12-02", "陳舊"),
 ("SL8", r"SPT[\-\s]?3G|ACT\s*DR6",
  "高ℓ 尾部上限 ℓ≲2000", "SPT-3G D1 high-ℓ TT 到 ℓ=11000 已公開；ACT DR6.02 全量已公開",
  "G2／G4（arXiv:2601.20551）", "2026-12-14", "已到·未消化"),
 ("SL9", r"PR4|Planck\s*PR4",
  "Planck PR4 為下一代", "PR4 仍未發佈；LK 內核/NC 重算未落地 ⟹ 2025 後不得當已到",
  "G2（corpus 自述上限）", "2026-12-14", "未到"),
 ("SL10", r"m_u\s*=\s*2\.14|m_u\s*=\s*2\.15",
  "m_u 用舊 PDG 值", "PDG 2026：m_u = 2.16 ± 0.07 (90% CL)；IDCM Q1 預言 2.1498 −0.24σ",
  "G3（PDG 2026）", "2026", "同值·零新預言力"),
]


def main():
    hits = {c: [] for c, *_ in TABLE}
    files = 0
    bytes_ = 0
    rx = [(c, re.compile(p)) for c, p, *_ in TABLE]
    for dirpath, dirnames, filenames in os.walk(V10):
        dirnames[:] = sorted(d for d in dirnames if d not in SKIP)
        for fn in sorted(filenames):
            if not fn.endswith(TEXT_EXT):
                continue
            path = os.path.join(dirpath, fn)
            try:
                if os.path.getsize(path) > MAXB:
                    continue
                txt = open(path, encoding="utf-8", errors="replace").read()
            except OSError:
                continue
            files += 1
            bytes_ += len(txt)
            for c, r in rx:
                n = len(r.findall(txt))
                if n:
                    hits[c].append({"file": os.path.relpath(path, V10), "n": n})
    print("M56/GL4 — 陳舊界線清查（v10 corpus）")
    print("掃描：%d 檔／%.1f MB（%s）" % (files, bytes_ / 1e6, V10))
    print()
    rows = []
    for c, pat, old, new, src, date, kind in TABLE:
        hs = hits[c]
        nf = len(hs)
        nt = sum(h["n"] for h in hs)
        rows.append({"code": c, "pattern": pat, "old": old, "authoritative": new,
                     "source": src, "date": date, "state": kind,
                     "files": nf, "occurrences": nt,
                     "sample": [h["file"] for h in sorted(hs, key=lambda x: -x["n"])[:3]]})
        print("%-4s %-12s 檔 %-4d 次 %-5d  %s" % (c, kind, nf, nt, old))
        for s in [h["file"] for h in sorted(hs, key=lambda x: -x["n"])[:2]]:
            print("       · %s" % s)
    tot_files = len({h["file"] for hs in hits.values() for h in hs})
    print()
    print("受影響檔總數（去重）= %d｜條目 %d" % (tot_files, len(TABLE)))
    json.dump({"scanned": {"files": files, "bytes": bytes_, "root": V10},
               "table": rows, "affected_files": tot_files},
              open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("data → %s" % OUT)
    return 0


if __name__ == "__main__":
    sys.exit(main())
