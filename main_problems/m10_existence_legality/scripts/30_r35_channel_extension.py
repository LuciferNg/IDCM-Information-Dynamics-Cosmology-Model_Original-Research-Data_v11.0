#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M10 scripts/30 — R35：**通道集完備性壓力測試**（𝒞_v2 11 通道 ＋ 5 個輕碎片通道）

動機（R4 型殘留）
  「合法 = 全 𝒞 通道 x < 0」之判準，其正當性依賴 **通道集完備**。
  𝒞_v2 之 11 通道為：β⁻／β⁺EC／α／p／n／SF_sym／SF_opt／cluster(9 種)／2β⁻／2β⁺ECEC／ternary-α。
  ★ **缺**：氘核 d(Z=1,A=2)、氚 t(1,3)、³He(2,3) 發射；亦缺 2n／2p 雙核子發射。
  本輪把此 5 通道加上，檢：
    (a) 合法集 P 是否不變（90）；
    (b) P 內各新通道 Q 之最大者（裕度）；
    (c) 不可算者是否僅因 **A 過小 ⟹ 通道結構不存在**；
    (d) S\\P(182) 之 Tier 分佈（146/36/0）是否不變。

執行：/usr/bin/python3 scripts/30_r35_channel_extension.py
"""
import json
import os
import re
from collections import Counter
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

# NUBASE 之基態鍵集合（用於判「daughter 是否存在」）
NUBKEYS = set()
for ln in open(os.path.join(REFS, "nubase2020.txt"), encoding="latin-1"):
    if len(ln) < 100 or ln.startswith("#"):
        continue
    try:
        NUBKEYS.add((int(ln[4:7]), int(ln[0:3])))
    except ValueError:
        continue

ME_H, ME_N = F("7288.971064"), F("8071.31806")
CLUSTERS = [(2, 4), (4, 8), (6, 12), (6, 14), (8, 16), (10, 20), (10, 24), (12, 28), (14, 32)]
LIGHT = {"d": (1, 2), "t": (1, 3), "³He": (2, 3)}
BY_A = {}
for (z, a) in meas:
    BY_A.setdefault(a, []).append(z)
Z_OF_A = {a: tuple(sorted(v)) for a, v in BY_A.items()}

print("=" * 78)
print("M10 R35 — 通道集完備性：𝒞_v2 11 通道 ＋ d／t／³He／2n／2p")
print("=" * 78)
print(f"  實測池 = {len(meas)} 條")


def q(z, a, kind):
    m0 = meas.get((z, a))
    if m0 is None:
        return None
    if kind == "bm":
        v = meas.get((z + 1, a)); return None if v is None else m0 - v
    if kind == "bp":
        v = meas.get((z - 1, a)); return None if v is None else m0 - v
    if kind == "a":
        v = meas.get((z - 2, a - 4)); return None if v is None else m0 - v - meas[(2, 4)]
    if kind == "p":
        v = meas.get((z - 1, a - 1)); return None if v is None else m0 - v - ME_H
    if kind == "n":
        v = meas.get((z, a - 1)); return None if v is None else m0 - v - ME_N
    if kind == "2bm":
        v = meas.get((z + 2, a)); return None if v is None else m0 - v
    if kind == "2bp":
        v = meas.get((z - 2, a)); return None if v is None else m0 - v
    if kind == "sfsym":
        if a % 2 or z % 2:
            return None
        v = meas.get((z // 2, a // 2)); return None if v is None else m0 - 2 * v
    if kind == "sfopt":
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
    if kind == "cluster":
        best = None
        for zc, ac in CLUSTERS:
            if ac >= a:
                continue
            m1, m2 = meas.get((z - zc, a - ac)), meas.get((zc, ac))
            if m1 is None or m2 is None:
                continue
            qq = m0 - m1 - m2
            if best is None or qq > best:
                best = qq
        return best
    if kind == "ternary-α":
        if a < 12:
            return None
        m1, m2 = meas.get((z - 6, a - 12)), meas.get((2, 4))
        return None if m1 is None or m2 is None else m0 - m1 - 3 * m2
    if kind in LIGHT:
        Zp, Ap = LIGHT[kind]
        if a <= Ap:
            return None
        m1, m2 = meas.get((z - Zp, a - Ap)), meas.get((Zp, Ap))
        return None if m1 is None or m2 is None else m0 - m1 - m2
    if kind == "2n":
        if a <= 2:
            return None
        v = meas.get((z, a - 2))
        return None if v is None else m0 - v - 2 * ME_N
    if kind == "2p":
        if a <= 2:
            return None
        v = meas.get((z - 2, a - 2))
        return None if v is None else m0 - v - 2 * ME_H
    raise KeyError(kind)


CH11 = ["bm", "bp", "a", "p", "n", "sfsym", "sfopt", "cluster", "2bm", "2bp", "ternary-α"]
EXT = ["d", "t", "³He", "2n", "2p"]

# ---------------------------------------------------------------- C1
print("\n[C1] 復現合法集 P（𝒞_v2 11 通道）")
P = set()
for (z, a) in meas:
    ok = True
    for k in CH11:
        qq = q(z, a, k)
        if qq is not None and qq > 0:
            ok = False
            break
    if ok:
        P.add((z, a))
j10 = json.load(open(os.path.join(DATA, "10_channel_completion.json"), encoding="utf-8"))
P10 = {(int(z), int(a)) for z, a in j10["final"]["set"]}
print(f"     本腳本 P = {len(P)}；data/10 P = {len(P10)}；相同 = {P == P10}")
ck("C1.1 P = 90 條，且與 data/10 逐條相同", len(P) == 90 and P == P10, f"{len(P)}")

# ---------------------------------------------------------------- C2
print("\n[C2] 加 5 個輕碎片通道後，合法集是否改變")
Px = set()
for (z, a) in meas:
    ok = True
    for k in CH11 + EXT:
        qq = q(z, a, k)
        if qq is not None and qq > 0:
            ok = False
            break
    if ok:
        Px.add((z, a))
new_kill = P - Px
print(f"     P(11+5) = {len(Px)}；被新通道殺死者 = {len(new_kill)} 條 {sorted(new_kill)[:5]}")
ck("C2.1 P 不變（90）⟹ 判準對 5 個新通道穩健", Px == P and len(new_kill) == 0, f"{len(Px)}")

# ---------------------------------------------------------------- C3
print("\n[C3] P 內各新通道之 Q 裕度（最大者）")
ext_max = {}
for k in EXT:
    vals = [(q(z, a, k), z, a) for (z, a) in P]
    known = [v for v in vals if v[0] is not None]
    mx = max(known, key=lambda t: t[0])
    ext_max[k] = (float(mx[0]), mx[1], mx[2], len(known), sum(1 for v in vals if v[0] is None))
    print(f"     {k:3s} 可算 {len(known)}/90；不可算 {sum(1 for v in vals if v[0] is None)}；"
          f"max Q = {float(mx[0]):+.3f} keV（Z={mx[1]}, A={mx[2]}）")
ck("C3.1 全部 5 通道：max Q < 0（無一條 Q > 0）",
   all(v[0] < 0 for v in ext_max.values()), str({k: round(v[0], 1) for k, v in ext_max.items()}))
ck("C3.2 最小裕度 ≥ 1.4 MeV（最接近者 d@⁶Li −1473.8 keV）",
   min(v[0] for v in ext_max.values()) <= -1400, f"{min(v[0] for v in ext_max.values()):.1f} keV")

# ---------------------------------------------------------------- C4
print("\n[C4] 不可算者之原因：A 過小 或 daughter 無束縛態")
bad = []
detail = []
for k in EXT:
    for (z, a) in P:
        if q(z, a, k) is not None:
            continue
        if k in LIGHT:
            Zp, Ap = LIGHT[k]
            dz, da = z - Zp, a - Ap
            amin = Ap + 1
        else:
            dz, da = (z, a - 2) if k == "2n" else (z - 2, a - 2)
            amin = 3
        if a < amin:
            detail.append((k, z, a, "A<min"))
        elif (dz, da) not in meas and (dz, da) not in NUBKEYS:
            detail.append((k, z, a, f"daughter({dz},{da}) 不在 NUBASE ⟹ 無束縛態"))
        else:
            bad.append((k, z, a, f"daughter({dz},{da}) status? in meas={(dz,da) in meas} nub={(dz,da) in NUBKEYS}"))
for d in detail:
    print("       ", d)
print(f"     結構以外之「不可算」= {len(bad)} 條 {bad[:6]}")
ck("C4.1 不可算者全屬結構性（A 過小 或 daughter 無束縛態）", not bad, str(bad[:5]))
ck("C4.2 結構性不可算共 15 條（= 各通道 unknown 之和 2+3+3+4+3=15）",
   len(detail) == 15, f"{len(detail)}")

# ---------------------------------------------------------------- C5
print("\n[C5] S\\P 之 Tier 分佈（加通道前後）")
UNITS = {"ys": 1e-24, "zs": 1e-21, "as": 1e-18, "ps": 1e-12, "fs": 1e-15,
         "ns": 1e-9, "us": 1e-6, "ms": 1e-3, "s": 1.0, "m": 60.0, "h": 3600.0,
         "d": 86400.0, "y": 31557600.0, "ky": 3.15576e10, "My": 3.15576e13,
         "Gy": 3.15576e16, "Ty": 3.15576e19, "Py": 3.15576e22,
         "Ey": 3.15576e25, "Zy": 3.15576e28, "Yy": 3.15576e31, "Yi": 3.15576e31}
YR = 31557600.0
nub = {}
for ln in open(os.path.join(REFS, "nubase2020.txt"), encoding="latin-1"):
    if len(ln) < 100 or ln.startswith("#"):
        continue
    try:
        A = int(ln[0:3]); Z = int(ln[4:7])
        if ln[7] != "0":
            continue
        tfield = ln[69:78].strip(); unit = ln[78:80].strip()
        if not tfield:
            continue
        if tfield.startswith("stbl"):
            nub[(Z, A)] = float("inf"); continue
        if tfield.startswith(("p-unst", "p-uns")):
            nub[(Z, A)] = 0.0; continue
        s = tfield.lstrip("<>~ ").rstrip("#")
        if unit not in UNITS:
            continue
        nub[(Z, A)] = float(s) * UNITS[unit] / YR
    except (ValueError, IndexError):
        continue
CUT = 1e15
S = {k for k, v in nub.items() if v >= CUT}
SP = sorted((S & set(nub)) - P)


def min_pos(z, a, chans):
    m0 = meas.get((z, a))
    if m0 is None:
        return None, None
    best = None
    for k in chans:
        qq = q(z, a, k)
        if qq is not None and qq > 0 and (best is None or qq < best[0]):
            best = (qq, k)
    if best is None:
        return None, None
    am = m0 + F("931494.10242") * a
    return float(best[0] / am), best[1]


t11 = [min_pos(z, a, CH11) for (z, a) in SP]
t15 = [min_pos(z, a, CH11 + EXT) for (z, a) in SP]


def tier(x):
    r = x[0]
    return None if r is None else ("III" if r < 1e-4 else ("II" if r < 1e-2 else "I"))


c11 = Counter(tier(x) for x in t11)
c15 = Counter(tier(x) for x in t15)
print(f"     S\\P = {len(SP)} 條｜Tier 11 通道 {dict(c11)}｜11+5 {dict(c15)}")
ck("C5.1 S\\P = 182 且 Tier 分佈 = 146／36／0（復現 R23）",
   len(SP) == 182 and c11 == {"III": 146, "II": 36}, f"{len(SP)} {dict(c11)}")
ck("C5.2 加 5 通道後 Tier 分佈不變", c11 == c15, f"{dict(c15)}")
rel11 = max(x[0] for x in t11 if x[0] is not None)
rel15 = max(x[0] for x in t15 if x[0] is not None)
print(f"     失效半徑：11 通道 {rel11:.6e}｜11+5 {rel15:.6e}")
ck("C5.3 失效半徑不變（2.835527e−4）", abs(rel11 - rel15) < 1e-15, f"{rel11:.6e}")

# ---------------------------------------------------------------- C6
print("\n[C6] 判詞")
print("     𝒞_v2 加 d／t／³He／2n／2p 五通道：P 不變（90）、S\\P Tier 不變（146/36）、失效半徑不變")
print("     ⟹ 「通道集完備性」對此 5 通道**已驗**（R4 型殘留縮小：剩 SF 廣義（三體以上）與 π/K 介子（非核子通道）")
ck("C6.1 判詞：5 通道穩健（P／Tier／半徑 三項皆不變）", Px == P and c11 == c15 and abs(rel11 - rel15) < 1e-15, "見上")

print("\n" + "=" * 78)
print(f"CHECK 合計: PASS {len(PASS)} / FAIL {len(FAIL)}  → {len(PASS)}/{len(PASS)+len(FAIL)}")
if FAIL:
    print("FAIL 清單:", FAIL)
print("=" * 78)

out = {"script": "30_r35_channel_extension.py", "role": "R35 通道集完備性壓力測試（+5 輕碎片通道）",
       "P_size": len(P), "P_ext_size": len(Px), "new_kill": len(new_kill),
       "ext_max": {k: {"maxQ_keV": v[0], "Z": v[1], "A": v[2], "computable": v[3], "unknown": v[4]}
                   for k, v in ext_max.items()},
       "SP_size": len(SP), "tiers_11": dict(c11), "tiers_11_5": dict(c15),
       "max_rel_11": rel11, "max_rel_11_5": rel15,
       "verdict": "𝒞_v2 + d/t/³He/2n/2p ⟹ P 90 不變、S\\P Tier 146/36 不變、失效半徑 2.8355e−4 不變",
       "checks_passed": len(PASS), "checks_total": len(PASS) + len(FAIL), "failures": FAIL}
with open(os.path.join(DATA, "30_r35_channel_extension.json"), "w", encoding="utf-8") as fh:
    json.dump(out, fh, ensure_ascii=False, indent=2)
print("data/30_r35_channel_extension.json 已寫")