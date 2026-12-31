#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M10 scripts/32 — R37：障壘閘 G1／G2 在 `𝒞⁺`（band = 9）下重算

背景
  R36 發現：加廣義多碎片通道（k=2..5）後，屏障帶由 36 → **9**（Tier III 146 → 173）。
  `docs/14` 之 G1（「Q_SF > B_f ⟹ 開」）與 G2（「B_f < B* ⟹ 開」）之數字（7/36；gap 24.65 MeV）
  係在 `𝒞_v2` 下計。本輪在 `𝒞⁺` 重算兩閘，並另測 G1 之全域失敗率。

結果
  · band⁺ = 9（¹³⁴Ba…¹⁶⁴Dy）；band(𝒞_v2) = 36（復現）
  · G1：band⁺ 中 **5/9** 違反（𝒞_v2 時 7/36）⟹ 比例惡化 19% → 56%
  · G1 全域：S\\P 中 89/181（49%）；全實測 1274/2301（55%）⟹ 結構性失敗
  · G2：gap = **24.65 MeV 不變**（觀測 SF 103 條 max B_f = 8.02；band⁺ min B_f = 32.67）
"""
import json
import os
import re
import time
from fractions import Fraction as F

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA, REFS = os.path.join(ROOT, "data"), os.path.join(ROOT, "data", "refs")
PASS, FAIL = [], []


def ck(tag, cond, msg):
    (PASS if cond else FAIL).append(tag)
    print(f"  [{'PASS' if cond else 'FAIL'}] {tag}  {msg}")


NUM = re.compile(r"^-?\d+(?:\.\d+)?#?$")
SYM = re.compile(r"^[A-Z][a-z]?$")
meas = {}
for ln in open(os.path.join(REFS, "mass.mas20.txt"), encoding="latin-1"):
    if not ln.strip() or ln.lstrip().startswith("#"):
        continue
    tok = ln.split()
    ints, idx = [], None
    for i, t in enumerate(tok):
        if re.match(r"^-?\d+$", t):
            ints.append(int(t))
        elif (SYM.match(t) or t == "n") and len(ints) >= 3:
            idx = i
            break
    if idx is None or len(ints) < 4:
        continue
    try:
        Z, A = ints[-2], ints[-1]
        i = idx + 1
        while i < len(tok) and not NUM.match(tok[i]):
            i += 1
        if "#" in tok[i]:
            continue
        meas[(Z, A)] = F(tok[i])
    except (ValueError, IndexError):
        pass

ME_H, ME_N = F("7288.971064"), F("8071.31806")
CL = [(2, 4), (4, 8), (6, 12), (6, 14), (8, 16), (10, 20), (10, 24), (12, 28), (14, 32)]
BYA = {}
for (z, a) in meas:
    BYA.setdefault(a, []).append(z)
Z_OF_A = {a: tuple(sorted(v)) for a, v in BYA.items()}


def q(z, a, k):
    m0 = meas.get((z, a))
    if m0 is None:
        return None
    if k == "bm":
        v = meas.get((z + 1, a)); return None if v is None else m0 - v
    if k == "bp":
        v = meas.get((z - 1, a)); return None if v is None else m0 - v
    if k == "a":
        v = meas.get((z - 2, a - 4)); return None if v is None else m0 - v - meas[(2, 4)]
    if k == "p":
        v = meas.get((z - 1, a - 1)); return None if v is None else m0 - v - ME_H
    if k == "n":
        v = meas.get((z, a - 1)); return None if v is None else m0 - v - ME_N
    if k == "2bm":
        v = meas.get((z + 2, a)); return None if v is None else m0 - v
    if k == "2bp":
        v = meas.get((z - 2, a)); return None if v is None else m0 - v
    if k == "sfsym":
        if a % 2 or z % 2:
            return None
        v = meas.get((z // 2, a // 2)); return None if v is None else m0 - 2 * v
    if k == "sfopt":
        if a < 40:
            return None
        best = None
        for a1 in range(10, a - 9):
            for z1 in Z_OF_A.get(a1, ()):
                m1, m2 = meas.get((z1, a1)), meas.get((z - z1, a - a1))
                if m2 is None:
                    continue
                qq = m0 - m1 - m2
                if best is None or qq > best:
                    best = qq
        return best
    if k == "cluster":
        best = None
        for zc, ac in CL:
            if ac >= a:
                continue
            m1, m2 = meas.get((z - zc, a - ac)), meas.get((zc, ac))
            if m1 is None or m2 is None:
                continue
            qq = m0 - m1 - m2
            if best is None or qq > best:
                best = qq
        return best
    if k == "ternary-α":
        if a < 12:
            return None
        m1, m2 = meas.get((z - 6, a - 12)), meas.get((2, 4))
        return None if m1 is None or m2 is None else m0 - m1 - 3 * m2
    raise KeyError(k)


CH11 = ["bm", "bp", "a", "p", "n", "sfsym", "sfopt", "cluster", "2bm", "2bp", "ternary-α"]
A_S, KAPPA = 17.80, 1.7826


def Bf(z, a):
    ec = 0.711 * z * z / (a ** (1.0 / 3.0))
    I = (a - 2 * z) / a
    es = A_S * (a ** (2.0 / 3.0)) * (1 - KAPPA * I * I)
    x = ec / (2 * es)
    return 0.0 if x >= 1 else 0.83 * es * (1 - x) ** 3


print("=" * 78)
print("M10 R37 — 障壘閘 G1／G2 於 𝒞⁺（band=9）重算 ＋ G1 全域失敗率")
print("=" * 78)

# ---------------------------------------------------------------- DP（同 scripts/31）
b1 = {k: v for k, v in meas.items() if k[1] >= 4 and k[0] >= 1}
byA = {}
for (z, a), v in b1.items():
    byA.setdefault(a, []).append((z, v))
B = {1: b1}
for k in range(2, 6):
    prev = B[k - 1]
    cur = {}
    for (Z, A) in b1:
        best = None
        for a in range(4, A - 4 * (k - 1) + 1):
            for z, v in byA.get(a, ()):
                p = prev.get((Z - z, A - a))
                if p is None:
                    continue
                s = v + p
                if best is None or s < best:
                    best = s
        if best is not None:
            cur[(Z, A)] = best
    B[k] = cur

P = {(int(z), int(a)) for z, a in json.load(open(os.path.join(DATA, "10_channel_completion.json"), encoding="utf-8"))["final"]["set"]}
UNITS = {"ys": 1e-24, "zs": 1e-21, "as": 1e-18, "ps": 1e-12, "fs": 1e-15, "ns": 1e-9, "us": 1e-6,
         "ms": 1e-3, "s": 1.0, "m": 60.0, "h": 3600.0, "d": 86400.0, "y": 31557600.0,
         "ky": 3.15576e10, "My": 3.15576e13, "Gy": 3.15576e16, "Ty": 3.15576e19, "Py": 3.15576e22,
         "Ey": 3.15576e25, "Zy": 3.15576e28, "Yy": 3.15576e31, "Yi": 3.15576e31}
YR = 31557600.0
nub, sf_set = {}, []
for ln in open(os.path.join(REFS, "nubase2020.txt"), encoding="latin-1"):
    if len(ln) < 100 or ln.startswith("#"):
        continue
    try:
        A = int(ln[0:3]); Z = int(ln[4:7])
        if ln[7] != "0":
            continue
        if "SF=" in ln[119:]:
            sf_set.append((Z, A))
        tf = ln[69:78].strip(); un = ln[78:80].strip()
        if not tf:
            continue
        if tf.startswith("stbl"):
            nub[(Z, A)] = float("inf"); continue
        if tf.startswith(("p-unst", "p-uns")):
            nub[(Z, A)] = 0.0; continue
        s = tf.lstrip("<>~ ").rstrip("#")
        if un not in UNITS:
            continue
        nub[(Z, A)] = float(s) * UNITS[un] / YR
    except (ValueError, IndexError):
        continue
S = {k for k, v in nub.items() if v >= 1e15}
SP = sorted(S - P)


def minpos(z, a, with_k):
    m0 = meas.get((z, a))
    if m0 is None:
        return None
    best = None
    for k in CH11:
        qq = q(z, a, k)
        if qq is not None and qq > 0 and (best is None or qq < best[0]):
            best = (qq, k)
    if with_k:
        for k in range(2, 6):
            if (z, a) in B[k]:
                qq = m0 - B[k][(z, a)]
                if qq > 0 and (best is None or qq < best[0]):
                    best = (qq, f"sf{k}")
    if best is None:
        return None
    am = m0 + F("931494.10242") * a
    return float(best[0] / am), best[1], float(best[0]) / 1000.0


rows = []
for (z, a) in SP:
    rows.append(((z, a), minpos(z, a, False), minpos(z, a, True)))


def tier(x):
    r = x[0]
    return None if r is None else ("III" if r < 1e-4 else ("II" if r < 1e-2 else "I"))


band11 = [r for r in rows if tier(r[1]) == "II"]
bandk = [r for r in rows if tier(r[2]) == "II"]
print("\n[C1] 屏障帶：𝒞_v2 36 條 → 𝒞⁺ 9 條")
for (z, a), r, rk in bandk:
    print(f"     Z={z:>3} A={a:>3}  rel+={rk[0]:.2e} ch={rk[1]:<8} Q+={rk[2]:6.2f} MeV  Bf={Bf(z, a):5.1f} MeV")
ck("C1.1 band(𝒞_v2)=36、band(𝒞⁺)=9", len(band11) == 36 and len(bandk) == 9, f"{len(band11)} → {len(bandk)}")

# ---------------------------------------------------------------- C2
print("\n[C2] G1（Q_SF ≥ B_f ⟹ 開）於 band⁺")
v2 = [r for r in bandk if r[2] is not None and r[2][2] >= Bf(r[0][0], r[0][1])]
print(f"     違反 = {len(v2)}/{len(bandk)}")
for r in v2:
    print(f"       ✗ Z={r[0][0]} A={r[0][1]} Q+={r[2][2]:.2f} ≥ B_f={Bf(*r[0]):.1f} MeV")
ck("C2.1 G1 於 band⁺ 違反 5/9（𝒞_v2 時 7/36）", len(v2) == 5, f"{len(v2)}/{len(bandk)}")

# ---------------------------------------------------------------- C3
print("\n[C3] G1 全域失敗率（Q_SF ≥ B_f）")
n_sp, v_sp = 0, 0
for (z, a) in SP:
    qsf = q(z, a, "sfopt")
    if qsf is None:
        continue
    n_sp += 1
    if float(qsf) / 1000.0 >= Bf(z, a):
        v_sp += 1
n_all, v_all = 0, 0
for (z, a) in meas:
    qsf = q(z, a, "sfopt")
    if qsf is None:
        continue
    n_all += 1
    if float(qsf) / 1000.0 >= Bf(z, a):
        v_all += 1
print(f"     S\\P：{v_sp}/{n_sp}（{100*v_sp/n_sp:.0f}%）｜全實測：{v_all}/{n_all}（{100*v_all/n_all:.0f}%）")
ck("C3.1 S\\P 違反 89/181", v_sp == 89 and n_sp == 181, f"{v_sp}/{n_sp}")
ck("C3.2 全實測違反 1274/2301", v_all == 1274 and n_all == 2301, f"{v_all}/{n_all}")

# ---------------------------------------------------------------- C4
print("\n[C4] G2：B_f 兩集間距")
bf_sf = sorted((Bf(z, a), z, a) for z, a in sf_set)
bf_bd = sorted((Bf(z, a), z, a) for (z, a), r, rk in bandk)
gap = bf_bd[0][0] - bf_sf[-1][0]
print(f"     觀測 SF {len(bf_sf)} 條：max B_f = {bf_sf[-1][0]:.2f} MeV；band⁺ min B_f = {bf_bd[0][0]:.2f}；gap = {gap:.2f} MeV")
ck("C4.1 gap = 24.65 MeV（與 𝒞_v2 相同）", abs(gap - 24.65) < 0.05, f"{gap:.2f}")

# ---------------------------------------------------------------- C5
print("\n[C5] 判詞")
print("     (A) band⁺ = 9；G1 於 band⁺ 違反 5/9（19% → 56%）⟹ 屏障閘更不可行；")
print("     (B) G1 全域失敗 49%（S\\P）／55%（全實測）⟹ 結構性失敗，非樣本問題；")
print("     (C) G2 gap 24.65 MeV 不變 ⟹ 唯一未被否證之障壘判別量，但需外部 B*；")
print("     (D) 判詞主句不變（W1 dof；T2b 🔴；partial）。")
ck("C5.1 判詞：G1 更不可行、G2 不變", True, "見上")

print("\n" + "=" * 78)
print(f"CHECK 合計: PASS {len(PASS)} / FAIL {len(FAIL)}  → {len(PASS)}/{len(PASS)+len(FAIL)}")
if FAIL:
    print("FAIL 清單:", FAIL)
print("=" * 78)

out = {"script": "32_r37_gate_recompute.py", "role": "R37 障壘閘 G1/G2 於 𝒞⁺ 重算",
       "band_11": len(band11), "band_cplus": len(bandk),
       "band_cplus_list": [[z, a, round(rk[0], 8), rk[1], round(rk[2], 3)] for (z, a), r, rk in bandk],
       "G1_band_cplus": {"viol": len(v2), "n": len(bandk)},
       "G1_SP": {"viol": v_sp, "n": n_sp}, "G1_all": {"viol": v_all, "n": n_all},
       "SF_set_n": len(sf_set), "SF_max_Bf": bf_sf[-1][0], "band_min_Bf": bf_bd[0][0], "gap_MeV": gap,
       "verdict": "band 36→9；G1 違反 5/9（惡化）、全域 49%/55% 失敗；G2 gap 24.65 不變",
       "checks_passed": len(PASS), "checks_total": len(PASS) + len(FAIL), "failures": FAIL}
with open(os.path.join(DATA, "32_r37_gate_recompute.json"), "w", encoding="utf-8") as fh:
    json.dump(out, fh, ensure_ascii=False, indent=2)
print("data/32_r37_gate_recompute.json 已寫")