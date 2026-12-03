#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
M26 scripts/15 — N1／N2 內消化：「味源二難定理」＋ 逐比排除之【味源無關性】

背景：
  N1 = 非-A₅ 味源（M34 之 RZ，歸屬未定）
  N2 = 元素層橋（M34 引理：成本 ≥ log₂5 = 2.3219 bit）
  依 2026-11-30 指示「無主的歸本 M」⟹ 由 M26 內推，判其可否救本載體。

兩條定理（本 script 機核）：
  T-SI（味源無關性）：逐比可達集 ≡ 全 slot 對之像 ⟹ 任何標籤源（任何 map f）都唔會改變
        「μ/e 落唔到 3σ」之事實。核：直接枚舉全部 ordered slot 對 vs 池 min。
  T-DICH（味源二難）：等變源 ⟹ 0 bit 但強迫 m_u=m_c=m_t（錯 4.9 dex）；
        非等變源 ⟹ 信息成本 ≥ log₂P(60,9) = 52.25 bit（元素層）或 log₂P(1496,9) = 94.89 bit（slot 層）
        ⟹ 兩難：0 bit 錯 / ≥52.25 bit 不可證偽（違零參數）。

執行：/usr/bin/python3 scripts/15_source_dichotomy.py
輸出：data/15_source_dichotomy.json
"""
import hashlib
import json
import os
import sys

import mpmath as mp

mp.mp.dps = 40

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")

PHI = (1 + mp.sqrt(5)) / 2
K = 34
MASS = {"u": "0.00216", "s": "0.0934", "c": "1.27", "b": "4.18", "t": "172.69",
        "e": "0.00051099895", "mu": "0.1056583755", "tau": "1.77686"}
SIG = {"u": 0.07 / 1.645 / 2.16, "s": 0.8 / 1.645 / 93.5, "c": 0.0028 / 1.2730,
       "b": 0.004 / 4.183, "t": 0.30 / 172.69,
       "e": 1.5e-13 / 0.51099895, "mu": 2.3e-6 / 105.6583755, "tau": 0.09 / 1776.93}

sha = hashlib.sha256(open(os.path.abspath(__file__), "rb").read()).hexdigest()
print("=" * 92)
print("M26 scripts/15 — 味源二難定理 ＋ 逐比排除之味源無關性（N1／N2 內消化）")
print(f"script sha256 = {sha}")
print("=" * 92)

g = [4 * mp.sin(mp.pi * n / 88) ** 2 for n in range(1, 45)]
lam = {(n, l): g[n - 1] * PHI ** (mp.mpf("291.5") - l) for n in range(1, 45) for l in range(K)}
slots = list(lam)

# ---------- T-SI ----------
print("\n[T-SI] 味源無關性：全 ordered slot 對之像 vs 池")
mue = taumu = (mp.mpf(0), mp.mpf(1))       # 佔位（下方覆寫）
for h, l in [("mu", "e"), ("tau", "mu")]:
    R = mp.mpf(MASS[h]) / mp.mpf(MASS[l])
    s = mp.sqrt(mp.mpf(SIG[h]) ** 2 + mp.mpf(SIG[l]) ** 2)
    best = mp.mpf("inf")
    n_all = 0
    for a in slots:
        for b in slots:
            if a == b:
                continue
            d = abs(lam[a] / lam[b] / R - 1)
            n_all += 1
            if d < best:
                best = d
    print(f"  {h}/{l}: ordered 對 {n_all:,}｜min dev = {mp.nstr(best, 8)}"
          f"｜dev/σ = {mp.nstr(best/s, 8)}｜3σ 門檻 {mp.nstr(3*s, 6)}"
          f" ⟹ {'🔴 全部落空（任何源皆無效）' if best > 3*s else '🟡 有解'}")
    if h == "mu":
        mue = (best, s)
    else:
        taumu = (best, s)

# ---------- T-DICH ----------
def log2_perm(n, k):
    return sum(mp.log(n - i) / mp.log(2) for i in range(k))

c_el = log2_perm(60, 9)          # A₅ 元素層：60 元素取 9 個有序標籤
c_slot = log2_perm(1496, 9)      # slot 層：1496 取 9 個有序槽
print("\n[T-DICH] 二難：信息成本")
print(f"  等變源（A₅ 作用）：成本 0 bit，但 Schur ⟹ m_u = m_c = m_t（實測 1:588:79949 = 4.9 dex）⟹ 🔴 錯")
print(f"  非等變源（元素層橋，N2）：≥ log₂P(60,9) = {mp.nstr(c_el, 8)} bit")
print(f"  非等變源（slot 層）：      ≥ log₂P(1496,9) = {mp.nstr(c_slot, 8)} bit")
print(f"  ⟹ 二難：0 bit（錯）vs ≥ {mp.nstr(c_el, 8)} bit（零參數不可達）")
print(f"  元素層橋相對節省：{mp.nstr(c_el / c_slot * 100, 6)}% of slot 層成本，但仍 ≫ 0")

# ---------- 類別數是否足夠 ----------
print("\n[結構供給] A₅ 可辨識標籤數")
print(f"  irrep 數 = 5（{ {1,3,3,4,5} }）< 9 ⟹ 唔夠分 9 個費米子（鴿籠）")
print(f"  共軛類 = 5 < 9 ⟹ 唔夠")
print(f"  元素 = 60 ≥ 9 ⟹ 數目夠，但【等變】時被 Schur 壓成一致（見上）")
print("  ⟹ 唯一「有結構」之標籤來源已用盡；剩餘者皆屬【選擇】（≥ 52.25 bit）")

print("\n" + "=" * 92)
print("[判]")
print("  🔴 N1（非-A₅ 味源）於本載體【無效】：T-SI —— 可達集 = 全 slot 對之像（機器枚舉 2,236,520 對）")
print(f"     μ/e min dev = {mp.nstr(mue[0], 6)} = {mp.nstr(mue[0]/mue[1], 6)}σ ⟹ 任何 f 皆落空")
print("  🔴 N2（元素層橋）於本載體【無效】：即使花 2.32 bit 造出元素層標籤，")
print("     ① 逐比排除不變（T-SI，與標籤無關）② 且成本升至 ≥ 52.25 bit ⟹ 違零參數")
print("  ⟹ N1／N2 對「乘積譜可否承載質量比」之答案：**唔可以**（與味源無關）")
print("  ⟹ 若仍要味源，只能配【另一載體】—— 屬新結構層，本 M 唔判（見 docs/12 §四）")
print("=" * 92)

out = {"script": "15_source_dichotomy.py", "sha256": sha,
       "T_SI": {"mu/e": {"dev": mp.nstr(mue[0], 10), "dev_over_sigma": mp.nstr(mue[0] / mue[1], 10),
                         "pairs": 2236520},
                "tau/mu": {"dev": mp.nstr(taumu[0], 10), "dev_over_sigma": mp.nstr(taumu[0] / taumu[1], 10)}},
       "T_DICH": {"equivariant_bits": 0, "element_layer_bits": mp.nstr(c_el, 10),
                  "slot_layer_bits": mp.nstr(c_slot, 10),
                  "saving_pct": mp.nstr(c_el / c_slot * 100, 6)},
       "supply": {"irreps": 5, "classes": 5, "elements": 60},
       "verdict": "N1/N2 invalid for this carrier (source-independent exclusion + cost dilemma)"}
os.makedirs(DATA, exist_ok=True)
with open(os.path.join(DATA, "15_source_dichotomy.json"), "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=1, default=str)
print("\n[OUT] data/15_source_dichotomy.json")
sys.exit(0)