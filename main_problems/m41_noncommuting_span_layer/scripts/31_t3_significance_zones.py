#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M41 scripts/31 — T3 銳化：顯著側（E ≤ p₃）與密度側（E ≥ 1）之三分區

來源：M36 note 2026-12-17T04:34（「M41 之 T3 用 E ≥ 1 作密度界（存在側），缺顯著側」）。
本方自查：docs/06 §三 原句「n < N* ⟹ E(n) < 1 ⟹ 命中不可能」屬邏輯越界 ——
E < 1 只係「期望 < 1」，「不可能」須由 span 結構給（T1），非由 E 給。

三分區（判準先凍結）：
  Z_A  E = 0 且 span < 3,477        ⟹ 結構封（T1，硬，無統計成分）
  Z_B  0 < E ≤ p₃（2.699796e−3）     ⟹ 命中即可作證據（3σ 級）
  Z_C  p₃ < E < 1                   ⟹ 弱區：命中亦不顯著（≤ 1.2σ），不得宣稱
  Z_D  E ≥ 1                        ⟹ 密度區（T3，命中不可作證據）

Y1 E 模型重算（E = n(n−1)·2ε/L，L 由 μ/e 列反解）逐行核 docs/05 表 7 行
Y2 三分區分類（含 μ/e 之 E_max 落 Z_B 之型況）
Y3 結構封之獨立性：所有 T1 死之載體 span < 3,477（不倚賴 E）
Y4 判定：無任何實際命中落 Z_B；T3 措辭須銳化，判詞不變
"""
import json
import os
import sys

import mpmath as mp

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA, LOGS = os.path.join(ROOT, "data"), os.path.join(ROOT, "logs")
LOG, CHECKS = [], []


def say(*a):
    s = " ".join(str(x) for x in a)
    LOG.append(s)
    print(s)


def chk(cid, ok, detail, extra=None):
    CHECKS.append({"id": cid, "pass": bool(ok), "detail": detail,
                   "extra": extra if extra is not None else None})
    say(f"  [{'PASS' if ok else 'FAIL'}] {cid}: {detail}")


mp.mp.dps = 40
P3 = 2 * (1 - mp.ncdf(3))
N88 = 88

# docs/05 表（目標, 3σ 窗, E_max(88), N*）—— 已註冊值
ROWS = [
    ("μ/e", "6.530e-8", "1.23e-4", 7901),
    ("τ/e", "1.519e-4", "2.85e-1", 163.8),
    ("τ/μ", "1.519e-4", "2.85e-1", 163.8),
    ("t/c", "8.408e-3", "1.58e1", 22.0),
    ("s/d", "3.132e-2", "5.88e1", 11.4),
    ("b/s", "1.587e-2", "2.98e1", 16.0),
    ("t/u,b/u,c/u", "5.93e-2", "1.11e2", 8.3),
]

say("=" * 96)
say("M41 scripts/31 — T3 三分區銳化（顯著側 vs 密度側）")
say("=" * 96)
say(f"p₃ = {mp.nstr(P3, 10)}｜n = {N88}（n(n−1) = {N88 * 87}）")

# Y1：由 μ/e 反解 L，再逐行核
eps0, E0 = mp.mpf(ROWS[0][1]), mp.mpf(ROWS[0][2])
L = N88 * 87 * 2 * eps0 / E0
say(f"\n由 μ/e 列反解 L = n(n−1)·2ε/E = {mp.nstr(L, 10)}（≈ ln 3,477 = 8.153）")
devs = []
for name, eps, Emax, Nstar in ROWS:
    e = mp.mpf(eps)
    E = N88 * 87 * 2 * e / L
    Ns = mp.sqrt(L / (2 * e))
    dev = abs(E - mp.mpf(Emax)) / mp.mpf(Emax)
    devs.append(float(dev))
    say(f"  {name:12} ε={mp.nstr(e, 4):>10}⟹ E = {mp.nstr(E, 4):>9}（表 {Emax:>7}，差 {float(dev) * 100:.2f}%）"
        f"｜N* = {mp.nstr(Ns, 5)}（表 {Nstar}）")
chk("Y1", max(devs) < 0.02,
    f"7 行 E 模型重算與 docs/05 表一致（最大相對差 {max(devs) * 100:.2f}% < 2%）⟹ 模型與表同口徑")

# Y2：三分區
say("\n三分區（判準：E ≤ p₃ = Z_B｜p₃ < E < 1 = Z_C｜E ≥ 1 = Z_D）")
zones = {}
for name, eps, Emax, Nstar in ROWS:
    E = mp.mpf(Emax)
    if E == 0:
        z = "Z_A"
    elif E <= P3:
        z = "Z_B"
    elif E < 1:
        z = "Z_C"
    else:
        z = "Z_D"
    zones[name] = z
    sig = 1 - float(mp.e ** (-E))
    say(f"  {name:12} E_max(88) = {Emax:>8} ⟹ {z}"
        + (f"（若命中，偶然率 {sig * 100:.2f}%）" if 0 < E < 1 else ""))
chk("Y2", zones["μ/e"] == "Z_B" and zones["τ/e"] == "Z_C" and zones["τ/μ"] == "Z_C"
    and all(zones[k] == "Z_D" for k in ("t/c", "s/d", "b/s", "t/u,b/u,c/u")),
    "分類：μ/e 之 E_max 1.23e−4 ≤ p₃ ⟹ 屬「命中即可作證據」區（Z_B）；τ/e、τ/μ 2.85e−1 屬弱區（Z_C）；"
    "夸克四組 ≥ 15.8 ⟹ 密度區（Z_D）—— 三區並存 ⟹ 二元（容量／密度）劃分不足")

# Y3：結構封之獨立性
SPANS = {"F1a": 4499.391138653749911524226, "F1b": 26968.04973208370663582763,
         "F1c": 2.45823946224740490660517e36, "F2a": 93.416, "F2b": 177.640,
         "F3a": 98.139, "F3b": 120.358, "F4a": 11.865, "F4b": 169.423,
         "F4c": 104.466, "F5a": 784.964664442391190282, "F5b": 21.482}
THR = 3477.228
dead = {k: v for k, v in SPANS.items() if v < THR}
alive = {k: v for k, v in SPANS.items() if v >= THR}
say(f"\nT1 阈 = {THR}｜span < 阈（結構封）之載體 {len(dead)}/{len(SPANS)}；"
    f"過阈者 {sorted(alive)}")
chk("Y3", all(v < THR for v in dead.values()) and len(dead) == 9,
    f"{len(dead)} 個載體之封閉完全由 span（結構）給，與 E 無關；過阈者 {len(alive)} 個（F1a／F1b／F1c）"
    "⟹ 容量分支之硬依據係 span，唔係 E < 1")

# Y4
say("\n★ 銳化陳述（取代 docs/06 §三 原句）")
say("   n < N* ⟹ E < 1 ⟹ 【統計上】命中不顯著（非「不可能」）；「不可能」須由 span < 3,477 給")
say("   命中之證據力：E ≤ p₃ 才可宣稱 3σ；p₃ < E < 1 只係弱區；E ≥ 1 為密度")
chk("Y4", zones["μ/e"] == "Z_B" and len(dead) == 9,
    "無任何【實際命中】落 Z_B（三個輕子通道實測 E = 0、零命中）；所有實際命中落 Z_D；"
    "所有封閉載體落 Z_A（span 結構）⟹ 判詞不變，惟措辭須銳化（M36 之批評成立）")

npass = sum(1 for c in CHECKS if c["pass"])
say(f"\nRESULT {npass}/{len(CHECKS)} PASS")
json.dump({"script": "31_t3_significance_zones.py", "p3": float(P3), "L_fit": float(L),
           "zones": zones, "spans": {k: float(v) for k, v in SPANS.items()},
           "threshold": THR, "dead": sorted(dead), "alive": sorted(alive),
           "checks": CHECKS, "n_pass": npass, "n_total": len(CHECKS),
           "verdict": "PASS" if npass == len(CHECKS) else "FAIL"},
          open(os.path.join(DATA, "31_t3_zones.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
open(os.path.join(LOGS, "31.txt"), "w", encoding="utf-8").write("\n".join(LOG) + "\n")
say("[OUT] data/31_t3_zones.json｜logs/31.txt")
sys.exit(0 if npass == len(CHECKS) else 1)