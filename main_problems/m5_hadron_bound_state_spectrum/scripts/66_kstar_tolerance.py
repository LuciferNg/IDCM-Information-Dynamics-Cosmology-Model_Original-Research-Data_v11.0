#!/usr/bin/python3
"""M5 scripts/66 — k* 之 ε-依賴（核 M1 2026-12-21T22:03 之精算）

判定項（逐條對應 docs/65）：
  W1 重現 M1 之 2.761704e−4：m_c = 1270、k = 12 時容量 λ_max(12)·M₀ 之相對缺口
  W2 k*(ε) 表：ε ∈ {0, 1e−4, 1e−3, 1e−2} × m_c ∈ {1270, 1273}
     —— M1 判：1270 於 ε = 1e−3 得 12、1273（PDG2022）得 13
  W3 τ 之穩健性：m_τ ∈ {1776.86, 1776.93, 1777.0} 於 ε = 0 與 1e−3 是否皆 19
  W4 單調性：λ_max(k) 嚴格遞增（k = 1…44）⟹ k* 可解析（非掃描）
  W5 四項同標紀律之量化：列出引 k* 所需之四元組 (m, PDG 年, M₀, ε)

數據來源：本檔自算（mpmath 50 dps）；不讀 M1 data/51。
輸出：data/66_kstar_tolerance.json
"""
import json
import os
from mpmath import mp, mpf, sin, pi, nstr

mp.dps = 50
GAMMA = lambda n: 4 * sin(pi * n / 88) ** 2
LAM = lambda k: 4 * k - sum(GAMMA(j) for j in range(k))     # 虧量形（docs/64）
M0 = mpf("27.9009145112")                                   # M1 正典
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE) if os.path.basename(HERE) == "scripts" else HERE

def kstar(m, eps):
    """最小 k 使 λ_max(k)·M₀ ≥ m·(1−ε)；ε 為容許相對缺口。"""
    for k in range(1, 45):
        if LAM(k) * M0 >= m * (1 - eps):
            return k
    return None

out = {}

# ---- W1 M1 之 2.761704e−4 ----
cap12 = LAM(12) * M0
def_w1 = (mpf("1270") - cap12) / mpf("1270")
out["W1"] = {"cap_k12": nstr(cap12, 14), "m_c": "1270", "rel_deficit": nstr(def_w1, 8),
             "m1_reported": "2.761704e-4", "abs_diff_from_m1": nstr(abs(def_w1 - mpf("2.761704e-4")), 3)}

# ---- W2 k*(ε) ----
EPS = ("0", "1e-4", "1e-3", "1e-2")
grid = {}
for m in ("1270", "1273"):
    grid[m] = {e: kstar(mpf(m), mpf(e)) for e in EPS}
out["W2"] = {"grid": grid,
             "m1_claim": {"1270@1e-3": 12, "1273@1e-3": 13},
             "match_1270": grid["1270"]["1e-3"] == 12,
             "match_1273": grid["1273"]["1e-3"] == 13}

# ---- W3 τ 穩健性 ----
tau = {}
for m in ("1776.86", "1776.93", "1777.0"):
    tau[m] = {"eps0": kstar(mpf(m), mpf("0")), "eps1e-3": kstar(mpf(m), mpf("1e-3")),
              "rel_deficit_k18": nstr((mpf(m) / M0 - LAM(18)) / (mpf(m) / M0), 6)}
out["W3"] = {"tau": tau, "robust": all(v["eps0"] == 19 and v["eps1e-3"] == 19 for v in tau.values())}

# ---- W4 單調性 ----
diffs = [LAM(k + 1) - LAM(k) for k in range(1, 44)]
out["W4"] = {"strictly_increasing": all(d > 0 for d in diffs),
             "min_step": nstr(min(diffs), 12), "max_step": nstr(max(diffs), 12),
             "note": "λ_max(k+1)−λ_max(k) = γ_{44−k} > 0 ⟹ 嚴格遞增 ⟹ k* 為單調臨界、可解析求取（非掃描）"}

# ---- W5 四項同標紀律 ----
out["W5"] = {"quadruple": ["m 值", "PDG 年份", "M₀", "ε"],
             "example": "k*(c) = 12 若 (m_c = 1270, M₀ = 27.9009145112, ε = 1e−3)；= 13 若 ε = 0 或 m_c = 1273（PDG2022）",
             "rule": "凡引 k* 須同標四項；缺 ε 即可能差一"}

with open(os.path.join(ROOT, "data", "66_kstar_tolerance.json"), "w", encoding="utf-8") as fh:
    json.dump(out, fh, ensure_ascii=False, indent=1)

print("[W1] m_c = 1270、k = 12：容量 = %s ⟹ 相對缺口 = %s（M1 報 2.761704e−4，差 %s）"
      % (nstr(cap12, 12), nstr(def_w1, 8), out["W1"]["abs_diff_from_m1"]))
print("[W2] k*(ε)：m_c=1270 ⟹ %s ；m_c=1273 ⟹ %s"
      % ({e: grid["1270"][e] for e in EPS}, {e: grid["1273"][e] for e in EPS}))
print("     M1 判 1270@1e−3=12、1273@1e−3=13 ⟹ %s / %s"
      % (out["W2"]["match_1270"], out["W2"]["match_1273"]))
print("[W3] τ：%s ⟹ 穩健 = %s" % ({k: (v["eps0"], v["eps1e-3"]) for k, v in tau.items()}, out["W3"]["robust"]))
print("[W4] λ_max 嚴格遞增 = %s（步長 %s … %s）⟹ k* 可解析"
      % (out["W4"]["strictly_increasing"], out["W4"]["min_step"], out["W4"]["max_step"]))
print("[W5] 同標四元組：%s" % "、".join(out["W5"]["quadruple"]))
print("\n-> data/66_kstar_tolerance.json")
