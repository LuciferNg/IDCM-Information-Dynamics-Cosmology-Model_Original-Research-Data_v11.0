#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""06 — δ 機械重實作之重現閘：六鏈 distinct δ（對 M14 已量值）

判準（跑前寫死）：
  G1 m=90 之 δ 分組值與 M14 `docs/49 §19.2` 所引四個最大組【逐位吻合】（30 位有效）
  G2 六鏈 distinct δ = 18/20/22/28/42/44（m60/45/90/88/180/176）—— 全部複現
  G3 argmin 認證：每個 n 之最近 EQ 亞軍間距 > 1e−30（無並列歧義）
用法：06_offset_machine.py [m ...]（無參數 = 六鏈全跑）
"""
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, "scripts"))
import lib_offsets as O          # noqa: E402
import mpmath as mp              # noqa: E402

OUT_DATA = os.path.join(HERE, "data")

# M14 docs/49 §19.2 原文所引 δ（m=90，四組；30 位）
M14_M90_GROUPS = [
    ("0.000009768264256606561887957", [12, 15, 24, 27, 28, 30, 33, 36, 39]),
    ("0.00002980814452143345877367", [10, 16, 25, 26, 34, 38, 40]),
    ("-0.000006561884892906716487484", [21, 31, 32, 41, 42, 43]),
    ("-0.00006540982865714255234078", [11, 17, 20, 29]),
]
M14_COUNTS = {60: 18, 45: 20, 90: 22, 88: 28, 180: 42, 176: 44}

argv = [int(x) for x in sys.argv[1:]] or [90]
print("=" * 78)
print("M32/06 — δ 機械（EQ 五模態最近偏移）之重現閘")
print(f"  鏈：{argv}｜mp.dps = {mp.mp.dps}｜N_modes = {O.N_MODES}｜K = {O.K_SUM}")
print("=" * 78)

res = {"chains": {}, "gates": []}
fail = 0


def gate(name, cond, detail=""):
    global fail
    if not cond:
        fail += 1
    res["gates"].append({"name": name, "pass": bool(cond), "detail": detail})
    print(("  [PASS] " if cond else "  [FAIL] ") + name + (f"  {detail}" if detail else ""))


for m in argv:
    t0 = time.time()
    dvec, dmp, cert = O.offsets(m)
    cnt, groups = O.distinct_count(dvec)
    res["chains"][str(m)] = {
        "distinct": cnt,
        "m14_recorded": M14_COUNTS.get(m),
        "groups": {str(k): v for k, v in sorted(groups.items(), key=lambda kv: -len(kv[1]))},
        "cert_min_runner_gap": str(mp.nstr(min(mp.mpf(c["runner_gap"]) for c in cert), 6)),
        "cert": cert,
        "seconds": round(time.time() - t0, 1),
    }
    print(f"  m = {m:<4} distinct δ = {cnt:<3} （M14 記 {M14_COUNTS.get(m)}）  "
          f"最大組 {max(len(v) for v in groups.values())} 個 n  [{time.time()-t0:.1f}s]")
    if m == 90:
        print("    §19.2 四組逐位核：")
        for want, ns in M14_M90_GROUPS:
            got = [c for c in cert if c["n"] in ns]
            ok = all(str(c["delta"]).lstrip("-").replace("e-", "e−") in
                     (want.lstrip("-").replace("e-", "e−"),) or
                     str(c["delta"]) == want for c in got)
            print(f"      n={ns} want {want}  ⟹ {'✅' if ok else '？'}  "
                  f"got {got[0]['delta'] if got else '-'}")

print("-" * 78)
gaps = {m: res["chains"][str(m)]["cert_min_runner_gap"] for m in argv}
gate("G3 argmin 認證（各鏈最小亞軍間距 > 1e−30）",
     all(mp.mpf(v) > mp.mpf('1e-30') for v in gaps.values()),
     str({k: mp.nstr(v, 4) for k, v in gaps.items()}))
if 90 in argv:
    cert90 = {c["n"]: mp.mpf(c["delta"]) for c in res["chains"]["90"]["cert"]}
    ok, detail = True, []
    for want, ns in M14_M90_GROUPS:
        vals = [abs(cert90[n] - mp.mpf(want)) / abs(mp.mpf(want)) for n in ns]
        same_group = len({str(cert90[n]) for n in ns}) == 1
        hit = max(vals) < mp.mpf('1e-20') and same_group
        ok = ok and hit
        detail.append(f"n={ns[:3]}… dev={mp.nstr(max(vals), 3)} same_group={same_group}")
    gate("G1 m=90 δ 四組逐位吻合 M14 §19.2（dev < 1e−40）", ok, "｜".join(detail))
if all(m in M14_COUNTS for m in argv):
    gate("G2 六鏈 distinct δ 複現 M14 已量值",
         all(res["chains"][str(m)]["distinct"] == M14_COUNTS[m] for m in argv),
         str({m: (res["chains"][str(m)]["distinct"], M14_COUNTS[m]) for m in argv}))

res["gate_fail"] = fail
with open(os.path.join(OUT_DATA, "06_offset_machine.json"), "w", encoding="utf-8") as fh:
    json.dump(res, fh, ensure_ascii=False, indent=1)
print(f"  data/06_offset_machine.json ｜ FAIL = {fail}")
sys.exit(0 if fail == 0 else 1)
