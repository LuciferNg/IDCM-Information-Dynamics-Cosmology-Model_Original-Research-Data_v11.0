#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M59 scripts/35 — R10 L3 文檔交叉核（docs/21,22 ↔ data/34）"""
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
print("== M59/35 R10 L3 文檔交叉核 ==")
d21 = rd('docs/21_r10_prereg.md'); d22 = rd('docs/22_r10_results.md'); d = dj('34_r10_ek4_eh1.json')
S = d['summary']

chk("L3 data/34 = 12/12", d['result'] == '12/12', d['result'])
chk("L3 ratio = 22 在 docs/22", '22.0000000000037' in d22 and abs(float(S['ratio']) - 22) < 1e-9, "")
chk("L3 λ_max = 88 = N 在 docs/22", '88.0000000000' in d22, "")
chk("L3 17,269.2226 = 22 × 784.9646644", '22 × 784.9646644' in d22, "")
chk("L3 22 = N/4 = W（ℓ_sync/2）明寫", 'N/4' in d22 and 'W' in d22, "")
chk("L3 退化點三例在 docs/22", all(t in d22 for t in ('−179.2542', '1.6005', '+1.000')), "")
chk("L3 docs/21 §5 勘誤 E1", '§5 勘誤' in d21 and 'E1' in d21, "")
chk("L3 docs/22 殘留 EL1–EL5", all(('EL%d' % i) in d22 for i in range(1, 6)), "")
refs = sorted(set(re.findall(r'scripts/(\d\d)', d21 + d22)))
missing = [r for r in refs if not glob.glob(os.path.join(ROOT, 'scripts', r + '*.py'))]
chk("L3 文檔引用腳本存在", not missing, "refs=%s" % refs)

print()
print("RESULT %d/%d PASS" % (n_ok, n_all))
if fails: print("  FAILED:", fails)
sys.exit(0 if n_ok == n_all else 1)
