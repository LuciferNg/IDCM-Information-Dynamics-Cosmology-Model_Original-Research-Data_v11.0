#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M59 scripts/31 — R8 L3 文檔交叉核（docs/17,18 ↔ data/30）"""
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
    print(("  PASS " if ok else "  FAIL ") + tag + (("  " + str(detail)) if detail != "" else ""))

rd = lambda p: open(os.path.join(ROOT, p), encoding='utf-8').read()
dj = lambda n: json.load(open(os.path.join(ROOT, 'data', n), encoding='utf-8'))
print("== M59/31 R8 L3 文檔交叉核 ==")
d17 = rd('docs/17_r8_prereg.md'); d18 = rd('docs/18_r8_results.md'); d = dj('30_r8_defect.json')
S = d['summary']

chk("L3 data/30 = 9/9", d['result'] == '9/9', d['result'])
chk("L3 span(C₈₈) = 784.964664 在 docs/18", '784.964664' in d18, "")
chk("L3 A4 最大增益 1.3294 在 docs/18", '1.3294' in d18, "")
chk("L3 P₈₇ = 3066.93（比值 3.907）在 docs/18", '3066.93' in d18 and '3.907' in d18, "")
chk("L3 飽和值 3138.525（4N²/π²）在 docs/18", '3138.525' in d18, "")
chk("L3 上確界資料一致：sup = 3137.86 ± 2",
    abs(float(str(S['weak_link_saturation'])) - 3137.858) < 2, str(S['weak_link_saturation']))
chk("L3 差 17.14 dex 之陳述與 data 一致",
    abs((float(mp.log10(mp.mpf(S['T']))) - float(mp.log10(mp.mpf(S['sup_defect_span'])))) - 17.14) < 0.05,
    "%.3f dex" % (float(mp.log10(mp.mpf(S['T']))) - float(mp.log10(mp.mpf(S['sup_defect_span'])))))
chk("L3 docs/17 §6 勘誤 E1–E4", '§6 勘誤' in d17 and all(('E%d' % i) in d17 for i in range(1, 5)), "")
chk("L3 docs/18 殘留 EJ1–EJ4", all(('EJ%d' % i) in d18 for i in range(1, 5)), "")
refs = sorted(set(re.findall(r'scripts/(\d\d)', d17 + d18)))
missing = [r for r in refs if not glob.glob(os.path.join(ROOT, 'scripts', r + '*.py'))]
chk("L3 文檔引用腳本存在", not missing, "refs=%s" % refs)

print()
print("RESULT %d/%d PASS" % (n_ok, n_all))
if fails: print("  FAILED:", fails)
sys.exit(0 if n_ok == n_all else 1)
