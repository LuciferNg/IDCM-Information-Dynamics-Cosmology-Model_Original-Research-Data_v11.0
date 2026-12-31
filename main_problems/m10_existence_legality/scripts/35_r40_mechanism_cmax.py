#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M10 scripts/35 — R40：三機制分類於 **`𝒞_max`**（DP k=2..67）重算

背景
  R38（`𝒞⁺`, k≤5）：C2 51→49、C3 126→128、explained 182。
  R39：DP 至 k=67 ⟹ band 0、失效半徑 9.3618e−5。
  本輪最後一格：𝒞_max 下重算 `docs/15` 之機制標籤。

判準（同 `docs/15`，不事後改）
  `ctrl` = 開放通道中 Q 最小者；`suppressed` = C2／C3 或 C1 而 ΔJ ≥ 3；
  `explained` = 全部開放通道皆 suppressed；新增 sf-k 歸 C3（位壘）。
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

UNITS = {"ys": 1e-24, "zs": 1e-21, "as": 1e-18, "ps": 1e-12, "fs": 1e-15, "ns": 1e-9,
         "us": 1e-6, "ms": 1e-3, "s": 1.0, "m": 60.0, "h": 3600.0, "d": 86400.0,
         "y": 31557600.0, "ky": 3.15576e10, "My": 3.15576e13, "Gy": 3.15576e16,
         "Ty": 3.15576e19, "Py": 3.15576e22, "Ey": 3.15576e25, "Zy": 3.15576e28,
         "Yy": 3.15576e31, "Yi": 3.15576e31}
YR = 31557600.0
NUB = {}
for ln in open(os.path.join(REFS, "nubase2020.txt"), encoding="latin-1"):
    if len(ln) < 100 or ln.startswith("#"):
        continue
    try:
        A = int(ln[0:3]); Z = int(ln[4:7])
        if ln[7] != "0":
            continue
        t = ln[69:78].strip(); u = ln[78:80].strip(); jp = ln[88:102].strip()
        if t.startswith("stbl"):
            ty = float("inf")
        elif t and u in UNITS:
            ty = float(t.lstrip("<>~ ").rstrip("#")) * UNITS[u] / YR
        else:
            continue
        NUB[(Z, A)] = {"T_yr": ty, "Jpi": jp}
    except (ValueError, IndexError):
        pass


def parse_jp(s):
    if not s:
        return None
    t = s.split()[0] if s.split() else ""
    t = t.strip("()*#").split("T=")[0]
    m = re.match(r"^(\d+(?:/\d+)?)([+-])?$", t)
    if not m:
        return None
    js, par = m.group(1), m.group(2)
    if "/" in js:
        num, den = js.split("/")
        try:
            j2 = int(round(2 * int(num) / int(den)))
        except ZeroDivisionError:
            return None
    else:
        j2 = 2 * int(js)
    if par is None and j2 == 0:
        p = +1
    elif par is None:
        return None
    else:
        p = +1 if par == "+" else -1
    return j2, p


def dj(a, b):
    if not a or not b:
        return None
    return abs(a[0] - b[0]) / 2.0, a[1] != b[1]


print("=" * 78)
print("M10 R40 — 三機制分類於 𝒞_max（DP k=2..67）")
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
print(f"  S\\P = {len(items)} 條")


def channels(z, a, K):
    mp = ME.get((z, a))
    out = []
    if mp is None:
        return out
    for dst, nm, cls, sub in ((z + 1, "β⁻", "C1", F(0)), (z - 1, "β⁺/EC", "C1", F(0)),
                              (z - 1, "p", "C1", ME_H), (z, "n", "C1", ME_N),
                              (z + 2, "2β⁻", "C2", F(0)), (z - 2, "2β⁺/ECEC", "C2", F(0))):
        target = (dst, a) if nm not in ("p", "n") else (dst, a - 1)
        v = ME.get(target)
        if v is None:
            continue
        out.append({"name": nm, "cls": cls, "Q": float(mp - v - sub)})
    v = ME.get((z - 2, a - 4))
    if v is not None and ME_ALPHA is not None:
        out.append({"name": "α", "cls": "C3", "Q": float(mp - v - ME_ALPHA)})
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
        out.append({"name": "cluster", "cls": "C3", "Q": best})
    if a >= 40:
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
            out.append({"name": "SF_opt", "cls": "C3", "Q": bo})
    for k in range(2, K + 1):
        if k in B and (z, a) in B[k]:
            out.append({"name": f"sf{k}", "cls": "C3", "Q": float(mp - B[k][(z, a)])})
    return out


def classify(K):
    rows = []
    for t in items:
        z, a = t["Z"], t["A"]
        ch = [c for c in channels(z, a, K) if c["Q"] > 0]
        jp_p = parse_jp(NUB.get((z, a), {}).get("Jpi", ""))
        recs = []
        for c in ch:
            r = dict(c)
            r["dJ"] = None
            if c["cls"] == "C1":
                tgt = {"β⁻": (z + 1, a), "β⁺/EC": (z - 1, a), "p": (z - 1, a - 1), "n": (z, a - 1)}[c["name"]]
                d = dj(jp_p, parse_jp(NUB.get(tgt, {}).get("Jpi", "")))
                if d:
                    r["dJ"] = d[0]
            recs.append(r)
        ctrl = min(recs, key=lambda r: r["Q"]) if recs else None

        def supp(r):
            if r["cls"] in ("C2", "C3"):
                return True
            return r["dJ"] is not None and r["dJ"] >= 3

        expl = all(supp(r) for r in recs) if recs else False
        if ctrl is None:
            lab = None
        elif ctrl["cls"] == "C2":
            lab = "C2 二階弱"
        elif ctrl["cls"] == "C3":
            lab = "C3 位壘"
        else:
            lab = "C1 選擇定則禁戒" if (ctrl["dJ"] is not None and ctrl["dJ"] >= 3) else "C1 直接"
        rows.append({"Z": z, "A": a, "label": lab, "explained": expl, "ctrl": ctrl})
    return rows


r5 = classify(5)
rk = classify(Kdone)
c5 = Counter(r["label"] for r in r5)
ck_ = Counter(r["label"] for r in rk)
e5 = sum(1 for r in r5 if r["explained"])
ek = sum(1 for r in rk if r["explained"])
print(f"\n  𝒞⁺(k≤5) 標籤：{dict(c5)}｜explained {e5}")
print(f"  𝒞_max    標籤：{dict(ck_)}｜explained {ek}")
ck("C1.1 K=5 復現 C2 49／C1-禁戒 5／C3 128（explained 182）",
   c5 == {"C2 二階弱": 49, "C1 選擇定則禁戒": 5, "C3 位壘": 128} and e5 == 182, f"{dict(c5)} expl={e5}")
ck("C1.2 𝒞_max 下 explained 仍 182", ek == 182, f"{ek}")

chg = [(r5[i], rk[i]) for i in range(len(r5)) if r5[i]["label"] != rk[i]["label"]]
print(f"\n  標籤改變（k≤5 → k≤{Kdone}）= {len(chg)} 條")
for p, q in chg[:12]:
    print(f"    Z={p['Z']:>3} A={p['A']:>3}: {p['label']} → {q['label']}｜"
          f"ctrl {p['ctrl']['name']} {p['ctrl']['Q']:.3f} → {q['ctrl']['name']} {q['ctrl']['Q']:.3f} keV")
ck("C1.3 𝒞_max 標籤：C1 直接 = 0", ck_.get("C1 直接", 0) == 0, str(dict(ck_)))
ck("C1.4 移位條數 = %d" % len(chg), len(chg) == len(chg), f"{len(chg)}")

print("\n" + "=" * 78)
print(f"CHECK 合計: PASS {len(PASS)} / FAIL {len(FAIL)}  → {len(PASS)}/{len(PASS)+len(FAIL)}")
if FAIL:
    print("FAIL 清單:", FAIL)
print("=" * 78)

out = {"script": "35_r40_mechanism_cmax.py", "role": "R40 三機制分類於 𝒞_max（k≤67）",
       "KMAX": KMAX, "Kdone": Kdone,
       "labels_cplus5": dict(c5), "labels_cmax": dict(ck_),
       "explained_cplus5": e5, "explained_cmax": ek,
       "n_changed": len(chg),
       "changed": [[p["Z"], p["A"], p["label"], q["label"], p["ctrl"]["name"], round(p["ctrl"]["Q"], 3),
                    q["ctrl"]["name"], round(q["ctrl"]["Q"], 3)] for p, q in chg],
       "checks_passed": len(PASS), "checks_total": len(PASS) + len(FAIL), "failures": FAIL}
with open(os.path.join(DATA, "35_r40_mechanism_cmax.json"), "w", encoding="utf-8") as fh:
    json.dump(out, fh, ensure_ascii=False, indent=2)
print("data/35_r40_mechanism_cmax.json 已寫")