#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""59 — 合併分析：110 點之 (a,b) 與乘積律再判（純分析，不重建族）"""
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(HERE, "data")


def load(fn):
    p = os.path.join(OUT, fn)
    rows = {}
    if os.path.exists(p):
        for line in open(p, encoding="utf-8"):
            if line.strip():
                r = json.loads(line)
                rows[(int(r["m"]), int(r["n"]))] = (float(r["G"]), int(r["m"]), int(r["n"]))
    return rows


pts = {}
for fn, tag in (("57_points_partial.jsonl", "57"), ("58_points.jsonl", "58"), ("56_fixed_window.json", "56")):
    p = os.path.join(OUT, fn)
    if not os.path.exists(p):
        continue
    if fn.endswith(".jsonl"):
        for line in open(p, encoding="utf-8"):
            if line.strip():
                r = json.loads(line)
                pts[(int(r["m"]), int(r["n"]))] = float(r["G"])
    else:
        d = json.load(open(p, encoding="utf-8"))
        for r in d["points"]:
            if r.get("G") and float(r["G"]) > 0:
                pts[(int(r["m"]), int(r["n"]))] = float(r["G"])

print("=" * 78)
print(f"M32/59 — 合併分析（{len(pts)} 點）")
print("=" * 78)
ms = sorted({m for m, _ in pts})
print("  m 集合：" + str(ms))
for m in ms:
    ns = sorted(n for mm, n in pts if mm == m)
    print(f"    m={m:<4} 點 {len(ns):<3} n ∈ [{ns[0]}, {ns[-1]}]")


def lstsq(A, y):
    Am = np.asarray(A, float)
    yv = np.asarray(y, float)
    coef, *_ = np.linalg.lstsq(Am, yv, rcond=None)
    rss = float(((yv - Am @ coef) ** 2).sum())
    dof = len(yv) - Am.shape[1]
    s2 = rss / max(1, dof)
    cov = s2 * np.linalg.inv(Am.T @ Am)
    return coef, rss, dof, np.sqrt(np.diag(cov))


items = [(m, n, G) for (m, n), G in pts.items()]
A2 = [[math.log(m), math.log(n), 1.0] for m, n, G in items]
y = [math.log(G) for m, n, G in items]
c2, rss2, dof2, se2 = lstsq(A2, y)
Ap = [[math.log(m * n), 1.0] for m, n, G in items]
cp, rssp, dofp, sep = lstsq(Ap, y)
A1 = [[math.log(m * n * n), 1.0] for m, n, G in items]   # a=2 固定之變體
c1v, rss1, dof1, se1 = lstsq(A1, y)
print("-" * 78)
print(f"  A 雙指數：a {c2[0]:+.3f} ± {se2[0]:.3f}｜b {c2[1]:+.3f} ± {se2[1]:.3f}｜sd {math.sqrt(rss2/dof2):.4f}")
print(f"  B 乘積律：t {-cp[0]:+.3f} ± {sep[0]:.3f}｜sd {math.sqrt(rssp/dofp):.4f}")
print(f"  C m·n²  ：s {-c1v[0]:+.3f} ± {se1[0]:.3f}｜sd {math.sqrt(rss1/dof1):.4f}")
print(f"  sd 比（B/A）= {math.sqrt(rssp/dofp)/math.sqrt(rss2/dof2):.3f}｜（C/A）= {math.sqrt(rss1/dof1)/math.sqrt(rss2/dof2):.3f}")

# 固定 a = 2 之條件下測 b（與 docs/57 之 α=2.016 一致性檢查）
A = [[math.log(n), 1.0] for m, n, G in items]
yfix = [math.log(G) + 2.0 * math.log(m) for m, n, G in items]
cb, rssb, dofb, seb = lstsq(A, yfix)
print(f"  a≡2 固定：b {cb[0]:+.3f} ± {seb[0]:.3f}｜sd {math.sqrt(rssb/dofb):.4f}")
A = [[math.log(m), 1.0] for m, n, G in items]
yfix = [math.log(G) + 2.8794 * math.log(n) for m, n, G in items]
ca, rssa, dofa, sea = lstsq(A, yfix)
print(f"  b≡2.879 固定：a {ca[0]:+.3f} ± {sea[0]:.3f}｜sd {math.sqrt(rssa/dofa):.4f}")

fail = 0


def gate(name, cond, detail="", kind="machine"):
    global fail
    if not cond and kind == "machine":
        fail += 1
    print(("  [PASS] " if kind == "machine" else ("  [預言中] " if cond else "  [預言否] ")) + name
          + (f"  {detail}" if detail else ""))


gate("M1 樣本充分（dof = 點數 − 3 ≥ 80）", len(items) - 3 >= 80, f"{len(items)} 點｜dof {len(items)-3}")
gate("M2 全部 G > 0", all(G > 0 for _, _, G in items), "全部")
gate("Q1 a 顯著為正且 |a − 2| ≤ 0.5", c2[0] > 0 and abs(c2[0] - 2) <= 0.5, f"a {c2[0]:+.3f}", kind="prediction")
gate("Q2 b 之 95% 區間含 2.88", abs(c2[1] - 2.8794) <= 2 * se2[1], f"b {c2[1]:+.3f} ± {2*se2[1]:.3f}", kind="prediction")
gate("Q3 乘積律 sd 比 ≥ 1.05（即較差）", math.sqrt(rssp/dofp) / math.sqrt(rss2/dof2) >= 1.05,
     f"比 {math.sqrt(rssp/dofp)/math.sqrt(rss2/dof2):.3f}", kind="prediction")

res = {"n_points": len(items), "m_set": ms,
       "two_exp": {"a": float(c2[0]), "b": float(c2[1]), "se": [float(se2[0]), float(se2[1])],
                   "sd": math.sqrt(rss2 / dof2), "dof": dof2},
       "product": {"t": float(-cp[0]), "se": float(sep[0]), "sd": math.sqrt(rssp / dofp)},
       "mn2": {"s": float(-c1v[0]), "se": float(se1[0]), "sd": math.sqrt(rss1 / dof1)},
       "a_fixed2": {"b": float(cb[0]), "se": float(seb[0]), "sd": math.sqrt(rssb / dofb)},
       "b_fixed": {"a": float(ca[0]), "se": float(sea[0]), "sd": math.sqrt(rssa / dofa)},
       "fail": fail}
with open(os.path.join(OUT, "59_pooled_fit.json"), "w", encoding="utf-8") as fh:
    json.dump(res, fh, ensure_ascii=False, indent=1, default=str)
print(f"  FAIL = {fail}")
sys.exit(1 if fail else 0)