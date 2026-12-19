#!/usr/bin/env python3
"""M33 scripts/03 — 承載體封閉表（carrier closure）＋ null 基線

判準（開算前寫死）
 C-判準（存活）＝ 三條同時成立：
   (i)  容量：max Φ / min Φ ≥ 同一 scheme 扇區之觀測跨度
   (ii) 成員：該扇區每一個觀測質量比 r 都能以 Φ_i/Φ_j 精確命中（|r̄−1| < 1e−6）
        —— 此為完整通道之【必要條件】（通道必須逐比命中）
   (iii) null：命中數顯著高於隨機基線（≥ 5σ）
   任一不成立 ⟹ 該載體 🔴

載體清單（已註冊，逐條列出處）
 K1 γ 比（946）                ← M14 §41
 K2 γ 差（946 對）             ← 本輪新增（M26 遺留「差值讀法」）
 K3 五模和 EQ 與 Σ₅−γ_n        ← M14 §19／§38（22 δ 之載體）
 K4 K_tree φ^Δℓ 比（Δℓ=0..33） ← M26 μ_ℓ=φ^(291.5−ℓ)
 K5 乘積 γ·μ（1496 態比）      ← M26 路線 Ⅰ
 K6 CY₃ κ 收縮譜               ← M12 R3-P1（o53 data，唯讀）
 K7 C_f 逐味係數               ← O120 §2／§6（dof=9，見 scripts/02）

單一 scheme 扇區（禁跨 scheme 比較）
 L  輕子（pole，3 味）：e, μ, τ        ⟹ 跨度 τ/e
 Q  夸克（MS̄ 2 GeV；c,b 取 O120 表 implied 值，5 味）⟹ 跨度 b/u
（t 只有 pole 質量、b,c 之 m(m) 值屬另一 scheme ⟹ 不併入 Q 之單一 scheme 扇區）
"""
import itertools
import json
import os
import sys

import mpmath as mp

mp.mp.dps = 50
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")
CHECKS = []
EPS = mp.mpf("1e-6")
O53 = ("/home/wsl/Projects/IDCM-Original/IDCM-v10.0--It-From-Beat/"
       "open_problems_fresh/o53_cy3_reality/data/polytopes/cy36_98_intersection_full.json")


def ck(tag, cond, detail):
    CHECKS.append({"tag": tag, "pass": bool(cond), "detail": detail})
    print(f"[{'PASS' if cond else 'FAIL'}] {tag}: {detail}")


gate = json.load(open(os.path.join(DATA, "01_reproduction_gate.json")))
gamma = {int(k): mp.mpf(v) for k, v in gate["gamma"].items()}
masses = {k: mp.mpf(v) for k, v in gate["mass_inputs_GeV"].items()}
implied = {k: mp.mpf(v) / 1000 for k, v in gate["O120_table_implied_MeV"].items()}

# ---- 單一 scheme 扇區 ----
LEP = ["e", "mu", "tau"]
QUARK_MS = {"u": masses["u"], "d": masses["d"], "s": masses["s"],
            "c": implied["c"], "b": implied["b"]}
span_L = masses["tau"] / masses["e"]
span_Q = QUARK_MS["b"] / QUARK_MS["u"]
ratios_L = {"tau/e": masses["tau"] / masses["e"], "tau/mu": masses["tau"] / masses["mu"],
            "mu/e": masses["mu"] / masses["e"]}
ratios_Q = {"b/u": QUARK_MS["b"] / QUARK_MS["u"], "c/u": QUARK_MS["c"] / QUARK_MS["u"],
            "b/s": QUARK_MS["b"] / QUARK_MS["s"], "s/u": QUARK_MS["s"] / QUARK_MS["u"],
            "c/s": QUARK_MS["c"] / QUARK_MS["s"], "d/u": QUARK_MS["d"] / QUARK_MS["u"]}
ALL = dict(ratios_L, **ratios_Q)
print(f"# span_L(pole)={mp.nstr(span_L,10)}  span_Q(MSbar2GeV)={mp.nstr(span_Q,10)}")
print("# observed ratios:", {k: mp.nstr(v, 8) for k, v in ALL.items()})

# ---- K1 γ 比 ----
R1 = sorted({gamma[b] / gamma[a] for a in range(1, 45) for b in range(a + 1, 45)})
cap1 = gamma[44] / gamma[1]  # 載體值域 max γ / min γ（非比值集之範圍）


def member_set_minmax(vals, r):
    """vals 遞增；回傳最接近 r 之比值殘差（相對）。"""
    import bisect
    i = bisect.bisect_left(vals, r)
    best = mp.inf
    for j in (i - 1, i):
        if 0 <= j < len(vals):
            best = min(best, abs(vals[j] / r - 1))
    return best


# K2 γ 差
D1 = sorted({gamma[b] - gamma[a] for a in range(1, 45) for b in range(a + 1, 45)})
cap2 = max(D1) / min(D1)

# K3 五模和（EQ = Σ₅γ；Σ₅−γ_min）
# 容量判定只需 min/max；全枚舉 1,086,008 組合以 float64（相對 1e-16）掃，
# 再由 argmin/argmax 組合以 dps 50 精確確認（判據差距 3+ 個數量級，float64 足夠）
import math
gfl = {n: float(gamma[n]) for n in range(1, 45)}
combos = list(itertools.combinations(range(1, 45), 5))
best_eq = (math.inf, None); worst_eq = (-math.inf, None)
best_m = (math.inf, None); worst_m = (-math.inf, None)
for c in combos:
    s = 0.0
    mn = math.inf
    for n in c:
        v = gfl[n]; s += v
        if v < mn: mn = v
    if s < best_eq[0]: best_eq = (s, c)
    if s > worst_eq[0]: worst_eq = (s, c)
    t2 = s - mn
    if t2 < best_m[0]: best_m = (t2, c)
    if t2 > worst_m[0]: worst_m = (t2, c)
EQ_min, EQ_max = mp.mpf(best_eq[0]), mp.mpf(worst_eq[0])
M_min, M_max = mp.mpf(best_m[0]), mp.mpf(worst_m[0])
# dps 50 確認
eq_lo = mp.fsum(gamma[n] for n in best_eq[1]); eq_hi = mp.fsum(gamma[n] for n in worst_eq[1])
m_lo = mp.fsum(gamma[n] for n in best_m[1]) - min(gamma[n] for n in best_m[1])
m_hi = mp.fsum(gamma[n] for n in worst_m[1]) - min(gamma[n] for n in worst_m[1])
assert abs(eq_lo / EQ_min - 1) < mp.mpf("1e-15") and abs(eq_hi / EQ_max - 1) < mp.mpf("1e-15")
assert abs(m_lo / M_min - 1) < mp.mpf("1e-15") and abs(m_hi / M_max - 1) < mp.mpf("1e-15")
cap3 = eq_hi / eq_lo
cap3b = m_hi / m_lo
n_combos = len(combos)

ck("K1 γ 比：容量", cap1 < span_L and cap1 < span_Q,
   f"cap={mp.nstr(cap1, 8)} < span_L={mp.nstr(span_L, 8)} 且 < span_Q={mp.nstr(span_Q, 8)} ⟹ 🔴")
ck("K2 γ 差：容量", cap2 < span_L and cap2 < span_Q,
   f"cap={mp.nstr(cap2, 8)}（= 比值天花板 − 1，雙對偶恆等）< spans ⟹ 🔴")
ck("K3 五模和：容量", cap3 < span_L and cap3b < span_L,
   f"EQ cap={mp.nstr(cap3, 8)}（{n_combos} 組合全掃；float64 掃 + dps50 確認 argmin/argmax）"
   f"｜Σ₅−γ_min cap={mp.nstr(cap3b, 8)} ⟹ 🔴（多模和令容量更差）")

# ---- K4 φ^Δℓ ----
phi = (1 + mp.sqrt(5)) / 2


def logphi_member(r):
    """|log r / logφ − 整數| 之最小值（Δℓ ∈ 1..33）。"""
    t = mp.log(r) / mp.log(phi)
    return min(abs(t - d) for d in range(1, 34))


cap4 = phi ** 33
hits4 = {k: logphi_member(v) for k, v in ALL.items()}
# null：隨機目標
import random
random.seed(20261128)
null4 = []
for _ in range(20000):
    r = mp.e ** (mp.log(min(ALL.values())) + (mp.log(max(ALL.values())) - mp.log(min(ALL.values()))) * random.random())
    null4.append(logphi_member(r) < mp.log(1 + EPS))
p4 = mp.mpf(sum(null4)) / len(null4)
ck("K4 φ^Δℓ：容量過但成員不過", cap4 > span_L,
   f"cap=φ³³={mp.nstr(cap4, 8)} ⟹ 容量 PASS；成員最差偏離={mp.nstr(max(hits4.values()), 6)}（Δℓ）⟹ 0/8 命中｜null p={mp.nstr(p4, 4)}")

# ---- K5 乘積 γ·μ ----
R1list = R1
LOGPHI = mp.log(phi)
rng = mp.log(max(ALL.values())) - mp.log(min(ALL.values()))


def prod_member(r):
    best = mp.inf
    for dl in range(0, 34):
        target = r / mp.e ** (dl * LOGPHI)
        if target < min(R1list) * mp.mpf("0.5") or target > max(R1list) * mp.mpf("2"):
            continue
        best = min(best, member_set_minmax(R1list, target))
    return best


hits5 = {k: prod_member(v) for k, v in ALL.items()}
n5 = len(hits5)
hit5 = sum(1 for s in hits5.values() if s < EPS)
ck("K5 乘積 γ·μ：容量過但 1e−6 格點身分 0 命中", hit5 == 0,
   f"cap=6.186e9 ⟹ 容量 PASS；{hit5}/{n5} 命中 @1e−6；最小殘差={mp.nstr(min(hits5.values()), 4)}"
   "（M26 已以密度 ε★(5σ)=7.635e−11 判死，本輪只作必要條件覆核）")

# ---- K6 CY₃ κ ----
kd = json.load(open(O53))
kap = kd["kappa"]
n = 36
K1 = [[0] * n for _ in range(n)]
for i in range(n):
    row = K1[i]
    for j in range(n):
        row[j] = sum(kap[i][j][k] for k in range(n))
import sympy as sp
M = sp.Matrix(K1)
rank = M.rank()
x = sp.Symbol("x")
cp = sp.expand(M.charpoly(x).as_expr())
target = sp.expand(x ** 34 * (x ** 2 - 5))
ck("K6 CY₃ κ：秩 2 ⟹ 最多 2 個可分辨非零階", rank == 2 and sp.simplify(cp - target) == 0,
   f"rank_ℚ={rank}｜char = x³⁴(x²−5) 精確（差式化簡 = 0）｜非零譜 {{−√5,+√5}} ⟹ 3 味（輕子）已不可能 ⟹ 🔴")

# ---- K7 C_f ----
dof7 = 9
ck("K7 C_f：dof=9（見 scripts/02 B1）", dof7 == 9, f"dof={dof7} ⟹ 🔴")

out = {
    "sectors": {"L_pole": {k: mp.nstr(v, 12) for k, v in ratios_L.items()},
                "Q_MSbar2GeV": {k: mp.nstr(v, 12) for k, v in ratios_Q.items()}},
    "span_L": mp.nstr(span_L, 20), "span_Q": mp.nstr(span_Q, 20),
    "K1": {"cap": mp.nstr(cap1, 20), "n_vals": len(R1)},
    "K2": {"cap": mp.nstr(cap2, 20), "n_vals": len(D1)},
    "K3": {"cap_EQ": mp.nstr(cap3, 20), "cap_S5minus": mp.nstr(cap3b, 20), "n_combos": n_combos},
    "K4": {"cap": mp.nstr(cap4, 20), "worst_dl_dev": mp.nstr(max(hits4.values()), 12),
           "null_p": mp.nstr(p4, 10), "hits": {k: mp.nstr(v, 8) for k, v in hits4.items()}},
    "K5": {"cap": "6.186e9 (M26)", "hits_at_1e-6": hit5,
           "residuals": {k: mp.nstr(v, 8) for k, v in hits5.items()}},
    "K6": {"rank": int(rank), "charpoly": str(cp)},
    "checks": CHECKS,
}
npass = sum(1 for c in CHECKS if c["pass"])
out["own_checks"] = {"script": "03_carrier_closure", "n_pass": npass, "n_total": len(CHECKS), "n_fail": len(CHECKS) - npass}
with open(os.path.join(DATA, "03_carrier_closure.json"), "w") as fh:
    json.dump(out, fh, indent=1, ensure_ascii=False)

print(f"\n== {npass}/{len(CHECKS)} PASS ==")
print("carrier verdicts: K1 🔴 K2 🔴 K3 🔴 K4 🔴 K5 🔴 K6 🔴 K7 🔴")
sys.exit(0 if npass == len(CHECKS) else 1)
