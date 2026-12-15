"""scripts/11b — 探針：自由族最近者之 (a,b,c) 身份 ＋ 局部 λ（決定係噪音抑或真候選）"""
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

mp.mp.dps = 50
lnT = float(mp.log(L.T))
ln2, ln3, ln5 = np.log(2), np.log(3), np.log(5)
S_A = {88, 44, 176, 90, 92, 178, 45, 46, 7744, 421, 60, 120, 36, 98, 264, 24, 12, 18, 16, 41, 19, 528, 2025, 8100}

best = (np.inf, None)
allv = []
for a in range(0, 89):
    for b in range(0, 89):
        base = lnT - a * ln2 - b * ln3
        c = base / ln5
        c0 = int(round(c))
        for cc in (c0 - 1, c0, c0 + 1):
            if 0 <= cc <= 88:
                v = a * ln2 + b * ln3 + cc * ln5
                d = abs(v - lnT)
                if d < best[0]:
                    best = (d, (a, b, cc))
                allv.append((v, (a, b, cc)))

d, tri = best
print(f"自由族最近者：2^{tri[0]}·3^{tri[1]}·5^{tri[2]}")
print(f"  |X/T−1| = {abs(np.exp(d)-1)*100:.6f}%   (Δlog10 = {d/np.log(10):.6e} dex)")
print(f"  三元組 ∈ 𝒮_A？ {[t in S_A for t in tri]}")
print(f"  指數之小結構身份：{tri}")
print(f"  log10 X = {(tri[0]*ln2+tri[1]*ln3+tri[2]*ln5)/np.log(10):.9f}；log10 T = {float(L.LOG10T):.9f}")

# 局部 λ（±1 dex 內候選數 / 2 dex 寬）
arr = np.array([v for v, _ in allv])
near = int(((arr >= lnT - np.log(10)) & (arr <= lnT + np.log(10))).sum())
band = float(np.log10(1.001 / 0.999))
lam_near = near * band / 2.0
print(f"  ±1 dex 內候選數 = {near}；局部 λ = {lam_near:.4f}")

# 結構指數積族（指數 ∈ 𝒮_A）之局部 λ
struct_vals = []
SA = sorted(S_A)
for a in SA:
    for b in SA:
        for c in SA:
            struct_vals.append(a * ln2 + b * ln3 + c * ln5)
sa = np.array(struct_vals)
near_s = int(((sa >= lnT - np.log(10)) & (sa <= lnT + np.log(10))).sum())
lam_s = near_s * band / 2.0
print(f"結構指數積族（|𝒮_A|³ = {len(sa)}）：±1 dex 內 {near_s} 個；局部 λ = {lam_s:.4f}")
best_s = np.min(np.abs(sa - lnT))
print(f"  最近 dev = {abs(np.exp(best_s)-1)*100:.6f}%")

out = dict(triple=list(tri), dev=float(abs(np.exp(d) - 1)), in_S_A=[bool(t in S_A) for t in tri],
           local_lambda=lam_near, struct_family_local_lambda=lam_s,
           struct_family_best_dev=float(abs(np.exp(best_s) - 1)), struct_family_n=len(sa))
with open(os.path.join(HERE, "..", "data", "11b_probe.json"), "w") as fh:
    json.dump(out, fh, indent=1)
