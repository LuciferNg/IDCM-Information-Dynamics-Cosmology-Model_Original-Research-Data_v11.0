"""scripts/11 — R62-c：態數族掃描（導出型 C1–C4 ＋ 自由指數族只報 λ）

判據：docs/06_prereg_r2.md §2（凍結族）、§3 E4。
凍結：指數必須係已註冊結構數；自由整數指數族（2^a3^b5^c）只可報 λ，不得作結論（Z12）。
輸出：data/11_r62c_counts.json
"""
import importlib.util
import json
import os
import sys

import mpmath as mp
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("m62lib", os.path.join(HERE, "00_lib.py"))
L = importlib.util.module_from_spec(spec)
spec.loader.exec_module(L)

ck = L.Ck("scripts/11")
mp.mp.dps = 60

LOG10T = float(L.LOG10T)
TOL = 1e-3
HALFB = float(mp.log10(1 + TOL))          # |log10 X − log10 T| ≤ 此 ⟺ |X/T−1| ≤ 1e−3（單側）

S_A = [88, 44, 176, 90, 92, 178, 45, 46, 7744, 421, 60, 120, 36, 98, 264, 24, 12, 18, 16, 41, 19, 528, 2025, 8100]
assert len(S_A) == 24
K_SET = [12, 16, 18, 19, 24, 36, 41, 44, 45, 46, 60, 88]

cands = []      # (family, label, log10 value)


def add(fam, label, log10v):
    cands.append((fam, label, float(log10v)))


print("=" * 92)
print("§1 建族（C1–C4）")
print("=" * 92)
for d in (2, 3, 4, 5):
    for N in S_A:
        add("C1", f"{d}^{N}", N * np.log10(d))
for N in S_A:
    for k in K_SET:
        if k <= N:
            lg = float(mp.loggamma(N + 1) - mp.loggamma(k + 1) - mp.loggamma(N - k + 1)) / np.log(10)
            add("C2", f"C({N},{k})", lg)
for k in range(1, 9):
    add("C3", f"sum_dr^{k}", np.log10(1 + 2 * 3 ** k + 4 ** k + 5 ** k))
    add("C3", f"60^{k}", k * np.log10(60))
for N in S_A:
    if N % 2 == 0:
        lg = float(mp.loggamma(N + 1) - 2 * mp.loggamma(N // 2 + 1)) / np.log(10)
        add("C4", f"C({N},{N}//2)", lg)

n_by_fam = {}
for fam, lab, v in cands:
    n_by_fam[fam] = n_by_fam.get(fam, 0) + 1
print(f"  n_cand = {len(cands)}   各族：{n_by_fam}")

print()
print("=" * 92)
print("§2 命中判（|X/T − 1| ≤ 1e−3 ⟺ |Δlog10| ≤ log10(1.001) = 4.341e−4）")
print("=" * 92)
hits = []
rows = []
for fam, lab, v in cands:
    dev_log = v - LOG10T
    dev = abs(10 ** dev_log - 1) if dev_log < 300 else float("inf")
    rows.append((fam, lab, v, dev))
    if abs(dev_log) <= HALFB:
        hits.append((fam, lab, v, dev))
print(f"  HALFB = {HALFB:.6e} dex")
print(f"  命中數 = {len(hits)}")
rows.sort(key=lambda r: r[3])
print("  最近 8 個候選：")
for fam, lab, v, dev in rows[:8]:
    ratio = 10 ** (v - LOG10T) if abs(v - LOG10T) < 300 else float("inf")
    print(f"    {fam}  {lab:16s} log10={v:12.6f}  dev={dev*100:10.4f}%  X/T={ratio:.6f}")
ck("2.1 C1–C4 零命中（|X/T−1| ≤ 1e−3 者 0）", len(hits) == 0, f"hits={len(hits)}")

# 容量檢查：族之 max 是否够大（指數型確實有容量）
maxv = max(r[2] for r in rows)
print(f"  族之 max log10 = {maxv:.4f}（T = {LOG10T:.4f}）⟹ 容量 {'够' if maxv > LOG10T else '不够'}")
ck("2.2 指數族之容量足够（max > T，故判死不可歸於容量）", maxv > LOG10T,
   f"max={maxv:.2f} dex vs T={LOG10T:.2f}")

print()
print("=" * 92)
print("§3 λ 校準（導出族；Span 用實測值域）")
print("=" * 92)
vals = np.array([r[2] for r in rows])
span_dex = float(vals.max() - vals.min())
band_dex = float(np.log10(1.001 / 0.999))
N_cand = len(rows)
lam = N_cand * band_dex / span_dex
print(f"  N_cand={N_cand}  Band_dex={band_dex:.6e}  Span_dex={span_dex:.4f}  λ={lam:.6f}")
ck("3.1 λ ≤ 0.3 ⟹ 導出族之 0 命中具判別力", lam <= 0.3, f"λ={lam:.6f}")

# 局部密度（近 T ±1 dex 之候選數）—— 更保守之判別力
near = int(((vals >= LOG10T - 1) & (vals <= LOG10T + 1)).sum())
lam_near = near * band_dex / 2.0
print(f"  ±1 dex 內候選 = {near}；局部 λ_near = {lam_near:.6f}")
ck("3.2 局部判別力亦足（λ_near ≤ 0.3）", lam_near <= 0.3, f"λ_near={lam_near:.6f}")

print()
print("=" * 92)
print("§4a 自由指數族 2^a·3^b·5^c（a,b,c ≤ 88）—— 判別力不足，不作結論（Z12）")
print("=" * 92)
lnT = float(mp.log(L.T))
ln2, ln3, ln5 = np.log(2), np.log(3), np.log(5)
best = (np.inf, None)
allv = []
for a in range(0, 89):
    for b in range(0, 89):
        c0 = int(round((lnT - a * ln2 - b * ln3) / ln5))
        for cc in (c0 - 1, c0, c0 + 1):
            if 0 <= cc <= 88:
                v = a * ln2 + b * ln3 + cc * ln5
                allv.append(v)
                if abs(v - lnT) < best[0]:
                    best = (abs(v - lnT), (a, b, cc))
d_free, tri = best
A_arr = np.array(allv)
near_free = int(((A_arr >= lnT - np.log(10)) & (A_arr <= lnT + np.log(10))).sum())
lam_free = near_free * band_dex / 2.0
print(f"  N_cand={len(A_arr)}  最近者 2^{tri[0]}·3^{tri[1]}·5^{tri[2]}：|X/T−1| = {abs(np.exp(d_free)-1)*100:.6f}%")
print(f"  ±1 dex 內候選 {near_free} 個 ⟹ 局部 λ_free = {lam_free:.4f}（>1 ⟹ 預計 ~{lam_free:.0f} 個此類近命中 = 噪音）")
ck("4a.1 自由族局部 λ > 1 ⟹ 其近命中無證據力（判別力不足）", lam_free > 1, f"λ_free={lam_free:.4f}")
ck("4a.2 該近命中三元組全部 ∉ 𝒮_A ⟹ 要採用即需選 3 個自由整數 ⟹ dof ≥ 3 ⟹ K4 排除",
   all(t not in set(S_A) for t in tri), f"triple={tri}")

print()
print("=" * 92)
print("§4b 結構指數積族（指數 ∈ 𝒮_A，|𝒮_A|³ = 13824）—— 有判別力之版本")
print("=" * 92)
sv = []
for a in S_A:
    for b in S_A:
        for c in S_A:
            sv.append(a * ln2 + b * ln3 + c * ln5)
sv = np.array(sv)
near_s = int(((sv >= lnT - np.log(10)) & (sv <= lnT + np.log(10))).sum())
lam_s = near_s * band_dex / 2.0
best_s = float(np.min(np.abs(sv - lnT)))
print(f"  N_cand={sv.size}  最近 dev = {abs(np.exp(best_s)-1)*100:.6f}%")
print(f"  ±1 dex 內候選 {near_s} 個 ⟹ 局部 λ = {lam_s:.4f}")
ck("4b.1 結構指數積族：局部 λ ≤ 0.3（具判別力）", lam_s <= 0.3, f"λ={lam_s:.4f}")
ck("4b.2 結構指數積族：0 命中且最近 dev > 1e−3", abs(np.exp(best_s) - 1) > TOL,
   f"nearest dev={abs(np.exp(best_s)-1)*100:.4f}%")

print()
print("=" * 92)
print("§5 整數性陳述")
print("=" * 92)
log2T = float(L.LOG10T / np.log10(2))
log3T = float(L.LOG10T / np.log10(3))
print(f"  log2 T = {log2T:.8f}（∉ ℤ；frac {abs(log2T-round(log2T)):.6f}）")
print(f"  log3 T = {log3T:.8f}")
ck("5.1 log2 T ∉ ℤ（純 2^N 族結構上不可命中）", abs(log2T - round(log2T)) > 1e-3, f"log2T={log2T:.6f}")
ck("5.2 log3 T ∉ ℤ", abs(log3T - round(log3T)) > 1e-3, f"log3T={log3T:.6f}")

out = ck.summary()
out["n_cand"] = N_cand
out["n_by_fam"] = n_by_fam
out["hits"] = hits
out["nearest8"] = [dict(fam=f, label=l, log10=v, dev=d) for f, l, v, d in rows[:8]]
out["lambda"] = lam
out["lambda_near"] = lam_near
out["span_dex"] = span_dex
out["max_log10"] = maxv
out["free_lambda"] = lam_free
out["free_best_dev"] = float(abs(np.exp(best[0]) - 1))
out["log2T"] = log2T
with open(os.path.join(HERE, "..", "data", "11_r62c_counts.json"), "w") as fh:
    json.dump(out, fh, indent=1)
sys.exit(0 if out["fail"] == 0 else 1)
