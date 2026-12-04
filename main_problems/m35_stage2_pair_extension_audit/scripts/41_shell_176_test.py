#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M35 scripts/41 — 殼層檢定：176 環（分形雙覆蓋）是否只在譜層重合，抑或連算子層亦重合？
產物: data/41_shell_176_test.json

預註冊判準（先寫死）：
  H0（純雙覆蓋）：E_176(2k) = E_88(k) 且 |dm|_176(2k) = |dm|_88(k) ⟹ 176 只係形式重複
  H1（算子層不等）：譜重合但 |dm| 不同 ⟹ 176 之「偶模子空間」并非 88 鏈之同一物件
判別量：dev_k = |ln|dm|_176(2k) − ln|dm|_88(k)|；並報 Spearman 秩相關
構造（與 scripts/22 / O136 / O120 完全同約定，便於對比）：
  Ψ_N[x,n] = √(2/(N+1))·sin(nπx/(N+1))，x = 1..N
  V_N[n,m] = Σ_x Ψ[x,n](x−x̄)Ψ[x,m]
  E_N[n]   = 4sin²(nπ/N)
  |dm|_N(n) = |Σ_{m≠n, (m−n) 奇} V[n,m]²/(E_n−E_m)|
"""
import json
import math
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "data")


def build(N):
    xbar = (N + 1) / 2.0
    basis = [[0.0] * (N + 1) for _ in range(N + 1)]      # basis[x][n], 1-indexed
    norm = math.sqrt(2.0 / (N + 1))
    for n in range(1, N + 1):
        for x in range(1, N + 1):
            basis[x][n] = norm * math.sin(n * math.pi * x / (N + 1))
    V = [[0.0] * (N + 1) for _ in range(N + 1)]
    for n in range(1, N + 1):
        for m in range(n, N + 1):
            s = 0.0
            for x in range(1, N + 1):
                s += basis[x][n] * (x - xbar) * basis[x][m]
            V[n][m] = s
            V[m][n] = s
    E = [0.0] * (N + 1)
    for n in range(1, N + 1):
        E[n] = 4.0 * math.sin(n * math.pi / N) ** 2
    return V, E


def dm_all(N, V, E, modes=None):
    if modes is None:
        modes = range(1, N + 1)
    out = {}
    for n in modes:
        tot = 0.0
        for m in range(1, N + 1):
            if m == n or (m - n) % 2 == 0:
                continue
            d = E[n] - E[m]
            if d == 0:
                continue
            tot += V[n][m] ** 2 / d
        out[n] = abs(tot)
    return out


V88, E88 = build(88)
DM88 = dm_all(88, V88, E88)

V176, E176 = build(176)
EVEN = list(range(2, 177, 2))
DM176E = dm_all(176, V176, E176, EVEN)

# 譜層檢驗
spec_dev = max(abs(E176[2 * k] - E88[k]) for k in range(1, 89))

# 算子層檢驗
pairs = []
for k in range(1, 89):
    a, b = DM176E[2 * k], DM88[k]
    if a > 0 and b > 0:
        pairs.append((k, math.log(a), math.log(b)))
devs = [abs(x[1] - x[2]) for x in pairs]
devs_sorted = sorted(devs)

# Spearman（秩相關）
def spearman(xs, ys):
    n = len(xs)
    rx = {v: i for i, v in enumerate(sorted(xs))}
    ry = {v: i for i, v in enumerate(sorted(ys))}
    dx = [rx[v] - (n - 1) / 2 for v in xs]
    dy = [ry[v] - (n - 1) / 2 for v in ys]
    return sum(a * b for a, b in zip(dx, dy)) / math.sqrt(sum(a * a for a in dx) * sum(b * b for b in dy))


rho = spearman([x[1] for x in pairs], [x[2] for x in pairs])

# A5 集 sanity（scripts/23 之 std_A5 = 1.536211，用 ddof = 1）
A5 = [1, 2, 3, 4, 5, 7, 9, 11, 13]
logs = [math.log(DM88[n]) for n in A5]
mu = sum(logs) / len(logs)
std_a5_ddof0 = math.sqrt(sum((v - mu) ** 2 for v in logs) / len(logs))
std_a5 = math.sqrt(sum((v - mu) ** 2 for v in logs) / (len(logs) - 1))

# 追加：176 偶模是否只係 88 之單調重標度？擬合 ln|dm|_176 = a + b·ln|dm|_88
xs = [x[2] for x in pairs]
ys = [x[1] for x in pairs]
n_ = len(xs)
mx, my = sum(xs) / n_, sum(ys) / n_
b = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sum((x - mx) ** 2 for x in xs)
a = my - b * mx
resid = [y - (a + b * x) for x, y in zip(xs, ys)]
rms_resid = math.sqrt(sum(r * r for r in resid) / n_)

# logscore 對照（與 scripts/22 同法：升序配對之 Pearson 殘差）
MASS = {"e": 0.510999, "mu": 105.6584, "tau": 1776.86,
        "u": 2.16, "d": 4.67, "s": 93.4, "c": 1270.0, "b": 4180.0, "t": 172690.0}
LM = sorted(math.log(v) for v in MASS.values())
LM_MU = sum(LM) / 9
LM_SD = (sum((y - LM_MU) ** 2 for y in LM) / 9) ** 0.5


def logscore(vals):
    v = [abs(x) for x in vals]
    if min(v) <= 0:
        return 9e9
    lv = sorted(math.log(x) for x in v)
    mx_ = sum(lv) / 9
    sxy = sum((p - mx_) * (q - LM_MU) for p, q in zip(lv, LM))
    sxx = sum((p - mx_) ** 2 for p in lv)
    syy = sum((q - LM_MU) ** 2 for q in LM)
    r = sxy / math.sqrt(sxx * syy)
    return LM_SD * math.sqrt(max(0.0, 1 - r * r))


S88 = logscore([DM88[n] for n in A5])
S176 = logscore([DM176E[2 * n] for n in A5])

H0 = (spec_dev < 1e-12) and (max(devs) < 1e-9)

rep = {
    "spectrum_identity_max_dev": spec_dev,
    "E176_2k_equals_E88_k": spec_dev < 1e-12,
    "dm_dev_max": max(devs), "dm_dev_median": devs_sorted[len(devs_sorted) // 2],
    "dm_dev_min": min(devs),
    "spearman_logdm": rho,
    "n_pairs": len(pairs),
    "sample_pairs": [{"k": k, "dm88": DM88[k], "dm176_even": DM176E[2 * k],
                      "dev": abs(a - b)} for k, a, b in pairs[:6]],
    "std_A5_check_expect_1.536211": std_a5,
    "std_A5_ddof0": std_a5_ddof0,
    "power_law_fit": {"a": a, "b": b, "rms_resid_ln": rms_resid},
    "logscore_88": S88, "logscore_176_even": S176,
    "verdict": ("H0" if H0 else "H1"),
    "note": ("譜層精確重合（4sin²(2kπ/176) ≡ 4sin²(kπ/88)），但 |dm| 是否重合取決於"
             "V 是否重合；Ψ_176 之偶模 sin(2kπx/177) ≠ Ψ_88 之 sin(kπx/89)（分母 177 vs 89）"),
}
with open(os.path.join(OUT, "41_shell_176_test.json"), "w", encoding="utf-8") as f:
    json.dump(rep, f, ensure_ascii=False, indent=2)

print("=== scripts/41 — 176 殼層檢定 ===")
print(f"譜層：max|E_176(2k) − E_88(k)| = {spec_dev:.3e} ⟹ {'重合' if spec_dev<1e-12 else '不重合'}")
print(f"算子層：dev = |Δln|dm||  min {min(devs):.6f}｜median {devs_sorted[len(devs_sorted)//2]:.6f}｜max {max(devs):.6f}")
print(f"Spearman(log|dm|_176 even, log|dm|_88) = {rho:+.6f}（n = {len(pairs)}）")
print(f"冪律擬合 ln|dm|_176 = a + b·ln|dm|_88  ⟹  a = {a:+.6f}｜b = {b:.6f}｜rms = {rms_resid:.6f}")
print(f"logscore：88 鏈 {S88:.6f} dex｜176 偶模 {S176:.6f} dex")
print(f"sanity：std_A5(ddof=1) = {std_a5:.9f}（scripts/23 報 1.536211）｜ddof=0 = {std_a5_ddof0:.9f}")
for s in rep["sample_pairs"]:
    print(f"   k={s['k']:2d}  dm88={s['dm88']:.6e}  dm176e={s['dm176_even']:.6e}  dev={s['dev']:.3e}")
print(f"H0（純雙覆蓋）成立？{H0} ⟹ 判 {rep['verdict']}")
print(f"data -> {os.path.join(OUT,'41_shell_176_test.json')}")