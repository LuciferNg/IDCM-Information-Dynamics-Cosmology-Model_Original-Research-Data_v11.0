#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M59 scripts/09 — L2 獨立重推（不 import lib_spectrum；raw mpmath，dps 80）

目的：以【另一條計算路徑】重算 docs/02、docs/03 之關鍵量，再與 data/01,02,04,06,07 對照。
禁：import lib_spectrum（L1）；禁讀 scripts/*.py 內之常數。
"""
import sys, os, json
import mpmath as mp

mp.mp.dps = 80
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

n_ok = n_all = 0
fails = []
def chk(tag, ok, detail=""):
    global n_ok, n_all
    n_all += 1
    n_ok += 1 if ok else 0
    if not ok:
        fails.append(tag)
    print(("  PASS " if ok else "  FAIL ") + tag + ("  " + detail if detail else ""))

def load(name):
    with open(os.path.join(ROOT, 'data', name), encoding='utf-8') as f:
        return json.load(f)

# ---------- 獨立公式（全部重打，不經 lib）----------
def g(n, N):                      # 由 sin(πn/N) 直接計，唔用 4sin² 之化簡
    s = mp.sin(mp.pi * n / N)
    return 4 * (s * s)

def sp_direct(N):                 # 直接取 max/min（唔用 1/sin² 閉式）
    vals = [g(n, N) for n in range(1, N)]
    return max(vals) / min(vals)

print("== M59/09 L2 獨立重推 (dps=80) ==")

# 1) span(88) 直接法
s88 = sp_direct(88)
d01 = load('01_inputs.json')
chk("L2-1 span(88) 直接 max/min vs data/01",
    abs(s88 - mp.mpf(d01['values']['span88'])) / s88 < mp.mpf('1e-18'),
    mp.nstr(s88, 18))

# 2) R 三重恆等（三條式各自獨立寫）
R1 = sp_direct(176) / sp_direct(88)
R2 = 4 * mp.cos(mp.pi / 176) ** 2
R3 = 4 * (1 - mp.sin(mp.pi / 176) ** 2)
chk("L2-2 R 三式一致（max/min｜cos²｜4−4sin²）",
    abs(R1 - R2) < mp.mpf('1e-60') and abs(R1 - R3) < mp.mpf('1e-60'), mp.nstr(R1, 18))
chk("L2-3 R vs data/01", abs(R1 - mp.mpf(d01['values']['R'])) / R1 < mp.mpf('1e-18'), "")

# 3) d_eff（獨立寫法：ln(4cos²)=2ln(2cos)）
deff = 2 * mp.log(2 * mp.cos(mp.pi / 176)) / mp.log(mp.mpf(4))
deff_alt = mp.log(R2) / mp.log(mp.mpf(4))
chk("L2-4 d_eff 兩寫法一致", abs(deff - deff_alt) < mp.mpf('1e-60'), mp.nstr(deff, 18))
# ★ 歸型（測試 bug）：data 以 mp.nstr(...,12..20) 存 12 位有效數字 ⟹ 對照容差須按儲存精度（1e−9），
#   原寫 1e−14 屬過度要求。
chk("L2-5 d_eff vs data/01", abs(deff - mp.mpf(d01['values']['d_eff'])) < mp.mpf('1e-9'), "")

# 4) T 由兩個獨立常數組合（M_Pl 與 M₀；再用 μ 交叉）
T = mp.mpf('1.22089012821e19') / mp.mpf('0.027900915')
chk("L2-6 T vs data/01", abs(T - mp.mpf(d01['values']['T'])) / T < mp.mpf('1e-18'), mp.nstr(T, 20))

# 5) 容量：獨立窮舉（以「終點集」列舉，不重用 L1 之 walk）
terms = {2, 4, 8, 11, 22, 44}
reaches = {t: sp_direct(88) / sp_direct(t) for t in sorted(terms)}
sup = max(reaches.values())
chk("L2-7 容量 sup = span88/span2", abs(sup - sp_direct(88) / sp_direct(2)) < mp.mpf('1e-60'),
    mp.nstr(sup, 16))
d02 = load('02_ladder_capacity.json')
chk("L2-8 sup vs data/02", abs(sup - mp.mpf(d02['summary']['sup_reach'])) / sup < mp.mpf('1e-18'), "")

# 6) b=2 階梯（獨立 wrote：從 88 反覆除 2）
n = 88
path = [n]
while n % 2 == 0:
    n //= 2
    if n < 2:
        break
    path.append(n)
chk("L2-9 b=2 階梯終止於 11", path == [88, 44, 22, 11], str(path))
reach_dbl = sp_direct(88) / sp_direct(11)
chk("L2-10 階梯 reach vs data/02",
    abs(reach_dbl - mp.mpf(d02['summary']['doubling_ladder']['reach'])) / reach_dbl < mp.mpf('1e-9'),
    mp.nstr(reach_dbl, 12))

# 7) 細化方向
L4 = mp.log(T) / mp.log(mp.mpf(4))
d04 = load('04_finegraining.json')
chk("L2-11 log₄T vs data/04", abs(L4 - mp.mpf(d04['summary']['L_4'])) < mp.mpf('1e-9'), mp.nstr(L4, 16))
best = min(((abs(mp.mpf(4) ** L / T - 1), L) for L in range(1, 121)))
chk("L2-12 B=4 最優整數深度 dev 32.55%",
    abs(best[0] - mp.mpf('0.325501')) < mp.mpf('1e-5') and best[1] == 34,
    "L=%d dev=%.5f" % (best[1], float(best[0])))

# 8) 樹側 / Q3
phi = (1 + mp.sqrt(5)) / 2
union33 = sup * phi ** 33
D_need = mp.log(T / sup) / mp.log(phi)
d06 = load('06_sector_union.json'); d07 = load('07_q3_capacity_forms.json')
chk("L2-13 φ³³ 獨立展開", abs(phi ** 33 - mp.mpf(d06['summary']['phi33'])) / (phi ** 33) < mp.mpf('1e-6'),
    mp.nstr(phi ** 33, 12))
chk("L2-14 D_need vs data/07", abs(D_need - mp.mpf(d07['summary']['D_need'])) < mp.mpf('1e-10'), mp.nstr(D_need, 12))
N_need = mp.pi / mp.asin(1 / mp.sqrt(T))
chk("L2-15 N_need vs data/07", abs(N_need - mp.mpf(d07['summary']['N_need'])) / N_need < mp.mpf('1e-9'),
    mp.nstr(N_need, 12))

# 9) 判詞字串一致性（data 內 result 行）
tot = 0
for nm, exp in [('01_inputs.json', '15/15'), ('02_ladder_capacity.json', '12/12'),
                ('03_depth_scan.json', '5/5'), ('04_finegraining.json', '11/11'),
                ('05_bond_dimension.json', '12/12'), ('06_sector_union.json', '10/10'),
                ('07_q3_capacity_forms.json', '9/9')]:
    r = load(nm)['result']
    ok = (r == exp)
    chk("L2-16 %s result=%s" % (nm, exp), ok, r)
    tot += int(exp.split('/')[0])
chk("L2-17 七支腳本合計 74 檢查", tot == 74, "sum=%d" % tot)

print()
print("RESULT %d/%d PASS" % (n_ok, n_all))
if fails:
    print("  FAILED:", fails)
sys.exit(0 if n_ok == n_all else 1)
