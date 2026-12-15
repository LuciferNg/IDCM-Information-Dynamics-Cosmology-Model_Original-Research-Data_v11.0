#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M59 scripts/18 — R3 L3 文檔交叉核（docs/07,08 ↔ data/17）"""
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

print("== M59/18 R3 L3 文檔交叉核 ==")
d7 = rd('docs/07_r3_prereg.md'); d8 = rd('docs/08_r3_results.md'); d17 = dj('17_r3_doors.json')

chk("L3 data/17 result = 14/14", d17['result'] == '14/14', d17['result'])

TRACE = [
    ('8100', 'summary.A.sup_A', 1e-9), ('6.909', None, None), ('6.4169538e9', 'summary.A.X0', 1e-7),
    ('10.241181', 'summary.A.ratio', 1e-6), ('84.91510794', 'summary.B.D_need', 1e-9),
    ('4.1697', 'summary.B.best_dev', 1e-4), ('41.7', 'summary.B.dev_over_tol', 1e-2),
    ('8,832', 'summary.C.N', 1e-9), ('0.038', 'summary.C.lambda', 1e-2),
    ('5.11', 'summary.C.near_noncirc_dev', 1e-2), ('0.084892', 'summary.B.dist_int', 1e-4),
]
for tok, path, tol in TRACE:
    if path is None:
        chk("L3 docs/08 含 %s（純文檔值：dex 差）" % tok, tok in d8, "")
        continue
    val = mp.mpf(str(dig(d17, path)))
    # dev 以分數儲存，文中以百分比表述 ⟹ 分數且 >1 之文中值需 ×100
    tokv = mp.mpf(tok.replace(',', ''))
    if abs(val) < 1 and abs(tokv) > 1:
        val = val * 100
    dev = abs(tokv - val) / max(abs(val), mp.mpf('1e-30'))
    chk("L3 docs/08 %s ← data/17:%s" % (tok, path), (tok in d8) and dev < tol,
        "in_doc=%s dev=%.1e" % (tok in d8, float(dev)))

# 預註冊與勘誤
chk("L3 docs/07 含 A1–A4／B1–B2／C／E1–E3 判據", all(t in d7 for t in ('A1', 'A2', 'A3', 'A4', 'B1', 'B2', 'E1', 'E2', 'E3')), "")
chk("L3 docs/07 §5 勘誤（E1–E5b 六條）", '§5 勘誤' in d7 and all(t in d7 for t in ('E1', 'E2', 'E3', 'E4', 'E5', 'E5b')), "")
chk("L3 docs/07 方向性聲明（修正單向）", '全部單向' in d7 or '單向' in d7, "")
chk("L3 docs/08 有 Scope 段（§六）", '§六 Scope' in d8, "")
chk("L3 docs/08 殘留 DE1–DE3", all(('DE%d' % i) in d8 for i in range(1, 4)), "")
chk("L3 docs/08 明示循環判為【符號證】", '符號' in d8 and '單位重寫' in d8, "")

# 循環命中表自洽
a3n = dig(d17, 'summary.A3.noncirc'); cn = dig(d17, 'summary.C.noncirc')
chk("L3 循環判一致（A3 非循環=0、C 非循環=0）", a3n == 0 and cn == 0, "A3=%s｜C=%s" % (a3n, cn))
rows = dig(d17, 'summary.A3.rows')
sym_ok = all(r[6] is True for r in rows)
chk("L3 A3 之 4 個命中皆標循環", len(rows) == 4 and sym_ok, str([r[7] for r in rows]))
crow = dig(d17, 'summary.C.circ_rows')
chk("L3 C 之命中皆帶符號理由（c／c²／1）", len(crow) >= 4 and all(('c' in str(r[5]) or '1' in str(r[5])) for r in crow),
    str([r[5] for r in crow]))

refs = sorted(set(re.findall(r'scripts/(\d\d)', d7 + d8)))
missing = [r for r in refs if not glob.glob(os.path.join(ROOT, 'scripts', r + '*.py'))]
chk("L3 文檔引用腳本存在", not missing, "refs=%s" % refs)

print()
print("RESULT %d/%d PASS" % (n_ok, n_all))
if fails: print("  FAILED:", fails)
sys.exit(0 if n_ok == n_all else 1)
