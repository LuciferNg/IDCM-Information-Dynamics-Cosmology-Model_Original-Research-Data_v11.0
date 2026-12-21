#!/usr/bin/env python3
"""R3-c：兩種凍結全序（先 k／先 deg）是否真會給不同見證？—— data/64_canonical_order_dissolve.json

問題
    docs/03 §0 凍結全序 = (n_q, p, k, lex)↑（先最小支撐 k，再 lex）
    候選替代       = (n_q, p, deg, lex)↑（先最小簡併度 deg，再 lex）
    兩者是否揀到唔同見證？

判法（可算死）
    對每粒 F0 粒子掃**全部** k = 1…44，計 deg(k) := 窗內**恰 k 模**之解數
    deg-first 之選擇 = argmin{ deg(k) : deg(k) ≥ 1 }（同值取最小 k）
    ① 若 argmin = k* ⟹ 兩序同一見證 ⟹ R3-c 為空問題
    ② 若 argmin ≠ k* ⟹ 真分歧，逐點列出
附帶：記錄 deg(k) 之形狀（μ／s 型：先升後降；c／τ 型：單調升）—— 供 docs/55 §八 引用
"""
import json
import os

import numpy as np
from mpmath import mp, mpf, cos, pi

mp.dps = 40
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE) if os.path.basename(HERE) == "oneoff" else HERE
if not os.path.isdir(os.path.join(ROOT, "data")):
    ROOT = os.path.dirname(ROOT)

N = 44
EPS = mpf("1e-3")
M0 = mpf("27.9009145112")
FER = {"mu": "105.6583755", "s": "93.4", "c": "1273.0", "tau": "1776.86"}
KSTAR = {"mu": 2, "s": 3, "c": 13, "tau": 19}
G = [2 - 2 * cos(mpf(n) * pi / 44) for n in range(1, N + 1)]
Gf = np.array([float(g) for g in G])
chk = []


def C(name, ok, detail=""):
    chk.append({"name": name, "ok": bool(ok), "detail": detail})


def build(ids):
    sums = np.zeros(1)
    sizes = np.zeros(1, dtype=np.int8)
    for mid in ids:
        sums = np.concatenate([sums, sums + Gf[mid]])
        sizes = np.concatenate([sizes, sizes + 1])
    return [np.sort(sums[sizes == k]) for k in range(0, len(ids) + 1)]


TA = build(list(range(22)))
TB = build(list(range(22, 44)))


def deg_exact(lo, hi, k):
    """窗內支撐**恰 k** 之解數（MITM，一次掃）"""
    tot = 0
    for ka in range(0, min(k, len(TA) - 1) + 1):
        kb = k - ka
        if kb < 0 or kb > len(TB) - 1:
            continue
        sa, sb = TA[ka], TB[kb]
        if sa.size == 0 or sb.size == 0:
            continue
        lo_i = np.searchsorted(sb, lo - sa, side="left")
        hi_i = np.searchsorted(sb, hi - sa, side="right")
        tot += int(np.maximum(hi_i - lo_i, 0).sum())
    return tot

rows = {}
print("=" * 72)
for name, mass in FER.items():
    t = mpf(mass) / M0
    lo, hi = float(t * (1 - EPS)), float(t * (1 + EPS))
    degs = {k: deg_exact(lo, hi, k) for k in range(1, N + 1)}
    nz = {k: v for k, v in degs.items() if v >= 1}
    argmin = min(nz, key=lambda k: (nz[k], k))
    seq = [degs[k] for k in sorted(degs)]
    # 形狀：在 k*..k*+6 段是否嚴格遞增
    ks = [k for k in sorted(degs) if KSTAR[name] <= k <= min(KSTAR[name] + 6, N)]
    mono = all(degs[ks[i]] < degs[ks[i + 1]] for i in range(len(ks) - 1))
    rows[name] = {
        "k_star": KSTAR[name], "argmin_deg_k": argmin, "min_deg": nz[argmin],
        "deg_by_k_nonzero": {str(k): v for k, v in nz.items()},
        "k_range_with_solutions": [min(nz), max(nz)],
        "monotone_in_kstar_window": mono,
        "deg_at_kstar": degs[KSTAR[name]],
    }
    print(f"{name:>4} k*={KSTAR[name]}｜有解之 k ∈ [{min(nz)},{max(nz)}]｜deg(k*)={degs[KSTAR[name]]}"
          f"｜argmin deg 於 k={argmin}（deg={nz[argmin]}）｜k*段嚴格遞增={mono}")

C("★ ① 兩序**真分歧**：s／c／τ 之 argmin_k deg(k) ≠ k*（μ 例外）",
  sum(1 for r in rows.values() if r["argmin_deg_k"] != r["k_star"]) == 3,
  json.dumps({n: {"k*": r["k_star"], "argmin": r["argmin_deg_k"], "deg_at_argmin": r["min_deg"],
                  "deg_at_kstar": r["deg_at_kstar"]} for n, r in rows.items()}, ensure_ascii=False))
C("② μ 例外：argmin deg = k*（deg = 1）", rows["mu"]["argmin_deg_k"] == rows["mu"]["k_star"],
  f"k*={rows['mu']['k_star']}｜argmin={rows['mu']['argmin_deg_k']}")
C("③ 假設「deg(k) 於 k* 段全段嚴格遞增」被否證（μ／s 先升後降；c／τ 遞增）",
  not all(r["monotone_in_kstar_window"] for r in rows.values()),
  json.dumps({n: r["monotone_in_kstar_window"] for n, r in rows.items()}))

# ★ ④ 穩定性判：兩候選見證之支撐在 M₀／m 擾動下能否存活
M0V = [("M₀×(1−0.0028)", mpf("0.9972")), ("M₀", mpf(1)), ("M₀×(1+0.0028)", mpf("1.0028"))]
MASSV = {"c": [("1273.0", "canon"), ("1270.0", "PDG舊")],
         "tau": [("1776.86", "canon"), ("1776.93", "PDG變體")]}
stab = {}
for name, mass in FER.items():
    kf, kd = rows[name]["k_star"], rows[name]["argmin_deg_k"]
    rec = []
    for mv, mtag in MASSV.get(name, [(mass, "canon")]):
        for m0tag, scale in M0V:
            t = mpf(mv) / (M0 * scale)
            lo, hi = float(t * (1 - EPS)), float(t * (1 + EPS))
            rec.append({"mass": mv, "mass_tag": mtag, "m0": m0tag,
                        "deg_at_k_first": deg_exact(lo, hi, kf),
                        "deg_at_k_deg": deg_exact(lo, hi, kd)})
    stab[name] = {"k_first": kf, "k_deg": kd, "points": rec}
    alive_f = sum(1 for r in rec if r["deg_at_k_first"] >= 1)
    alive_d = sum(1 for r in rec if r["deg_at_k_deg"] >= 1)
    print(f"[STAB] {name:>4} k_first={kf} 存活 {alive_f}/{len(rec)}｜k_deg={kd} 存活 {alive_d}/{len(rec)}")

C("★ ④ 穩定性：deg-first 之支撐在各擾動點之存活率 ≤ k-first（否則 deg-first 較優）",
  all(sum(1 for r in st["points"] if r["deg_at_k_deg"] >= 1) <=
      sum(1 for r in st["points"] if r["deg_at_k_first"] >= 1) for st in stab.values()),
  json.dumps({n: {"k_first": st["k_first"], "k_deg": st["k_deg"],
                  "alive_first": sum(1 for r in st["points"] if r["deg_at_k_first"] >= 1),
                  "alive_deg": sum(1 for r in st["points"] if r["deg_at_k_deg"] >= 1),
                  "n_points": len(st["points"])} for n, st in stab.items()}, ensure_ascii=False))

C("★ ⑤ deg-first 退化為「取最大可行 k」：s／c／τ 之 argmin deg 之 k = 最大可行 k（μ 例外）",
  all(rows[n]["argmin_deg_k"] == rows[n]["k_range_with_solutions"][1] for n in ("s", "c", "tau")),
  json.dumps({n: [rows[n]["argmin_deg_k"], rows[n]["k_range_with_solutions"][1]] for n in ("s", "c", "tau")}))
C("⑥ 支撐代價：deg-first 之 k 為 k-first 之 ≥ 1.9 倍（實測 3.667／2.462／1.947）",
  all(rows[n]["argmin_deg_k"] >= 1.9 * rows[n]["k_star"] for n in ("s", "c", "tau")),
  json.dumps({n: f"{rows[n]['k_star']}→{rows[n]['argmin_deg_k']}" for n in ("s", "c", "tau")}))

out = {
    "kind": "canonical_order_dissolve",
    "question": "R3-c：(n_q,p,k,lex) 與 (n_q,p,deg,lex) 是否給不同見證？",
    "verdict": "兩序**真分歧**：s／c／τ 之 argmin_k deg(k) ≠ k*（deg-first 揀尾段高支撐：s k=11、c k=32、τ k=37）；"
               "穩定性判見 stability —— 若 deg-first 之支撐在 M₀／m 擾動下存活率不優於 k-first，則維持凍結全序",
    "rows": rows,
    "stability": stab,
    "checks": chk,
    "n_pass": sum(1 for c in chk if c["ok"]),
    "n_total": len(chk),
    "n_fail": sum(1 for c in chk if not c["ok"]),
}
with open(os.path.join(ROOT, "data", "64_canonical_order_dissolve.json"), "w", encoding="utf-8") as fh:
    json.dump(out, fh, ensure_ascii=False, indent=1)

print("")
for c in chk:
    print(("PASS  " if c["ok"] else "FAIL  ") + c["name"] + (f"  [{c['detail']}]" if c["detail"] else ""))
print(f"RESULT {out['n_pass']}/{out['n_total']} PASS")
raise SystemExit(0 if out["n_fail"] == 0 else 1)
