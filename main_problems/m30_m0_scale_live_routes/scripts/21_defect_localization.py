#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M30 scripts/21 — 缺陷可否再局部化？N_O38／μ 之純數結構掃描

背景：ZK3 定稿為「1 個未導無量綱 μ = M₀/M_Pl」（docs/14）；N_IDCM ≈ 137^{28.5}（docs/11，弱候選）。
恆等：μ = N_O38/N_IDCM（三者同源 ⟹ 零信息）。
問：N_O38 或 μ 本身有無結構形式（b^{±k}, k 半整數）？
法：14 結構底 × 半整數指數（k ≤ 200）× 容差 {1e−3, 1e−4}；解析 null E；覆蓋 5600 候選。
"""
import json, os, sys
import mpmath as mp

mp.mp.dps = 45
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")
P, F = [], []


def chk(tag, cond, detail=""):
    (P if cond else F).append(tag)
    print(f"{'PASS' if cond else 'FAIL'}  {tag}  {detail}")


gate = json.load(open(os.path.join(DATA, "00_reproduction_gate.json")))
N_O38 = mp.mpf(gate["N_O38"])
mu = mp.mpf(gate["mu"])
N_IDCM = mp.mpf(gate["N_IDCM"])
BASES = [2, 3, 4, 5, 7, 11, 22, 44, 45, 55, 88, 90, 137, 176]


def scan(target, sign):
    """sign=+1：掃 b^{+e}；sign=−1：掃 b^{−e}。回 hits<1e−3, hits<1e−4, 覆蓋數"""
    h1, h2, n = [], [], 0
    for b in BASES:
        for j in range(1, 401):
            e = mp.mpf(j) / 2
            rel = abs(mp.mpf(b) ** (sign * e) / target - 1)
            n += 1
            if rel < mp.mpf("1e-3"):
                h1.append({"base": b, "exp": mp.nstr(sign * e, 5), "dev": mp.nstr(rel, 5)})
            if rel < mp.mpf("1e-4"):
                h2.append({"base": b, "exp": mp.nstr(sign * e, 5), "dev": mp.nstr(rel, 5)})
    E = sum(2 * mp.mpf("1e-3") / (mp.mpf("0.5") * mp.log(b)) for b in BASES)
    return h1, h2, n, E


print(f"  N_O38 = {mp.nstr(N_O38, 20)}")
h1, h2, n1, E1 = scan(N_O38, +1)
p1 = 1 - mp.e ** (-E1)
print(f"  B1：覆蓋 {n1}｜<1e−3 命中 {len(h1)}｜<1e−4 命中 {len(h2)}｜E={mp.nstr(E1,4)} P(≥1)={mp.nstr(p1,4)}")
for x in h2[:5]:
    print(f"     {x['base']}^{x['exp']}  dev={x['dev']}")
chk("B1.1 掃描覆蓋 14 底 × 400 半整數 = 5600 候選", n1 == 5600, f"n={n1}")
chk("B1.2 N_O38 無 <1e−4 之結構形式（強負）", len(h2) == 0, f"hits={h2[:3]}")
chk("B1.3 <1e−3 命中數 ≤ 解析 null 之 3 倍（無過剩結構）",
    len(h1) <= 3 * E1 + 1, f"hits={len(h1)} E={mp.nstr(E1,3)}")

print(f"  μ = {mp.nstr(mu, 20)}")
m1, m2, n2, E2 = scan(mu, -1)
p2 = 1 - mp.e ** (-E2)
print(f"  B2：覆蓋 {n2}｜<1e−3 命中 {len(m1)}｜<1e−4 命中 {len(m2)}｜E={mp.nstr(E2,4)} P(≥1)={mp.nstr(p2,4)}")
for x in m2[:5]:
    print(f"     {x['base']}^{x['exp']}  dev={x['dev']}")
chk("B2.1 掃描覆蓋 5600 候選", n2 == 5600, f"n={n2}")
chk("B2.2 μ 無 <1e−4 之結構形式（強負）", len(m2) == 0, f"hits={m2[:3]}")
chk("B2.3 μ 之 <1e−3 命中 ≤ 3E+1", len(m1) <= 3 * E2 + 1, f"hits={len(m1)}")

# ── B4 檢定力（依 M24 12-04 之池密度警告）：區分【精確形式】與【近似 0.1% 形式】──
P0 = mp.e ** (-E1)
power = 1 - P0
chk("B4.1 近似 0.1% 形式之檢定力 = 1−P(0) = 2.59%（弱）",
    abs(power / mp.mpf("0.02593") - 1) < mp.mpf("0.02"), f"power={mp.nstr(power,4)}")
chk("B4.2 精確形式之排除係決定性（0/5600）：族內若有 b^k 精確命中，dev→0 必被 1e−4 容差抓到",
    len(h1) == 0 and len(h2) == 0, "0 命中 ⟹ 精確形式排除；近似形式僅弱負")

ident = N_O38 / N_IDCM
chk("B3.1 μ ≡ N_O38/N_IDCM（解析恆等；數值殘差 <1e−6，源於 data/00 之 t_Pl 7 位截斷）",
    abs(ident / mu - 1) < mp.mpf("1e-6"), f"dev={mp.nstr(abs(ident/mu-1),3)}")

verdict = (f"N_O38：<1e−3 {len(h1)}／<1e−4 {len(h2)}；μ：<1e−3 {len(m1)}／<1e−4 {len(m2)}"
           " ⟹ 精確形式排除（決定性）；近似 0.1% 形式僅弱負（檢定力 2.6%，依 M24 池密度警告）"
           " ⟹ 缺陷唔可以再局部化（此結論主要由精確形式之排除支撐）")
out = {"N_O38": mp.nstr(N_O38, 20), "mu": mp.nstr(mu, 20),
       "hits_N": {"lt1e-3": h1, "lt1e-4": h2, "E": mp.nstr(E1, 5), "p": mp.nstr(p1, 5), "n": n1},
       "hits_mu": {"lt1e-3": m1, "lt1e-4": m2, "E": mp.nstr(E2, 5), "p": mp.nstr(p2, 5), "n": n2},
       "identity_dev": mp.nstr(abs(ident / mu - 1), 5),
       "verdict": verdict, "pass": len(P), "fail": len(F), "failed": F}
json.dump(out, open(os.path.join(DATA, "21_defect_localization.json"), "w"), ensure_ascii=False, indent=1)
print(f"\n=== M30/21 缺陷局部化：{len(P)} PASS / {len(F)} FAIL ===")
sys.exit(0 if not F else 1)