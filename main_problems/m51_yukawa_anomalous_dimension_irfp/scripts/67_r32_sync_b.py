#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M51 R32 收尾續：CANON 加 29、A2 工具前綴改萬用、README 重跑塊、四件套水位 → 現算。"""
import io
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def rd(p):
    with io.open(p, encoding="utf-8") as fh:
        return fh.read()


def wr(p, s):
    with io.open(p, "w", encoding="utf-8") as fh:
        fh.write(s)


# 現算水位
tot = tol = 0
for f in sorted(os.listdir(os.path.join(ROOT, "data"))):
    if not f.endswith(".json") or "FROZEN" in f or not f[:2].isdigit() or f.startswith("10_"):
        continue
    d = json.load(open(os.path.join(ROOT, "data", f), encoding="utf-8"))
    if "n_pass" in d:
        tot += d["n_pass"]
        tol += d["n_total"]
WATER = "%d/%d" % (tot, tol)
print("live water:", WATER)

# ── 1. CANON 加 29；A2 前綴改 60–99 萬用 ─────────────────────
p = os.path.join(ROOT, "scripts", "10_audit_verify.py")
t = rd(p)
t = t.replace('"27_r30_correction_audit", "28_r31_laurent_correction"]',
              '"27_r30_correction_audit", "28_r31_laurent_correction",\n         "29_number_provenance_scan"]')
old = t[t.index('unclassified = [p for p in allpy'):t.index('chk("A2 全部 scripts/NN_*.py 已歸類')]
new = '''unclassified = [p for p in allpy
                if p[:-3] not in CANON and not p.startswith("10_")
                and not (p[:2].isdigit() and int(p[:2]) >= 60)]
'''
t = t.replace(old, new)
t = t.replace('chk("A2 全部 scripts/NN_*.py 已歸類（正典／收尾工具 95–99／審計 10）", not unclassified,',
              'chk("A2 全部 scripts/NN_*.py 已歸類（正典 ∪ 收尾／同步工具 60–99 ∪ 審計 10）", not unclassified,')
wr(p, t)
print("audit: CANON +29；A2 前綴 60–99")

# ── 2. README 重跑塊 ＋ 水位 ＋ 產物表 ─────────────────────────
p = os.path.join(ROOT, "README.md")
t = rd(p)
block = """
## 重跑（正典全支；審計支排最後）

```bash
cd /home/wsl/Projects/IDCM-Original/IDCM-v11.0--Reality-Architecture/main_problems/m51_yukawa_anomalous_dimension_irfp
export PYTHONDONTWRITEBYTECODE=1
for f in $(ls scripts/0[1-9]_*.py scripts/1[1-9]_*.py scripts/2[0-9]_*.py); do
  s=$(basename "$f" .py); timeout 420 /usr/bin/python3 "$f" > "logs/$s.txt" 2>&1 || echo "FAIL $s"
done
/usr/bin/python3 scripts/10_audit_verify.py > logs/10_audit_verify.txt 2>&1
grep -E "^RESULT|^\\[FAIL\\]" logs/10_audit_verify.txt
```
"""
if "## 重跑（正典全支" not in t:
    t = t.rstrip() + "\n" + block
# 水位
t = re.sub(r"機核 288/288 PASS（", "機核 %s PASS（" % WATER, t)
t = t.replace("R30 4、R31 5）", "R30 4、R31 5、R32 6）")
# 產物表加 29 與 oneoff
t = t.replace("scripts/01..28               二十七輪主腳本",
              "scripts/01..29               二十八輪主腳本")
if "scripts/oneoff/probes_m51" not in t:
    t = t.replace("scripts/01..29", "scripts/oneoff/probes_m51/  探針（R26／R31 探索；不入 L1 glob）\nscripts/01..29")
wr(p, t)
print("README: rerun block + water + product table")

# ── 3. 四件套水位同步（三份剩餘）─────────────────────────────
for fn, pats in [
    ("final_result.md", [("288/288", WATER)]),
    ("SESSION_START.md", [("288/288", WATER)]),
    ("01_problem_record.md", [("288/288", WATER)]),
]:
    p = os.path.join(ROOT, fn)
    s = rd(p)
    for a, b in pats:
        s = s.replace(a, b)
    wr(p, s)
print("four-piece water ->", WATER)
