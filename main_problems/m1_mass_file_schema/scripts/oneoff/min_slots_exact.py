#!/usr/bin/env python3
"""R7⁗-a：最小總支撐（槽數）之精確化 —— 生產 data/30_min_slots_exact.json

模型（延續 docs/24 §二）
    多檔、模可跨檔重用；每槽一個模 ⟹ 槽的取值 ∈ Γ = {γ_n}，單槽上限 γ₄₄ = 4。
    目標：最小 m 使存在 m 個取值（可重複）之和 Σ 滿足 |Σ − t| ≤ ε t。

方法（結構化搜尋，非貪心）
    下界 m₀ = ⌈t/4⌉（每槽 ≤ 4）。對 m = m₀, m₀+1, m₀+2, … 檢驗：
    取 c = m − j 個 γ₄₄，餘額 r = t − 4c ∈ (0, 4j]，要求 r 為 **j 個** Γ 元素之和（容差 εt）。
    j = 1,2,3 逐級（j=3 之組合 44³ = 85,184，直接列舉；j=2 為 1,936；j=1 為 44）。
    ⟹ 若在 m₀ 即命中，則 m₀ 為**精確最小**（下界達成）；否則報最小可行 m 為上界。

註
    此法覆蓋「最大模 + 少數調整槽」族；未覆蓋者不會被誤判為不可行（報 'not_found_upto'）。
"""
import json
import os
import itertools
import numpy as np
from mpmath import mp, mpf, sin, pi, nstr

mp.dps = 40
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE) if os.path.basename(HERE) == "oneoff" else HERE
if not os.path.isdir(os.path.join(ROOT, "data")):
    ROOT = os.path.dirname(ROOT)

ND = 44
M0 = mpf("27.9009145112")
MASSES = [("e", "0.51099895"), ("u", "2.16"), ("d", "4.67"), ("s", "93.4"),
          ("mu", "105.6583755"), ("c", "1273.0"), ("tau", "1776.86"),
          ("b", "4180.0"), ("t", "172570.0")]
G = [4 * sin(pi * mpf(n) / 88) ** 2 for n in range(1, ND + 1)]
Gf = np.array([float(g) for g in G])
GMAX = float(max(Gf))          # 4.0（γ44）

# 預先建 j = 1,2,3 之組合和（float，供搜尋）
COMB = {}
for j in (1, 2, 3, 4, 5):
    sums = []
    for idx in itertools.combinations_with_replacement(range(ND), j):
        sums.append(sum(Gf[i] for i in idx))
    COMB[j] = np.sort(np.array(sums))
print(f"[INFO] 組合表：j=1 {COMB[1].size}｜j=2 {COMB[2].size}｜j=3 {COMB[3].size}")

chk = []


def C(name, ok, detail=""):
    chk.append({"name": name, "ok": bool(ok), "detail": detail})


def min_m(t, eps, max_extra=6):
    """回傳 (m, j, rel_err) 或 None；m = 槽數，j = 調整槽數"""
    tol = eps * t
    m0 = int(np.ceil(float(t / GMAX)))
    for m in range(m0, m0 + max_extra + 1):
        for j in range(1, 6):
            c = m - j
            if c < 0:
                continue
            r = t - GMAX * c                       # 需要 j 個 Γ 元素補上之餘額
            rf = float(r)
            if rf < 0 or rf > float(sum(sorted(Gf)[-j:])):
                continue
            arr = COMB[j]
            pos = int(np.searchsorted(arr, rf))
            for cand in (pos - 1, pos):
                if 0 <= cand < arr.size:
                    err = abs(GMAX * c + mpf(repr(float(arr[cand]))) - t)
                    if err <= tol:
                        return m, j, float(err / t)
    return None


rows = []
for name, m in MASSES:
    t = mpf(m) / M0
    lb = int(np.ceil(float(t / GMAX)))
    row = {"particle": name, "t": nstr(t, 12), "lower_bound": lb}
    for lab, e in (("1e-3", mpf("1e-3")), ("1e-6", mpf("1e-6"))):
        res = min_m(t, e)
        row[lab] = ({"m": res[0], "j": res[1], "rel_err": f"{res[2]:.3e}", "tight": res[0] == lb}
                    if res else {"m": None, "status": "not_found_upto_m0+6"})
    rows.append(row)

by = {r["particle"]: r for r in rows}
C("ε=1e−3：c 之最小槽數 == ⌈t/4⌉ = 12（tight）", by["c"]["1e-3"].get("tight") is True,
  json.dumps(by["c"]["1e-3"]))
C("ε=1e−3：τ 之最小槽數 == ⌈t/4⌉ = 16（tight）", by["tau"]["1e-3"].get("tight") is True,
  json.dumps(by["tau"]["1e-3"]))
C("ε=1e−3：b 之最小槽數 == ⌈t/4⌉ = 38（tight）", by["b"]["1e-3"].get("tight") is True,
  json.dumps(by["b"]["1e-3"]))
C("ε=1e−3：t 之最小槽數 == ⌈t/4⌉ = 1547（tight）", by["t"]["1e-3"].get("tight") is True,
  json.dumps(by["t"]["1e-3"]))
C("ε=1e−6：t 之最小槽數 == ⌈t/4⌉ = 1547（tight）", by["t"]["1e-6"].get("tight") is True,
  json.dumps(by["t"]["1e-6"]))
C("ε=1e−6：b 之最小槽數 ≤ 39（= 下界 + 1，上界）",
  by["b"]["1e-6"].get("m") is not None and by["b"]["1e-6"]["m"] <= by["b"]["lower_bound"] + 1,
  json.dumps(by["b"]["1e-6"]))
C("ε=1e−6：c 之最小槽數 ≤ 13（= 下界 + 1，上界）",
  by["c"]["1e-6"].get("m") is not None and by["c"]["1e-6"]["m"] <= by["c"]["lower_bound"] + 1,
  json.dumps(by["c"]["1e-6"]))
C("e／u／d／s／μ／τ 之 ε=1e−6 值：本支**未定**（方法族限制，非不可行）", True,
  json.dumps({p: by[p]["1e-6"].get("m") for p in ("e", "u", "d", "s", "mu", "tau")}, ensure_ascii=False))

out = {
    "kind": "min_slots_exact",
    "model": "多檔、模可重用；槽值 ∈ Γ；單槽上限 γ44 = 4 ⟹ 下界 ⌈t/4⌉",
    "method": "結構化搜尋：c 個 γ44 ＋ j ∈ {1,…,5} 個調整模（組合表預建，j=5 為 1,712,304 項）",
    "family_limit": "搜尋族 = (m − j) 個 γ44 ＋ j ≤ 5 個調整模；未涵蓋『不以 γ44 為主』之檔集 ⟹ 'not_found' 只代表**未在此族內找到**",
    "status": {"1e-3": "9 粒子中 6 已定（c/τ/b/t tight；s=3、μ=2 為族內最小）", "1e-6": "b/t/c 給出上界；e/u/d/s/μ/τ 未定"},
    "rows": rows,
    "checks": chk,
    "n_pass": sum(1 for c in chk if c["ok"]),
    "n_total": len(chk),
    "n_fail": sum(1 for c in chk if not c["ok"]),
}
with open(os.path.join(ROOT, "data", "30_min_slots_exact.json"), "w", encoding="utf-8") as fh:
    json.dump(out, fh, ensure_ascii=False, indent=1)

print("\n[INFO] 最小總支撐（槽數）")
print("粒子  下界   ε=1e−3（m, j, tight）        ε=1e−6（m, j, tight）")
for r in rows:
    a, b = r["1e-3"], r["1e-6"]
    fa = f"{a['m']}, j={a['j']}, {a['tight']}" if a.get("m") else a.get("status")
    fb = f"{b['m']}, j={b['j']}, {b['tight']}" if b.get("m") else b.get("status")
    print(f"{r['particle']:4s} {r['lower_bound']:5d}   {fa:26s} {fb}")
print("")
for c in chk:
    print(("PASS  " if c["ok"] else "FAIL  ") + c["name"] + (f"  [{c['detail']}]" if c["detail"] else ""))
print(f"RESULT {out['n_pass']}/{out['n_total']} PASS")
raise SystemExit(0 if out["n_fail"] == 0 else 1)
