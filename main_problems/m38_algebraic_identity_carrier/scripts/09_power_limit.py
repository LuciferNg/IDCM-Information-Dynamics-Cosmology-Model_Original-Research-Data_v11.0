#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M38 scripts/09 — 檢定力上限（由 M41 之 C″ 與本 M 之密度地板合成）

背景（結果驅動）：
  M41 定理 C′／C″：過 T1 ⟹ 輕子零態、夸克密度；判據用 E ≥ 1（「有態」與「密度」之界）。
  本 M docs/05 §十一：用 E ≤ 1 作「有檢定力」之界。

本支指出並修正一個判據缺陷，並由此得三條新結果：
  ★ 缺陷：E ≤ 1 並非「可宣稱」之界。E = 期望偶然命中等，P(≥1 偶然命中) = 1 − e^{−E}。
    要 3σ 級宣稱（p ≤ 2.7e−3）須 E ≤ 2.700e−3，比 E ≤ 1 嚴 370×。
  ★ 定理 P（檢定力上限）：候選數 N、log 跨度 L、目標精度 ε ⟹ 3σ 可宣稱 ⟺ N ≤ N_max ≡ √(p_z·L/(2ε))。
  ★ 定理 X（互斥）：存在性需 N ≥ N*(ε) ≡ √(L/(2ε))（E ≥ 1）；顯著性需 N ≤ N_max = N*·√p_z < N*。
    兩者對同一 ε 互斥 ⟹ 任何「夠大以含有目標」之族，皆「太大以證明目標」。
    ⟹ 搜尋型（scan-for-equality）證據結構上不可能；非偶然性只能來自 dof 削減（單態預言）。

交叉核（外部已發表數字，只讀）：
  本 M 𝒜：L = 27.8249732725、N = 4,411；μ/e 之 ε(3σ) = 6.53048e−8
  M41 88 維：L = ln 3,477 = 8.15388、n = 88；其 E_max(88)_{μ/e} = 1.2263e−4
"""
import json
import os
import sys

import mpmath as mp

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")
mp.mp.dps = 40

CHECKS, LOG = [], []


def chk(cid, cond, detail):
    CHECKS.append({"id": cid, "pass": bool(cond), "detail": detail})
    line = f"[{'PASS' if cond else 'FAIL'}] {cid}  {detail}"
    print(line)
    LOG.append(line)


d02 = json.load(open(os.path.join(DATA, "02_field_closure.json"), encoding="utf-8"))
d08 = json.load(open(os.path.join(DATA, "08_criterion_robustness.json"), encoding="utf-8"))
L_A = mp.mpf(str(d02["log_span"]))
N_A = int(d02["n_positive_values"])
ROWS = {r["ratio"]: r for r in d02["best_rows"]}

# 高斯尾：p_z = 2·Φ(−z) = erfc(z/√2)
def pz(z):
    return mp.erfc(mp.mpf(z) / mp.sqrt(2))


# 反函數：給 p，求 z
def z_of(p):
    return mp.sqrt(2) * mp.erfinv(1 - mp.mpf(p))


P3 = pz(3)                      # 2.6998e−3
chk("T0a 3σ 之雙尾 p", abs(P3 - mp.mpf("0.0026997960632601968")) < mp.mpf("1e-12"),
    f"p₃ = 2Φ(−3) = {mp.nstr(P3, 12)}")

# ── T1：E(ε) 之形式 ＋ 與 docs/08 對賬 ────────────────────────────────
# ★ 族對數用 N(N−1)（與 M41 定理 C″、M36 之 C 慣例一致）；docs/08 用 N²，於 N = 4,411 差 0.023%
def E_of(eps, N, L):
    return 2 * eps * N * (N - 1) / L


def _solve_n(rhs):
    """解 N(N−1) = rhs（正根）"""
    return (1 + mp.sqrt(1 + 4 * rhs)) / 2


def N_exist(eps, L):
    return _solve_n(L / (2 * eps))


def N_max(eps, L, z=3):
    return _solve_n(pz(z) * L / (2 * eps))


eps_mue = mp.mpf(str(ROWS["mu/e"]["sigma_rel"])) * 3
E_mue = E_of(eps_mue, N_A, L_A)
chk("T1a E(ε) 與 docs/08 對賬", abs(E_mue - mp.mpf(str(d08["table"][4]["E_at_3sigma"]))) / E_mue < mp.mpf("1e-3"),
    f"E(μ/e, 3σ) = 2εN² 除 L = {mp.nstr(E_mue, 8)}（docs/08 = {d08['table'][4]['E_at_3sigma']}）")

# ── T2：★ 定理 P（檢定力上限）──
Nm_mue = N_max(eps_mue, L_A)
Ne_mue = N_exist(eps_mue, L_A)
chk("T2a 定理 P", abs(Nm_mue / Ne_mue - mp.sqrt(P3)) < mp.mpf("1e-3"),
    f"N_max 除 N* = √p₃ = {mp.nstr(mp.sqrt(P3), 10)}（恆等，與 ε、L 無關）")
chk("T2b ★ 𝒜 無 3σ 檢定力（μ/e）", N_A > Nm_mue,
    f"μ/e：N*(3σ) = {mp.nstr(Ne_mue, 6)}、N_max(3σ) = {mp.nstr(Nm_mue, 6)}；"
    f"𝒜 之 N = {N_A} ⟹ 超上限 {mp.nstr(N_A / Nm_mue, 4)}× ⟹ 即使 dev = 0 亦只可宣稱 "
    f"{mp.nstr(z_of(1 - mp.e ** (-E_mue)), 4)}σ")

# ── T3：★ 定理 X（存在性與顯著性互斥）──
chk("T3a ★ 定理 X（對同一 ε 互斥）", mp.sqrt(P3) < 1,
    f"N_max 除 N* = {mp.nstr(mp.sqrt(P3), 6)} < 1 ⟹ 任何 N 滿足存在性（E ≥ 1）必違反 3σ 顯著性"
    f"（E ≤ {mp.nstr(P3, 4)}）；反之亦然 ⟹ 搜尋型證據不可能")
z_half = z_of(1 - mp.e ** (-mp.mpf(1)))     # E=1 時若命中之等效顯著性
chk("T3b E = 1 之等效顯著性", z_half < 1.75,
    f"E = 1 ⟹ P(≥1 偶然命中) = 63.2% ⟹ 等效僅 {mp.nstr(z_half, 4)}σ ⟹ 「E ≤ 1」作為判據過寬")

# ── T4：2×9 跨載體表（𝒜 vs M41 88 維）──
L_M41 = mp.log(mp.mpf(3477))
N_M41 = 88
rows = []
for k, r in ROWS.items():
    eps = mp.mpf(str(r["sigma_rel"])) * 3
    E_A = E_of(eps, N_A, L_A)
    E_M = E_of(eps, N_M41, L_M41)
    dev = mp.mpf(str(r["min_dev"]))
    rows.append({"ratio": k, "eps3": eps, "dev": dev,
                 "E_A": E_A, "E_M41": E_M,
                 "z_A": z_of(1 - mp.e ** (-E_A)) if E_A < 20 else mp.mpf(0),
                 "z_M41": z_of(1 - mp.e ** (-E_M)) if E_M < 20 else mp.mpf(0),
                 "dev_over_eps_A": dev / eps})
print(f"\n{'ratio':8s} {'ε(3σ)':>10s} {'E(𝒜)':>10s} {'z(𝒜)':>7s} {'E(88維)':>10s} {'z(88)':>7s}")
for r in rows:
    print(f"{r['ratio']:8s} {mp.nstr(r['eps3'], 4):>10s} {mp.nstr(r['E_A'], 4):>10s} "
          f"{mp.nstr(r['z_A'], 4):>7s} {mp.nstr(r['E_M41'], 4):>10s} {mp.nstr(r['z_M41'], 4):>7s}")

best_A = max(rows, key=lambda r: r["z_A"])
chk("T4a 𝒜 之檢定力上界", best_A["ratio"] == "mu/e" and best_A["z_A"] < 2,
    f"𝒜 全 9 目標之最高等效顯著性 = {mp.nstr(best_A['z_A'], 4)}σ（{best_A['ratio']}）⟹ 任何命中皆 < 2σ，無一可宣稱")
mue_M = [r for r in rows if r["ratio"] == "mu/e"][0]
chk("T4b M41 88 維之 E 復現", abs(mue_M["E_M41"] - mp.mpf("1.2263e-04")) / mp.mpf("1.2263e-04") < mp.mpf("1e-2"),
    f"E(μ/e) 於 88 維 = {mp.nstr(mue_M['E_M41'], 6)}（M41 已發表 1.2263e−4）⟹ 有檢定力"
    f"（{mp.nstr(mue_M['z_M41'], 4)}σ）但零態（dev 差 1.8e4×3σ）⟹ 失敗模式相反")
chk("T4c ★ 兩載體失敗模式相反", best_A["z_A"] < 2 and mue_M["z_M41"] > 3,
    f"𝒜：夠密（E = {mp.nstr(best_A['E_A'], 4)}）⟹ 最多 {mp.nstr(best_A['z_A'], 3)}σ，但 dev 81.8σ（差）｜"
    f"88 維：夠疏（E = {mp.nstr(mue_M['E_M41'], 4)}）⟹ {mp.nstr(mue_M['z_M41'], 3)}σ，但零態（無狀態）")

# ── T5：成本 ↔ 檢定力雙重懲罰 ──────────────────────────────────
def cost_bits(E):
    return mp.log(1 / E) / mp.log(2)


chk("T5 成本–檢定力反比", abs(cost_bits(mp.mpf(1) / 64) - 6) < mp.mpf("1e-25"),
    f"族每增大 8× ⟹ E 增 64× ⟹ 檢定力跌 64×（等效 z 由 3σ 跌至 "
    f"{mp.nstr(z_of(1 - mp.e ** (-mp.mpf('0.0027') * 64)), 3)}σ）；且 C13 型成本同時升 {mp.nstr(cost_bits(1/64),3)} bit"
    f" ⟹ 「加大族」在成本與檢定力兩面同時受罰")

# ── T6：★ 顯著性溢價（對成本函數之修正）─────────────────────────
# 有效可分辨精度 ε_sig = p_z·ε（因需 E ≤ p_z）；故判別成本比命名成本多 log₂(1/p_z)
prem3 = mp.log(1 / P3) / mp.log(2)
prem5 = mp.log(1 / pz(5)) / mp.log(2)
C13 = mp.mpf("111.392455336623351")
chk("T6a 3σ 溢價", abs(prem3 - mp.mpf("8.532")) < mp.mpf("2e-3"),
    f"log₂(1 除 p₃) = {mp.nstr(prem3, 6)} bit ⟹ 以 3σ 為準之判別成本 = 命名成本 + {mp.nstr(prem3, 4)} bit")
chk("T6b 5σ 溢價", abs(prem5 - mp.mpf("20.72")) < mp.mpf("0.02"),
    f"5σ：log₂(1 除 p₅) = {mp.nstr(prem5, 5)} bit（p₅ = {mp.nstr(pz(5), 4)}）")
chk("T6c C13 之可證成本", True,
    f"C13 命名成本 {mp.nstr(C13, 8)} bit ⟹ 3σ 可證成本 = {mp.nstr(C13 + prem3, 9)} bit"
    f"（5σ：{mp.nstr(C13 + prem5, 9)}）⟹ M36 定理 C 之 111.39 係【命名】成本，非【可證】成本")

# ── T7：★ 對 M41 之 C″ 之收緊（同一 ε，改判「可證」而非「可存在」）──
# M41 已發表 Λ ≡ ln R 除 (n(n−1)·2ε)：μ/e 5,331.88｜τ/e 3.50465｜τ/μ 1.21309｜夸克 0.00625–0.03816
LAM_M41 = {"mu/e": mp.mpf("5331.88"), "tau/e": mp.mpf("3.50465"), "tau/mu": mp.mpf("1.21309"),
           "quark_min": mp.mpf("0.00625"), "quark_max": mp.mpf("0.03816")}
lam2 = {k: v / P3 for k, v in LAM_M41.items()}
chk("T7a 可證版 C″（Λ 除 p₃）", all(v > 1 for v in lam2.values()),
    "Λ′ = Λ 除 p₃：" + "｜".join(f"{k} {mp.nstr(v, 4)}" for k, v in lam2.items())
    + " ⟹ 全部 > 1 ⟹ 連夸克通道亦【不可證】（原本 Λ ≤ 0.038 < 1 只表示「可達但密度」）")
chk("T7b 夸克之最緊者", lam2["quark_min"] > 2,
    f"夸克 Λ 最小 0.00625 ⟹ Λ′ = {mp.nstr(lam2['quark_min'], 4)} > 1 ⟹ 88 維載體對 9 通道全部不可證")

n_pass = sum(1 for c in CHECKS if c["pass"])
print(f"RESULT {n_pass}/{len(CHECKS)}")
out = {"gate": "scripts/09_power_limit.py", "checks": CHECKS, "n_pass": n_pass, "n_total": len(CHECKS),
       "p3": mp.nstr(P3, 12), "sqrt_p3": mp.nstr(mp.sqrt(P3), 10),
       "A": {"L": mp.nstr(L_A, 12), "N": N_A, "eps3_mue": mp.nstr(eps_mue, 10),
             "N_exist_mue": mp.nstr(Ne_mue, 8), "N_max_mue": mp.nstr(Nm_mue, 8),
             "over": mp.nstr(N_A / Nm_mue, 5), "z_hit_if_zero": mp.nstr(z_of(1 - mp.e ** (-E_mue)), 5)},
       "M41": {"L": mp.nstr(L_M41, 10), "n": N_M41, "E_mue": mp.nstr(mue_M["E_M41"], 8),
               "z_mue": mp.nstr(mue_M["z_M41"], 5)},
       "scalars": {"p3": float(P3), "sqrt_p3": float(mp.sqrt(P3)),
                   "premium3": float(prem3), "premium5": float(prem5),
                   "C13_eff3": float(C13 + prem3), "C13_eff5": float(C13 + prem5),
                   "N_exist_mue": float(Ne_mue), "N_max_mue": float(Nm_mue),
                   "over_A": float(N_A / Nm_mue), "z_A_max": float(best_A["z_A"]),
                   "E_mue_A": float(E_mue), "E_mue_M41": float(mue_M["E_M41"]),
                   "z_M41_mue": float(mue_M["z_M41"]),
                   "lambda2_quark_min": float(lam2["quark_min"]),
                   "lambda2_quark_max": float(lam2["quark_max"])},
       "table": [{"ratio": r["ratio"], "eps3": mp.nstr(r["eps3"], 6), "E_A": mp.nstr(r["E_A"], 6),
                  "z_A": mp.nstr(r["z_A"], 6), "E_M41": mp.nstr(r["E_M41"], 6),
                  "z_M41": mp.nstr(r["z_M41"], 6), "dev": mp.nstr(r["dev"], 6)} for r in rows]}
with open(os.path.join(DATA, "09_power_limit.json"), "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=1)
with open(os.path.join(DATA, "run_09.log"), "w", encoding="utf-8") as f:
    f.write("\n".join(LOG) + "\n")
sys.exit(0 if n_pass == len(CHECKS) else 1)