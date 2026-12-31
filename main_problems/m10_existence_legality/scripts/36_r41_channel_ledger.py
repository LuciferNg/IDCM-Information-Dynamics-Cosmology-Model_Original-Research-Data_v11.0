#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M10 scripts/36 — R41：`𝒞_max` 下 182 條之**通道歸屬會計**（ctrl 通道名稱分佈）

背景
  R38／R40：機制標籤（C2／C1-禁戒／C3）於 𝒞_v2 → 𝒞⁺ → 𝒞_max 只微移（51/5/126 → 46/5/131）。
  本輪為純會計：把「每條 S\\P 之 ctrl（最小正 Q 開放通道）」按**通道名稱**統計，
  三個通道集（`𝒞_v2`／`𝒞⁺` k≤5／`𝒞_max` k≤67）並列，看歸屬由誰轉向誰。
"""
import json
import os
import re
import time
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
ME = {}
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
        ME[(Z, A)] = F(tok[i].rstrip("#"))
    except (ValueError, IndexError):
        pass

BY_A = {}
for (z, a), v in ME.items():
    BY_A.setdefault(a, []).append((v, z))
Z_OF_A = {a: tuple(sorted(z for _, z in v)) for a, v in BY_A.items()}
ME_H, ME_N = F("7288.971064"), F("8071.31806")
ME_ALPHA = ME.get((2, 4))
CLUSTERS = [(4, 8), (6, 12), (6, 14), (8, 16), (10, 20), (10, 24), (12, 28), (14, 32)]

print("=" * 78)
print("M10 R41 — 𝒞_max 下 182 條之通道歸屬會計")
print("=" * 78)

# ---- DP
b1 = {k: v for k, v in ME.items() if k[1] >= 4 and k[0] >= 1}
byA = {}
for (z, a), v in b1.items():
    byA.setdefault(a, []).append((z, v))
KMAX = max(a for z, a in b1) // 4
t0 = time.time()
B = {1: b1}
for k in range(2, KMAX + 1):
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
    if not cur:
        break
    B[k] = cur
Kdone = max(B)
print(f"  DP k=1..{Kdone}（{time.time()-t0:.1f}s）")

j11 = json.load(open(os.path.join(DATA, "11_falsification_nubase.json"), encoding="utf-8"))
items = j11["test_B"]["items"]


def chans(z, a, K, DP):
    mp = ME.get((z, a))
    out = []
    if mp is None:
        return out
    for dst, nm, sub in ((z + 1, "β⁻", F(0)), (z - 1, "β⁺/EC", F(0)),
                         (z - 1, "p", ME_H), (z, "n", ME_N),
                         (z + 2, "2β⁻", F(0)), (z - 2, "2β⁺/ECEC", F(0))):
        target = (dst, a) if nm not in ("p", "n") else (dst, a - 1)
        v = ME.get(target)
        if v is None:
            continue
        out.append((nm, float(mp - v - sub)))
    v = ME.get((z - 2, a - 4))
    if v is not None and ME_ALPHA is not None:
        out.append(("α", float(mp - v - ME_ALPHA)))
    if K >= 11:
        best = None
        for zc, ac in CLUSTERS:
            if ac >= a:
                continue
            v1, v2 = ME.get((z - zc, a - ac)), ME.get((zc, ac))
            if v1 is None or v2 is None:
                continue
            qq = float(mp - v1 - v2)
            if best is None or qq > best:
                best = qq
        if best is not None:
            out.append(("cluster", best))
    if K >= 11 and a >= 40:
        bo = None
        for a1 in range(10, a - 9):
            for z1 in Z_OF_A.get(a1, ()):
                v1, v2 = ME.get((z1, a1)), ME.get((z - z1, a - a1))
                if v1 is None or v2 is None:
                    continue
                qq = float(mp - v1 - v2)
                if bo is None or qq > bo:
                    bo = qq
        if bo is not None:
            out.append(("SF_opt", bo))
    if K >= 11 and a >= 12:
        m1, m2 = ME.get((z - 6, a - 12)), ME.get((2, 4))
        if m1 is not None and m2 is not None:
            out.append(("ternary-α", float(mp - m1 - 3 * m2)))
    for k in range(2, DP + 1):
        if k in B and (z, a) in B[k]:
            out.append((f"sf{k}", float(mp - B[k][(z, a)])))
    # 𝒞_v2 之 sfsym
    if K >= 11 and a % 2 == 0 and z % 2 == 0:
        v = ME.get((z // 2, a // 2))
        if v is not None:
            out.append(("sfsym", float(mp - 2 * v)))
    return out


def ctrl_dist(K, DP):
    c = Counter()
    rows = {}
    for t in items:
        z, a = t["Z"], t["A"]
        ch = [(n, q) for n, q in chans(z, a, K, DP) if q > 0]
        if not ch:
            c["none"] += 1
            continue
        nm, q = min(ch, key=lambda x: x[1])
        fam = nm if not nm.startswith("sf") or nm == "sfsym" else "sf-k"
        c[fam] += 1
        rows[(z, a)] = (nm, q)
    return c, rows


print("\n[C1] ctrl 通道名稱分佈（三通道集）")
for (K, DP), nm in (((11, 0), "𝒞_v2"), ((11, 5), "𝒞⁺(k≤5)"), ((11, Kdone), "𝒞_max")):
    c, rows = ctrl_dist(K, DP)
    print(f"  {nm:>10}: {dict(c.most_common())}")

c11, r11 = ctrl_dist(11, 0)
c5, r5 = ctrl_dist(11, 5)
ck_, rk = ctrl_dist(11, Kdone)
ck("C1.1 三集 ctrl 總數皆 182", sum(c11.values()) == 182 and sum(c5.values()) == 182 and sum(ck_.values()) == 182,
   f"{sum(c11.values())}/{sum(c5.values())}/{sum(ck_.values())}")
ck("C1.2 𝒞_max 下 ctrl = sf-k 者 = 64、cluster = 4、α = 52",
   ck_["sf-k"] == 64 and ck_["cluster"] == 4 and ck_["α"] == 52,
   str({k: v for k, v in ck_.items()}))
ck("C1.3 𝒞_v2 下 ctrl 無 sf-k 一族（DP 通道未引入）", c11["sf-k"] == 0, str(dict(c11)))

sh = Counter()
for key in r11:
    a_, b_ = r11[key][0], rk[key][0]
    fa = "sf-k" if (a_.startswith("sf") and a_ != "sfsym") else a_
    fb = "sf-k" if (b_.startswith("sf") and b_ != "sfsym") else b_
    if fa != fb:
        sh[f"{fa} → {fb}"] += 1
print("\n[C2] 𝒞_v2 → 𝒞_max 之 ctrl 族轉移")
for k, v in sh.most_common():
    print(f"     {k}: {v}")
ck("C2.1 轉移全為 → sf-k（無一轉回）", sh and all(k.endswith("→ sf-k") for k in sh), str(dict(sh)))

# k 分佈
kk = Counter()
for key in rk:
    nm = rk[key][0]
    if nm.startswith("sf") and nm != "sfsym":
        kk[int(nm[2:])] += 1
print(f"\n[C3] ctrl = sf-k 之 k 分佈：{dict(sorted(kk.items()))}（合計 {sum(kk.values())}）")

print("\n" + "=" * 78)
print(f"CHECK 合計: PASS {len(PASS)} / FAIL {len(FAIL)}  → {len(PASS)}/{len(PASS)+len(FAIL)}")
if FAIL:
    print("FAIL 清單:", FAIL)
print("=" * 78)

out = {"script": "36_r41_channel_ledger.py", "role": "R41 通道歸屬會計（𝒞_v2／𝒞⁺／𝒞_max）",
       "Kdone": Kdone,
       "ctrl_c_v2": dict(c11), "ctrl_c_plus": dict(c5), "ctrl_c_max": dict(ck_),
       "transfers": dict(sh), "kdistribution": dict(sorted(kk.items())),
       "rows_c_max": {f"{z},{a}": [v[0], round(v[1], 3)] for (z, a), v in rk.items()},
       "checks_passed": len(PASS), "checks_total": len(PASS) + len(FAIL), "failures": FAIL}
with open(os.path.join(DATA, "36_r41_channel_ledger.json"), "w", encoding="utf-8") as fh:
    json.dump(out, fh, ensure_ascii=False, indent=2)
print("data/36_r41_channel_ledger.json 已寫")