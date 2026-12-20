#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M38 scripts/12 — 「39.2 bit」之來源審計（回應 M41 docs/19 A3 之反問）

M41 反問：其 39.2 bit 只係引述本 M docs/04 §四，無算式；若由實測 σ／有理高度導出，
          則同屬成本函數，應由本 M 自行標註。

本支查出三件事：
  T1  39.2 = 54.2616 − 11.58 − 3.46，其中 54.2616 = log₂(num·den)（有理逼近之 bit 和）✓ 可復現
  T2  ★ 該分數之相對誤差 5.97e−11，比 3σ 觀測窗（6.53e−8）精 1.09e3 倍 ⟹ 佢唔係由 σ 定，
      而係由【十進位位數】（PDG 給 206.7682830）定 ⟹ 值本身含未聲明之精度選擇
  T3  ★ 同一量在不同判準下：3σ 窗 ⟹ 最小有理目標僅 20.407 bit（q = 82）；
      1e−40 判準 ⟹ ≈ log₂(1/ε_rel) = 132.9 bit（量級估計）
      ⟹ 39.2 屬【成本函數】族（與 M41 之 k、M36 之 C13 同類），不可作結構量
  T4  判不變：以 3σ 窗，需注入 ≥ 23.9 − 15.04 ≈ 8.8 bit；以 1e−40，需 ≥ 117.9 bit
      ⟹ 兩者皆 > 0 ⟹ dof > 0 之結論不受影響（數值須下修）
"""
import json
import os
import sys
from fractions import Fraction as F

import mpmath as mp

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")
mp.mp.dps = 40
CHECKS, LOG = [], []


def chk(cid, cond, detail):
    CHECKS.append({"id": cid, "pass": bool(cond), "detail": detail})
    print(f"[{'PASS' if cond else 'FAIL'}] {cid}  {detail}")
    LOG.append(CHECKS[-1]["detail"])


d02 = json.load(open(os.path.join(DATA, "02_field_closure.json"), encoding="utf-8"))
d04 = json.load(open(os.path.join(DATA, "04_naming_cost.json"), encoding="utf-8"))
sig = [r for r in d02["best_rows"] if r["ratio"] == "mu/e"][0]
sig_rel = mp.mpf(str(sig["sigma_rel"]))

X = F(206768283, 1000000)              # μ/e 之十進位（PDG 206.7682830）
STORED = F(2113167510, 10219979)       # docs/04 §四 所用之分數
bits = lambda f: mp.log(f.numerator * f.denominator) / mp.log(2)
# ★ 詞彙容量用精確 log（原 11.58 + 3.46 係四捨五入，會令復現值漂 1.25e−3）
VOCAB = mp.log(mp.mpf(3060)) / mp.log(2) + mp.log(mp.mpf(11)) / mp.log(2)

# ── T1：復現 54.2616 ──
b_stored = bits(STORED)
chk("T1a 54.26 可復現", abs(b_stored - mp.mpf("54.26164888373178")) < mp.mpf("1e-12"),
    f"log₂(num·den) = {mp.nstr(b_stored, 8)} bit ⟹ 54.26 之差額 39.2 = {mp.nstr(b_stored - VOCAB, 6)}"
    f"（docs/04 記 39.2；data/04 記 39.22290132751447）")
chk("T1b 39.2 之公式（精確詞彙位元）", abs((b_stored - VOCAB) - mp.mpf(str(d04["required_injection_bits"]))) < mp.mpf("1e-6"),
    f"39.2 ≡ log₂(num·den) − log₂3060 − log₂11 = {mp.nstr(b_stored - VOCAB, 12)}")

# ── T2：該分數相對 3σ 窗精幾多倍 ──
rel_err = abs(mp.mpf(STORED.numerator) / mp.mpf(STORED.denominator) - mp.mpf(X.numerator) / mp.mpf(X.denominator)) / (mp.mpf(X.numerator) / mp.mpf(X.denominator))
ratio = sig_rel / rel_err
chk("T2 ★ 非 σ 所定", abs(rel_err - mp.mpf("5.9653e-11")) < mp.mpf("1e-13") and ratio > 300,
    f"該分數之相對誤差 = {mp.nstr(rel_err, 6)}；3σ 窗 = {mp.nstr(sig_rel, 6)} ⟹ 精 {mp.nstr(ratio, 5)} 倍"
    f" ⟹ 其精度係由【十進位位數】定，非由 σ 定")

# ── T3：同一量在不同判準下 ──
def cf(f, n=40):
    a = []
    while len(a) < n:
        q = f.numerator // f.denominator
        a.append(q)
        r = f - q
        if r == 0:
            break
        f = 1 / r
    return a


CONV, p0, p1, q0, q1 = [], 0, 1, 1, 0
for ai in cf(X):
    p0, p1 = p1, ai * p1 + p0
    q0, q1 = q1, ai * q1 + q0
    CONV.append(F(p1, q1))

eps3 = 3 * sig_rel * mp.mpf(X.numerator) / mp.mpf(X.denominator)   # 絕對窗（3σ）
pick = [c for c in CONV if abs(mp.mpf(c.numerator) / mp.mpf(c.denominator) - mp.mpf(X.numerator) / mp.mpf(X.denominator)) <= eps3]
c3 = pick[0]
b3 = bits(c3)
chk("T3a 3σ 窗之最小有理目標", abs(b3 - mp.mpf("20.407")) < mp.mpf("1e-2"),
    f"ε_abs = {mp.nstr(eps3, 5)} ⟹ 最小 q = {c3.denominator}、bits = {mp.nstr(b3, 6)}"
    f"（遠低於 54.2616 ⟹ 54.2616 係過度規格）")
b_1e40 = mp.log(1 / mp.mpf("1e-40")) / mp.log(2)
chk("T3b 1e−40 判準之量級", abs(b_1e40 - mp.mpf("132.877")) < mp.mpf("0.01"),
    f"≈ log₂(1 除 ε_rel) = {mp.nstr(b_1e40, 8)} bit（量級估計，非精算）⟹ 同一量由 20.4 漂到 132.9")

# ── T4：判不變 ──
inj3 = mp.log(1 / (3 * sig_rel)) / mp.log(2) - VOCAB
inj40 = b_1e40 - VOCAB
chk("T4 ★ dof > 0 之結論不受影響", inj3 > 8 and inj40 > 100,
    f"3σ 窗：需注入 ≥ {mp.nstr(inj3, 5)} bit（> 0）；1e−40：≥ {mp.nstr(inj40, 6)} bit ⟹ 兩者皆 dof > 0；"
    f"但 39.2 之具體值應改標為【歷史值：以 10 位小數之有理逼近為輸入】")

n_pass = sum(1 for c in CHECKS if c["pass"])
print(f"RESULT {n_pass}/{len(CHECKS)}")
out = {"gate": "scripts/12_bits_provenance.py", "checks": CHECKS, "n_pass": n_pass, "n_total": len(CHECKS),
       "scalars": {"b_stored": float(b_stored), "inject_old": float(b_stored - VOCAB),
                   "vocab_exact": float(VOCAB),
                   "rel_err": float(rel_err), "sigma_rel": float(sig_rel),
                   "finer_x": float(ratio), "b_3sigma": float(b3), "q_3sigma": int(c3.denominator),
                   "b_1e40": float(b_1e40), "inj_3sigma": float(inj3), "inj_1e40": float(inj40)}}
with open(os.path.join(DATA, "12_bits_provenance.json"), "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=1)
with open(os.path.join(DATA, "run_12.log"), "w", encoding="utf-8") as f:
    f.write("\n".join(LOG) + "\n")
sys.exit(0 if n_pass == len(CHECKS) else 1)