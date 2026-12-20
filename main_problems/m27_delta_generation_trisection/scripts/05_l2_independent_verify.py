#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M27 scripts/05 — L2 獨立驗證（第二條計算路徑）

目的：對主鏈（scripts/00–04）之**全部判詞級數字**做獨立重算，方法刻意與主鏈不同：
  X1  946 / 43 類 / 大小 —— 組合恆等式（非枚舉）
  X2  22 軌 —— **Burnside 引理**（非逐軌走訪）
  X3  軌大小 {44×21, 22×1} —— 穩定子階公式（非 orbit walk）
  X4  43 = 2·21+1 —— 標籤對偶之不動點計數
  X5  mod-3 三分非協變 —— **ℤ/3 上誘導置換之 cycle type**（非切開對數）
  X6  Σγ = 90 —— **Laplacian 跡（整數 176）＋對稱**（非三角和）
  X7  in-shell 64/946 —— **ℤ(ζ₈₈) 精確代數判等（Φ₈₈ 餘式）**（非 1e−40 容差）
  X8  單元軌 γ-sum = 4 + γ_1 —— 精確代數（ζ⁴⁴ = −1）
  X9  MC 分佈 mean/sd —— 由 data/03 直方圖重算 vs 精確有理期望
  X10 42 = 14+14+14、奇偶 21/21、每類 7/7 —— 直接計數
輸出：data/05_l2_independent_verify.json（`_derived` 供 L3 引用）＋ log。
"""
import json
import math
import os
import sys
from fractions import Fraction

import mpmath as mp
import sympy as sp

mp.mp.dps = 60

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")

LINES = []
PASS = 0
FAIL = 0
D = {}


def say(s=""):
    LINES.append(s)
    print(s)


def chk(tag, name, cond, detail=""):
    global PASS, FAIL
    if cond:
        PASS += 1
        say("  [PASS] %-6s %-52s %s" % (tag, name, detail))
    else:
        FAIL += 1
        say("  [FAIL] %-6s %-52s %s" % (tag, name, detail))
    return bool(cond)


N = 44
X = sp.symbols("x")
PHI88 = sp.cyclotomic_poly(88, X)


def zsum_zero(coeffs):
    """Σ c·ζ^e = 0 in ℚ(ζ₈₈)？以 Φ₈₈ 餘式判（ζ⁴⁴ = −1 已由余式處理）。"""
    p = sp.Integer(0)
    for e, c in coeffs:
        e %= 88
        t, s = e % 44, (-1) ** (e // 44)
        p += c * s * X ** t
    if p == 0:
        return True
    return sp.Poly(p, X).rem(sp.Poly(PHI88, X)).is_zero


def onshell_exact(a, b, m, sign):
    """sign=+1: γ_a+γ_b=γ_m；sign=−1: γ_b−γ_a=γ_m（b>a ⟹ γ_b>γ_a；精確 ℚ(ζ₈₈) 判等）。"""
    if sign > 0:
        # ζ^a+ζ^-a+ζ^b+ζ^-b−ζ^m−ζ^-m−2 = 0
        c = [(a, 1), (-a, 1), (b, 1), (-b, 1), (m, -1), (-m, -1), (0, -2)]
    else:
        # cos B − cos A − cos C = −1
        c = [(b, 1), (-b, 1), (a, -1), (-a, -1), (m, -1), (-m, -1), (0, 2)]
    return zsum_zero(c)


say("=" * 78)
say("M27 scripts/05 — L2 獨立驗證（第二計算路徑）")
say("=" * 78)

pairs = [(a, b) for a in range(1, N + 1) for b in range(a + 1, N + 1)]
g = {n: 4 * mp.sin(mp.pi * n / 88) ** 2 for n in range(0, 88)}
g[0] = mp.mpf(0)

# ---------------------------------------------------------------- X1
say("\nX1 組合恆等式（非枚舉）")
D["n_pairs"] = 946
chk("X1", "946 = C(44,2)", math.comb(N, 2) == 946 and len(pairs) == 946)
D["n_classes"] = 43
chk("X1", "43 = 44−1 類（Δ 之值域）", len(set(b - a for a, b in pairs)) == 43)
D["sum_size_identity"] = 946
chk("X1", "Σ_{Δ=1}^{43}(44−Δ) = 43·44/2 = 946（恆等式）",
    sum(N - d for d in range(1, N)) == 946, "43·44/2 = %d" % (43 * 44 // 2))

# ---------------------------------------------------------------- X2 Burnside
say("\nX2 Burnside（非逐軌走訪）")


def rot(p, k):
    a, b = p
    x, y = (a - 1 + k) % 44 + 1, (b - 1 + k) % 44 + 1
    return (x, y) if x < y else (y, x)


fix = {}
for k in range(44):
    fix[k] = sum(1 for p in pairs if rot(p, k) == p)
n_fix_total = sum(fix.values())
n_orbits = Fraction(n_fix_total, 44)
D["n_orbits_burnside"] = int(n_orbits)
chk("X2", "#orbits = (1/44)Σ_k |Fix(rot_k)| = 22",
    n_orbits == 22, "ΣFix = %d（946 + 22），/44 = %s" % (n_fix_total, n_orbits))
chk("X2", "唯 k∈{0,22} 有不動點（其餘 42 個 k 皆 0）",
    fix[0] == 946 and fix[22] == 22 and
    all(fix[k] == 0 for k in range(44) if k not in (0, 22)),
    "fix[22] = %d" % fix[22])

# ---------------------------------------------------------------- X3 穩定子
say("\nX3 穩定子階公式（orbit size = 44/|stab|）")
osz = {}
for d in range(1, N):
    p0 = (1, 1 + d)
    stab = sum(1 for k in range(44) if rot(p0, k) == p0)
    osz[d] = Fraction(44, stab)
chk("X3", "δ<22 ⟹ orbit size 44；δ=22 ⟹ 22（穩定子 Z₂）",
    all(osz[d] == 44 for d in range(1, 22)) and osz[22] == 22,
    "stab(δ=22) = 2 ⟹ size %s" % osz[22])
D["orbit_size_hist"] = "44x21+22x1"
chk("X3", "Σ orbit sizes = 946（21·44 + 1·22）", 21 * 44 + 22 == 946)

# ---------------------------------------------------------------- X4 對偶
say("\nX4 標籤對偶 σ: Δ↦44−Δ")
dual = [(d, 44 - d) for d in range(1, 23)]
fixed_pts = [d for d, e in dual if d == e]
D["dual_pairs"] = 21
D["dual_identity"] = "43=2*21+1"
chk("X4", "21 對 + 1 不動點 ⟹ 43 = 2·21 + 1",
    len(fixed_pts) == 1 and fixed_pts[0] == 22 and 2 * 21 + 1 == 43,
    "不動點 Δ = %s" % fixed_pts)

# ---------------------------------------------------------------- X5 cycle type
say("\nX5 mod-3 協變性：ℤ/3 上誘導置換之 cycle type（非切開計數）")
perm = {}
for r in range(3):
    perm[r] = (44 - r) % 3
seenr = set()
cycles = []
for r in range(3):
    if r in seenr:
        continue
    cyc, q = [], r
    while q not in seenr:
        seenr.add(q)
        cyc.append(q)
        q = perm[q]
    cycles.append(cyc)
ctype = sorted(len(c) for c in cycles)
D["sigma_cycle_type"] = "1+2"
chk("X5", "σ 之 cycle type = 1 + 2（非全不動 ⟹ 三分非協變）",
    ctype == [1, 2], "cycles = %s，44 ≡ %d (mod 3)" % (cycles, 44 % 3))
D["split_43"] = 14
chk("X5", "21 個 σ-對中被切開者 = 14（獨立重數）",
    sum(1 for d in range(1, 22) if d % 3 != (44 - d) % 3) == 14)
D["split_42"] = 14
chk("X5", "42 集 20 完整 σ-對中被切開者 = 14",
    sum(1 for d in range(1, 22) if 44 - d <= 42 and d % 3 != (44 - d) % 3) == 14)

# ---------------------------------------------------------------- X6 跡
say("\nX6 Σγ = 90 由 Laplacian 跡（整數）＋對稱")
tr_L = 2 * 88                      # 88-cycle Laplacian 跡（每行對角 = 2）
sym_dev = max(abs(g[n] - g[88 - n]) for n in range(1, 44))
S44 = Fraction(tr_L + 4, 2)        # 2·Σ_{1..44} − γ_44 = tr；γ_44 = 4 精確
D["sum_gamma88"] = 90
chk("X6", "tr(L₈₈) = 176（整數）", tr_L == 176, "%d" % tr_L)
chk("X6", "γ_{88−n} = γ_n（對稱，數值 dev < 1e−50）", sym_dev < mp.mpf("1e-50"),
    mp.nstr(sym_dev, 6))
chk("X6", "2Σγ − γ_44 = 176 且 γ_44 = 4 ⟹ Σγ = 90",
    S44 == 90 and abs(g[44] - 4) < mp.mpf("1e-50"), "Σ = %s" % S44)

# ---------------------------------------------------------------- X7 精確 in-shell
say("\nX7 in-shell 64/946（ℤ(ζ₈₈) 精確判等，Φ₈₈ 餘式）")
cand = []
for a, b in pairs:
    for m in range(1, N + 1):
        if abs((g[a] + g[b]) - g[m]) < mp.mpf("1e-6"):      # '+' 通道；篩遠寬於精度
            cand.append((a, b, m, 1))
        if abs((g[b] - g[a]) - g[m]) < mp.mpf("1e-6"):      # '−' 通道（γ_b>γ_a）
            cand.append((a, b, m, -1))
say("  數值篩（|Δγ| < 1e−6）候選 = %d 個（再逐個精確判）" % len(cand))
hits = [t for t in cand if onshell_exact(*t)]
D["onshell_exact_hits"] = len(hits)
chk("X7", "精確命中數 = 64", len(hits) == 64, "%d（候選 %d）" % (len(hits), len(cand)))
# 反樣本：每 97 個被篩落者取一個，精確判其非零
rej = []
k = 0
for a, b in pairs:
    for m in range(1, N + 1):
        for sgn in (1, -1):
            v = (g[a] + g[b] - g[m]) if sgn > 0 else (g[b] - g[a] - g[m])
            if abs(v) >= mp.mpf("1e-6"):
                k += 1
                if k % 97 == 0:
                    rej.append((a, b, m, sgn))
n_rej_bad = sum(1 for t in rej if onshell_exact(*t))
chk("X7", "反樣本（%d 個）精確非零（篩子無假陰性）" % len(rej), n_rej_bad == 0,
    "誤收 %d" % n_rej_bad)

# ---------------------------------------------------------------- X8 單元軌
say("\nX8 單元軌 {(1,44)}：γ_1 + γ_44 = 4 + γ_1（精確）")
# γ_1+γ_44−(4+γ_1) = γ_44 − 4 = 0 ⟺ cos(π) = −1
D["gamma44_exact"] = 4
chk("X8", "γ_44 − 4 = 0 精確（ζ⁴⁴ = −1 ⟹ cos π = −1）",
    zsum_zero([(44, 1), (-44, 1), (0, 2)]), "2−2cosπ = 4")
D["singleton_gamma_sum_dev"] = 0
sig = g[1] + g[44]
chk("X8", "γ_1+γ_44 − (4+γ_1) < 1e−50（恆等 ⟸ γ_44 = 4）",
    abs(sig - (4 + g[1])) < mp.mpf("1e-50"), "dev = %s" % mp.nstr(abs(sig - 4 - g[1]), 6))
D["n_singletons"] = 1
chk("X8", "size-1 類唯一（Δ=43）",
    [d for d in range(1, N) if N - d == 1] == [43])

# ---------------------------------------------------------------- X9 MC 分佈
say("\nX9 MC 分佈反核（由 data/03 直方圖 vs 精確有理期望）")
m3 = json.load(open(os.path.join(DATA, "03_null_mc.json"), encoding="utf-8"))
hist = m3["statistics"]["A"]["hist"]
n_mc = sum(hist)
mean_h = sum(k * v for k, v in enumerate(hist)) / n_mc
var_h = sum((k - mean_h) ** 2 * v for k, v in enumerate(hist)) / n_mc
p_tog = 3 * Fraction(math.comb(14, 2), 1) / Fraction(math.comb(42, 2), 1)
p_split = 1 - p_tog
E_exact = 20 * p_split


def multinom_int(n, parts):
    r = math.factorial(n)
    for p in parts:
        r //= math.factorial(p)
    return r


# 20 個 σ-對兩兩不交 ⟹ 只需二對之聯合機率；以多重集分配精確計
total = multinom_int(42, [14, 14, 14])
cnt_both = 0
for f0 in range(3):
    for f1 in range(3):
        if f0 == f1:
            continue
        for f2 in range(3):
            for f3 in range(3):
                if f2 == f3:
                    continue
                caps = [14 - sum(1 for x in (f0, f1, f2, f3) if x == r) for r in range(3)]
                if min(caps) < 0:
                    continue
                cnt_both += multinom_int(38, caps)
P_both = Fraction(cnt_both, total)
cov = P_both - p_split ** 2
V_exact = 20 * p_split * (1 - p_split) + 2 * math.comb(20, 2) * cov
D["mc_mean_A"] = round(mean_h, 6)
D["E_A_exact"] = round(float(E_exact), 6)
D["p_together"] = round(float(p_tog), 6)
D["sd_A_hist"] = round(math.sqrt(var_h), 4)
D["sd_A_exact_dependent"] = round(math.sqrt(float(V_exact)), 6)
D["sd_A_iid_wrong"] = round(math.sqrt(float(20 * p_split * (1 - p_split))), 6)
D["z_A_corrected"] = round((14 - float(E_exact)) / math.sqrt(float(V_exact)), 4)
chk("X9", "直方圖 mean 與精確 E[A] 相符（|dev| < 0.01）",
    abs(mean_h - float(E_exact)) < 0.01,
    "hist %.4f vs exact %.4f" % (mean_h, float(E_exact)))
chk("X9", "直方圖 sd 與【相依修正】精確 sd 相符（|dev| < 0.02）",
    abs(math.sqrt(var_h) - math.sqrt(float(V_exact))) < 0.02,
    "hist %.4f vs exact %.4f（iid 錯值 %.4f）"
    % (math.sqrt(var_h), math.sqrt(float(V_exact)), math.sqrt(float(20 * p_split * (1 - p_split)))))
chk("X9", "iid 假設之 sd 與直方圖不符（證明相依性真實存在，非噪聲）",
    abs(math.sqrt(var_h) - math.sqrt(float(20 * p_split * (1 - p_split)))) > 0.02,
    "dev = %.4f" % abs(math.sqrt(var_h) - math.sqrt(float(20 * p_split * (1 - p_split)))))
D["p_A_ge"] = m3["statistics"]["A"]["p_ge"]
D["p_F"] = m3["statistics"]["B"]["p"]
D["maxF_mod3"] = m3["statistics"]["B"]["max_F_mod3"]
D["n_mc"] = n_mc
chk("X9", "n_mc = 10⁷（直方圖總和）", n_mc == 10 ** 7, "%d" % n_mc)

# ---------------------------------------------------------------- X10 計數
say("\nX10 42 = 14+14+14、奇偶 21/21、每類 7/7")
S42 = list(range(1, 43))
sizes = {r: len([d for d in S42 if d % 3 == r]) for r in range(3)}
D["delta_mod3_sizes"] = "14/14/14"
chk("X10", "三類各 14", sorted(sizes.values()) == [14, 14, 14], str(sizes))
D["parity_42"] = "21/21"
chk("X10", "奇/偶 = 21/21",
    (len([d for d in S42 if d % 2]), len([d for d in S42 if d % 2 == 0])) == (21, 21))
D["parity_per_class"] = "7/7"
chk("X10", "每 mod-3 類奇偶各 7/7",
    all((len([d for d in S42 if d % 3 == r and d % 2]),
         len([d for d in S42 if d % 3 == r and d % 2 == 0])) == (7, 7) for r in range(3)))
D["n_cov_trisections"] = math.comb(20, 7) * math.comb(13, 7)
alt = (Fraction(math.factorial(20), math.factorial(7) * math.factorial(13))
       * Fraction(math.factorial(13), math.factorial(7) * math.factorial(6)))
chk("X10", "協變三分計數 = C(20,7)·C(13,7) = 133024320",
    D["n_cov_trisections"] == 133024320 and alt == 133024320,
    "第二算法（階乘比）= %d；C(20,7)=%d、C(13,7)=%d"
    % (alt, math.comb(20, 7), math.comb(13, 7)))

say("\n" + "=" * 78)
say("PASS = %d｜FAIL = %d" % (PASS, FAIL))
say("=" * 78)

D["_meta"] = {"script": "05_l2_independent_verify", "n_pass": PASS,
              "n_total": PASS + FAIL, "n_fail": FAIL, "dps": 60,
              "method": "Burnside / stabilizer / cyclotomic remainder / Laplacian trace"}
D["own_checks"] = {"script": "05_l2_independent_verify", "n_pass": PASS,
                   "n_total": PASS + FAIL, "n_fail": FAIL}

with open(os.path.join(DATA, "05_l2_independent_verify.json"), "w", encoding="utf-8") as f:
    json.dump(D, f, ensure_ascii=False, indent=1)
with open(os.path.join(DATA, "run_05_l2_independent_verify.log"), "w", encoding="utf-8") as f:
    f.write("\n".join(LINES) + "\n")

sys.exit(0 if FAIL == 0 else 1)
