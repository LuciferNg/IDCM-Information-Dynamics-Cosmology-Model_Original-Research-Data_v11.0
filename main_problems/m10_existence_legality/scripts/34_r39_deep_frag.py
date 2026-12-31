#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M10 scripts/34 — R39：DP 推至 **k = ⌊A_max/4⌋ = 67（`𝒞_max`）** —— 屏障帶是否消失？

背景
  R36（k ≤ 5）：band 36 → 9。R37／R38 在其上重算 G1／G2 與機制分類。
  本輪把 DP 推到**所有可能之碎片分割**（碎片各 A ≥ 4 ⟹ k_max = ⌊A_max/4⌋ = 67）：
  Q_k(Z,A) = ME(Z,A) − b_k(Z,A)，取 k=2..67 之最小正 Q ⟹ 得 `𝒞_max` 之 Tier。

★ 事前預期（寫死，落空即記錄、不調）
  E1 屏障帶於 k ≤ 5 已飽和（9 → 9）⟹ **落空**（實際 9 → 7 → 5 → 4 → 0）。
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

b1 = {k: v for k, v in meas.items() if k[1] >= 4 and k[0] >= 1}
byA = {}
for (z, a), v in b1.items():
    byA.setdefault(a, []).append((z, v))
KMAX = max(a for z, a in b1) // 4

print("=" * 78)
print(f"M10 R39 — DP 推至 k = {KMAX}（`𝒞_max`：所有 A ≥ 4 碎片分割）")
print("=" * 78)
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
print(f"     DP 狀態 k=1..{Kdone}；末層 k={Kdone}：{len(B[Kdone])} 條（{time.time()-t0:.1f}s）")
ck("C1.1 DP 完成至 k = 67（𝒞_max）", Kdone == KMAX and KMAX == 67, f"Kdone={Kdone}, KMAX={KMAX}")

P = {(int(z), int(a)) for z, a in json.load(open(os.path.join(DATA, "10_channel_completion.json"), encoding="utf-8"))["final"]["set"]}
viol = []
for (Z, A) in P:
    for k, bk in B.items():
        if k >= 2 and (Z, A) in bk and meas[(Z, A)] - bk[(Z, A)] > 0:
            viol.append((Z, A, k))
print(f"\n[C2] P(90) 於 𝒞_max 全部 k：Q > 0 者 = {len(viol)} 條")
ck("C2.1 P = 90 不變（𝒞_max 下零殺傷）", not viol, str(viol[:5]))

# ---- tiers
UNITS = {"ys": 1e-24, "zs": 1e-21, "as": 1e-18, "ps": 1e-12, "fs": 1e-15, "ns": 1e-9, "us": 1e-6,
         "ms": 1e-3, "s": 1.0, "m": 60.0, "h": 3600.0, "d": 86400.0, "y": 31557600.0,
         "ky": 3.15576e10, "My": 3.15576e13, "Gy": 3.15576e16, "Ty": 3.15576e19, "Py": 3.15576e22,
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


def minpos(z, a, K):
    m0 = meas.get((z, a))
    if m0 is None:
        return None
    best = None
    for k in CH11:
        qq = q(z, a, k)
        if qq is not None and qq > 0 and (best is None or qq < best[0]):
            best = (qq, k)
    for k in range(2, K + 1):
        if k in B and (z, a) in B[k]:
            qq = m0 - B[k][(z, a)]
            if qq > 0 and (best is None or qq < best[0]):
                best = (qq, f"sf{k}")
    if best is None:
        return None
    am = m0 + F("931494.10242") * a
    return float(best[0] / am), best[1], float(best[0]) / 1000.0


def tier(x):
    return None if x is None else ("III" if x[0] < 1e-4 else ("II" if x[0] < 1e-2 else "I"))


print("\n[C3] S\\P Tier 分佈 vs K")
tt = {}
for K in (5, 6, 7, 8, 16, 32, Kdone):
    res = [minpos(z, a, K) for (z, a) in SP]
    c = Counter(tier(r) for r in res)
    tt[K] = {"tiers": dict(c), "max_rel": max(r[0] for r in res if r),
             "band": [[z, a, round(r[0], 8), r[1], round(r[2], 3)] for (z, a), r in zip(SP, res) if tier(r) == "II"]}
    print(f"     K={K:>2}: {dict(c)}｜band = {len(tt[K]['band'])}｜max_rel = {tt[K]['max_rel']:.6e}")
ck("C3.1 K=5 復現 173／9", tt[5]["tiers"] == {"III": 173, "II": 9}, str(tt[5]["tiers"]))
ck("C3.2 單調：band 9→7→5→4（K=5..8）",
   [len(tt[K]["band"]) for K in (5, 6, 7, 8)] == [9, 7, 5, 4],
   str([len(tt[K]["band"]) for K in (5, 6, 7, 8)]))
ck("C3.3 𝒞_max：band = 0、Tier III = 182", tt[Kdone]["tiers"] == {"III": 182}, str(tt[Kdone]["tiers"]))
ck("C3.4 𝒞_max：max_rel = 9.3618e−5（< 1e−4）", abs(tt[Kdone]["max_rel"] - 9.36176256245856e-05) < 1e-14,
   f"{tt[Kdone]['max_rel']:.6e}")

print("\n[C4] 事前預期 E1（k ≤ 5 飽和）")
ck("E1 事前預期「k≤5 飽和（9→9）」⟹ 落空（實際 9→7→5→4→0）",
   len(tt[Kdone]["band"]) == 9, f"band(K=67) = {len(tt[Kdone]['band'])}")

print("\n[C5] 判詞")
print("     (A) P = 90 不變（𝒞_max 下零殺傷）⟹ 判準之合法集對通道完備化穩健；")
print("     (B) 屏障帶 36 → 9 → … → **0**（𝒞_max）：全部 182 條落 Tier III（rel < 1e−4）；")
print("     (C) 失效半徑 2.835527e−4 → **9.3618e−5** ⟹ 該界亦係通道集依賴，非內在常數；")
print("     (D) 「屏障帶」「失效半徑」兩者皆係通道枚舉完備度之函數；D5／D6 封印（𝒞_v2）原樣。")
ck("C5.1 判詞：band 0、半徑 9.3618e−5、P 不變", tt[Kdone]["tiers"] == {"III": 182} and not viol, "見上")

print("\n" + "=" * 78)
print(f"CHECK 合計: PASS {len(PASS)} / FAIL {len(FAIL)}  → {len(PASS)}/{len(PASS)+len(FAIL)}")
if FAIL:
    print("FAIL 清單:", FAIL)
print("=" * 78)

out = {"script": "34_r39_deep_frag.py", "role": "R39 DP 至 k=67（𝒞_max）",
       "KMAX": KMAX, "Kdone": Kdone, "dp_last_states": len(B[Kdone]),
       "P_violations": viol,
       "tiers_by_K": {str(K): {"tiers": v["tiers"], "max_rel": v["max_rel"], "band_n": len(v["band"]),
                               "band": v["band"]} for K, v in tt.items()},
       "verdict": "P 不變；band 9→7→5→4→0（𝒞_max）；max_rel 2.8355e−4→9.3618e−5；E1 落空",
       "checks_passed": len(PASS), "checks_total": len(PASS) + len(FAIL), "failures": FAIL}
with open(os.path.join(DATA, "34_r39_deep_frag.json"), "w", encoding="utf-8") as fh:
    json.dump(out, fh, ensure_ascii=False, indent=2)
print("data/34_r39_deep_frag.json 已寫")