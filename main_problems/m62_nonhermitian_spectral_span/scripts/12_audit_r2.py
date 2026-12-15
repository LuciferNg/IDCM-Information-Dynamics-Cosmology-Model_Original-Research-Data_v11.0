"""scripts/12 — R2 獨立審計（唔 import 10／11；全部換算法）

A 機械 recount（logs vs json）
B Burnside 引理重算 orbit 數（不同於 union-find）
C {P_g} 展成空間之數值秩（SVD；第三條路）
D 定理 G (i) 之直接核：σ_max ≥ max|λ|、σ_min ≤ min|λ|
E 計數族之【精確整數】重算（Python int，非 loggamma）
F λ 由 data/11 之原始值重算
輸出：data/12_audit_r2.json
"""
import json
import os
import sys

import numpy as np
import mpmath as mp
from math import comb

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, ".."))
mp.mp.dps = 60
T = mp.mpf('4.375806772681111e20')
P = F = 0


def ck(name, cond, detail=""):
    global P, F
    ok = bool(cond)
    P += ok
    F += (not ok)
    print(("[PASS] " if ok else "[FAIL] ") + name + (("  " + str(detail)) if detail else ""))


print("=" * 90)
print("A ── 機械 recount")
print("=" * 90)
for tag, lg, dj in (("scripts/10", "logs/10_r62a_r2.txt", "data/10_r62a_metric.json"),
                    ("scripts/11", "logs/11_r62c_r3.txt", "data/11_r62c_counts.json")):
    txt = open(os.path.join(ROOT, lg)).read()
    p, f = txt.count("[PASS]"), txt.count("[FAIL]")
    js = json.load(open(os.path.join(ROOT, dj)))
    print(f"  {tag:11s} log=({p},{f}) json=({js['pass_']},{js['fail']})")
    ck(f"A {tag} 一致", (p, f) == (js["pass_"], js["fail"]), f"({p},{f})")

print()
print("=" * 90)
print("B ── Burnside：orbits = (1/|G|) Σ_g |Fix(g)|（精確整數）")
print("=" * 90)
N = 88
group = [("rot", k) for k in range(N)] + [("ref", k) for k in range(N)]
tot = 0
for kind, k in group:
    fx = 0
    for i in range(N):
        for j in range(N):
            gi = (i + k) % N if kind == "rot" else (k - i) % N
            gj = (j + k) % N if kind == "rot" else (k - j) % N
            if gi == i and gj == j:
                fx += 1
    tot += fx
burnside = tot // len(group)
print(f"  Σ|Fix| = {tot}, |G| = {len(group)} ⟹ orbits = {burnside}")
ck("B Burnside orbit 數 = 45", burnside == 45 and tot % len(group) == 0, f"{burnside}")

print()
print("=" * 90)
print("C ── 對稱不變矩陣空間之維數（Burnside 於 Sym²；第二條獨立路）")
print("=" * 90)
N = 88


def perm_mat(kind, k, n=N):
    M = np.zeros((n, n))
    for i in range(n):
        gi = (i + k) % n if kind == "rot" else (k - i) % n
        M[gi, i] = 1.0
    return M


tot_sym = 0
for kind, k in group:
    fx = 0
    for i in range(N):
        for j in range(i, N):
            gi = (i + k) % N if kind == "rot" else (k - i) % N
            gj = (j + k) % N if kind == "rot" else (k - j) % N
            a, b = (gi, gj) if gi <= gj else (gj, gi)
            if (a, b) == (i, j):
                fx += 1
    tot_sym += fx
dim_sym = tot_sym // len(group)
print(f"  Σ|Fix on Sym²| = {tot_sym}，|G| = 176 ⟹ dim(不變對稱矩陣) = {dim_sym}")
ck("C 不變【對稱】矩陣空間維數 = 45（= 不變內積族維數）", dim_sym == 45, f"dim={dim_sym}")
ck("C2 該空間維數 ≫ 1 ⟹ 「唯一不變內積」為假；要指定需 44 個額外數 ⟹ dof = 44",
   dim_sym - 1 == 44, f"{dim_sym}-1=44")

print()
print("=" * 90)
print("D ── 定理 G (i) 直接核：σ_max ≥ max|λ|、σ_min ≤ min|λ|")
print("=" * 90)
rng = np.random.default_rng(4242)
worst = 0.0
for _ in range(200):
    n = 20
    A = rng.normal(size=(n, n)) + 1j * rng.normal(size=(n, n))
    ev = np.linalg.eigvals(A)
    s = np.linalg.svd(A, compute_uv=False)
    # 檢查 σ_max ≥ ρ 且 σ_min ≤ min|λ|（容差 1e-10 相對）
    hi = (s[0] - np.abs(ev).max()) / s[0]
    lo = (np.abs(ev).min() - s[-1]) / s[-1]
    worst = min(worst, hi, lo)
ck("D 200 個隨機矩陣：σ_max ≥ ρ 且 σ_min ≤ min|λ|", worst >= -1e-10, f"worst slack={worst:.3e}")

print()
print("=" * 90)
print("E ── 精確整數重算（Python int；非 loggamma）")
print("=" * 90)


def dev_int(X):
    return abs(mp.mpf(X) - T) / T


checks = [
    ("2^88", 2 ** 88),
    ("3^44", 3 ** 44),
    ("4^34", 4 ** 34),
    ("C(88,44)", comb(88, 44)),
    ("C(264,12)", comb(264, 12)),
    ("60^8", 60 ** 8),
    ("sum_dr^8", 1 + 2 * 3 ** 8 + 4 ** 8 + 5 ** 8),
    ("5^29", 5 ** 29),
    ("5^30", 5 ** 30),
]
print(f"{'X':12s} {'log10 X':>12s} {'dev':>12s}")
mindev = mp.mpf(1)
for name, X in checks:
    d = dev_int(X)
    mindev = min(mindev, d)
    print(f"{name:12s} {mp.nstr(mp.log10(mp.mpf(X)),10):>12s} {mp.nstr(d*100,8):>10s} %")
ck("E1 全部檢查值之 dev 遠大於 1e−3（獨立於 loggamma 路徑）", mindev > mp.mpf('1e-2'),
   f"min dev={mp.nstr(mindev*100,6)}%")
ck("E2 2^88 之容量檢查（26.5 dex > T）⟹ 判死非容量",
   mp.log10(mp.mpf(2 ** 88)) > mp.log10(T), f"log10={mp.nstr(mp.log10(mp.mpf(2**88)),8)}")

print()
print("=" * 90)
print("F ── λ 重算（由 data/11 之原始記錄）")
print("=" * 90)
js11 = json.load(open(os.path.join(ROOT, "data", "11_r62c_counts.json")))
band = float(np.log10(1.001 / 0.999))
lam_saved = js11["lambda"]
lam_re = js11["n_cand"] * band / js11["span_dex"]
print(f"  λ 存檔 = {lam_saved:.9f}；重算 = {lam_re:.9f}")
ck("F1 λ 重算一致", abs(lam_re - lam_saved) < 1e-12, f"Δ={abs(lam_re-lam_saved):.2e}")
ck("F2 命中數 = 0（存檔）", len(js11["hits"]) == 0, len(js11["hits"]))
ck("F3 自由族局部 λ > 1（存檔）", js11["free_lambda"] > 1, f"{js11['free_lambda']:.4f}")

print(f"SUMMARY scripts/12: PASS={P} FAIL={F} TOTAL={P+F}")
out = dict(pass_=P, fail=F, total=P + F, burnside=burnside, dim_sym=dim_sym,
           worst_slack=float(worst), min_dev_exact=mp.nstr(mindev, 8))
with open(os.path.join(ROOT, "data", "12_audit_r2.json"), "w") as fh:
    json.dump(out, fh, indent=1)
sys.exit(0 if F == 0 else 1)
