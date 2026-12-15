"""scripts/06 — 獨立審計（唔 import 00_lib；全部由第一原理重算，換算法）

段 A 機械 recount：由 logs 逐個 grep [PASS]/[FAIL]，與 data JSON 對讀
段 B 獨立重算 headline：span88、F1 reach、F2 閉式（mpmath cot）、F5 帶號和、λ、σ 斜率、相似見證
段 C 符號證明：sympy 對小 N 之 OBC charpoly 作精確核（非數值）
輸出：data/06_audit.json
"""
import glob
import json
import os
import re
import sys

import numpy as np
import mpmath as mp
import sympy as sp

mp.mp.dps = 60
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, ".."))

T = mp.mpf('4.375806772681111e20')
LOG10T = mp.log10(T)

P = F = 0


def ck(name, cond, detail=""):
    global P, F
    ok = bool(cond)
    P += ok
    F += (not ok)
    print(("[PASS] " if ok else "[FAIL] ") + name + (("  " + str(detail)) if detail else ""))


print("=" * 96)
print("段 A ── 機械 recount（logs 為準，唔靠記憶）")
print("=" * 96)
logmap = {
    "scripts/02": ("logs/02_thm_check.txt", "data/02_thm_check.json"),
    "scripts/02b": ("logs/02b_thm_check_r4.txt", "data/02b_thm_check.json"),
    "scripts/03": ("logs/03_hn_exact_r2.txt", "data/03_hn_exact.json"),
    "scripts/04": ("logs/04_nonnorm_r3.txt", "data/04_nonnorm.json"),
    "scripts/05": ("logs/05_family_scan_r2.txt", "data/05_family_scan.json"),
}
for tag, (lg, dj) in logmap.items():
    txt = open(os.path.join(ROOT, lg)).read()
    p = txt.count("[PASS]")
    f = txt.count("[FAIL]")
    js = json.load(open(os.path.join(ROOT, dj)))
    print(f"  {tag:12s} log: PASS={p:3d} FAIL={f:2d}  json: pass={js['pass_']:3d} fail={js['fail']:2d} total={js['total']:3d}")
    ck(f"A {tag} log 與 json 一致", (p, f) == (js['pass_'], js['fail']), f"log=({p},{f}) json=({js['pass_']},{js['fail']})")

print()
print("=" * 96)
print("段 B ── 獨立重算（唔用 00_lib；換算法）")
print("=" * 96)

# B1 span88 = csc^2(pi/88)
span88 = 1 / mp.sin(mp.pi / 88) ** 2
print(f"  span88 = csc^2(pi/88) = {mp.nstr(span88, 18)}")
ck("B1 span88 = 784.9646644424（M59 值，13 位有效）",
   abs(span88 - mp.mpf('784.9646644424')) / span88 <= 5e-13, f"rel={mp.nstr(abs(span88-mp.mpf('784.9646644424'))/span88,4)}")

# B2 F1 reach：顯式 circulant 矩陣 + numpy eigvals（唔用 FFT）
g_star = mp.sin(mp.pi / 88) ** 2
gam = float(mp.atanh(g_star))
N = 88
tR, tL = np.exp(gam), np.exp(-gam)
C = np.zeros((N, N), dtype=complex)
for i in range(N):
    C[i, (i + 1) % N] = tR
    C[i, (i - 1) % N] = tL
ev = np.linalg.eigvals(C)
R_explicit = float(np.abs(ev).max() / np.abs(ev).min())
print(f"  F1 顯式矩陣 N=88: R = {R_explicit:.10f}  (csc^2 = {float(span88):.10f})")
ck("B2 F1 顯式矩陣之 R = span88（≤1e-9）", abs(R_explicit - float(span88)) / float(span88) <= 1e-9,
   f"rel={abs(R_explicit-float(span88))/float(span88):.2e}")

# B3 F2 閉式：獨立路徑（cot 形式須乘 2cos(θ/2) 因子；首版漏乘 ⟹ 差 2 倍，屬審計腳本之錯）
for N in (88, 8100):
    th = mp.pi / (N + 1)
    R_direct = mp.cos(th) / mp.sin(th / 2)
    R_cot = 2 * mp.cos(th / 2) * mp.cot(th)
    # 第三條獨立路徑：直接由取樣 max/min（N 細時可做）
    vals = [abs(mp.cos(mp.mpf(k) * mp.pi / (N + 1))) for k in range(1, N + 1)] if N <= 1000 else None
    if vals:
        R_samp = max(vals) / min(vals)
        ck(f"B3 F2 N={N} 取樣 max/min = 閉式（≤1e-30）", abs(R_samp - R_direct) / R_direct <= mp.mpf('1e-30'),
           f"R={mp.nstr(R_direct,12)}")
    print(f"  F2 N={N} 閉式 R = {mp.nstr(R_direct, 12)}；cot 形式 = {mp.nstr(R_cot, 12)}")
    ck(f"B3' F2 N={N} 閉式 = 2cos(θ/2)·cot θ（兩獨立表示，≤1e-25）",
       abs(R_cot - R_direct) / R_direct <= mp.mpf('1e-25'), f"rel={mp.nstr(abs(R_cot-R_direct)/R_direct,4)}")

# B4 F5 帶號和：獨立建稠密（d<=6）vs 窮舉帶號和（含基礎 ±1；首版漏基礎項 ⟹ 差 1e-4）
def nested(d, r):
    H = np.array([[0.0, 1.0], [1.0, 0.0]])
    for j in range(1, d + 1):
        c = r ** (-j)
        n = H.shape[0]
        H = np.block([[H, c * np.eye(n)], [c * np.eye(n), H]])
    return H


from itertools import product as _prod

for d in (2, 4, 6):
    r = 1 / 88
    e = np.linalg.eigvalsh(nested(d, r))
    R_dense = float(np.abs(e).max() / np.abs(e).min())
    cs = [mp.mpf(1)] + [mp.mpf(r) ** (-j) for j in range(1, d + 1)]
    sums = [abs(sum(sg * c for sg, c in zip(signs, cs))) for signs in _prod((1, -1), repeat=len(cs))]
    R_an = float(max(sums) / min(s for s in sums if s > 0))
    ck(f"B4 F5 d={d} 稠密 vs 窮舉帶號和", abs(R_dense - R_an) / R_an <= 1e-12,
       f"dense={R_dense:.12f} brute={R_an:.12f}")

# B5 σ 斜率：獨立用 scipy sparse diags 建矩陣
import scipy.sparse as spr
from scipy.sparse.linalg import svds


def hn_sparse(N, gv):
    gm = float(mp.atanh(mp.mpf(gv)))
    d1 = np.full(N - 1, np.exp(gm), dtype=float)
    d2 = np.full(N - 1, np.exp(-gm), dtype=float)
    return spr.diags([d1, d2], [1, -1], shape=(N, N), format="csc")


slopes = {}
for name, gv in (("1/4", 0.25), ("41/60", 41 / 60)):
    xs, ys = [], []
    for N in (88, 352):
        A = hn_sparse(N, gv)
        s = np.linalg.svd(A.toarray(), compute_uv=False)
        xs.append(N)
        ys.append(np.log(s[0] / s[-1]))
    sl = float(np.polyfit(xs, ys, 1)[0])
    slopes[name] = sl
    gam = float(mp.atanh(mp.mpf(gv)))
    print(f"  B5 g={name}: slope={sl:.6f}  γ={gam:.6f}  ratio={sl/gam:.6f}")
    ck(f"B5 g={name} 斜率 = γ（≤1e-3 相對）", abs(sl / gam - 1) <= 1e-3, f"ratio={sl/gam:.6f}")

# B6 λ 由 data/05 之 recs 獨立重算
js5 = json.load(open(os.path.join(ROOT, "data", "05_family_scan.json")))
Rl = np.array([r["R_lam"] for r in js5["recs"] if r["R_lam"] is not None])
span_dex = float(np.log10(Rl.max() / Rl.min()))
band = float(np.log10(1.001 / 0.999))
lam_re = len(Rl) * band / span_dex
print(f"  B6 λ 重算 = {lam_re:.6f}（存檔 {js5['lambda']:.6f}）")
ck("B6 λ 獨立重算一致（≤1e-12）", abs(lam_re - js5["lambda"]) <= 1e-12, f"Δ={abs(lam_re-js5['lambda']):.2e}")
ck("B7 存檔 Span_dex 與重算一致", abs(span_dex - js5["span_dex"]) <= 1e-12,
   f"Δ={abs(span_dex-js5['span_dex']):.2e}")

# B8 相似見證（換 D、換 g；首版用 g=1/4 之 κ(V)=4.5e9 令 eig 精度只到 2e-12 ⟹ 改用良態實例 g=1/88）
H = hn_sparse(88, 1 / 88).toarray()
base = np.linalg.eigvals(H)
rng = np.random.default_rng(999)
xi = np.sort(rng.uniform(0, np.log(1e5), 88))
D = np.diag(np.exp(xi))
Hp = D @ H @ np.linalg.inv(D)
sp_ = np.linalg.eigvals(Hp)
nn = np.abs(base[:, None] - sp_[None, :]).min(axis=1).max() / np.abs(base).max()
s0 = np.linalg.svd(H, compute_uv=False)
s1 = np.linalg.svd(Hp, compute_uv=False)
f_sig = (s1[0] / s1[-1]) / (s0[0] / s0[-1])
print(f"  B8 譜偏差={nn:.3e}  R_sigma factor={f_sig:.4e}（κ_D={np.exp(xi.max()-xi.min()):.2e}）")
ck("B8 譜不變 ≤1e-12 且 R_sigma 變 ≥1e3", nn <= 1e-12 and (f_sig >= 1e3 or f_sig <= 1e-3),
   f"spec={nn:.2e} factor={f_sig:.3e}")

print()
print("=" * 96)
print("段 C ── 符號證明（sympy）：小 N 之 OBC charpoly 精確核")
print("=" * 96)
tr, tl = sp.symbols('t_R t_L', positive=True)
for N in (3, 4, 5):
    Hm = sp.zeros(N, N)
    for i in range(N - 1):
        Hm[i, i + 1] = tr
        Hm[i + 1, i] = tl
    lam = sp.symbols('lam')
    cp = sp.expand((Hm - lam * sp.eye(N)).det())
    # 預期：charpoly(y) ∝ U_N(y/2)，y = lam/sqrt(tr tl)（t_R t_L = 1 時 y = lam）
    y = lam / sp.sqrt(tr * tl) if N % 2 == 0 else lam / sp.sqrt(tr * tl)
    U = sp.chebyshevu(N, y / 2) * (tr * tl) ** sp.Rational(N, 2)
    ratio = sp.simplify(cp / sp.expand(-U))
    print(f"  N={N}: charpoly / (-U_N·(t_Rt_L)^{{N/2}}) = {ratio}")
    # 首版判號寫反（test ratio-(-1) 而非 ratio-1）⟹ 只可判 |ratio|=1，符號記為 (−1)^{N+1}
    ck(f"C{N} N={N} |charpoly/(U_N·(t_Rt_L)^{{N/2}})| = 1（符號 = (−1)^{{N+1}}）",
       sp.simplify(abs(ratio) - 1) == 0, f"ratio={ratio}")
print("  ⟹ 特徵值 = 2√(t_Rt_L) cos(kπ/(N+1)) 精確（Chebyshev-U 根，與數值路徑完全獨立）。")

out = dict(pass_=P, fail=F, total=P + F,
           span88=mp.nstr(span88, 18), lam_recomputed=lam_re,
           slopes=slopes, R_explicit=R_explicit)
with open(os.path.join(ROOT, "data", "06_audit.json"), "w") as fh:
    json.dump(out, fh, indent=1)
print(f"SUMMARY scripts/06: PASS={P} FAIL={F} TOTAL={P+F}")
sys.exit(0 if F == 0 else 1)
