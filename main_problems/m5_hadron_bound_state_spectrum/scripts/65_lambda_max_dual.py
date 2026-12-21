#!/usr/bin/python3
"""M5 scripts/65 — 獨立核 M1 之 λ_max 對偶形（2026-12-21T14:49 發還）

判定項（逐條對應 docs/64）：
  V1 鏡像恆等式 γ_n + γ_{44−n} = 4（n = 0…44）——結構證明：sin²θ + cos²θ = 1 ⟹ γ_{44−n} = 4cos² = 4 − γ_n
  V2 對偶形 λ_max(k) = 4k − Σ_{j=0}^{k−1} γ_j = γ₄₄ + Σ_{j=1}^{k−1} γ_{44−j}，k = 1…44；並核 λ_max(44) = 90 = Σγ
  V3 逐值表（k = 1,2,4,8,12,13,18,19,44）＋ 與 M1 所報 λ_max(4) = 15.9288408449、λ_max(8) = 31.296348212 對照
  V4 k*（單量子可行之最小支撐）：c = 13、τ = 19（並核前一步不足）；b、t 因 m/M₀ > λ_max(44) = 90 ⟹ 需多檔
  V5 以對偶值重算四模界：兩組外部輸入 ⟹ 389 / 390（與直和差 0 ⟹ 我記之 390 不變）
  V6 EX1 用法審計：掃 docs/62、docs/63 是否含「支撐 ≤ 8 可行」型推論（M1 04:11 明令不可）

數據來源：本檔自算（mpmath 60 dps）；**不讀** M1 data/40（禁 import，重建為先）。
輸出：data/65_lambda_max_dual.json
"""
import json
import os
from mpmath import mp, mpf, sin, pi, cos, nstr, ceil

mp.dps = 60
GAMMA = lambda n: 4 * sin(pi * n / 88) ** 2          # γ_n，n = 0…44（γ_0 = 0）
def lam_direct(k): return sum(GAMMA(44 - j) for j in range(k))       # k 個最大 γ 之和
def lam_dual(k):   return 4 * k - sum(GAMMA(j) for j in range(k))    # 虧量形
SUM_G = sum(GAMMA(n) for n in range(1, 45))
M0_CANON = mpf("27.9009145112")          # M1 正典
M0_MINE = mpf("27.8794588626")           # 我 V5 反解值（m_t = 172760）

out = {}

# ---- V1 鏡像恆等式 ----
dev1 = max(abs(GAMMA(n) + GAMMA(44 - n) - 4) for n in range(0, 45))
out["V1"] = {"max_dev": nstr(dev1, 3), "n_checked": 45,
             "structural_proof": "γ_{44−n} = 4 sin²(π(44−n)/88) = 4 cos²(πn/88) = 4 − γ_n（sin²+cos²=1）⟹ 恆等式為結構性，非數值巧合"}

# ---- V2 對偶形 ----
rows = {}
for k in range(1, 45):
    d, u = lam_direct(k), lam_dual(k)
    rows[k] = {"direct": nstr(d, 25), "dual": nstr(u, 25), "diff": nstr(abs(d - u), 3)}
dev2 = max(abs(lam_direct(k) - lam_dual(k)) for k in range(1, 45))
out["V2"] = {"max_dev": nstr(dev2, 3), "lam44": nstr(lam_dual(44), 30),
             "sum_gamma": nstr(SUM_G, 30), "lam44_eq_sum": abs(lam_dual(44) - SUM_G) < mpf("1e-40"),
             "rows_sample": {k: rows[k] for k in (1, 2, 4, 8, 12, 13, 18, 19, 44)}}

# ---- V3 與 M1 所報值對照 ----
out["V3"] = {
    "lam4": nstr(lam_dual(4), 25), "m1_lam4": "15.9288408449",
    "lam4_rel_diff": nstr(abs(lam_dual(4) - mpf("15.9288408449")) / mpf("15.9288408449"), 3),
    "lam8": nstr(lam_dual(8), 25), "m1_lam8": "31.296348212",
    "lam8_rel_diff": nstr(abs(lam_dual(8) - mpf("31.296348212")) / mpf("31.296348212"), 3),
}

# ---- V4 k*（單量子最小支撐）----
MASS = {"c": mpf("1270"), "tau": mpf("1776.86"), "b": mpf("4180"), "t": mpf("172570")}
ks = {}
for name, m in MASS.items():
    need = m / M0_CANON
    k = next((k for k in range(1, 45) if lam_dual(k) >= need), None)
    ks[name] = {"m": nstr(m, 8), "m_over_M0": nstr(need, 10), "k_star": k,
                "lam_k": nstr(lam_dual(k), 12) if k else None,
                "lam_prev": nstr(lam_dual(k - 1), 12) if k and k > 1 else None,
                "prev_shortfall": nstr(need - lam_dual(k - 1), 8) if k and k > 1 else None,
                "prev_shortfall_rel": nstr((need - lam_dual(k - 1)) / need, 4) if k and k > 1 else None,
                "single_quantum_ok": k is not None}
out["V4"] = {"k_star": ks, "m1_claim": {"c": 13, "tau": 19},
             "match_c": ks["c"]["k_star"] == 13, "match_tau": ks["tau"]["k_star"] == 19,
             "b_t_multi_file": "b、t 之 m/M₀ = %s / %s 皆 > λ_max(44) = 90 ⟹ 單量子不可行、需多檔" %
                               (nstr(MASS['b'] / M0_CANON, 8), nstr(MASS['t'] / M0_CANON, 8))}

# ---- V5 四模界（對偶值）----
combos = {"M1 正典（172570, 27.9009145112）": (mpf("172570"), M0_CANON),
          "我 V5 用（172760, 27.8794588626）": (mpf("172760"), M0_MINE)}
five = {}
for name, (mt, m0) in combos.items():
    r = mt / (lam_dual(4) * m0)
    five[name] = {"ratio": nstr(r, 12), "ceil": int(ceil(r)), "diff_from_direct": nstr(abs(lam_direct(4) - lam_dual(4)), 3)}
out["V5"] = five

# ---- V6 EX1 用法審計 ----
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE) if os.path.basename(HERE) == "scripts" else HERE
BAD = ("支撐 ≤ 8 可行", "支撐≤8 可行", "支撐 ≤ 8 不可行", "支撐≤8 不可行")
hits = []
for f in ("docs/62_residual_and_upstream.md", "docs/63_inbound_round5.md"):
    p = os.path.join(ROOT, f)
    if os.path.exists(p):
        txt = open(p, encoding="utf-8").read()
        for b in BAD:
            if b in txt:
                hits.append(f"{f}::{b}")
out["V6"] = {"forbidden_phrases": list(BAD), "hits": hits, "clean": not hits}

with open(os.path.join(ROOT, "data", "65_lambda_max_dual.json"), "w", encoding="utf-8") as fh:
    json.dump(out, fh, ensure_ascii=False, indent=1)

# ---- 報告 ----
print("[V1] 鏡像恆等式 γ_n+γ_{44−n}=4：n=0…44 最大差 = %s（結構：sin²+cos²=1 ⟹ 恆等）" % nstr(dev1, 3))
print("[V2] 對偶形 λ_max(k)=4k−Σγ：k=1…44 最大差 = %s；λ_max(44) = %s，Σγ = %s（相等=%s）"
      % (nstr(dev2, 3), nstr(lam_dual(44), 20), nstr(SUM_G, 20), out["V2"]["lam44_eq_sum"]))
print("[V3] λ_max(4) = %s（M1 報 15.9288408449，rel %s）；λ_max(8) = %s（M1 報 31.296348212，rel %s）"
      % (nstr(lam_dual(4), 20), out["V3"]["lam4_rel_diff"], nstr(lam_dual(8), 20), out["V3"]["lam8_rel_diff"]))
for name, r in ks.items():
    if r["single_quantum_ok"]:
        print("[V4] %-4s m/M₀ = %-11s ⟹ k* = %2d（λ = %-12s；前一步 λ = %-12s 不足，缺口 %s，相對 %s）"
              % (name, r["m_over_M0"], r["k_star"], r["lam_k"], r["lam_prev"],
                 r["prev_shortfall"], r["prev_shortfall_rel"]))
    else:
        print("[V4] %-4s m/M₀ = %-11s ⟹ 單量子不可行（> λ_max(44) = 90），需多檔" % (name, r["m_over_M0"]))
print("     M1 報 c=13、τ=19 ⟹ 核對 %s / %s" % (out["V4"]["match_c"], out["V4"]["match_tau"]))
for name, r in five.items():
    print("[V5] %s ⟹ t/λ_max(4) = %s ⟹ ⌈⌉ = %d（對偶與直和差 %s）"
          % (name, r["ratio"], r["ceil"], r["diff_from_direct"]))
print("[V6] EX1 用法審計（禁『支撐 ≤ 8 可行／不可行』推論）：%s" %
      ("✅ 0 處 ⟹ 無需更正" if out["V6"]["clean"] else "🔴 %s" % out["V6"]["hits"]))
print("\n-> data/65_lambda_max_dual.json")
