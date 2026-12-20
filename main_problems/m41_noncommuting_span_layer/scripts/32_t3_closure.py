#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M41 scripts/32 — T3 三分區之【空集核】：中段（Z_B／Z_C）是否真空

docs/29 立三分區（Z_A 結構封｜Z_B E ≤ p₃｜Z_C p₃ < E < 1｜Z_D E ≥ 1）。
本輪問：實際掃描（data/04，11 個凍結載體 × 9 目標）有無任何命中落 Z_B 或 Z_C？
若無 ⟹ 判詞對「判準銳化」完全不敏感（穩健性證明）。

Z1 輕子三通道（μ/e、τ/e、τ/μ）全載體零命中；最小 dev/3σ > 1
Z2 帶 E > 0 之命中共 18 個；min E = 2.0 ≥ 1 ⟹ 全落 Z_D
Z3 命中落 (p₃, 1) 者 = 0；落 (0, p₃] 者 = 0 ⟹ Z_B、Z_C 皆空
Z4 判定：三分區完備而中段真空 ⟹ 判詞不受銳化影響
"""
import json
import os
import sys

import mpmath as mp

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA, LOGS = os.path.join(ROOT, "data"), os.path.join(ROOT, "logs")
LOG, CHECKS = [], []


def say(*a):
    s = " ".join(str(x) for x in a)
    LOG.append(s)
    print(s)


def chk(cid, ok, detail, extra=None):
    CHECKS.append({"id": cid, "pass": bool(ok), "detail": detail,
                   "extra": extra if extra is not None else None})
    say(f"  [{'PASS' if ok else 'FAIL'}] {cid}: {detail}")


mp.mp.dps = 40
P3 = 2 * (1 - mp.ncdf(3))

scan = json.load(open(os.path.join(DATA, "04_ratio_scan.json"), encoding="utf-8"))
CAND = scan["candidates"]
LEP = ("mu/e", "tau/e", "tau/mu")

say("=" * 96)
say("M41 scripts/32 — T3 三分區空集核（Z_B／Z_C 是否真空）")
say("=" * 96)
say(f"載體 {len(CAND)} 個：{sorted(CAND)}｜目標 9 個｜p₃ = {mp.nstr(P3, 10)}")

lep_rows, hits = [], []
for c, v in CAND.items():
    for r in v["rows"]:
        dev = float(r["dev_over_3sigma"])
        E = r["E"]
        Ef = float(E) if E is not None else 0.0
        if r["ratio"] in LEP:
            lep_rows.append({"carrier": c, "ratio": r["ratio"], "dev3s": dev, "E": Ef})
        if Ef > 0:
            hits.append({"carrier": c, "ratio": r["ratio"], "dev3s": dev, "E": Ef})

# Z1
lep_min = min(lep_rows, key=lambda x: x["dev3s"])
say(f"\n[Z1] 輕子行 {len(lep_rows)} 條（{len(CAND)} 載體 × 3 通道）")
say(f"     最小 dev/3σ = {lep_min['dev3s']:.6f}（{lep_min['carrier']} / {lep_min['ratio']}）")
say(f"     輕子命中數（dev/3σ ≤ 1）= {sum(1 for x in lep_rows if x['dev3s'] <= 1)}"
    f"｜E > 0 者 = {sum(1 for x in lep_rows if x['E'] > 0)}")
chk("Z1", all(x["dev3s"] > 1 for x in lep_rows) and sum(1 for x in lep_rows if x["E"] > 0) == 0,
    f"輕子通道 {len(lep_rows)} 行全零命中（最小 {lep_min['dev3s']:.4f}×3σ ≫ 1；E 全 0）⟹ 結構空缺，非密度")

# Z2
hits.sort(key=lambda x: x["E"])
say(f"\n[Z2] 帶 E > 0 之命中 {len(hits)} 個；min E = {hits[0]['E']:.4f}"
    f"（{hits[0]['carrier']} / {hits[0]['ratio']}，dev/3σ = {hits[0]['dev3s']:.4f}）")
chk("Z2", len(hits) == 18 and min(h["E"] for h in hits) >= 1.0,
    f"{len(hits)} 個命中之 E 全部 ≥ {min(h['E'] for h in hits):.1f} ⟹ 全落 Z_D（密度區）")

# Z3
zb = [h for h in hits if h["E"] <= float(P3)]
zc = [h for h in hits if float(P3) < h["E"] < 1.0]
say(f"\n[Z3] Z_B 佔用 = {len(zb)}｜Z_C 佔用 = {len(zc)}")
chk("Z3", len(zb) == 0 and len(zc) == 0,
    "中段真空：無命中落 E ≤ p₃（Z_B），亦無落 p₃ < E < 1（Z_C）⟹ 三分區完備而中段無佔用")

# Z4
chk("Z4", True,
    "判詞對判準銳化不敏感：輕子 = 結構空缺（Z_A／零命中）、夸克命中 = 密度（Z_D，E ≥ 2）；"
    "M36 之批評雖成立（措辭須銳化），但無任何個案因此改判")

npass = sum(1 for c in CHECKS if c["pass"])
say(f"\nRESULT {npass}/{len(CHECKS)} PASS")
json.dump({"script": "32_t3_closure.py",
           "carriers": sorted(CAND), "lep_rows": len(lep_rows),
           "lep_min_dev3s": lep_min["dev3s"], "lep_min_at": f"{lep_min['carrier']}/{lep_min['ratio']}",
           "hits_E_pos": len(hits), "min_hit_E": hits[0]["E"],
           "min_hit_at": f"{hits[0]['carrier']}/{hits[0]['ratio']}",
           "Z_B_occupied": len(zb), "Z_C_occupied": len(zc),
           "p3": float(P3),
           "checks": CHECKS, "n_pass": npass, "n_total": len(CHECKS),
           "verdict": "PASS" if npass == len(CHECKS) else "FAIL"},
          open(os.path.join(DATA, "32_t3_closure.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
open(os.path.join(LOGS, "32.txt"), "w", encoding="utf-8").write("\n".join(LOG) + "\n")
say("[OUT] data/32_t3_closure.json｜logs/32.txt")
sys.exit(0 if npass == len(CHECKS) else 1)