#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M59 scripts/19 — R3 L2 獨立重推（不 import lib；另一條 Planck 關係）

對 A3／C 之四個「循環命中」以【另一條恆等式】重證：
  本輪 scripts/17 用 G = ħc/M_Pl² ⟹ t_Pl = √(ħG/c⁵)；
  此處改用標準式 t_Pl = ħ/(M_Pl c²)（不經 G）⟹ 若仍化簡為 c^k ⟹ 恆等成立。
"""
import sys, os, json
import mpmath as mp
import sympy as sp

mp.mp.dps = 80
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
n_ok = n_all = 0
fails = []
def chk(tag, ok, detail=""):
    global n_ok, n_all
    n_all += 1; n_ok += 1 if ok else 0
    if not ok: fails.append(tag)
    print(("  PASS " if ok else "  FAIL ") + tag + ("  " + detail if detail else ""))

print("== M59/19 R3 L2 獨立重推 (dps=80) ==")

# --- 1) 目標與門檻量（獨立重打）---
T = mp.mpf('1.22089012821e19') / mp.mpf('0.027900915')
cap = 1 / mp.sin(mp.pi / 88) ** 2          # span(88)/span(2)，閉式直寫
phi = (1 + mp.sqrt(5)) / 2
N_need = mp.pi / mp.asin(1 / mp.sqrt(T))
D_need = mp.log(T / cap) / mp.log(phi)
X0 = mp.mpf('27.900915') / mp.mpf('4.348e-9')
chk("L2-1 N_need = 6.571718328e10", abs(N_need / mp.mpf('6.571718328e10') - 1) < mp.mpf('1e-9'),
    mp.nstr(N_need, 12))
chk("L2-2 D_need = 84.91510794", abs(D_need - mp.mpf('84.91510794')) < mp.mpf('1e-8'), mp.nstr(D_need, 12))
chk("L2-3 X₀ = 6.4169538e9、N_need/X₀ = 10.241181",
    abs(X0 / mp.mpf('6.4169538e9') - 1) < mp.mpf('1e-8')
    and abs(N_need / X0 - mp.mpf('10.241181')) < mp.mpf('1e-6'),
    "ratio=%s" % mp.nstr(N_need / X0, 10))
chk("L2-4 sup 𝒮_A = 8100 < N_need（6.909 dex 差）",
    mp.log10(mp.mpf(8100)) < mp.log10(N_need) and
    abs((mp.log10(N_need) - mp.log10(mp.mpf(8100))) - mp.mpf('6.909')) < mp.mpf('1e-3'),
    "%.4f" % float(mp.log10(N_need) - mp.log10(8100)))

# --- 2) 符號恆等（另一條 Planck 關係；不經 G）---
MPl, M0, hb, w, c = sp.symbols('MPl M0 hbar w c', positive=True)
tPl_alt = hb / (MPl * c ** 2)              # ★ 另一條定義
N1 = 1 / (tPl_alt * w)
NO = M0 / (hb * w)
NP = MPl / (hb * w)
X0s = M0 / sp.sqrt(MPl * hb * w)
Tsym = MPl / M0
cases = {'N1/N_O38': N1 / NO, 'NP/N_O38': NP / NO,
         'X0^-1·N1^0.5': N1 ** sp.Rational(1, 2) / X0s}
res = {}
for k, e in cases.items():
    r = sp.simplify(e / Tsym)
    res[k] = r
    chk("L2-5 %s / T ≡ %s（free ⊆ {c}）" % (k, r), r.free_symbols <= {c}, str(r))

# --- 3) 數值一致性（四個循環命中之下限）---
vals = {'N1/NO': mp.log('7.884688115687542e60') if False else
        mp.mpf('7.884688115687542e60') / mp.mpf('1.8018823340071709e40'),
        'NP/NO': mp.mpf('7.88468892072e60') / mp.mpf('1.8018823340071709e40'),
        'X0^-1·N1^0.5': mp.sqrt(mp.mpf('7.884688115687542e60')) / X0}
for k, v in vals.items():
    # ★ 歸型：X0^-1·N1^0.5 含 E_kchain = 4.348 meV（4 位有效數字）⟹ 數值精度只到 1e−4；
    #   恆等性已由 L2-5 之符號證（= c）成立，此處只作數量級一致檢
    tol = mp.mpf('1e-4') if 'X0' in k else mp.mpf('1e-5')
    chk("L2-6 %s 之 |v/T−1| ≤ %s（自然單位下即 T）" % (k, tol),
        abs(v / T - 1) <= tol, "%.2e" % float(abs(v / T - 1)))

# --- 4) data/17 之水位 ---
d = json.load(open(os.path.join(ROOT, 'data', '17_r3_doors.json'), encoding='utf-8'))
chk("L2-7 data/17 = 14/14 且非循環命中 = 0",
    d['result'] == '14/14' and d['summary']['A3']['noncirc'] == 0 and d['summary']['C']['noncirc'] == 0,
    d['result'])

print()
print("RESULT %d/%d PASS" % (n_ok, n_all))
if fails: print("  FAILED:", fails)
sys.exit(0 if n_ok == n_all else 1)
