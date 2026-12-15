#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M59 scripts/21 — R4 L3 文檔交叉核（docs/09,10 ↔ data/20）"""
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
def dig(o, path):
    for k in path.split('.'):
        o = o[k]
    return o

print("== M59/21 R4 L3 文檔交叉核 ==")
d9 = rd('docs/09_r4_prereg.md'); d10 = rd('docs/10_r4_results.md'); d20 = dj('20_r4_window.json')
chk("L3 data/20 result = 15/15", d20['result'] == '15/15', d20['result'])

TRACE = [('35.93555159', 'summary.h_star', 1e-9), ('9.3457', 'summary.F1b.h36_dev', 1e-4),
         ('0.04368911987', 'summary.F3.q_star', 1e-9), ('68.56811093', None, None),
         ('2,867', 'summary.F3.hits', 1e-9)]
for tok, path, tol in TRACE:
    if path is None:
        chk("L3 docs/10 含 %s（log₂T）" % tok, tok in d10, "")
        continue
    raw = str(dig(d20, path))
    if tok == '9.3457':      # 文件以百分比寫，data 以分數存
        val = mp.mpf(raw) * 100
    else:
        val = mp.mpf(raw)
    dev = abs(mp.mpf(tok.replace(',', '')) - val) / max(abs(val), mp.mpf('1e-30'))
    chk("L3 docs/10 %s ← data/20:%s" % (tok, path), (tok in d10) and dev < tol,
        "in_doc=%s dev=%.1e" % (tok in d10, float(dev)))

chk("L3 docs/09 含 F1–F6 與 G1", all(t in d9 for t in ('F1', 'F2', 'F3', 'F4', 'F5', 'F6', 'G1')), "")
chk("L3 docs/09 §6 勘誤 E1′–E3′", '§6 勘誤' in d9 and all(t in d9 for t in ('E1′', 'E2′', 'E3′')), "")
chk("L3 docs/10 明寫 F5 為無判別力（λ=0.71）", '0.71' in d10 and '不作證據' in d10, "")
chk("L3 docs/10 四條判死理由齊", all(t in d10 for t in ('①', '②', '③', '④')), "")
chk("L3 docs/10 殘留 EF1–EF3", all(('EF%d' % i) in d10 for i in range(1, 4)), "")
refs = sorted(set(re.findall(r'scripts/(\d\d)', d9 + d10)))
missing = [r for r in refs if not glob.glob(os.path.join(ROOT, 'scripts', r + '*.py'))]
chk("L3 文檔引用腳本存在", not missing, "refs=%s" % refs)

print()
print("RESULT %d/%d PASS" % (n_ok, n_all))
if fails: print("  FAILED:", fails)
sys.exit(0 if n_ok == n_all else 1)
