#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
M36 scripts/02 — T3 可證偽（數值）：逐候選、逐比之「可達集下界」＋ 判別密度 E_k

對每個通過 T1 之候選，對每個比 R：
  dev_min = min over 全部 ordered pairs (i≠j) |λ_i/λ_j/R − 1|
  E_k     = #{ordered pairs : dev ≤ 3σ_rel}      ← 判別密度（有多少個態對同樣合格）
  pass    = dev_min ≤ 3σ_rel
判詞口徑（跑前凍結）：
  G1  每個候選之 pass 數（R8 與 R9 分開報）；≥8 才算「數量上達標」。
  G2  E_k ≤ 1 才叫「判別唯一」；E_k ≥ 2 ⟹ 任何命中都要額外 log₂E_k bit 去判別（計入 T2c）。
  G3  1% 窗或池覆蓋率不得作證據（M26 docs/06 §三）——本 script 唔用。
  G4  C0 之 μ/e、τ/μ 之 dev/(3σ) 必須重現 M26 docs/06 §二（1315.1／7.3；容差 0.5%）——閘。
  G5  C4 以「γ 對 × k∈[−66,66]」解析枚舉（103,873 點）＋ 重數卷積，唔用 50,864² 對。
自審：
  S1  M ≤ 2000 之候選另做 naive 全對枚舉，與 searchsorted 法比對 dev_min（相對差 ≤ 1e−12）
  S2  C0 之 E(μ/e) 應為 0（M26：全池最接近點仍差 1315σ）

執行：/usr/bin/python3 scripts/02_achievability.py
輸出：data/02_achievability.json、logs/02.txt
"""
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")
LIB = os.path.join(DATA, "01_carrier_library.json")

MASS = {"u": 0.00216, "d": 0.00467, "s": 0.0934, "c": 1.27, "b": 4.18, "t": 172.69,
        "e": 0.00051099895, "mu": 0.1056583755, "tau": 1.77686}
SIG = {"u": 0.07 / 1.645 / 2.16, "d": 0.07 / 1.645 / 4.70, "s": 0.8 / 1.645 / 93.5,
       "c": 0.0028 / 1.2730, "b": 0.004 / 4.183, "t": 0.30 / 172.69,
       "e": 1.5e-13 / 0.51099895, "mu": 2.3e-6 / 105.6583755, "tau": 0.09 / 1776.93}
R8 = [("t", "u"), ("tau", "e"), ("b", "u"), ("c", "u"), ("mu", "e"), ("b", "s"), ("tau", "mu"), ("t", "c")]
R9 = R8 + [("s", "d")]
LOGP = math.log((1 + math.sqrt(5)) / 2)

checks = []


def chk(cid, cond, detail):
    checks.append({"id": cid, "pass": bool(cond), "detail": detail})
    print(f"  [{'PASS' if cond else 'FAIL'}] {cid}: {detail}")


def ratio_target(h, l):
    R = MASS[h] / MASS[l]
    s = math.sqrt(SIG[h] ** 2 + SIG[l] ** 2)
    return R, s, math.log(R)


def pair_scan(s, t, w):
    """s = sorted log-spectrum (np.float64)；回 (dev_min, E)
       dev = |exp(d)−1|，d = s_i − s_j − t；視窗 dev ≤ w（w = 3σ_rel）"""
    M = s.size
    q = s + t                                  # 對每個 i，要找 s_j ≈ s_i + t（使 d = s_j − s_i − t ≈ 0）
    pos = np.searchsorted(s, q)
    best = np.inf
    for off in (-2, -1, 0, 1, 2):
        p = np.clip(pos + off, 0, M - 1)
        d = s[p] - q
        # 排除 j == i（d == −t 且 i==p）
        same = (p == np.arange(M))
        dev = np.abs(np.expm1(d))
        if same.any():
            dev = np.where(same, np.inf, dev)
        m = dev.min()
        if m < best:
            best = m
    # E：窗內對數（用 dev ≤ w ⟺ |d| ≤ log1p(w) 對 d>0；對 d<0 ⟹ |expm1(d)| ≤ w ⟺ −d ≤ −log1p(−w)）
    dpos = math.log1p(w)          # d ≥ 0 邊界：|e^d−1| ≤ w ⟹ d ≤ log(1+w)
    dneg = math.log1p(-w)         # d < 0 邊界：|1−e^d| ≤ w ⟹ d ≥ log(1−w)（負數）
    lo = np.searchsorted(s, q + dneg, "left")
    hi = np.searchsorted(s, q + dpos, "right")
    cnt = int((hi - lo).sum())
    # 減去自配（i==j 落窗 ⟺ |e^{−t}−1| ≤ w，一般唔會，但照扣）
    idx = np.arange(M)
    self_in = int(np.count_nonzero((idx >= lo) & (idx < hi)))
    return float(best), int(cnt - self_in)


def naive_dev(s, t):
    """naive 全對（僅用於 M ≤ 2000 之自審）"""
    M = s.size
    best = np.inf
    for i in range(M):
        d = np.abs(np.expm1(s - s[i] - t))
        d[i] = np.inf
        best = min(best, float(d.min()))
    return best


def carrier_logs_from_lib(lib, key):
    """重建候選譜（與 scripts/01 同一構造；獨立重寫，避免 import 上游 script）"""
    NDL = 291.5
    lg = [math.log(4 * math.sin(math.pi * n / 88) ** 2) for n in range(1, 45)]
    lm = [(NDL - m) * LOGP for m in range(34)]
    if key == "C0":
        return np.array(sorted(x + y for x in lg for y in lm))
    if key == "C1":
        return np.array(sorted(max(a, b) + math.log1p(math.exp(-abs(a - b))) for a in lg for b in lm))
    if key == "C2":
        return np.array(sorted(max(lm[m], lm[m2]) + math.log1p(math.exp(-abs(lm[m] - lm[m2])))
                               for m in range(34) for m2 in range(m, 34)))
    if key == "C3":
        g = [4 * math.sin(math.pi * n / 88) ** 2 for n in range(1, 45)]
        return np.array(sorted(math.log(g[i] + g[j]) for i in range(44) for j in range(i, 44)))
    if key == "C5":
        g = [4 * math.sin(math.pi * n / 88) ** 2 for n in range(1, 45)]
        return np.array(sorted(math.log(g[n - 1]) for n in (1, 2, 3, 4, 5, 7, 9, 11, 13)))
    if key == "C6":
        g = [4 * math.sin(math.pi * n / 88) ** 2 for n in range(1, 45)]
        return np.array(sorted(math.log(g[n - 1]) + y for n in (1, 2, 3, 4, 5, 7, 9, 11, 13) for y in lm))
    if key == "C8":
        return np.array(sorted(math.log(4 * math.sin(math.pi * n / 90) ** 2) for n in range(1, 45)))
    if key == "C10":
        return 0.5 * carrier_logs_from_lib(lib, "C0")
    if key == "C11":
        return 0.5 * carrier_logs_from_lib(lib, "C2")
    raise KeyError(key)


def c4_scan(t, w):
    """C4：{logγ_a − logγ_b + k logφ}, |k| ≤ 66；重數 mult(L)·c(k)
       mult(L)：該 logγ 差之 γ 對數；c(k)：m1+m2−(m3+m4)=k 之有序四元組數（m∈0..33）"""
    g = [4 * math.sin(math.pi * n / 88) ** 2 for n in range(1, 45)]
    lg = [math.log(x) for x in g]
    # γ 差重數
    pairmult = {}
    for i in range(44):
        for j in range(44):
            if i == j:
                continue
            L = lg[i] - lg[j]
            key = round(L, 12)
            pairmult[key] = pairmult.get(key, 0) + 1
    # 卷積 c(k)：sum of two uniforms on 0..33
    c1 = [1] * 34
    c2 = [0] * 67
    for i in range(34):
        for j in range(34):
            c2[i + j] += 1
    csum = {}
    for a in range(67):
        for b in range(67):
            csum[a - b] = csum.get(a - b, 0) + c2[a] * c2[b]
    best = (math.inf, None)
    E = 0
    wlog_p = math.log1p(w)
    wlog_n = math.log1p(-w)
    for L, m in pairmult.items():
        for k in range(-66, 67):
            r = L + k * LOGP - t
            dev = abs(math.expm1(r))
            if dev < best[0]:
                best = (dev, {"L": L, "gamma_pair_mult": m, "k": k})
            if wlog_n <= r <= wlog_p:
                E += m * csum.get(k, 0)
    return best[0], E, best[1]


def main():
    lib = json.load(open(LIB, encoding="utf-8"))["library"]
    print("=" * 100)
    print("M36 scripts/02 — T3 可證偽：可達集下界 ＋ 判別密度")
    print("=" * 100)
    print(f"{'carrier':>7} {'ratio':>7} {'dev':>12} {'3σ':>11} {'dev/3σ':>8} {'E_k':>8} {'bits':>6} 判")

    out = {}
    for key in ["C0", "C1", "C2", "C4", "C6", "C10", "C11"]:
        s = None if key == "C4" else carrier_logs_from_lib(lib, key)
        rows = []
        seq = [(f"{h}/{l}", h, l, (f"{h}/{l}" in [f"{a}/{b}" for a, b in R8])) for h, l in R9]
        for label, h, l, in_r8 in seq:
            R, srel, t = ratio_target(h, l)
            w = 3 * srel
            if key == "C4":
                dev, E, info = c4_scan(t, w)
            else:
                dev, E = pair_scan(s, t, w)
                info = None
            bits = math.log2(E) if E >= 1 else 0.0
            ok = dev <= w
            rows.append({"ratio": label, "dev": dev, "three_sigma": w, "dev_over_3sigma": dev / w,
                         "E": E, "bits": bits, "pass": bool(ok), "in_R8": in_r8, "info": info})
            print(f"{key:>7} {label:>7} {dev:12.4e} {w:11.3e} {dev/w:8.3f} {E:>8d} {bits:6.2f} "
                  f"{'✅' if ok else '🔴'}")
        n8 = sum(r["pass"] for r in rows if r["in_R8"])
        n9 = sum(r["pass"] for r in rows)
        maxE = max(r["E"] for r in rows)
        out[key] = {"rows": rows, "pass_R8": n8, "pass_R9": n9, "max_E": maxE,
                    "bits_total": sum(r["bits"] for r in rows)}
        print(f"  ⟹ {key}: R8 {n8}/8｜R9 {n9}/9｜max E_k = {maxE}｜Σ bits = {out[key]['bits_total']:.2f}")
        print()

    # ---- 閘 G4：C0 對 M26 ----
    c0 = {r["ratio"]: r for r in out["C0"]["rows"]}
    chk("G4a", abs(c0["mu/e"]["dev_over_3sigma"] - 1315.0876 / 3) / (1315.0876 / 3) < 5e-3,
        f"C0 μ/e dev/(3σ) = {c0['mu/e']['dev_over_3sigma']:.4f}（M26 438.36）")
    chk("G4b", abs(c0["tau/mu"]["dev_over_3sigma"] - 7.2840931 / 3) / (7.2840931 / 3) < 5e-3,
        f"C0 τ/μ dev/(3σ) = {c0['tau/mu']['dev_over_3sigma']:.4f}（M26 2.4280）")

    # ---- 自審 S1 ----
    for key in ["C2", "C6"]:
        s = carrier_logs_from_lib(lib, key)
        for label, h, l in [("mu/e", "mu", "e"), ("tau/mu", "tau", "mu")]:
            R, srel, t = ratio_target(h, l)
            a, _ = pair_scan(s, t, 3 * srel)
            b = naive_dev(s, t)
            chk(f"S1.{key}.{label}", abs(a - b) <= 1e-12 * max(1.0, abs(b)),
                f"searchsorted {a:.6e} vs naive {b:.6e}")

    chk("S2", c0["mu/e"]["E"] == 0, f"C0 μ/e 窗內態對數 E = {c0['mu/e']['E']}（M26：全池最近點仍差 1315σ）")

    # ---- 自審 S3：E 之 naive 對照（E 曾在首版有符號 bug，故獨立核）----
    def naive_E(s, t, w):
        c = 0
        for i in range(s.size):
            d = s - s[i] - t
            c += int(np.count_nonzero(np.abs(np.expm1(d)) <= w))
            if abs(math.expm1(-t)) <= w:
                c -= 1
        return c

    for key in ["C0", "C2", "C6"]:
        s = carrier_logs_from_lib(lib, key)
        for label, h, l in [("t/u", "t", "u"), ("mu/e", "mu", "e")]:
            R, srel, t = ratio_target(h, l)
            _, E = pair_scan(s, t, 3 * srel)
            En = naive_E(s, t, 3 * srel)
            chk(f"S3.{key}.{label}", E == En, f"searchsorted E={E} vs naive E={En}")

    # ---- 匯總 ----
    print("\n[匯總]")
    for k, v in out.items():
        print(f"  {k:>4}: R8 {v['pass_R8']}/8｜R9 {v['pass_R9']}/9｜max E {v['max_E']:>6}｜Σbits {v['bits_total']:.2f}")
    npass = sum(1 for c in checks if c["pass"])
    print("\n" + "=" * 100)
    print(f"RESULT {npass}/{len(checks)} PASS")
    print("=" * 100)
    json.dump({"script": "02_achievability.py", "out": out, "checks": checks,
               "n_pass": npass, "n_total": len(checks),
               "verdict": "PASS" if npass == len(checks) else "FAIL"},
              open(os.path.join(DATA, "02_achievability.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    print("[OUT] data/02_achievability.json")
    sys.exit(0 if npass == len(checks) else 1)


if __name__ == "__main__":
    main()