#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
M45 scripts/05 — 巧合預算（look-elsewhere）：1% 容差在常數代數中幾便宜？

問：若允許「1 個連續標度 ＋ 若干整數」型組合（M40 R12 之擬合形態），
    有多少組合能落喺任何單一目標 1% 內？同時落喺 9 個目標 1% 內之期望 E = ?

方法：
  常數池 𝒫 = {2,4,8,11,16,22,29,43,44,45,88,90,176,352,70,252,924,1290,1291,2581}
  組合 = 池內 ≤3 個元素之積（可重複，保序）
  對每個目標 x_f 計 frac_f = #{組合：|c/x_f − 1| ≤ 1%} / #組合
  單目標期望命中 = frac_f × #組合；九目標同時 E = #組合 × Π_f frac_f

判：
  E ≪ 1 ⟹ 「1% 命中」在組合空間中非必然（本 M 之 0 命中與此一致）
  E ≫ 1 ⟹ 1% 判準過鬆，任何命中須再過對照族

執行：/usr/bin/python3 scripts/05_coincidence_budget.py
輸出：data/05_coincidence.json｜logs/05.txt
"""
import itertools
import json
import os

import mpmath as mp

mp.mp.dps = 40
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")
LOGS = os.path.join(ROOT, "logs")

M0 = mp.mpf("0.0279009145112")
MASS = {"u": "0.00216", "d": "0.00467", "s": "0.0934", "c": "1.27", "b": "4.18",
        "t": "172.69", "e": "0.00051099895", "mu": "0.1056583755", "tau": "1.77686"}
XF = {k: mp.mpf(v) / M0 for k, v in MASS.items()}

POOL = [2, 4, 8, 11, 16, 22, 29, 43, 44, 45, 88, 90, 176, 352, 70, 252, 924, 1290, 1291, 2581]
checks = []


def chk(cid, cond, detail):
    checks.append({"id": cid, "pass": bool(cond), "detail": detail})
    print(f"  [{'PASS' if cond else 'FAIL'}] {cid}: {detail}")


def main():
    os.makedirs(DATA, exist_ok=True)
    os.makedirs(LOGS, exist_ok=True)
    print("=" * 96)
    print("M45 scripts/05 — 巧合預算：1% 容差之 look-elsewhere")
    print("=" * 96)

    combos = set()
    for r in (1, 2, 3):
        for tup in itertools.combinations_with_replacement(POOL, r):
            v = 1
            for t in tup:
                v *= t
            combos.add(v)
    combos = sorted(combos)
    Nc = len(combos)
    print(f"\n[1] 組合數（池 {len(POOL)} 個，≤3 因子之積）= {Nc}")
    chk("C1 組合數 ≥ 1e3（搜尋空間夠大，1% 容差須核）", Nc >= 1000, f"{Nc}")

    print("\n[2] 每目標之 1% 命中率")
    frac = {}
    hits_by_target = {}
    for k, tgt in XF.items():
        hit = [c for c in combos if abs(mp.mpf(c) / tgt - 1) <= mp.mpf("0.01")]
        frac[k] = mp.mpf(len(hit)) / Nc
        hits_by_target[k] = hit[:12]
        print(f"   {k:4s} x = {mp.nstr(tgt, 10):>14s}｜命中組合數 = {len(hit):5d}"
              f"｜frac = {mp.nstr(frac[k], 6)}｜例：{hit[:4]}")

    print("\n[3] 九目標同時命中期望")
    E = mp.mpf(Nc)
    for k in XF:
        E *= frac[k]
    print(f"   E = #combos × Π_f frac_f = {mp.nstr(E, 8)}")
    chk("C2 E ≪ 1 ⟹ 1% 命中非必然", E < mp.mpf("1e-3"), f"E = {mp.nstr(E, 8)}")
    # 單目標層面：幾多目標有 ≥1 個 1% 內之整數組合（湊數廉價度）
    n_tgt_with_hit = sum(1 for k in XF if len(hits_by_target[k]) > 0)
    print(f"   單目標層面：{n_tgt_with_hit}/9 個目標有 ≥1 個「整數積」落 1% 內")
    chk("C3 單味 1% 有廉價整數解釋 ⟹ 單味 dev 不可獨作證據", n_tgt_with_hit >= 1,
        f"{n_tgt_with_hit}/9 個目標有整數積解釋（t：88·70 = 6160，dev 0.475%；tau：64，dev 0.495%）"
        f"；但九味同時 E = 0 ⟹ 判準只在 9/9 層面有意義")

    print("\n[4] x_t 之近鄰（≥1 因子，供記錄）")
    near = sorted([(abs(mp.mpf(c) / XF["t"] - 1), c) for c in combos])[:5]
    for d, c in near:
        print(f"   {c:>12d}  dev = {mp.nstr(d, 6)}")
    chk("C4 x_t 有 ≥1 個 ≤1% 之整數積（示範湊數廉價）", float(near[0][0]) <= 0.01,
        f"最佳 {near[0][1]} dev = {mp.nstr(near[0][0], 6)}")

    print("\n" + "=" * 96)
    npass = sum(1 for c in checks if c["pass"])
    print(f"PASS {npass}/{len(checks)}｜FAIL {len(checks)-npass}")
    print("=" * 96)

    res = {"checks": checks, "n_pass": npass, "n_total": len(checks), "n_combos": Nc,
           "frac": {k: mp.nstr(v, 10) for k, v in frac.items()},
           "E_9targets": mp.nstr(E, 12), "n_target_with_hit": n_tgt_with_hit,
           "xt_near": [(int(c), mp.nstr(d, 10)) for d, c in near]}
    with open(os.path.join(DATA, "05_coincidence.json"), "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)
    with open(os.path.join(LOGS, "05.txt"), "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)
    return 0 if npass == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())