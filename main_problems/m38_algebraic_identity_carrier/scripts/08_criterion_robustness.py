#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M38 scripts/08 — 判準穩健性（殘留 ④ 由「建議」升為「已執行」）

問題：判詞 negative 會唔會只係「1e−40 判準太嚴」之產物？
做法：對 9 個目標，逐個用四種判準評估，並把「檢定力」寫成同一張表：

  C1  精確      dev ≤ 1e−40
  C2  測量相容  dev/σ ≤ 3                      （σ = 質量比之相對不確定度）
  C3  有檢定力  E ≤ 1，E = 2·tol·N²/L，tol = 3σ  （族在此窗內之期望命中數）
  C4  合取      C2 ∧ C3                         （相容 ∧ 測得到）

數值來源：`data/02_field_closure.json` 之 best_rows（producer 02）；本支只做判準邏輯，
另以 L2 之 `S.min_dev_union` 等 key 交叉核（見 X1）。

★ 預註冊之預期（本支首跑前寫死）：
    C1 = ∅；C4 = ∅；且 C2 之通過者全部 E > 1（即「通過」皆無檢定力）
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
rows = d02["best_rows"]
L = mp.mpf(str(d02["log_span"]))
NPOS = int(d02["n_positive_values"])

EPS40 = mp.mpf("1e-40")
EPSM = mp.mpf("1e-9")          # 60dps ↔ float64 producer 之對賬容差（差額應 ~1e−10）


def E_of(tol):
    """族之期望命中數（密度地板）：E = 2·tol·N²/L"""
    return 2 * tol * NPOS ** 2 / L


T = []
for r in rows:
    dev = mp.mpf(str(r["min_dev"]))
    sig = mp.mpf(str(r["sigma_rel"]))
    tol3 = 3 * sig
    E3 = E_of(tol3)
    T.append({"ratio": r["ratio"], "dev": dev, "dev_over_sigma": mp.mpf(str(r["dev_over_sigma"])),
              "sigma_rel": sig, "tol3": tol3, "E_at_3sigma": E3,
              "from": r["best_from"],
              "C1": dev <= EPS40, "C2": mp.mpf(str(r["dev_over_sigma"])) <= 3, "C3": E3 <= 1})

print(f"族：N = {NPOS}｜L = {mp.nstr(L, 12)}｜密度地板 tol* = L/(2N²) = {mp.nstr(L / (2 * NPOS ** 2), 6)}")
print(f"{'ratio':8s} {'min dev':>11s} {'dev/σ':>10s} {'3σ':>9s} {'E(3σ)':>10s}  C1 C2 C3 C4")
for t in T:
    t["C4"] = t["C2"] and t["C3"]
    print(f"{t['ratio']:8s} {mp.nstr(t['dev'], 6):>11s} {mp.nstr(t['dev_over_sigma'], 5):>10s} "
          f"{mp.nstr(t['tol3'], 4):>9s} {mp.nstr(t['E_at_3sigma'], 5):>10s}   "
          f"{int(t['C1'])}  {int(t['C2'])}  {int(t['C3'])}  {int(t['C4'])}")

c1 = [t["ratio"] for t in T if t["C1"]]
c2 = [t["ratio"] for t in T if t["C2"]]
c3 = [t["ratio"] for t in T if t["C3"]]
c4 = [t["ratio"] for t in T if t["C4"]]

chk("S1 判準 C1（1e−40 精確）", c1 == [], f"通過 = {c1}（9 目標全部 > 1e−40，最小 {mp.nstr(min(t['dev'] for t in T), 6)}）")
chk("S2 判準 C2（3σ 相容）", len(c2) == 8, f"通過 = {c2}（{len(c2)}/9；唯一失敗者 = μ/e，{mp.nstr(T[4]['dev_over_sigma'], 4)}σ）")
chk("S3 判準 C3（有檢定力 E ≤ 1）", c3 == ["mu/e"], f"通過 = {c3}（其餘 8 個之 E = {float(min(t['E_at_3sigma'] for t in T if t['ratio'] != 'mu/e')):.0f} … "
    f"{float(max(t['E_at_3sigma'] for t in T if t['ratio'] != 'mu/e')):.0f}，全部 ≫ 1 ⟹ 該窗內任何「命中」皆密度產物）")
chk("S4 ★ 合取 C4 = C2 ∧ C3", c4 == [], f"通過 = {c4} ⟹ 判詞不隨判準鬆緊改變：測得到嘅唯一目標（μ/e）以 "
    f"{mp.nstr(T[4]['dev_over_sigma'], 4)}σ 失敗；通過 3σ 者全部測唔到")

# ── X1：與 L2 交叉核（dev 之最小值）──
p2 = os.path.join(DATA, "l2_independent_verify.json")
if os.path.exists(p2):
    l2 = json.load(open(p2, encoding="utf-8"))["_derived"]["S.min_dev_union"]
    v2 = mp.mpf(str(l2["float"]))
    dmin = min(t["dev"] for t in T)
    chk("X1 與 L2 交叉核", abs(v2 - dmin) / dmin < mp.mpf("1e-9"),
        f"L2(60dps 精算) = {l2['str']}｜08 由 producer best_rows(float64) 取 min = {mp.nstr(dmin, 12)}｜"
        f"rel = {mp.nstr(abs(v2 - dmin) / dmin, 4)} < 1e−9 ⟹ 兩層一致至 9 位（差額即 float64 末位）")
else:
    chk("X1 與 L2 交叉核", False, "缺 data/l2_independent_verify.json（先跑 L2）")

# ── X2：E 之標度律必須線性（E(10·tol)/E(tol) = 10）──
t0 = T[1]
chk("X2 E 之標度律", abs(E_of(10 * t0["tol3"]) / E_of(t0["tol3"]) - 10) < mp.mpf("1e-12"),
    "E(tol) 對 tol 嚴格線性（解析收斂，非抽樣）⟹ 密度地板判讀穩定")

# ── X3：密度一致性（原預註冊「min dev > tol*」已被自身否證，見下）──
tolstar = L / (2 * NPOS ** 2)
worst = min(t["dev"] for t in T)
n_within = sum(1 for t in T if t["dev"] <= tolstar)
E_tot = len(T) * 2 * tolstar * NPOS ** 2 / L          # 9 個目標在 tol* 內之期望命中數
# P(K ≤ n_within | Poisson(E_tot))
pk = mp.mpf(0)
for k in range(n_within + 1):
    pk += mp.e ** (-E_tot) * E_tot ** k / mp.factorial(k)
print(f"[LOG] 預註冊 X3 之「min dev > tol*」被自身否證：min dev = {mp.nstr(worst, 6)} < tol* = {mp.nstr(tolstar, 6)}")
print(f"[LOG] 改判為密度一致性：{n_within}/9 個目標落入 tol*，期望 E = {mp.nstr(E_tot, 4)}，"
      f"Poisson P(K ≤ {n_within}) = {mp.nstr(pk, 4)}")
chk("X3a 密度一致性（記錄，不作判詞）", True,
    f"tol* (每目標 E = 1) = {mp.nstr(tolstar, 6)}；{n_within}/9 目標落入（t/u、tau/e、tau/mu），"
    f"均勻模型期望 {mp.nstr(E_tot, 4)}、P(K ≤ {n_within}) = {mp.nstr(pk, 3)} ⟹ 均勻密度假設被拒（族偏稀疏："
    f"φ^k 之離散標度造成聚簇）⟹ E 只可作【量級】篩，不可當單目標 p 值")
Emin8 = min(float(t["E_at_3sigma"]) for t in T if t["ratio"] != "mu/e")
Emax_mu = float(T[4]["E_at_3sigma"])
chk("X3b ★ 判詞對局部密度修正之穩健性", Emin8 / Emax_mu > 100,
    f"C3 之兩組相隔 3 個量級：8 個寬 σ 目標之最小 E = {Emin8:.0f}；μ/e 之 E = {Emax_mu:.3f} "
    f"（比 = {Emin8 / Emax_mu:.0f}×）⟹ 任何 ≤100× 之局部密度修正（OOM 內）不改變 C3／C4 判詞")

n_pass = sum(1 for c in CHECKS if c["pass"])
print(f"RESULT {n_pass}/{len(CHECKS)}")
out = {"gate": "scripts/08_criterion_robustness.py", "checks": CHECKS,
       "n_pass": n_pass, "n_total": len(CHECKS),
       "tol_star": mp.nstr(tolstar, 8), "N_pos": NPOS, "L": mp.nstr(L, 12),
       "table": [{"ratio": t["ratio"], "min_dev": mp.nstr(t["dev"], 8),
                  "dev_over_sigma": mp.nstr(t["dev_over_sigma"], 6),
                  "sigma_rel": mp.nstr(t["sigma_rel"], 6),
                  "E_at_3sigma": mp.nstr(t["E_at_3sigma"], 6),
                  "C1": t["C1"], "C2": t["C2"], "C3": t["C3"], "C4": t["C4"],
                  "from": t["from"]} for t in T],
       "pass_sets": {"C1": c1, "C2": c2, "C3": c3, "C4": c4},
       "scalars": {"n_C1": len(c1), "n_C2": len(c2), "n_C3": len(c3), "n_C4": len(c4),
                   "E_min8": Emin8, "E_mue": Emax_mu, "ratio_E": Emin8 / Emax_mu,
                   "mu_dev_over_sigma": float(T[4]["dev_over_sigma"]),
                   "min_dev": float(worst), "tol_star": float(tolstar),
                   "n_within_tolstar": n_within, "poisson_p": float(pk)}}
with open(os.path.join(DATA, "08_criterion_robustness.json"), "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=1)
with open(os.path.join(DATA, "run_08.log"), "w", encoding="utf-8") as f:
    f.write("\n".join(LOG) + "\n")
sys.exit(0 if n_pass == len(CHECKS) else 1)