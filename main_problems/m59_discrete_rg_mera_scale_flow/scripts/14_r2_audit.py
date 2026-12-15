#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M59 scripts/14 — R2 L3 文檔交叉核（docs/06 ↔ data/11,12,13）"""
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

def rd(p):
    return open(os.path.join(ROOT, p), encoding='utf-8').read()
def dj(n):
    return json.load(open(os.path.join(ROOT, 'data', n), encoding='utf-8'))
def dig(o, path):
    for k in path.split('.'):
        o = o[k]
    return o

print("== M59/14 R2 L3 文檔交叉核 ==")
d5 = rd('docs/05_r2_prereg.md'); d6 = rd('docs/06_r2_results.md')

TRACE = [
    ('176', '12_r2_scan.json', 'summary.F1_sup', 1e-9),
    ('90', '12_r2_scan.json', 'summary.F2_sup', 1e-9),
    ('124.3642', '12_r2_scan.json', 'summary.F6a_sup', 1e-6),
    ('390492.26', '12_r2_scan.json', 'summary.F6b_sup', 1e-8),
    ('0.0045', '12_r2_scan.json', 'summary.lambda_total', 1e-2),
    ('29.53067801', '13_r2_capacity.json', 'summary.G.L5', 1e-9),
    ('57.43', '13_r2_capacity.json', 'summary.G.best_int.dev', 1e-3),
    ('23.42', '12_r2_scan.json', 'summary.F5.nearest_dev', 1e-3),
    ('53.36', '12_r2_scan.json', 'summary.F3.nearest_dev', 1e-3),
    ('45.19', '12_r2_scan.json', 'summary.F4.nearest_dev', 1e-3),
]
for tok, f, path, tol in TRACE:
    val = mp.mpf(str(dig(dj(f), path)))
    if 'dev' in path:            # dev 以分數存，文中以百分比
        val = val * 100
    tokv = mp.mpf(tok)
    dev = abs(tokv - val) / max(abs(val), mp.mpf('1e-30'))
    chk("L3 docs/06 %s ← %s:%s" % (tok, f, path), (tok in d6) and dev < tol,
        "in_doc=%s dev=%.2e" % (tok in d6, float(dev)))

# 三支腳本水位＋合計
tot = 0
for nm, exp in (('11_r2_family_exact.json', '17/17'), ('12_r2_scan.json', '14/14'),
                ('13_r2_capacity.json', '7/7')):
    r = dj(nm)['result']
    chk("L3 %s result=%s" % (nm, exp), r == exp, r)
    tot += int(r.split('/')[0])
chk("L3 R2 三支合計 = 38", tot == 38 and '38' in d6, "sum=%d" % tot)

# 預註冊完整
chk("L3 prereg 含 F1–F6", all(('F%d' % i) in d5 for i in range(1, 7)), "")
chk("L3 prereg 含 C1–C8", all(('C%d' % i) in d5 for i in range(1, 9)), "")
chk("L3 prereg 明寫禁自訂子集／禁組合", '自訂' in d5 and '組合' in d5, "")
chk("L3 docs/06 有後驗標記（§四）", '後凍結補充' in d6 and '後驗' in d6, "")
chk("L3 docs/06 有 Scope 段（§六）", '§六 Scope' in d6, "")
chk("L3 docs/06 殘留 CD1–CD3", all(('CD%d' % i) in d6 for i in range(1, 4)), "")
refs = sorted(set(re.findall(r'scripts/(\d\d)', d6 + d5)))
missing = [r for r in refs if not glob.glob(os.path.join(ROOT, 'scripts', r + '*.py'))]
chk("L3 文檔引用腳本存在", not missing, "refs=%s" % refs)

print()
print("RESULT %d/%d PASS" % (n_ok, n_all))
if fails: print("  FAILED:", fails)
sys.exit(0 if n_ok == n_all else 1)
