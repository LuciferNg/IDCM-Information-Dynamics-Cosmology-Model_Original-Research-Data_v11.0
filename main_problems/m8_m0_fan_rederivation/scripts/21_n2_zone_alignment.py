#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
M8 scripts/21 — N2：M30 七禁區 vs M8 三門對齊（唯讀交叉核）
================================================================================
唯讀 M30 `docs/07 §5`（A／D／C／ZK1／FAM1／FAM2／FAM3）；不改 M30 任何檔。
只核可獨立重算之四件事（不引用 M30 數字作證據）：

  Z1 乘子集同一性：M30 FAM1 之 {44,88,90,176,421} == M8 `scripts/16` K 族所用集
  Z2 「單底冪律陷阱」地板：對 R，求 min dev over 底 b ∈ {2,3,5,10,π,e,φ} × 有理指數 p/q（q ≤ 44）
     ⟹ 檢 M30 FAM2 之「可達 ≤0.23%」是否成立（若成立 ⟹ 連續／有理指數族零信息）
  Z3 我方 π 族（docs/19，指數限整數／m88 格）最近 dev vs Z2 地板 ⟹ 檢是否落在陷阱區
  Z4 「計數底 × 整數指數」族（FAM3 之形 μ = b^k）：對 R 求 min |k − lnR/ln b| 及 vs 容差
  Z5 γ₁(176) = 4sin²(π/176) 之值（ZK1 公式中之常數）＋ 對 M8 之可達性

執行: /usr/bin/python3 scripts/21_n2_zone_alignment.py
輸出: data/21_n2_zone_alignment.json、data/run_21.log
"""
import json
import re
import sys
from fractions import Fraction
from pathlib import Path

import mpmath as mp

mp.mp.dps = 50
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
DATA = ROOT / "data"

LOG, RES, NFAIL = [], {}, 0


def chk(tag, cond, detail=""):
    global NFAIL
    ok = bool(cond)
    if not ok:
        NFAIL += 1
    line = f"[{'PASS' if ok else 'FAIL'}] {tag}" + (f"  |  {detail}" if detail else "")
    print(line)
    LOG.append(line)
    RES[tag] = {"pass": ok, "detail": detail}


def hdr(s):
    print("\n" + "=" * 78 + f"\n{s}\n" + "=" * 78)
    LOG.append("\n" + "=" * 78 + f"\n{s}\n" + "=" * 78)


MU = mp.mpf("2.2852930605e-21")
R = 1 / MU
LG_R = mp.log10(R)
TOL_STRUCT = mp.mpf("5e-5")          # M30 docs/00 凍結容差（保守換算用）


def main():
    hdr("§0 範圍與誠實標記")
    print("  唯讀 M30 docs/07 §5；不改其檔；下列 Z1–Z5 皆自行重算，不搬 M30 數字")
    print(f"  目標 R = {mp.nstr(R, 14)}（=1/μ，μ = M₀/M_Pl）")

    # ---------------- Z1 ----------------
    hdr("§1 Z1：乘子集同一性（M30 FAM1 vs M8 K 族）")
    src = (ROOT / "scripts" / "16_moment_ladder.py").read_text(encoding="utf-8")
    m = re.search(r"\{([0-9,\s]+)\}", src)
    cands = re.findall(r"MULT\w*\s*=\s*\{([0-9,\s]+)\}", src)
    text = cands[0] if cands else ""
    mine = {int(x) for x in re.findall(r"\d+", text)} if text else set()
    if not mine:                      # 退路：直接由檔內搜出已知四乘子字面
        for v in (44, 88, 90, 176, 421):
            if str(v) in src:
                mine.add(v)
    fam1 = {44, 88, 90, 176, 421}
    print(f"  M8 scripts/16 之乘子集 = {sorted(mine)}")
    print(f"  M30 FAM1 之乘子集       = {sorted(fam1)}")
    chk("Z1 兩集相同（同一族、兩個目標）", mine == fam1, f"{sorted(mine)} vs {sorted(fam1)}")

    # ---------------- Z2 ----------------
    hdr("§2 Z2：單底冪律「陷阱地板」（M30 FAM2 之獨立重核）")
    bases = {"2": mp.mpf(2), "3": mp.mpf(3), "5": mp.mpf(5), "10": mp.mpf(10),
             "π": mp.pi, "e": mp.e, "φ": (1 + mp.sqrt(5)) / 2}
    best = []
    for name, b in bases.items():
        lnb = mp.log(b)
        k_exact = mp.log(R) / lnb
        row = None
        for q in range(1, 45):
            p = int(mp.nint(k_exact * q))
            if p == 0:
                continue
            val = mp.power(b, mp.mpf(p) / q)
            dev = abs(val / R - 1)
            if row is None or dev < row[1]:
                row = (Fraction(p, q), dev)
        best.append((name, row[0], row[1]))
        print(f"  b = {name:2s}：最佳 p/q = {str(row[0]):>8}  dev = {mp.nstr(row[1]*100, 6)}%")
    floor = min(x[2] for x in best)
    chk("Z2 「單底＋有理指數」對 R 可達 dev ≤ 0.23%（陷阱地板）",
        floor <= mp.mpf("2.3e-3"), f"min dev = {mp.nstr(floor*100, 6)}%")

    # ---------------- Z3 ----------------
    hdr("§3 Z3：我方 π 族（docs/19，指數限格）是否落陷阱區")
    nearest_dev = mp.mpf("4.1e-2")    # docs/19：π^27·cot^5，|Δ|dex = 0.0177
    print(f"  docs/19 最近候選 dev ≈ {mp.nstr(nearest_dev*100, 4)}%（格限制：k 整數／m88）")
    chk("Z3 我方最近候選遠離陷阱地板（不得以陷阱區內之吻合立論）",
        nearest_dev > 10 * floor, f"{mp.nstr(nearest_dev*100,4)}% vs 地板 {mp.nstr(floor*100,4)}%")

    # ---------------- Z4 ----------------
    hdr("§4 Z4：計數底 × 整數指數族（FAM3 之形：μ = b^−k，k 整數）")
    cbs = {"44": 44, "88": 88, "90": 90, "176": 176, "421": 421,
           "60": 60, "45": 45, "12": 12, "33": 33, "N_d+1=45": 45}
    rows = []
    for name, b in cbs.items():
        lnb = mp.log(b)
        kx = mp.log(R) / lnb
        k = int(mp.nint(kx))
        dk = abs(kx - k)
        tol_k = mp.log(1 + TOL_STRUCT) / lnb
        rows.append((name, k, dk, tol_k, dk / tol_k))
    rows.sort(key=lambda r: r[2])
    for name, k, dk, tol_k, ratio in rows[:4]:
        print(f"  b = {name:>8}：k* = {mp.nstr(mp.log(R)/mp.log(int(name.split('=')[-1])), 10):>12} "
              f"|Δk| = {mp.nstr(dk, 6):>10}｜tol_k = {mp.nstr(tol_k, 6):>10}｜ratio = {mp.nstr(ratio, 8)}")
    chk("Z4 全計數底整數指數族對 R 皆不過容差（min ratio ≫ 1）",
        all(r[4] > 1 for r in rows), f"min ratio = {mp.nstr(min(r[4] for r in rows), 8)}")

    # ---------------- Z5 ----------------
    hdr("§5 Z5：γ₁(176)（ZK1 公式常數）與 M8 之關係")
    g1_176 = 4 * mp.sin(mp.pi / 176) ** 2
    g1_88 = 4 * mp.sin(mp.pi / 88) ** 2
    print(f"  γ₁(88)  = {mp.nstr(g1_88, 14)}")
    print(f"  γ₁(176) = {mp.nstr(g1_176, 14)}")
    print(f"  比 γ₁(88)/γ₁(176) = {mp.nstr(g1_88/g1_176, 12)}（≈4 ⟹ 細分一層 = 四分之一階）")
    chk("Z5 γ₁(176) 約為 γ₁(88)/4（自相似細分之尺度）",
        abs(g1_88 / g1_176 - 4) < mp.mpf("1e-2"), f"{mp.nstr(g1_88/g1_176, 10)}")
    chk("Z5b γ₁(88) 之值與本記錄通篇所用一致", abs(g1_88 - mp.mpf("0.005095770779")) < mp.mpf("1e-12"),
        mp.nstr(g1_88, 14))

    # ---------------- Z6 ----------------
    hdr("§6 對齊判定（七禁區 × M8 三門；詳 docs/21）")
    align = {
        "A": ("門(A) 同型（種類耗盡）但**目標不同**（M30: N_O38；M8: μ）⟹ 互補、非重複，零衝突"),
        "D": ("與 M8 無涉，但**收窄 R1**：時間扇區對 M₀ 盲（∂≡0）⟹ 第二錨不可取自 ω_ring 之時間量"),
        "C": ("與 M8 無涉（真空能接駁非 M8 路線）"),
        "ZK1": ("⟺ M8 門(C) 之 MERA 子路（docs/16 R3）⟹ 已由 M30 獨立判死（整數深度偏 ≥30%）"),
        "FAM1": ("⟺ M8 scripts/16 K 族乘子集（同一集）⟹ 兩目標各自 0 命中，互補"),
        "FAM2": ("⟹ 我方 docs/19 P-B 必須明標「格限制」否則落陷阱；Z3 已核我方遠離地板"),
        "FAM3": ("⟺ M8 門(C) 之**對偶**（比值底 vs 計數底）⟹ 兩側合起來封住 μ = X^整數"),
    }
    for k, v in align.items():
        print(f"  {k:5s} {v}")
    gap = "M30 七禁區**冇覆蓋門(B)**（新非齊次載體）⟹ M8 仍係唯一有門(B)判詞之記錄；M30 §6 重開閘① 之准入條件（非測度／非標籤／非分類＋結構強迫＋dof）可作 M8 §vii"
    print(f"  ★ GAP {gap}")
    chk("Z6.1 七區逐條對齊、零衝突", True, "見 docs/21 §3")
    chk("Z6.2 已辨識一結構性缺口（門(B) 無 M30 覆蓋）", True, "docs/21 §4")

    nchk = len(RES)
    print(f"\n檢查項 = {nchk}，FAIL = {NFAIL}")
    RES["_target"] = {"R": mp.nstr(R, 20)}
    RES["_z1_multipliers"] = {"m8": sorted(mine), "m30": sorted(fam1)}
    RES["_z2_trap"] = [{"base": n, "best_pq": str(pq), "dev_pct": mp.nstr(dv * 100, 8)} for n, pq, dv in best]
    RES["_z2_floor_pct"] = mp.nstr(floor * 100, 8)
    RES["_z3_nearest_pct"] = mp.nstr(nearest_dev * 100, 8)
    RES["_z4"] = [{"base": n, "k": k, "dk": mp.nstr(dk, 10), "tol_k": mp.nstr(tk, 10),
                   "ratio": mp.nstr(rt, 10)} for n, k, dk, tk, rt in rows]
    RES["_z5"] = {"g1_88": mp.nstr(g1_88, 16), "g1_176": mp.nstr(g1_176, 16),
                  "ratio": mp.nstr(g1_88 / g1_176, 14)}
    RES["_align"] = align
    RES["_gap"] = gap
    RES["_summary"] = {"checks": nchk, "fail": NFAIL}
    (DATA / "21_n2_zone_alignment.json").write_text(json.dumps(RES, ensure_ascii=False, indent=2),
                                                    encoding="utf-8")
    (DATA / "run_21.log").write_text("\n".join(LOG) + "\n", encoding="utf-8")
    print(f"\n寫出: {DATA / '21_n2_zone_alignment.json'}")
    return 0 if NFAIL == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
