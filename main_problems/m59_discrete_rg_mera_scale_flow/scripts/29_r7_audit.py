#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M59 scripts/29 — R7 L3 文檔交叉核（docs/15,16 ↔ data/28）"""
import sys, os, json, glob, re
import mpmath as mp
mp.mp.dps = 40
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
n_ok = n_all = 0
fails = []
def chk(tag, ok, detail=""):
    global n_ok, n_all
    n_all += 1; n_ok += 1 if ok else 0
    if not ok: fails.append(tag)
    print(("  PASS " if ok else "  FAIL ") + tag + ("  " + detail if detail else ""))

rd = lambda p: open(os.path.join(ROOT, p), encoding='utf-8').read()
dj = lambda n: json.load(open(os.path.join(ROOT, 'data', n), encoding='utf-8'))
print("== M59/29 R7 L3 文檔交叉核 ==")
d15 = rd('docs/15_r7_prereg.md'); d16 = rd('docs/16_r7_results.md'); d = dj('28_r7_A_closed.json')

chk("L3 data/28 = 9/9", d['result'] == '9/9', d['result'])
chk("L3 A_m 閉式四值在 docs/16",
    all(t in d16 for t in ('0.0866025404', '0.0246480156', '0.0069507713')), "")
chk("L3 A_1 = 1 且標明帶頂制", 'A_1 = 2·f(x*_{m=1}) = 1' in d16, "")
chk("L3 N* 三值在 docs/16", all(t in d16 for t in ('8.604', '6.725', '6.279')), "")
chk("L3 支配條件 A_m < N/π 明寫", 'A_m < N/π' in d16, "")
chk("L3 A_100/A_99 = 0.2513 → 1/4", '0.2513' in d16, "")
chk("L3 docs/15 §5 勘誤 E1–E2", '§5 勘誤' in d15 and all(('E%d' % i) in d15 for i in range(1, 3)), "")
chk("L3 docs/16 殘留 EI1–EI3", all(('EI%d' % i) in d16 for i in range(1, 4)), "")
chk("L3 data 之 A_closed 與 docs/16 一致",
    abs(float(mp.mpf(d['summary']['A_closed']['2'])) - 0.0866025404) < 1e-9, d['summary']['A_closed']['2'])
refs = sorted(set(re.findall(r'scripts/(\d\d)', d15 + d16)))
missing = [r for r in refs if not glob.glob(os.path.join(ROOT, 'scripts', r + '*.py'))]
chk("L3 文檔引用腳本存在", not missing, "refs=%s" % refs)

print()
print("RESULT %d/%d PASS" % (n_ok, n_all))
if fails: print("  FAILED:", fails)
sys.exit(0 if n_ok == n_all else 1)
