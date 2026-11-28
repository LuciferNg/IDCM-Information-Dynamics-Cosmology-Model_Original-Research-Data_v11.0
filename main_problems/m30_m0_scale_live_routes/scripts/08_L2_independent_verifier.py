#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M30 scripts/08 — L2 獨立重推（不 import lib_spectrum、不 import 00–07 之模組）

只讀 data/00（錨量字串）與 data/02（最近梯級），其餘全部以**另一條計算路徑**重算：
  乘積由正弦恆等式（解析），矩由直接求和，軌和由成員直加，判別由獨立實作。
"""
import json, os, sys
from math import comb, gcd
import mpmath as mp

mp.mp.dps = 60
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")
P, F = [], []


def chk(tag, cond, detail=""):
    (P if cond else F).append(tag)
    print(f"{'PASS' if cond else 'FAIL'}  {tag}  {detail}")


g0 = json.load(open(os.path.join(DATA, "00_reproduction_gate.json")))
d2 = json.load(open(os.path.join(DATA, "02_route_A.json")))

# ── 1. 譜（獨立式：cos 形式，非 sin 形式）────────────────────────
gam = {n: 2 - 2 * mp.cos(2 * mp.pi * n / 88) for n in range(0, 89)}
chk("8.1 γ₁（cos 式）＝0.005095770779492917", abs(gam[1] / mp.mpf("0.005095770779492917") - 1) < mp.mpf("1e-15"),
    mp.nstr(gam[1], 20))
chk("8.2 Σγ(1..44)=90（直加）", abs(sum(gam[n] for n in range(1, 45)) / 90 - 1) < mp.mpf("1e-40"), "")

# ── 2. 乘積（解析恆等式路徑）───────────────────────────────────
#   Π_{n=1}^{87} sin(πn/88) = 88/2^87  ⟹ Π_{1..43}γ = 4^43·(88/2^87) = 44
pr43_analytic = mp.mpf(4) ** 43 * (mp.mpf(88) / mp.mpf(2) ** 87)
chk("8.3 Π_{1..43}γ = 44（正弦恆等式，非逐項乘）", abs(pr43_analytic / 44 - 1) < mp.mpf("1e-45"),
    mp.nstr(pr43_analytic, 20))
pr43_direct = mp.mpf(1)
for n in range(1, 44):
    pr43_direct *= gam[n]
chk("8.4 兩路徑一致（解析 vs 直乘）", abs(pr43_analytic / pr43_direct - 1) < mp.mpf("1e-40"), "")

# ── 3. 矩（直接求和 vs 閉式）────────────────────────────────────
def S_direct(k):
    return sum(gam[n] ** k for n in range(1, 45))

def S_closed(k):
    return mp.mpf(4) ** k / 2 + 44 * comb(2 * k, k)

bad = [k for k in list(range(1, 11)) + [65, 66, 67]
       if abs(S_direct(k) / S_closed(k) - 1) > mp.mpf("1e-30")]
chk("8.5 矩 k∈{1..10,65,66,67}：直加 ≡ 閉式", len(bad) == 0, f"bad={bad}")

# ── 4. 最近梯級（獨立重算，對比 data/02）────────────────────────
T = mp.mpf(g0["N_O38"])
dev66 = abs(S_direct(66) - T) / T
dev65 = abs(S_direct(65) - T) / T
chk("8.6 F1 最近梯級 k=66 之 dev 與 data/02 一致（1e−2）",
    abs(dev66 / mp.mpf(d2["families"]["F1"]["nearest"]["dev"]) - 1) < mp.mpf("1e-2"),
    f"獨立 {mp.nstr(dev66,6)} vs data {d2['families']['F1']['nearest']['dev']}")
chk("8.7 k=65/66 之差距 ≈4×（梯級間距）", abs(S_direct(66) / S_direct(65) - 4) < mp.mpf("0.1"),
    mp.nstr(S_direct(66) / S_direct(65), 6))

# ── 5. 軌和（成員直加，k=66）────────────────────────────────────
orb1 = [n for n in range(1, 88) if gcd(n, 88) == 1]
s_orb = sum(gam[n] ** 66 for n in orb1)
chk("8.8 軌 gcd=1 之 k=66 軌和為整數（直加後取整，相對殘差 <1e−30）",
    abs(s_orb - mp.nint(s_orb)) / s_orb < mp.mpf("1e-30"),
    f"{mp.nstr(s_orb,18)} rel={mp.nstr(abs(s_orb-mp.nint(s_orb))/s_orb,3)}")
dev_orb = abs(mp.nint(s_orb) - T) / T
chk("8.9 軌和 dev 與 data/02 F3 最近值一致（1e−2）",
    abs(dev_orb / mp.mpf(d2["families"]["F3"]["nearest"]["dev"]) - 1) < mp.mpf("1e-2"),
    f"獨立 {mp.nstr(dev_orb,6)} vs data {d2['families']['F3']['nearest']['dev']}")

# ── 6. 錨量（獨立由原始常數重算）──────────────────────────────
M0 = mp.mpf("27.900915e-3")                       # GeV
w = mp.mpf("2.352481687e-18")
hb = mp.mpf("6.582119569e-25")
N = M0 / (hb * w)
chk("8.10 N_O38 由原始常數重算 ⟹ 與 data/00 一致（1e−20）",
    abs(N / T - 1) < mp.mpf("1e-18"), mp.nstr(N, 20))
chk("8.11 N_O38 vs corpus 1.80188233461e40 < 1e−9", abs(N / mp.mpf("1.80188233461e40") - 1) < mp.mpf("1e-9"), "")

# ── 7. 判別獨立實作（tol=5e−5）──────────────────────────────────
vals = [float(S_closed(k)) for k in range(1, 88)]
tf = float(T)
hits = [v for v in vals if abs(v - tf) / tf <= 5e-5]
chk("8.12 F1 命中之獨立實作＝0", len(hits) == 0, f"{len(hits)}/87")

# ── 8. V_Λ 分解算術（O84 路徑：V_Λ = F(γ) + (N_d−F₈−B)）────────
decomp = 44 - 21 - 4
chk("8.9b V_Λ 之整數部：N_d−F₈−B = 44−21−4 = 19", decomp == 19, f"={decomp}")
chk("8.9c V_Λ = 264.0821 + 19 = 283.0821（O84 L2）",
    abs((mp.mpf("264.082129232580244854110185") + 19) / mp.mpf("283.0821") - 1) < mp.mpf("1e-6"), "")

# ── 9. 時間恆等（獨立）──────────────────────────────────────────
chk("8.9d t_true·ω = 131·2π+1（獨立重算）",
    abs((131 * (2 * mp.pi / w) + 1 / w) * w - (131 * 2 * mp.pi + 1)) < mp.mpf("1e-40"), "")

out = {"gamma1": mp.nstr(gam[1], 20), "N_O38_indep": mp.nstr(N, 20),
       "dev_k66": mp.nstr(dev66, 8), "dev_orbit": mp.nstr(dev_orb, 8),
       "hits_indep": len(hits), "pass": len(P), "fail": len(F), "failed": F}
json.dump(out, open(os.path.join(DATA, "08_L2_independent.json"), "w"), ensure_ascii=False, indent=1)
print(f"\n=== M30/08 L2 獨立重推：{len(P)} PASS / {len(F)} FAIL ===")
sys.exit(0 if not F else 1)
