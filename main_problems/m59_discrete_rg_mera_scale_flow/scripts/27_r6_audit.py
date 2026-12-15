#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M59 scripts/27 — R6 L3 文檔交叉核（docs/13,14 ↔ data/26）"""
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
print("== M59/27 R6 L3 文檔交叉核 ==")
d13 = rd('docs/13_r6_prereg.md'); d14 = rd('docs/14_r6_results.md'); d = dj('26_r6_gap_law.json')

chk("L3 data/26 = 12/12", d['result'] == '12/12', d['result'])
chk("L3 指數 2m−1 四例在 docs/14",
    all(t in d14 for t in ('1.00046', '2.99676', '4.99598', '6.99534')), "")
chk("L3 A_m 四常數在 docs/14",
    all(t in d14 for t in ('1.0000', '0.086603', '0.024648', '0.0069508')), "")
chk("L3 支配比值 0.3535 在 docs/14", '0.3535' in d14 or '0.35355' in d14, "")
chk("L3 命中 0 與 λ=0.0144", d['summary']['hits'] == [] and ('0.0144' in d14),
    "λ=%s" % d['summary']['lambda'])
chk("L3 docs/13 §6 勘誤 E1–E5", '§6 勘誤' in d13 and all(('E%d' % i) in d13 for i in range(1, 6)), "")
chk("L3 docs/14 明示 P4 部分否證（m=1/r=2 落 −2、r=3 部分失效）",
    '−2.00' in d14 or '-2.00' in d14, "")
chk("L3 docs/14 殘留 EH1–EH3", all(('EH%d' % i) in d14 for i in range(1, 4)), "")
refs = sorted(set(re.findall(r'scripts/(\d\d)', d13 + d14)))
missing = [r for r in refs if not glob.glob(os.path.join(ROOT, 'scripts', r + '*.py'))]
chk("L3 文檔引用腳本存在", not missing, "refs=%s" % refs)

print()
print("RESULT %d/%d PASS" % (n_ok, n_all))
if fails: print("  FAILED:", fails)
sys.exit(0 if n_ok == n_all else 1)
