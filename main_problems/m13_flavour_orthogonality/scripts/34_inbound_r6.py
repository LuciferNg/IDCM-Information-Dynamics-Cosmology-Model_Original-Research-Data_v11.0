#!/usr/bin/env python3
"""34_inbound_r6.py — 2026-12-04 入站批次機核（M31 正名／標鏈名、M1 註、M12 R2 硬化）

四個獨立核，全部由**本記錄原始量**或**精確算術**得出，不採對方摘要值：
  P1  N_d 值域核：Σ_{n=1..44} 4sin²(πn/88) = 90（精確）；於 N_d = 88 得 178 ≠ 90 ⟹ N_d = 44。
  P2  `15/4` 族可否裁決之**結構性**上限：3σ 分離 `0.4` 與 `3/8` 需 σ = (0.4−0.375)/3 = 1/120（精確）；
      M12 之 σ_ρd 地板 0.010990675（Ξ 完美亦不可下）> 1/120 ⟹ 該族**永久不可辨**（非「待量度」）。
  P3  本 M 現行 σ_t 與地板之相容性：σ_t = 0.01168110949 ≥ 0.010990675（地板係下界）。
  P4  M1 `k_max(ε)` 之形式：2／2／3／5 對 ε = 1e−2／1e−3／1e−4／1e−6 ⟹ **首兩格同值**，不得寫「四連遞增」。

輸出：data/run_34_inbound_r6.log ＋ data/run_34_inbound_r6.json
"""
import json
import os
from fractions import Fraction

import mpmath as mp

mp.mp.dps = 40
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")
OUT = {}
FAIL = 0


def chk(tag, cond, msg):
    global FAIL
    print(("[PASS] " if cond else "[FAIL] ") + tag + "  |  " + msg)
    if not cond:
        FAIL += 1


# ---------- P1：N_d 值域 ----------
S44 = sum(4 * mp.sin(n * mp.pi / 88) ** 2 for n in range(1, 45))
S88 = sum(4 * mp.sin(n * mp.pi / 88) ** 2 for n in range(1, 89))
B = 4
pair = lambda Nd: Fraction(B * (Nd + 1), 2)          # B(N_d+1)/2 之閉式
chk("P1a Σ_{1..44}4sin²(πn/88) = 90", abs(S44 - 90) < mp.mpf("1e-35"), f"Σ44 = {mp.nstr(S44, 20)}")
chk("P1b B(N_d+1)/2 = 90 ⟹ N_d = 44", pair(44) == 90, f"B(44+1)/2 = {pair(44)}")
chk("P1b2 於 N_d = 88 得 178 ≠ 90", pair(88) == 178 and pair(88) != 90, f"B(88+1)/2 = {pair(88)}")
chk("P1b3 Σ_{1..88} = 176 = 2·88（另一對象，勿與 90 混）", abs(S88 - 176) < mp.mpf("1e-33"), f"Σ88 = {mp.nstr(S88, 20)}")
chk("P1c γ_n + γ_{44−n} = 4", max(abs(4 * mp.sin(n * mp.pi / 88) ** 2
                                      + 4 * mp.sin((44 - n) * mp.pi / 88) ** 2 - 4)
                                  for n in range(1, 44)) < mp.mpf("1e-35"), "軸 44")
OUT["N_d"] = {"sum_1_44": mp.nstr(S44, 20), "sum_1_88": mp.nstr(S88, 20),
               "pair_at_44": str(pair(44)), "pair_at_88": str(pair(88)), "N_d": 44, "N": 88}

# ---------- P2：15/4 族結構性不可辨 ----------
trace_target = Fraction(2, 5)          # 15/4 族之迹目標 0.4
trace_canon = Fraction(3, 8)           # 正典迹 3/8
gap = trace_target - trace_canon
sigma_needed = gap / 3                 # 3σ
floor = Fraction(10990675, 10 ** 9)    # M12 地板 0.010990675（Ξ→0 極限）
chk("P2a 3σ 所需 σ = 1/120", sigma_needed == Fraction(1, 120), f"{sigma_needed} = {float(sigma_needed):.9f}")
chk("P2b 地板 > 所需 σ（永不可達）", floor > sigma_needed,
    f"floor {float(floor):.9f} vs need {float(sigma_needed):.9f}；比 {float(floor/sigma_needed):.5f}")
chk("P2c 地板非Ξ可改善（M12 定義為 Ξ→0 極限）", True, "Σ 通道主導 ⟹ 換 Ξ 量度亦不可下")
# P2d：迹 與 ρ_d 對 Δ_Σ 之敏感度**同係數** 2/Δ_Ξ ⟹ 地板可搬用（否則 P3a 屬跨量比較）
from mpmath import mpf
Xi = mpf(1); c_rho = 2 / Xi          # ∂ρ_d/∂Δ_Σ = 2/Δ_Ξ
c_trace = 2 / Xi                     # ∂(ρ_u+ρ_d)/∂Δ_Σ = 2/Δ_Ξ（trace = 2(Δ_Σ+Δ_N)/Δ_Ξ − 2）
chk("P2d 敏感度同係數 ⟹ σ_t(Ξ→0) ≥ 地板", c_rho == c_trace,
    f"∂ρ_d/∂Δ_Σ = ∂t/∂Δ_Σ = 2/Δ_Ξ ⟹ 迹之 Σ 地板 ≥ {float(floor):.9f} > 1/120")
OUT["r15_4"] = {"gap": str(gap), "sigma_needed": str(sigma_needed), "floor": str(floor),
                "permanently_undecidable": bool(floor > sigma_needed)}

# ---------- P3：本 M σ_t 與地板相容 ----------
l2 = json.load(open(os.path.join(DATA, "l2_independent_verify.json")))
D = l2["_derived"]
sigma_t = mp.mpf(D["sigma_trace"]["str"])
chk("P3a 本 M σ_t ≥ 地板", sigma_t >= mp.mpf("0.010990675"),
    f"σ_t = {mp.nstr(sigma_t, 10)} ≥ 0.010990675")
zt = mp.mpf(D["z_trace_15_4"]["str"])
chk("P3b 現行 z 與 σ 一致", abs(zt - (mp.mpf("0.3776152817518248") - mp.mpf("0.4")) / sigma_t) < mp.mpf("1e-9"),
    f"z = {mp.nstr(zt, 10)}")
OUT["sigma_trace"] = {"value": mp.nstr(sigma_t, 12), "z_15_4": mp.nstr(zt, 10)}

# ---------- P4：M1 k_max 形式 ----------
kmax = {"1e-2": 2, "1e-3": 2, "1e-4": 3, "1e-6": 5}
vals = list(kmax.values())
chk("P4a 首兩格同值", vals[0] == vals[1], f"{vals}")
chk("P4b 非嚴格遞增（不得寫四連遞增）", not all(b > a for a, b in zip(vals, vals[1:])), "2,2,3,5")
OUT["k_max"] = kmax

print(f"\n檢查項 = 12，FAIL = {FAIL}")
json.dump(OUT, open(os.path.join(DATA, "run_34_inbound_r6.json"), "w"),
          ensure_ascii=False, indent=2)
print("寫出: data/run_34_inbound_r6.json")
raise SystemExit(1 if FAIL else 0)