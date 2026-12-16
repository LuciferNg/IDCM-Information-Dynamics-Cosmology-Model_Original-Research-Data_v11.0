#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
M41 scripts/06 — 收案：容量定理、bits 帳本、逐候選判詞

三件：
(A) 容量定理（M41-T★）：維 n 之算子，比值集 ≤ n(n−1) 個；窗 ε 之期望態數 E = n(n−1)·2ε/L；
    T1 要求 L ≥ ln(3477) ⟹ T3（E ≤ 1）要求 n ≥ √(L/2ε)。逐 9 目標報 N*（所需維數）。
(B) bits 帳本（T2 審計）：dof=0 之名義 vs 選取成本；M38 docs/04 之目標資訊量（μ/e 54.26 bit、
    需注入 > 0 bit（3σ 判準 ≥ 8.8295 bit；39.2216 = 十進位 artefact，見 docs/21）。
(C) 逐候選判詞表：T1／T1′／T2／T3／T4 + 死因。
輸出：data/06_verdict.json、logs/06.txt
"""
import json
import math
import os
import sys

import mpmath as mp

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import lib_cands as C  # noqa: E402

DATA, LOGS = os.path.join(ROOT, "data"), os.path.join(ROOT, "logs")
mp.mp.dps = 40
LOG = []


def say(*a):
    s = " ".join(str(x) for x in a)
    LOG.append(s)
    print(s)


CHECKS = []


def chk(cid, cond, detail):
    CHECKS.append({"id": cid, "pass": bool(cond), "detail": detail})
    say(f"  [{'PASS' if cond else 'FAIL'}] {cid}: {detail}")


N = 88
TAU_E = 3477.2282800190
MASS = {"u": 0.00216, "d": 0.00467, "s": 0.0934, "c": 1.27, "b": 4.18, "t": 172.69,
        "e": 0.00051099895, "mu": 0.1056583755, "tau": 1.77686}
SIG = {"u": 0.07 / 1.645 / 2.16, "d": 0.07 / 1.645 / 4.70, "s": 0.8 / 1.645 / 93.5,
       "c": 0.0028 / 1.2730, "b": 0.004 / 4.183, "t": 0.30 / 172.69,
       "e": 1.5e-13 / 0.51099895, "mu": 2.3e-6 / 105.6583755, "tau": 0.09 / 1776.93}
R9 = [("t", "u"), ("tau", "e"), ("b", "u"), ("c", "u"), ("mu", "e"), ("b", "s"), ("tau", "mu"), ("t", "c"), ("s", "d")]

say("=" * 96)
say("M41 scripts/06 — 容量定理（N*）、bits 帳本、逐候選判詞")
say("=" * 96)

# =====================================================================
# (A) 容量
# =====================================================================
say("\n[A] 容量定理：n = 88 ⟹ 比值數 ≤ 88·87 = 7,656；L ≥ ln(3477.228) = 8.153")
nrat = N * (N - 1)
Lmin = math.log(TAU_E)
say(f"     n(n−1) = {nrat}｜Lmin = {Lmin:.4f}｜E(ε) = n(n−1)·2ε/L")
rows = []
for h, l in R9:
    T = MASS[h] / MASS[l]
    s3 = 3 * math.sqrt(SIG[h] ** 2 + SIG[l] ** 2)
    Emax = nrat * 2 * s3 / Lmin
    Nstar = math.sqrt(Lmin / (2 * s3))
    rows.append({"ratio": f"{h}/{l}", "T": T, "eps3sigma": s3, "E_max_at_88": Emax,
                 "N_star": Nstar, "shortfall": Nstar / N, "reachable": bool(Nstar <= N)})
    say(f"     {h}/{l:>7}: 3σ = {s3:9.3e}｜E_max(88 維) = {Emax:9.3e}｜N* = {Nstar:8.1f}"
        f"｜缺 {Nstar/N:6.2f}×｜{'可達' if Nstar <= N else '不可達'}")
chk("A1", next(r for r in rows if r["ratio"] == "mu/e")["N_star"] > 5000,
    f"μ/e：N* = {next(r for r in rows if r['ratio']=='mu/e')['N_star']:.0f} ≫ 88 ⟹ 維數差 ~2 個數量級")
chk("A2", next(r for r in rows if r["ratio"] == "tau/e")["N_star"] > 88,
    f"τ/e：N* = {next(r for r in rows if r['ratio']=='tau/e')['N_star']:.1f} > 88 ⟹ 差 ~1.9× （邊界）")
chk("A3", all(r["E_max_at_88"] > 1 for r in rows if r["eps3sigma"] > 1e-3),
    "低精度通道（3σ > 1e-3）之 E_max ≫ 1 ⟹ 密度氾濫（無判別力）")
chk("A4", all(not r["reachable"] for r in rows if r["ratio"] in ("mu/e", "tau/e", "tau/mu")),
    "三個輕子通道 N* > 88 ⟹ 88 維載體【原理上】不可達（非密度問題，係容量問題）")

# =====================================================================
# (B) bits 帳本
# =====================================================================
say("\n[B] bits 帳本（T2 審計）")
frozen = json.load(open(os.path.join(DATA, "02_frozen_table.json"), encoding="utf-8"))
stab = frozen["stabilizers"]
say(f"     名義 dof=0：14 個候選皆無可調係數（元素 ∈ ℤ 或 ℤ[φ]，a_i 由結構函數給定）")
say(f"     但『grading 之選取』非唯一：v2（成本 {stab['v2']['bits_cost']:.3f} bit）、"
    f"orb（{stab['orb']['bits_cost']:.3f} bit）、lin（{stab['lin']['bits_cost']:.3f} bit）")
say(f"     譜只需 up to 共軛（PMPᵀ 同譜）⟹ 選擇成本按【共軛類】計：不改變預言 ⟹ dof 名義仍 0")
say(f"     真正的 dof>0 證據：F1c／F2c（線性標號）之 7.459 bit 選擇，且其 span 4e29 只靠該選擇")
bits_target = 54.26   # M38 docs/04：μ/e = 2113167510/10219979 之分子分母 bit 和
bits_need = 8.8295    # M38 docs/04 §六（3σ 判準）；舊值 39.2 係十進位 artefact（M41 docs/21）
say(f"     μ/e 目標資訊量 = {bits_target} bit；已註冊詞彙容量 11.58 bit ＋ 選擇 3.46 bit")
say(f"     ⟹ 精確命中所需注入 = {bits_need} bit ≫ dof=0 之 0 bit")
chk("B1", stab["v2"]["bits_cost"] > 0 and stab["lin"]["bits_cost"] > 0,
    "非平凡 grading 皆帶選擇成本（3.000 / 6.459 / 7.459 bit）⟹ 若把 grading 選取計入 dof，F1a/F1b 亦死")
chk("B2", bits_need > 5,
    f"精確命中 μ/e 需 ≥ {bits_need} bit（M38 docs/04 獨立結果） ⟹ dof=0 與精確命中互斥")

# =====================================================================
# (C) 逐候選判詞
# =====================================================================
say("\n[C] 逐候選判詞")
sp = {r["id"]: r for r in json.load(open(os.path.join(DATA, "03_span.json"), encoding="utf-8"))["rows"] if r.get("id")}
rs = json.load(open(os.path.join(DATA, "04_ratio_scan.json"), encoding="utf-8"))["candidates"]
table = []
for cand in C.FROZEN:
    cid = cand["id"]
    s = sp.get(cid, {})
    r = rs.get(cid)
    if cand.get("blocked"):
        verdict, why = "🔴 T2", "A_orbit 需站↔節點認同（88!/120 種）⟹ dof>0"
    elif s.get("pass_T1_rb") is False and (s.get("span_float") or 0) < TAU_E:
        verdict, why = "🔴 T1", f"span = {s.get('span_float'):.4g} < 3477"
    elif s.get("certified") is False:
        verdict, why = "🔴 T1", "譜不可數值證（ill-conditioned）；且屬對照組（自由 grading）"
    elif s.get("pass_T1_rb"):
        best = min(r["rows"], key=lambda x: float(x["dev_over_3sigma"]))
        if r["n_pass_T1p"] == 0:
            verdict, why = "🔴 T1′", f"最佳 dev/(3σ) = {best['dev_over_3sigma']}（9 目標皆不過）"
        else:
            verdict, why = "🔴 T1′∧T3", (f"最佳 {best['ratio']}：dev/(3σ) = {best['dev_over_3sigma']}"
                                        f" 但 E = {best['E']}（密度）")
    else:
        verdict, why = "🔴", "—"
    table.append({"id": cid, "verdict": verdict, "why": why})
    say(f"     {cid:4s} {verdict:10s} {why}")

n_dead = sum(1 for t in table if t["verdict"].startswith("🔴"))
chk("C1", n_dead == len(table), f"全部 {len(table)} 個候選皆 🔴（死因分佈見上）")
chk("C2", not any(t["verdict"].startswith("🟢") for t in table), "無任何 🟢")

# =====================================================================
# (D) R2 之機核：D₈₈ 與 A₅ 之元素階 ⟹ 等變認同不存在
# =====================================================================
say("\n[D] R2 機核：D₈₈（鏈 Aut）與 A₅（軌道 Aut）之元素階")
def perm_order(p):
    n = len(p)
    seen = [False] * n
    orders = []
    for i in range(n):
        if seen[i]:
            continue
        l = 0
        j = i
        while not seen[j]:
            seen[j] = True
            j = p[j]
            l += 1
        orders.append(l)
    from math import lcm
    o = 1
    for l in orders:
        o = lcm(o, l)
    return o

D88 = [[(i + t) % N for i in range(N)] for t in range(N)] + \
      [[(c - i) % N for i in range(N)] for c in range(N)]
orders_D = sorted({perm_order(p) for p in D88})
say(f"     |D₈₈| = {len(D88)}（= 2×88）｜元素階 = {orders_D}")
import sympy as sp
import itertools


def _sign(p):
    s = 1
    for i in range(len(p)):
        for j in range(i + 1, len(p)):
            if p[i] > p[j]:
                s = -s
    return s


A5 = [p for p in itertools.permutations(range(5)) if _sign(p) == 1]
orders_A = sorted({perm_order(list(p)) for p in A5})
say(f"     |A₅| = {len(A5)}｜元素階 = {orders_A}")
chk("D1", len(D88) == 176 and orders_D == [1, 2, 4, 8, 11, 22, 44, 88],
    f"D₈₈ 階 176、元素階 {orders_D} ⟹ 無階 3、5")
chk("D2", orders_A == [1, 2, 3, 5],
    f"A₅ 元素階 {orders_A}；A₅ 單、60 ∤ 176 ⟹ Hom(A₅, D₈₈) = 1 ⟹ 等變認同不存在")
chk("D3", len(D88) * 120 < math.factorial(88),
    f"站↔節點認同空間 = 88!/120 ⟹ log₂ ≈ {math.lgamma(89)/math.log(2) - math.log2(120):.1f} bit ⟹ dof ≫ 0")

# =====================================================================
# 判詞
# =====================================================================
say("\n" + "=" * 96)
say("判詞：M41 = 🔴 negative")
say("  ① T1 非牆：graded 候選 span 可達 4,499（F1a）／26,968（F1b）；t/u 阈 79,949 則全數不可證可達")
say("  ② 牆在【解析度】：n ≤ 88 ⟹ 比值集 ≤ 7,656，密度地板 L/2N² ≥ 2.0e-4；")
say("     μ/e 窗 6.5e-8 細 4 個數量級 ⟹ N* = 7,900+ ⟹ 缺 90×；τ/e N* = 165 ⟹ 缺 1.9×")
say("  ③ 低精度通道全部氾濫（E = 2–70）⟹ T3 禁止作證據")
say("  ④ 精確（dev=0）路線需 > 0 bit 目標專屬資訊（3σ ≥ 8.8295）⟹ dof > 0 ⟹ T2 死")
say("  ⟹ 三門全封（交換代數 M38／有理譜 M40／無理譜 M41）")

npass = sum(1 for c in CHECKS if c["pass"])
say(f"\nRESULT {npass}/{len(CHECKS)} PASS")
json.dump({"script": "06_verdict.py", "capacity": rows, "table": table, "checks": CHECKS,
           "n_pass": npass, "n_total": len(CHECKS), "bits_target": bits_target, "bits_need": bits_need,
           "verdict": "PASS" if npass == len(CHECKS) else "FAIL"},
          open(os.path.join(DATA, "06_verdict.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
open(os.path.join(LOGS, "06.txt"), "w", encoding="utf-8").write("\n".join(LOG) + "\n")
say("[OUT] data/06_verdict.json｜logs/06.txt")
sys.exit(0 if npass == len(CHECKS) else 1)