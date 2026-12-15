#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M59 scripts/33 — R9 L3 文檔交叉核（docs/19,20 ↔ data/32）"""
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
print("== M59/33 R9 L3 文檔交叉核 ==")
d19 = rd('docs/19_r9_prereg.md'); d20 = rd('docs/20_r9_results.md'); d = dj('32_r9_nonlaplacian.json')
S = d['summary']

chk("L3 data/32 = 9/9", d['result'] == '9/9', d['result'])
chk("L3 Hodge 恆等（span Δ₀ = Δ₁ = 784.9646644）", '784.9646644412' in d20 or '784.9646644' in d20, "count=%d" % d20.count('784.9646644'))
chk("L3 單面填充 17,269.22 在 docs/20", '17,269.22' in d20 and abs(float(S['span_d1_filled']) - 17269.22) < 0.01, "")
chk("L3 多面填充五值在 docs/20", all(t in d20 for t in ('5,487', '4,514', '3,610', '2,306', '53')), "")
chk("L3 Dirac min|λ| ≤ 1e−12 且 m=1 之 span 2.236", float(S['dirac_min']) < 1e-12 and abs(float(S['span_massive']['1.0']) - 2.236) < 1e-3, "")
chk("L3 β* = 11.8971 且最近鄰 88/π² dev 33.4％", abs(float(S['beta_star']) - 11.8971) < 1e-3 and '33.4' in d20, "")
chk("L3 差 16.40 dex 之陳述與 data 一致",
    abs((float(mp.log10(mp.mpf(S['T']))) - float(mp.log10(mp.mpf(S['span_d1_filled'])))) - 16.40) < 0.05,
    "%.3f dex" % (float(mp.log10(mp.mpf(S['T']))) - float(mp.log10(mp.mpf(S['span_d1_filled'])))))
chk("L3 docs/19 §5 勘誤 E1", '§5 勘誤' in d19 and 'E1' in d19, "")
chk("L3 docs/20 殘留 EK1–EK4", all(('EK%d' % i) in d20 for i in range(1, 5)), "")
refs = sorted(set(re.findall(r'scripts/(\d\d)', d19 + d20)))
missing = [r for r in refs if not glob.glob(os.path.join(ROOT, 'scripts', r + '*.py'))]
chk("L3 文檔引用腳本存在", not missing, "refs=%s" % refs)

print()
print("RESULT %d/%d PASS" % (n_ok, n_all))
if fails: print("  FAILED:", fails)
sys.exit(0 if n_ok == n_all else 1)
