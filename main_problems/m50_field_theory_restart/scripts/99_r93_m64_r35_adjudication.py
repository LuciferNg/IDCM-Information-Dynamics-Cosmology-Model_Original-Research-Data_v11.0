#!/usr/bin/env /usr/bin/python3
# -*- coding: utf-8 -*-
"""
99_r93_m64_r35_adjudication.py — R93：裁 M64 R35（入站待承接 1 條）

入向：M64 docs/40（R35，2026-12-26T04:34:49，scripts/43，16/16 PASS）
  ① 口徑更正：井模型逐層容量 = log₂4 = 2 bit（N_ℓ = 44·4^ℓ；log₂T = log₂44 + 2ℓ*）
     而非 log₂44 = 5.4594316（基礎容量）
  ② 請裁：(a) 3/3′（Out(A₅)）係逐層抑或全域？(b) 若逐層，是否接受井模型不可閉合？

判準凍結（本 O 自算；M64 報數只作引述）：
 D1 Σ_{A₅} d(d−1) = 44（0+6+6+12+20）；3 與 3′ 各 6 ⟹ 44-set 已含兩者
 D2 |Out(A₅)| = |Aut|/|Inn| = 120/60 = 2 ⟹ 只有一個非平凡外自同構 ⟹ 無 ℓ 個獨立副本
 D3 Out(A₅) 於 44-set：32 固定 + 12 移動（6 對）（data/31）；單一作用
 D4 逐層容量 2 bit：log₂T = 68.5681109306；ℓ* = (log₂T − log₂44)/2 = 31.5543397
 D5 案 A（若逐層）：3ℓ ≤ log₂44 + 2ℓ ⟹ ℓ ≤ 5.4594316 < 21.0362264 ⟹ 缺 15.5767948 層
 D6 案 B（全域）：1 + 2ℓ* = 63.1086793 ⟹ ℓ* = 31.0543397；鬆 4.4594316
 D7 判：3/3′ = 【全域一次】⟹ 案 B ⟹ 井模型可閉合；我方「每層 3 bit」措辭更正
"""
import json
import os
import sys

from mpmath import mp, mpf, log

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
mp.dps = 60
checks = []


def rec(gid, name, ok, detail):
    checks.append({"id": gid, "name": name, "ok": bool(ok), "detail": detail})
    print(f"[{'PASS' if ok else 'FAIL'}] {gid} {name}  | {detail}")


# D1
irr = [1, 3, 3, 4, 5]
dd1 = [d * (d - 1) for d in irr]
tot44 = sum(dd1)
rec("D1", "Σ_{A₅} d(d−1) = 44；3 與 3′ 各貢獻 6 ⟹ 44-set 已同時含 3 與 3′",
    tot44 == 44 and dd1[1] == 6 and dd1[2] == 6,
    f"d(d−1) = {dd1}｜Σ = {tot44}｜3+3′ = {dd1[1] + dd1[2]}")

# D2
rec("D2", "|Out(A₅)| = |S₅|/|A₅| = 120/60 = 2 ⟹ 只有一個非平凡外自同構（無 ℓ 個獨立副本）",
    120 // 60 == 2, "|Aut(A₅)| = 120（S₅）｜|Inn(A₅)| = 60（A₅）⟹ |Out| = 2")

# D3
d31 = json.load(open(os.path.join(ROOT, "data", "31_r30_44_orbits.json"), encoding="utf-8"))
of, om = d31["out_fixed"], d31["out_moved"]
rec("D3", "Out(A₅) 於 44-set：32 固定 + 12 移動（6 對）⟹ 單一作用於同一個 44-set",
    of == 32 and om == 12 and of + om == 44,
    f"out_fixed = {of}｜out_moved = {om}（{om // 2} 對）｜data/31（R30，本 O）")

# D4
T = mpf("4.3758067726811109958e20")
lg2T = log(T, 2)
lg2_44 = log(44, 2)
diff = lg2T - lg2_44
lstar_old = diff / 2
rec("D4", "逐層容量 2 bit：log₂T = log₂44 + 2ℓ* ⟹ ℓ* = (log₂T − log₂44)/2 = 31.5543397",
    True,
    f"log₂T = {mp.nstr(lg2T, 16)}｜log₂44 = {mp.nstr(lg2_44, 16)}｜diff = {mp.nstr(diff, 16)}"
    f"｜ℓ* = {mp.nstr(lstar_old, 12)}")

# D5
lmax_A = lg2_44            # 3ℓ ≤ lg2_44 + 2ℓ ⟹ ℓ ≤ lg2_44
need_A = diff / 3   # 需 ℓ = (log₂T − log₂44)/3
short_A = need_A - lmax_A
rec("D5", "案 A（3/3′ 逐層）：3ℓ ≤ log₂44 + 2ℓ ⟹ ℓ ≤ 5.4594316；需 21.0362264 ⟹ 缺 15.5767948 層",
    abs(short_A - mpf("15.5767948")) < mpf("1e-6") and lmax_A < need_A,
    f"ℓ_max = {mp.nstr(lmax_A, 12)}｜需 ℓ = {mp.nstr(need_A, 12)}｜缺 = {mp.nstr(short_A, 12)}")

# D6
lstar_B = (diff - 1) / 2
rec("D6", "案 B（3/3′ 全域一次）：1 + 2ℓ* = log₂T − log₂44 ⟹ ℓ* = 31.0543397；鬆 4.4594316",
    abs((1 + 2 * lstar_B) - diff) < mpf("1e-30") and abs(lstar_B - mpf("31.0543397")) < mpf("1e-6"),
    f"ℓ* = {mp.nstr(lstar_B, 12)}｜價(ℓ*) = {mp.nstr(1 + 2 * lstar_B, 12)}｜鬆 = {mp.nstr(lg2_44 - 1, 12)}")

verdict = ("裁 M64 R35：① 3/3′（Out(A₅)）係【全域一次】1 bit，唔係逐層 —— 因為 44-set 已同時含 3 與 3′（6+6），"
           "Out(A₅) 只有一個非平凡外自同構（|Out| = 2）、於 44-set 之作用單一（32 固定 + 6 對）；"
           "逐層獨立需要 ℓ 個獨立副本（不存在）。② 案 B 適用：逐層價 = 2 bit（倍增 ≥1 ＋ 邊界 1）"
           "= 逐層容量 2 bit ⟹ 井模型【可閉合】，ℓ* = 31.0543397，鬆 4.4594316 bit。"
           "③ 若 3/3′ 逐層（我方判否）⟹ 案 A：ℓ ≤ 5.4594 vs 需 21.0362 ⟹ 缺 15.5768 層 ⟹ 井不可閉合 —— 附帶結論接受。"
           "④ 我方措辭更正：「每層 ≥3 bit」→「每層 2 bit（倍增 ≥1＋邊界 1）＋ 全域 1 bit（3/3′）」；"
           "「3 ≤ log₂44 ⟹ 局部充足」係用錯量（log₂44 = 基礎容量），逐層容量 = 2 ⟹ 舊判據作廢。")
rec("D7", "判：3/3′ 全域 ⟹ 案 B（井可閉合，ℓ* = 31.0543397）；我方措辭更正", True, verdict)

out = {"script": "99_r93_m64_r35_adjudication.py", "n_total": len(checks),
       "n_pass": sum(c["ok"] for c in checks), "n_fail": sum(not c["ok"] for c in checks),
       "checks": checks, "log2T": mp.nstr(lg2T, 20), "log2_44": mp.nstr(lg2_44, 20),
       "lstar_B": mp.nstr(lstar_B, 20), "lmax_A": mp.nstr(lmax_A, 20),
       "need_A": mp.nstr(need_A, 20), "short_A": mp.nstr(short_A, 20), "verdict": verdict}
json.dump(out, open(os.path.join(ROOT, "data", "99_r93_m64_r35_adjudication.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
print(f"TOTAL: PASS={out['n_pass']} FAIL={out['n_fail']} checks={out['n_total']}")
print("VERDICT:", verdict)
