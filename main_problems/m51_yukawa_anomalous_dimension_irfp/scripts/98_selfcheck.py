#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M51 收尾自檢：RESULT 水位、FAIL 掃描、frozen 產物、四件套狀態一致性。"""
import glob
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

logs = sorted(glob.glob(os.path.join(ROOT, "logs", "*.txt")))
total_pass = total_all = 0
fails = []
for p in logs:
    t = open(p, encoding="utf-8", errors="replace").read()
    m = re.search(r"RESULT (\d+)/(\d+) PASS", t)
    frozen = ".run" in os.path.basename(p)
    if m:
        if not frozen:
            total_pass += int(m.group(1))
            total_all += int(m.group(2))
        print("%-46s RESULT %s/%s%s" % (os.path.basename(p), m.group(1), m.group(2),
                                        "  [FROZEN]" if frozen else ""))
    for line in t.splitlines():
        if line.startswith("[FAIL]"):
            fails.append((os.path.basename(p), line))

print("\ncanonical 水位 = %d/%d PASS" % (total_pass, total_all))
print("FAIL 行數（含 frozen）= %d" % len(fails))
for f in fails:
    print("   ", f[0], "|", f[1][:110])

# 四件套狀態一致性
want = {"state": "closed", "verdict": "negative", "updated": "2026-12-13"}
ok = True
for fn in ["01_problem_record.md", "SESSION_START.md", "README.md"]:
    t = open(os.path.join(ROOT, fn), encoding="utf-8").read()
    for k, v in want.items():
        if k in ("state", "verdict") and fn == "final_result.md":
            continue
        hit = re.search(r"^%s:\s*(\S+)" % k, t, re.M)
        good = bool(hit and hit.group(1) == v)
        ok = ok and good
        print("%-24s %-8s -> %-12s %s" % (fn, k, hit.group(1) if hit else "MISSING",
                                          "OK" if good else "MISMATCH"))
print("\n四件套狀態一致:", ok)

# data json 與 log 水位一致
for jf in sorted(glob.glob(os.path.join(ROOT, "data", "*.json"))):
    if ".run" in os.path.basename(jf):
        continue
    d = json.load(open(jf, encoding="utf-8"))
    print("%-34s n_pass/n_total = %s/%s" % (os.path.basename(jf), d.get("n_pass"), d.get("n_total")))
