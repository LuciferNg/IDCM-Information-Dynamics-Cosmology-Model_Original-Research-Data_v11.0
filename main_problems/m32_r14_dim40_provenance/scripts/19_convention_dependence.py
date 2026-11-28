#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""19 — 約定依賴性檢定：只改 N_modes，不改 δ 之定義（預言凍結於 docs/16）

判準（docs/16 §三）：
  Q1  (m=45, N=22) ⟹ δ = 22（C=0 ⟹ 上限）
  Q2  (m=90, N=45) ⟹ |δ − 22| ≤ 3
  Q3  (m=60, N=30) ⟹ δ < 30
  Q4  全中 ⟹ δ 由【關係格 + N 上限】決定；否則屬約定量
"""
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, "scripts"))
import lib_offsets as O          # noqa: E402

OUT = os.path.join(HERE, "data")
CASES = [(45, 22), (45, 44), (60, 30), (60, 44), (90, 45), (90, 44), (88, 44)]


def relations_in(m, n):
    r1 = r2 = 0
    for a in range(1, n + 1):
        for b in range(a + 1, n + 1):
            if (b - a) % m == 0 or (b + a) % m == 0:
                r1 += 1
            if m % 2 == 0 and (a + b - m // 2) % m == 0:
                r2 += 1
    return r1, r2


print("=" * 78)
print("M32/19 — 約定依賴性：只改 N_modes")
print("=" * 78)
res = {"cases": {}, "gates": []}
for m, n in CASES:
    t0 = time.time()
    dvec, _d, _cert = O.offsets(m, n)
    cnt, _g = O.distinct_count(dvec)
    r1, r2 = relations_in(m, n)
    res["cases"][f"{m}_{n}"] = {"m": m, "N": n, "distinct": cnt, "r1": r1, "r2": r2,
                                "C": r1 + r2, "seconds": round(time.time() - t0, 1)}
    print(f"  m = {m:<4} N = {n:<3} ｜R1 {r1:<3} R2 {r2:<3}（C {r1+r2:<3}）"
          f"⟹ distinct δ = {cnt:<3}（上限 N = {n}）[{time.time()-t0:.1f}s]")

fail = 0


def gate(name, cond, detail=""):
    """機器正確性閘（FAIL ⟹ 腳本壞 ⟹ exit 1）"""
    global fail
    if not cond:
        fail += 1
    res["gates"].append({"name": name, "kind": "machine", "pass": bool(cond), "detail": detail})
    print(("  [PASS] " if cond else "  [FAIL] ") + name + (f"  {detail}" if detail else ""))


def pred(name, cond, detail=""):
    """預言檢定（FAIL 係結果，非腳本壞；不影響 exit code）"""
    res["gates"].append({"name": name, "kind": "prediction", "pass": bool(cond), "detail": detail})
    print(("  [預言中] " if cond else "  [預言否] ") + name + (f"  {detail}" if detail else ""))


c = res["cases"]
# 機器閘：N=44 須復現已知 δ（δ 機械未被我改壞）
gate("M1 機器自檢：N=44 之 δ 復現 22（m90）／28（m88）／20（m45）／18（m60）",
     (c["90_44"]["distinct"], c["88_44"]["distinct"], c["45_44"]["distinct"],
      c["60_44"]["distinct"]) == (22, 28, 20, 18),
     str({k: c[f"{k}_44"]["distinct"] for k in (90, 88, 45, 60)}))
pred("Q1 (45, N=22) δ = 22（C=0 ⟹ 上限）", c["45_22"]["distinct"] == 22,
     f"got={c['45_22']['distinct']}｜C={c['45_22']['C']}")
pred("Q2 (90, N=45) |δ − 22| ≤ 3", abs(c["90_45"]["distinct"] - 22) <= 3,
     f"got={c['90_45']['distinct']}｜C={c['90_45']['C']}（N=44 時 C 亦 22）")
pred("Q3 (60, N=30) δ < 30", c["60_30"]["distinct"] < 30,
     f"got={c['60_30']['distinct']}｜C={c['60_30']['C']}")

print("-" * 78)
print("  對照（同鏈不同 N）")
for m in (45, 60, 90):
    a = c[f"{m}_44"]["distinct"]
    nb = [n for (mm, n) in CASES if mm == m and n != 44]
    for n in nb:
        b = c[f"{m}_{n}"]["distinct"]
        print(f"    m {m:<3}：N=44 → δ {a}｜N={n} → δ {b}（Δ = {b - a:+d}；上限比 "
              f"{a}/44 = {a/44:.2f} vs {b}/{n} = {b/n:.2f}）")

res["gate_fail"] = fail
with open(os.path.join(OUT, "19_convention_dependence.json"), "w", encoding="utf-8") as fh:
    json.dump(res, fh, ensure_ascii=False, indent=1)
print(f"  data/19_convention_dependence.json ｜ FAIL = {fail}")
sys.exit(0 if fail == 0 else 1)
