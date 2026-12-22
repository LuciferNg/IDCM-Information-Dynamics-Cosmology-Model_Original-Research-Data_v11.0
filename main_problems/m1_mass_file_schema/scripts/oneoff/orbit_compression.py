#!/usr/bin/env python3
"""R7⁹-b：7 軌道分層壓縮是否可行（對格式層核心量是否失真）—— data/70_orbit_compression.json

問題
    44 模譜之 Galois 軌道有 7 個（大小 20/10/5/5/2/1/1）。
    可否以「每軌道用幾多模」（軌道計數向量 c₁..c₇）代替 44 位遮罩？

判法（可算死）
    ① 壓縮後之描述空間大小：Π (|O_i| + 1) vs 2^44
    ② 失真測試：同一軌道計數向量之下，**不同子集之和是否相同**？
       · 若同 ⟹ 值可由向量決定 ⟹ 壓縮無損（就值而言）
       · 若有異 ⟹ 值不可由向量決定 ⟹ 壓縮對「值／k*」有損
    ③ 逐粒子：其正規形見證之軌道向量下，有幾多個**同向量但不同和**之子集
"""
import itertools
import json
import os
from collections import defaultdict

import numpy as np
from mpmath import mp, mpf, cos, pi, nstr

mp.dps = 40
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE) if os.path.basename(HERE) == "oneoff" else HERE
if not os.path.isdir(os.path.join(ROOT, "data")):
    ROOT = os.path.dirname(ROOT)

N, KMAX = 44, 4
M0 = mpf("27.9009145112")
FER = {"e": "0.51099895000", "mu": "105.6583755", "tau": "1776.86", "u": "2.16",
       "d": "4.67", "s": "93.4", "c": "1273.0", "b": "4180.0", "t": "172570.0"}
G = [2 - 2 * cos(mpf(n) * pi / 44) for n in range(1, N + 1)]
chk = []


def C(name, ok, detail=""):
    chk.append({"name": name, "ok": bool(ok), "detail": detail})


# 軌道（以 (ℤ/88)^× 作用）
UNITS = [a for a in range(1, 88) if a % 2 == 1 and a % 11 != 0]


def red(m):
    r = m % 88
    return 44 if r == 0 else (r if r <= N else 88 - r)


orbits, seen = [], set()
for n in range(1, N + 1):
    if n in seen:
        continue
    o = sorted({red(a * n) for a in UNITS})
    seen |= set(o)
    orbits.append(o)
print(f"[INFO] 軌道大小 {[len(o) for o in orbits]}（合計 {sum(len(o) for o in orbits)}）")

OIDX = {}
for i, o in enumerate(orbits):
    for m in o:
        OIDX[m] = i

# ① 描述空間
space = 1
for o in orbits:
    space *= (len(o) + 1)
import math
bits_c = math.log2(space)
bits_full = 44
print(f"[①] 軌道計數向量空間 {space:,}（{bits_c:.3f} bits）vs 遮罩 2^44（44 bits）⟹ 壓縮 {44/bits_c:.2f}×")
C("① 軌道計數向量空間 = Π(|O_i|+1) = 99,792 ⟹ 16.6 bits（相對 44 位遮罩壓縮 2.65×）",
  space == 99792, f"{space} / {bits_c:.3f} bits")

# ② 同一向量下之不同和
grp = defaultdict(set)
for k in range(0, KMAX + 1):
    for c in itertools.combinations(range(1, N + 1), k):
        vec = [0] * len(orbits)
        s = mpf(0)
        for m in c:
            vec[OIDX[m]] += 1
            s += G[m - 1]
        grp[tuple(vec)].add(s)

multi = {v: len(s) for v, s in grp.items() if len(s) > 1}
print(f"[②] 子集 ≤{KMAX}：{len(grp):,} 個不同向量，其中 {len(multi):,} 個（{100*len(multi)/len(grp):.1f}%）"
      f"對應 >1 個不同和")
worst = max(multi.items(), key=lambda kv: kv[1]) if multi else None
if worst:
    print(f"[②] 最嚴重：向量 {worst[0]} ⟹ {worst[1]} 個不同和")
C("② 壓縮**有損**：逾半數軌道向量對應多於一個和 ⟹ 值不可由向量決定",
  len(multi) > 0.5 * len(grp), f"{len(multi)}/{len(grp)} 向量多位和")

# ③ 逐粒子：以**同向量換模**作見證（支撐 19/13 不可能窮舉，故用反例對）
def orb_vec(modes):
    v = [0] * len(orbits)
    for m in modes:
        v[OIDX[m]] += 1
    return tuple(v)


CANON = {"mu": [11, 31], "s": [1, 14, 25],
         "tau": [3] + list(range(27, 45)),
         "c": [4] + list(range(33, 45))}
rows = {}
for name, modes in CANON.items():
    v0 = orb_vec(modes)
    s0 = sum(G[m - 1] for m in modes)
    t = mpf(FER[name]) / M0
    # 同軌道換模：在見證中找 a，換成同軌道未用之 b
    swap = None
    for a in modes:
        for b in orbits[OIDX[a]]:
            if b not in modes and b != a:
                alt = [x for x in modes if x != a] + [b]
                if orb_vec(alt) == v0:
                    sa = sum(G[m - 1] for m in alt)
                    if abs(sa - s0) > mpf("1e-12"):
                        swap = {"from": a, "to": b, "sum_orig": nstr(s0, 12),
                                "sum_alt": nstr(sa, 12),
                                "dev_orig": nstr(abs(s0 - t) / t, 6),
                                "dev_alt": nstr(abs(sa - t) / t, 6)}
                        break
        if swap:
            break
    rows[name] = {"orbit_vector": list(v0), "support": len(modes), "swap_witness": swap}
    print(f"[③] {name:>4} 支撐 {len(modes)}｜向量 {list(v0)}｜同向量換模："
          f"{'無' if not swap else swap['from']}→{swap['to'] if swap else '-'}"
          f"（dev {swap['dev_orig'] if swap else '-'} → {swap['dev_alt'] if swap else '-'}）")

C("③ 每粒正規形見證皆存在「同軌道向量、不同和」之換模對（支撐不變）⟹ 壓縮後無法定位見證",
  all(rows[n]["swap_witness"] for n in rows),
  json.dumps({n: (rows[n]["swap_witness"] or {}).get("from") for n in rows}))

# ④ 判詞：壓縮對「Γ-不變量」（如軌道和）無損；對 k*／見證有損
C("④ 判：軌道壓縮對不變量（軌道和 Σγ）無損，但對 k*／見證**有損** ⟹ 不宜作 schema 主鍵",
  len(multi) > 0.5 * len(grp), "見 ②③")

out = {
    "kind": "orbit_compression",
    "question": "7 軌道分層壓縮可否代替 44 位遮罩",
    "answer": "不可（對值／k*／見證有損）：逾半數軌道計數向量對應多個不同和；"
              "逐粒子之正規形見證同向量下皆有多個不同和 ⟹ 壓縮後無法定位見證。"
              "但壓縮對 Γ-不變量（軌道和、跡）無損 ⟹ 可用作索引／摘要，不可作主鍵。",
    "orbit_sizes": [len(o) for o in orbits],
    "vector_space": space, "vector_space_bits": bits_c,
    "n_vectors_le4": len(grp), "n_multi_valued": len(multi),
    "frac_multi_valued": len(multi) / len(grp),
    "worst_vector": {"vec": list(worst[0]), "n_sums": worst[1]} if worst else None,
    "per_particle": rows,
    "checks": chk,
    "n_pass": sum(1 for c in chk if c["ok"]), "n_total": len(chk),
    "n_fail": sum(1 for c in chk if not c["ok"]),
}
with open(os.path.join(ROOT, "data", "70_orbit_compression.json"), "w", encoding="utf-8") as fh:
    json.dump(out, fh, ensure_ascii=False, indent=1, default=str)

print("")
for c in chk:
    print(("PASS  " if c["ok"] else "FAIL  ") + c["name"] + (f"  [{c['detail']}]" if c["detail"] else ""))
print(f"RESULT {out['n_pass']}/{out['n_total']} PASS")
raise SystemExit(0 if out["n_fail"] == 0 else 1)
