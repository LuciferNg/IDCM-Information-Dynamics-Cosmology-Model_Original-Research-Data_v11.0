#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M59 scripts/08 — L3 文檔交叉核（docs ↔ data ↔ logs 追溯）

只讀；不改任何檔。檢查：① 文檔數字可追溯至 data ② 腳本引用存在 ③ 計數一致 ④ 預註冊完整。
"""
import sys, os, json, glob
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
    with open(os.path.join(ROOT, p), encoding='utf-8') as f:
        return f.read()

def data(name):
    with open(os.path.join(ROOT, 'data', name), encoding='utf-8') as f:
        return json.load(f)

def dig(obj, path):
    for k in path.split('.'):
        obj = obj[k]
    return obj

print("== M59/08 L3 文檔交叉核 ==")
d2 = rd('docs/02_r1_results.md'); d3 = rd('docs/03_q2_q3_verdict.md'); d1 = rd('docs/01_r1_prereg.md')

TRACE = [
    ('docs/02', d2, '784.96466444239119', '01_inputs.json', 'values.span88'),
    ('docs/02', d2, '3.9987256513139833826', '01_inputs.json', 'values.R'),
    ('docs/02', d2, '0.999770151318424985', '01_inputs.json', 'values.d_eff'),
    ('docs/02', d2, '4.3758067726811109958e20', '01_inputs.json', 'values.T'),
    ('docs/02', d2, '20.641058136129', '01_inputs.json', 'values.log10T'),
    ('docs/02', d2, '34.2840554653052237', '01_inputs.json', 'values.log4T'),
    ('docs/02', d2, '98.7668845460881', '01_inputs.json', 'values.logphiT'),
    ('docs/02', d2, '2.894850107', '02_ladder_capacity.json', 'summary.sup_reach_dex'),
    ('docs/02', d2, '17.74620803', '02_ladder_capacity.json', 'summary.deficit_dex_chain'),
    ('docs/02', d2, '63.59316875', '02_ladder_capacity.json', 'summary.doubling_ladder.reach'),
    ('docs/02', d2, '34.2919374219', '04_finegraining.json', 'summary.L_R'),
    ('docs/02', d2, '6.1864604e9', '06_sector_union.json', 'summary.union.33.union'),
    ('docs/02', d2, '9.791442235', '06_sector_union.json', 'summary.union.33.dex'),
    ('docs/03', d3, '6.571718328e10', '07_q3_capacity_forms.json', 'summary.N_need'),
    ('docs/03', d3, '84.91510794', '07_q3_capacity_forms.json', 'summary.D_need'),
]
for doc, txt, tok, dfile, path in TRACE:
    in_doc = tok in txt
    val = mp.mpf(str(dig(data(dfile), path)))
    tokv = mp.mpf(tok)
    dev = abs(tokv / val - 1) if val != 0 else abs(tokv)
    chk("L3 %s %s ← %s:%s" % (doc, tok, dfile, path),
        in_doc and dev < mp.mpf('1e-6'),
        "in_doc=%s dev=%.2e" % (in_doc, float(dev)))

# 腳本引用存在
refs = sorted(set(__import__('re').findall(r'scripts/(\d\d[A-Za-z0-9_]*)', d2 + d3 + d1)))
# ★ 歸型：docs 以 `scripts/01` 之短形引用，實際檔名為 01_inputs.py ⟹ 以前綴匹配（原寫全名屬測試 bug）
missing = [r for r in refs if not glob.glob(os.path.join(ROOT, 'scripts', r + '*.py'))]
chk("L3 文檔引用之腳本全存在", not missing, "refs=%s missing=%s" % (refs, missing))

# 計數一致
tot = 0
for nm in sorted(glob.glob(os.path.join(ROOT, 'data', '0*.json'))):
    r = json.load(open(nm, encoding='utf-8'))['result']
    tot += int(r.split('/')[0])
chk("L3 七支腳本合計 = 74（docs/02 宣稱）", tot == 74 and '**74**' in d2, "sum=%d" % tot)
chk("L3 docs/02 之 53（01–04,06）一致", 15 + 12 + 5 + 11 + 10 == 53 and '**53**' in d2, "")

# 每個 data 有對應 log
dts = sorted(os.path.basename(p) for p in glob.glob(os.path.join(ROOT, 'data', '0*.json')))
lgs = sorted(os.path.basename(p) for p in glob.glob(os.path.join(ROOT, 'logs', '0*.txt')))
# ★ 歸型：08／09 屬核對層，只有 log 無 data ⟹ 判據為「每個 data 有同名 log」（子集），非集合相等
dpref = {x.split('_')[0] for x in dts}
lpref = {x.split('_')[0] for x in lgs}
chk("L3 每個 data 有同名 log（08/09 屬核對層，無 data）", dpref <= lpref,
    "data=%s｜logs 多出 %s" % (sorted(dpref), sorted(lpref - dpref)))

# 預註冊完整（C1–C8 全在）
chk("L3 預註冊含 C1–C8", all(('C%d' % i) in d1 for i in range(1, 9)), "")
chk("L3 預註冊含 D1–D7", all(('D%d' % i) in d1 for i in range(1, 8)), "")
chk("L3 預註冊含更正註（D7 容差）", '預註冊自校' in d1, "")

# 自我更正段存在（append-only 紀律）
chk("L3 docs/02 含自我更正段（S1/S2）", '§七 自我更正' in d2 and 'S1' in d2 and 'S2' in d2, "")
chk("L3 docs/02 記錄 C7 之限（D=88 越界）", 'C7' in d2 and '越界' in d2, "")
chk("L3 docs/02 記錄 registry 1e−7 不一致", '1.021e−7' in d2 or '1.021e-7' in d2, "")

print()
print("RESULT %d/%d PASS" % (n_ok, n_all))
if fails: print("  FAILED:", fails)
sys.exit(0 if n_ok == n_all else 1)
