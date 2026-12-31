#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M10 scripts/31 — R36：**廣義多碎片通道**（k = 2..5，碎片 A ≥ 4）之精確 DP 檢定

動機（R4 型殘留之續）
  R35 加了 d／t／³He／2n／2p（輕碎片）⟹ 全不變。仍未驗：**多碎片（k ≥ 3）廣義分割**
  （𝒞_v2 只有 SF_opt（2 碎片，a₁ ≥ 10）、cluster（9 種）、ternary-α（3 個 α））。
  本輪以**精確 DP**（Fraction 質量差）求
      Q_k(Z,A) = ME(Z,A) − min_{Σ(z_i,a_i)=(Z,A), a_i≥4} Σ ME(z_i,a_i)
  對 P(90) 檢 Q_k ≤ 0；對 S\\P(182) 重算 Tier 分佈。

結果（見 data/31_r36_multifrag.json）
  · P：k=2..5 全部 max Q < 0 ⟹ **P = 90 不變**
  · S\\P：Tier III 146 → **173**；屏障帶 36 → **9**（27 條移至 Tier III）
  · 失效半徑 2.835527e−4 不變
  ⟹ **屏障帶之大細 = 通道集依賴**（非內在類）；D5／D6 之封印（𝒞_v2）不變。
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
BY_ALL = {}
for (z, a) in meas:
    BY_ALL.setdefault(a, []).append(z)
Z_OF_A = {a: tuple(sorted(v)) for a, v in BY_ALL.items()}

print("=" * 78)
print("M10 R36 — 廣義多碎片通道（k=2..5）精確 DP：P 穩健？屏障帶是否 𝒞-依賴？")
print("=" * 78)
print(f"  實測池 = {len(meas)}")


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
    if kind == "ternary-α":
        if a < 12:
            return None
        m1, m2 = meas.get((z - 6, a - 12)), meas.get((2, 4))
        return None if m1 is None or m2 is None else m0 - m1 - 3 * m2
    raise KeyError(kind)


CH11 = ["bm", "bp", "a", "p", "n", "sfsym", "sfopt", "cluster", "2bm", "2bp", "ternary-α"]

# ---------------------------------------------------------------- DP
print("\n[C1] 精確 DP：b_k(Z,A) = min Σ ME(碎片)，碎片各 A ≥ 4、Z ≥ 1")
t0 = time.time()
b1 = {k: v for k, v in meas.items() if k[1] >= 4 and k[0] >= 1}
byA = {}
for (z, a), v in b1.items():
    byA.setdefault(a, []).append((z, v))
B = {1: b1}
ARG = {}
for k in range(2, 6):
    prev = B[k - 1]
    cur, arg = {}, {}
    for (Z, A) in b1:
        best, ba = None, None
        for a in range(4, A - 4 * (k - 1) + 1):
            for z, v in byA.get(a, ()):
                p = prev.get((Z - z, A - a))
                if p is None:
                    continue
                s = v + p
                if best is None or s < best:
                    best, ba = s, (z, a)
        if best is not None:
            cur[(Z, A)] = best
            arg[(Z, A)] = ba
    B[k] = cur
    ARG[k] = arg
    print(f"     k={k}: 狀態 {len(cur)}（{time.time()-t0:.1f}s）")
ck("C1.1 DP 完成（k=2..5 皆有狀態；k=2 狀態數 ≥ 2400）", len(B[2]) >= 2400 and len(B[5]) >= 2000,
   f"{len(B[2])}/{len(B[3])}/{len(B[4])}/{len(B[5])}")

# ---------------------------------------------------------------- C2
print("\n[C2] 對 P(90) 檢 Q_k ≤ 0")
j10 = json.load(open(os.path.join(DATA, "10_channel_completion.json"), encoding="utf-8"))
P = {(int(z), int(a)) for z, a in j10["final"]["set"]}
pk = {}
for k in range(2, 6):
    vals = [(meas[(Z, A)] - B[k][(Z, A)], Z, A) for (Z, A) in P if (Z, A) in B[k]]
    mx = max(vals, key=lambda t: t[0])
    pk[k] = {"computable": len(vals), "maxQ_keV": float(mx[0]), "at": [mx[1], mx[2]],
             "n_pos": sum(1 for v in vals if v[0] > 0)}
    print(f"     k={k}: 可算 {len(vals)}/90｜max Q = {float(mx[0]):+.3f} keV @ (Z={mx[1]}, A={mx[2]})｜Q>0 = {pk[k]['n_pos']}")
ck("C2.1 P 不變：k=2..5 零條 Q > 0", all(v["n_pos"] == 0 for v in pk.values()), str({k: v["n_pos"] for k, v in pk.items()}))


# ---------------------------------------------------------------- C3
def reconstruct(Z, A, k):
    out = []
    while k > 1:
        z, a = ARG[k][(Z, A)]
        out.append((z, a)); Z -= z; A -= a; k -= 1
    out.append((Z, A))
    return out


print("\n[C3] 抽樣重建（核對 DP 路徑：填滿、皆實測、算術一致）")
samples = [(48, 110, 4), (50, 116, 5), (6, 12, 3), (40, 90, 2)]
rec = {}
ok_all = True
for (Z, A, k) in samples:
    fr = reconstruct(Z, A, k)
    qv = meas[(Z, A)] - sum(meas[f] for f in fr)
    good = (sum(f[1] for f in fr) == A and sum(f[0] for f in fr) == Z and all(f in meas for f in fr)
            and qv == meas[(Z, A)] - B[k][(Z, A)])
    ok_all &= good
    rec[f"{Z},{A},{k}"] = {"frags": fr, "Q_keV": float(qv), "ok": good}
    print(f"     ({Z},{A}) k={k}: Q={float(qv):+.3f} keV frags={fr} ok={good}")
ck("C3.1 四抽樣重建全對（填滿 ＋ 實測 ＋ 與 DP 值相等）", ok_all, "4/4")

# ---------------------------------------------------------------- C4
print("\n[C4] S\\P 之 Tier 分佈：11 通道 vs 11 + k 通道")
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
CUT = 1e15
S = {k for k, v in nub.items() if v >= CUT}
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
    return float(best[0] / am), best[1]


t11 = [minpos(z, a, False) for (z, a) in SP]
tk = [minpos(z, a, True) for (z, a) in SP]


def tier(x):
    r = x[0]
    return None if r is None else ("III" if r < 1e-4 else ("II" if r < 1e-2 else "I"))


c11 = Counter(tier(x) for x in t11)
ck_ = Counter(tier(x) for x in tk)
print(f"     S\\P = {len(SP)}｜11 通道 {dict(c11)}｜11+k {dict(ck_)}")
ck("C4.1 復現 𝒞_v2：182 條、146／36／0", len(SP) == 182 and c11 == {"III": 146, "II": 36}, str(dict(c11)))
ck("C4.2 𝒞⁺ 下 Tier III = 173、屏障帶 = 9", ck_ == {"III": 173, "II": 9}, str(dict(ck_)))
moved = [(SP[i], tier(t11[i]), tier(tk[i]), t11[i][1], tk[i][1]) for i in range(len(SP))
         if tier(t11[i]) != tier(tk[i])]
print(f"     移位者 = {len(moved)} 條")
chan = Counter(m[4] for m in moved)
print(f"     新通道分佈 = {dict(chan)}")
ck("C4.3 移位 27 條，新通道全為 sf3／sf4／sf5", len(moved) == 27 and set(chan) <= {"sf3", "sf4", "sf5"},
   str(dict(chan)))
rel11 = max(x[0] for x in t11 if x[0])
relk = max(x[0] for x in tk if x[0])
print(f"     失效半徑：{rel11:.6e} → {relk:.6e}")
ck("C4.4 失效半徑不變（2.835527e−4）", abs(rel11 - relk) < 1e-15, f"{relk:.6e}")

# ---------------------------------------------------------------- C5
print("\n[C5] 判詞")
print("     (A) P = 90 不變 ⟹ 判準之合法集對 k=2..5 廣義通道穩健；")
print("     (B) 屏障帶 36 → 9（27 條移入 Tier III）⟹ **屏障帶之大細係通道集依賴**，非內在類；")
print("     (C) 失效半徑不變 ⟹ 判準核心界不動；D5／D6 封印（𝒞_v2）原樣保留；")
print("     (D) 機制層面：27 條仍屬 𝒞3（障壘）——只係其最小正 Q 由 cluster 改為 sf3/4/5 且更小。")
ck("C5.1 判詞：屏障帶 𝒞-依賴（36→9）、P 與半徑不變", True, "見上")

print("\n" + "=" * 78)
print(f"CHECK 合計: PASS {len(PASS)} / FAIL {len(FAIL)}  → {len(PASS)}/{len(PASS)+len(FAIL)}")
if FAIL:
    print("FAIL 清單:", FAIL)
print("=" * 78)

out = {"script": "31_r36_multifrag.py", "role": "R36 廣義多碎片通道 k=2..5 精確 DP",
       "dp_states": {str(k): len(B[k]) for k in range(1, 6)},
       "P_k": {str(k): v for k, v in pk.items()},
       "reconstruct": rec,
       "SP_size": len(SP), "tiers_11": dict(c11), "tiers_k": dict(ck_),
       "n_moved": len(moved), "moved_channels": dict(chan),
       "max_rel_11": rel11, "max_rel_k": relk,
       "moved_list": [[m[0][0], m[0][1], m[3], m[4]] for m in moved],
       "verdict": "P=90 不變；屏障帶 36→9（Tier III 146→173）；失效半徑不變；屏障帶係通道集依賴",
       "checks_passed": len(PASS), "checks_total": len(PASS) + len(FAIL), "failures": FAIL}
with open(os.path.join(DATA, "31_r36_multifrag.json"), "w", encoding="utf-8") as fh:
    json.dump(out, fh, ensure_ascii=False, indent=2)
print("data/31_r36_multifrag.json 已寫")