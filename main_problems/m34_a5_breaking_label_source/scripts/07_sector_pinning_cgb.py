#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
M34 / scripts/07 — ℓ-分量審計：上游「三釘層」二讀並存 ＋ 釘層版 CGB（最有利讀法）
==============================================================================

動機
----
第一／二輪只攻 n-分量（44 模式）。但 label→(n,ℓ) 之 ℓ-分量若已由已註冊結構釘死，
則「授予最大結構信用」之 CGB 應以**釘層池**重算，唔可以沿用 126,831 完備池。
本輪同時審計上游釘層是否良定義。

預註冊判據（跑前凍結）
----------------------
P1  verbatim 三源抄實（P10 `docs/00` §3／§6／§關鍵洞見 ＋ register O38 發還）：
    必須同時命中「ℓ=11/33」與「ℓ=7/14」兩種讀法 ⟹ 二讀並存係**機械事實**（非筆誤推測）。
P2  sector 分類（SM 標籤 → 3 sector）寫死；**任何 8 比之中，跨 sector 者 = b/u（1/8）**。
    若跨 sector 比數 ≠ 1 ⟹ FAIL（分類錯，全輪作廢）。
P3  釘層池（每 sector 單一 ℓ）：同 sector 比 ⟹ Δℓ = 0；跨 sector 比 ⟹ Δℓ ∈ {±Δℓ_sector}。
    兩種讀法（0/11/33 與 0/7/14）都要計；Δℓ_sector 分別 = 11 與 7。
P4  **判死判準**：兩種讀法下，3σ 被排除之比數皆 ≥ 2 ⟹ 釘層 CGB 仍空 ⟹ 「有釘層就救得返」否。
P5  自由度：釘層後只剩 n（每 sector 3 標籤 → C(44,3)·3! = 79,464）；
    報 3 sector 聯合 bits，並與未釘層 P(1496,9) bits 對照（須嚴格更小、但仍 > 0）。
P6  讀法獨立性：兩種讀法之排除集合相同 ⟹ 結論不依賴二讀之裁決（可先判、後裁）。

執行：/usr/bin/python3 -u scripts/07_sector_pinning_cgb.py
輸出：data/07_sector_pinning.json
"""
import json
import math
import os
import sys

import mpmath as mp
import numpy as np

mp.mp.dps = 40

HERE = os.path.dirname(os.path.abspath(__file__))
M34 = os.path.dirname(HERE)
DATA = os.path.join(M34, "data")
V10 = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(M34))),
                   "IDCM-v10.0--It-From-Beat")
P10DOC = os.path.join(V10, "main_problems", "p10_ktree_structure",
                      "docs", "00_33level_structure.md")
REG = "/home/wsl/Projects/IDCM-Original/problem_register/register.jsonl"

PASS = 0
FAIL = 0


def chk(tag, cond, detail=""):
    global PASS, FAIL
    if cond:
        PASS += 1
        print(f"PASS {tag} {detail}")
    else:
        FAIL += 1
        print(f"FAIL {tag} {detail}")


LOGPHI = float(mp.log((1 + mp.sqrt(5)) / 2))
MASS = {"u": "0.00216", "d": "0.00467", "s": "0.0934", "c": "1.27", "b": "4.18",
        "t": "172.69", "e": "0.00051099895", "mu": "0.1056583755", "tau": "1.77686"}
SIG = {"u": 0.07 / 1.645 / 2.16, "d": 0.07 / 1.645 / 4.70, "s": 0.8 / 1.645 / 93.5,
       "c": 0.0028 / 1.2730, "b": 0.004 / 4.183, "t": 0.30 / 172.69,
       "e": 1.5e-13 / 0.51099895, "mu": 2.3e-6 / 105.6583755, "tau": 0.09 / 1776.93}
RATIOS = [("t", "u"), ("tau", "e"), ("b", "u"), ("c", "u"),
          ("mu", "e"), ("b", "s"), ("tau", "mu"), ("t", "c")]
SECTOR = {"u": "up", "c": "up", "t": "up",
          "d": "down", "s": "down", "b": "down",
          "e": "lep", "mu": "lep", "tau": "lep"}
# 兩種讀法之 sector ℓ
READINGS = {"R1_P10§3": {"up": 0, "down": 11, "lep": 33},
            "R2_P10§6+register": {"up": 0, "down": 7, "lep": 14}}

NRING, ND = 88, 44
gam = np.array([float(4 * mp.sin(mp.pi * n / NRING) ** 2) for n in range(1, ND + 1)])
logg = np.log(gam)
PAIRS = [(a, b) for a in range(ND) for b in range(a + 1, ND)]
LR = np.array([logg[b] - logg[a] for a, b in PAIRS])       # 946 個純 γ 比


def main():
    print("=" * 100)
    print("M34 scripts/07 — ℓ-分量：上游釘層二讀審計 ＋ 釘層版 CGB")
    print("=" * 100)

    # ---------------- P1 verbatim ----------------
    txt = open(P10DOC, encoding="utf-8").read()
    regtxt = open(REG, encoding="utf-8").read()
    q1 = "IR 邊界 (ℓ=33)"
    q2 = "IR pinned (ℓ=14, M−2L₄=19)"
    q3 = "33 層只有 3 層 pinned (ℓ=0/7/14)"
    for tag, q, src in (("P1.a ℓ=33 讀法", q1, txt), ("P1.b ℓ=14 讀法", q2, txt),
                        ("P1.c register 側 ℓ=0/7/14", q3, regtxt)):
        hit = q in src
        line = src[:src.find(q)].count("\n") + 1 if hit else None
        chk(tag, hit, f"@{line}" if hit else "NOT FOUND")
    chk("P1.d 二讀並存（機械事實）", (q1 in txt) and (q2 in txt) and (q3 in regtxt),
        "P10 §3 = 0/11/33；P10 §6+洞見+register = 0/7/14")
    # 另外抄 §3 之 k_u / k_l 錨句
    chk("P1.e §3 之 pinned 句", ("Up pinned: k_u = 33β" in txt) and
        ("Lepton pinned: k_l = 19β" in txt), "Up@UV、Lepton@IR 之 k 值一致")

    # ---------------- P2 sector 分類 ----------------
    kinds = {}
    for h, l in RATIOS:
        kinds[f"{h}/{l}"] = "intra" if SECTOR[h] == SECTOR[l] else "cross"
    n_cross = sum(1 for v in kinds.values() if v == "cross")
    print(f"  8 比之 sector 分類：{kinds}")
    chk("P2 跨 sector 比 = 1（b/u）", n_cross == 1 and kinds["b/u"] == "cross",
        f"cross = {n_cross}：[{ [k for k,v in kinds.items() if v=='cross'] }]")

    # ---------------- P3/P4 釘層池 ----------------
    results = {}
    for rname, L in READINGS.items():
        d_sec = abs(L["down"] - L["up"])
        rows = []
        n_excl = 0
        for h, l in RATIOS:
            tgt = float(mp.log(mp.mpf(MASS[h]) / mp.mpf(MASS[l])))
            srel = float(np.hypot(SIG[h], SIG[l]))
            if kinds[f"{h}/{l}"] == "intra":
                pool = LR.copy()                       # Δℓ = 0
            else:
                pool = np.concatenate([LR + s * d_sec * LOGPHI for s in (1.0, -1.0)])
            dev = float(np.abs(pool - tgt).min())
            ex = dev > 3 * srel
            n_excl += int(ex)
            rows.append({"ratio": f"{h}/{l}", "kind": kinds[f"{h}/{l}"],
                         "pool_n": int(pool.size), "best_dev": dev,
                         "z": dev / srel, "excluded": bool(ex)})
        print(f"\n  [{rname}] Δℓ_sector = {d_sec}")
        for r in rows:
            print(f"    {r['ratio']:>8} {r['kind']:>5} pool={r['pool_n']:>4} "
                  f"best={r['best_dev']:.3e} z={r['z']:>9.1f} "
                  f"{'🔴' if r['excluded'] else '🟡'}")
        print(f"    3σ 排除 = {n_excl}/8")
        results[rname] = {"delta_ell_sector": d_sec, "rows": rows,
                          "n_excluded": n_excl}
        chk(f"P4[{rname}] 排除 ≥ 2", n_excl >= 2, f"{n_excl}/8")

    # ---------------- P6 讀法獨立 ----------------
    ex1 = sorted(r["ratio"] for r in results["R1_P10§3"]["rows"] if r["excluded"])
    ex2 = sorted(r["ratio"] for r in results["R2_P10§6+register"]["rows"] if r["excluded"])
    chk("P6 排除集合與讀法無關", ex1 == ex2, f"R1={ex1}｜R2={ex2}")

    # ---------------- P5 自由度 ----------------
    per_sector = math.comb(44, 3) * math.factorial(3)
    total = per_sector ** 3
    b_pinned = math.log2(total)
    # 未釘層：9 標籤 → 1496 態單射
    NS = 1496
    perm9 = math.perm(NS, 9)
    b_free = math.log2(perm9)
    print(f"\n  釘層後：每 sector {per_sector:,}｜3 sector = {total:,} ⟹ {b_pinned:.4f} bit")
    print(f"  未釘層：P(1496,9) = {perm9:.3e} ⟹ {b_free:.4f} bit")
    chk("P5 釘層嚴格減自由度但仍 > 0", b_pinned < b_free and b_pinned > 0,
        f"{b_pinned:.3f} < {b_free:.3f}；剩 {b_pinned:.3f} bit")

    # ---------------- 天花板（後驗追加，明文標記） ----------------
    # 觸發：P4 揭出 t/u、τ/e 之 best dev = 4.624／1.488（遠大於其他比，非密度現象）
    print("\n[天花板 後驗] Δℓ = 0 之比值上限")
    ceil_ratio = 4.0 / float(gam[0])
    ceil_log = math.log(ceil_ratio)
    print(f"    γ_44/γ_1 = {ceil_ratio:.6f}｜log = {ceil_log:.6f}｜log₁₀ = {math.log10(ceil_ratio):.5f} dex")
    for h, l in (("t", "u"), ("tau", "e")):
        tgt = float(mp.log(mp.mpf(MASS[h]) / mp.mpf(MASS[l])))
        print(f"    {h}/{l}：log R = {tgt:.6f} ⟹ 超界 {tgt - ceil_log:.6f} dex")
    tu_excess = float(mp.log(mp.mpf(MASS["t"]) / mp.mpf(MASS["u"]))) - ceil_log
    te_excess = float(mp.log(mp.mpf(MASS["tau"]) / mp.mpf(MASS["e"]))) - ceil_log
    chk("P7[後驗] 天花板判死 = t/u、τ/e 皆超界 > 1 dex", tu_excess > 1 and te_excess > 1,
        f"{tu_excess:.4f}／{te_excess:.4f} dex ⟹ Δℓ=0 原理上不可達")

    out = {"readings": results,
           "verbatim": {"p10_doc": P10DOC, "register": REG},
           "freedom": {"per_sector": per_sector, "total_pinned": str(total),
                       "bits_pinned": round(b_pinned, 6),
                       "perm_1496_9": str(perm9), "bits_unpinned": round(b_free, 6)},
           "sector_kind": kinds}
    out["checks"] = {"n_pass": PASS, "n_total": PASS + FAIL, "n_fail": FAIL}
    json.dump(out, open(os.path.join(DATA, "07_sector_pinning.json"), "w"),
              ensure_ascii=False, indent=1)
    print(f"\nRESULT 07 ℓ分量  {PASS}/{PASS+FAIL} PASS  {FAIL} FAIL")
    return 0 if FAIL == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
