#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M59 scripts/24 — R5 L3 文檔交叉核（docs/11,12 ↔ data/23）"""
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
print("== M59/24 R5 L3 文檔交叉核 ==")
d11 = rd('docs/11_r5_prereg.md'); d12 = rd('docs/12_r5_results.md'); d = dj('23_r5_general_window.json')

chk("L3 data/23 = 11/11", d['result'] == '11/11', d['result'])
chk("L3 律數 16 × 候選 31 = 496", d['summary']['n_combos'] == 496, str(d['summary']['n_combos']))
chk("L3 命中 0", d['summary']['hits'] == [], str(d['summary']['hits']))
chk("L3 λ = 0.0144 ← docs/12", ('0.0144' in d12) and abs(float(d['summary']['lambda']) - 0.0144) < 1e-4,
    "λ=%s" % d['summary']['lambda'])
chk("L3 最近者 9.346％（C_N Δ^1、N=2^36）",
    '9.346' in d12 and abs(float(d['summary']['nearest']['nearest_dev']) - 0.09346) < 1e-4,
    "%s" % d['summary']['nearest']['nearest_dev'])
chk("L3 16 律之 N_need 全在 docs/12", all(r['law'] in d12 for r in d['summary']['laws']),
    "缺: %s" % [r['law'] for r in d['summary']['laws'] if r['law'] not in d12])
chk("L3 docs/11 含 H1–H5", all(('H%d' % i) in d11 for i in range(1, 6)), "")
chk("L3 docs/12 有 Scope（§五）與殘留 EG1–EG3", '§五 Scope' in d12 and all(('EG%d' % i) in d12 for i in range(1, 4)), "")
refs = sorted(set(re.findall(r'scripts/(\d\d)', d11 + d12)))
missing = [r for r in refs if not glob.glob(os.path.join(ROOT, 'scripts', r + '*.py'))]
chk("L3 文檔引用腳本存在", not missing, "refs=%s" % refs)

print()
print("RESULT %d/%d PASS" % (n_ok, n_all))
if fails: print("  FAILED:", fails)
sys.exit(0 if n_ok == n_all else 1)
