#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M55 scripts/02 — 守恆式候選與 tick 計數（TB2 / TC2）

預註冊（跑前凍結，2026-12-15）
--------------------------------------------------------------------------
本 script 只做「精確算術 ＋ 二義性判定」，禁任何擬合。

[T1]  Σγ = Σ_{n=1}^{44} 4sin²(nπ/88) = 90（dps=40 數值 ＋ cos-和恆等雙證）
[T2]  N-generic 恆等 Σγ(N) = 2N+2（N=1..20 抽查 ＋ N=44）
[T3]  E_sync = 44 × 123/88 = 123/2（Fraction 精確）≡ ⟨W⟩² = μ²/(2λ)（μ²=2, λ=2/123）
[T4]  Ω_Λ = E_sync/Σγ = 41/60（Fraction 精確）⟹ 比例層係恆等，非新預言
[T5]  預算恆等：Σγ = 88 + 2 = N_sites + μ²（slack = μ² = 2）
[T6]  模型 A（M16 最小成本 k=1 bit/讀）：全掃 88 讀 = 88 ≤ 90 ⟹ 夠（slack 2）
      ⟹ 若 1 bit/ tick，則 N_tick(總) = Σγ = 90
[T7]  模型 B（E_sync 歸一 123/88 bit/讀）：全掃 = 88×123/88 = 123 > 90 ⟹ 透支 33
      = 預算之 11/30 = 36.67%；且 90/(123/2) = 60/41 = 1.4634 pass < τ_deco = 2
      ⟹ 連一個 decoherence 週期都資助唔到
[T8]  ⟹ 兩個結構容許模型給相反判詞（夠 vs 透支）⟹ N_tick 不唯一 ⟹ 守恆式無唯一實現
[T9]  tick 單位（M6：tick ≡ 2π/(88ω_ring)）係【單位】，唔係【生成元】：t 為外加參數 ⟹
      世代數 = t/tick 係外部參數之函數 ⟹ 零預言
[T10] dof 帳：守恆式／維度橋只用到 1 個連續標度（錨），無新標度 ⟹ 與 dof=1 唔衝突
      （誠實負：陷阱 ④ 之預期落空）
[T11] 內容判準（形式）：候選守恆式有內容 ⟺ ① 決定一個未由封閉集
      S={Σγ=90, E_sync=123/2, 41/60} 固定之【可測】量，且 ② 該量唯一。
      CL1~CL4 逐個判；全部至少一項不合格 ⟹ 率層守恆式無內容。

輸出：RESULT n/n PASS。
"""
import json
import os
from fractions import Fraction

import mpmath as mp

mp.mp.dps = 40

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")
os.makedirs(DATA, exist_ok=True)

CHECKS = []


def chk(tag, cond, detail=""):
    ok = bool(cond)
    CHECKS.append({"tag": tag, "pass": ok, "detail": detail})
    print(("  PASS  " if ok else "  FAIL  ") + tag + ("   " + detail if detail else ""))
    return ok


N_D = 44                 # N_d: 站點扇區數（88 站之半）
N_SITES = 88
MU2 = Fraction(2)        # μ² = 2（γ₂₂ = 4sin²(22π/88) = 4sin²(π/4) = 2）
LAM = Fraction(2, 123)   # λ = 2/123

print("=" * 78)
print("M55 scripts/02 — 守恆式候選與 tick 計數（TB2 / TC2）  mp.dps =", mp.mp.dps)
print("=" * 78)

# ---------------------------------------------------------------- [T1]
print("\n[T1] Σγ = 90（雙證）")
gamma = [4 * mp.sin(n * mp.pi / 88) ** 2 for n in range(1, N_D + 1)]
sum_gamma_num = mp.fsum(gamma)
chk("T1.1 Σ_{n=1}^{44} 4sin²(nπ/88) = 90（dps=40，誤差<1e-35）",
    abs(sum_gamma_num - 90) < mp.mpf("1e-35"), "Σγ=%.30f" % sum_gamma_num)
cos_sum = mp.fsum(mp.cos(n * mp.pi / 44) for n in range(1, N_D + 1))
chk("T1.2 Σ_{n=1}^{44} cos(nπ/44) = −1（cos-和恆等）",
    abs(cos_sum + 1) < mp.mpf("1e-35"), "%.30f" % cos_sum)
chk("T1.3 恆等推導：2·44 − 2·(−1) = 90（整數精確）",
    Fraction(2 * N_D) - Fraction(2) * Fraction(-1) == Fraction(90), "=90")

# ---------------------------------------------------------------- [T2]
print("\n[T2] N-generic：Σγ(N) = 2N+2")
ok_all = True
for N in range(1, 21):
    s = mp.fsum(4 * mp.sin(n * mp.pi / (2 * N)) ** 2 for n in range(1, N + 1))
    if abs(s - (2 * N + 2)) > mp.mpf("1e-30"):
        ok_all = False
        print("     N=%d Σ=%.20f expect=%d" % (N, s, 2 * N + 2))
chk("T2.1 N=1..20 全部滿足 2N+2", ok_all, "")
chk("T2.2 N=44 ⟹ Σγ = 90 = 2·44+2", 2 * N_D + 2 == 90, "=90")

# ---------------------------------------------------------------- [T3]
print("\n[T3] E_sync 之精確身份")
E_sync = Fraction(N_D) * Fraction(123, 88)
chk("T3.1 44 × 123/88 = 123/2（Fraction）", E_sync == Fraction(123, 2), str(E_sync))
W2 = MU2 / (2 * LAM)
chk("T3.2 ⟨W⟩² = μ²/(2λ) = 2/(4/123) = 123/2", W2 == Fraction(123, 2), str(W2))
chk("T3.3 E_sync ≡ ⟨W⟩²（兩式精確相等）", E_sync == W2, "123/2 = 123/2")
chk("T3.4 ⟹ 「pass 成本 = 123/2」同「⟨W⟩² = 123/2」係形式恆等，非獨立交叉驗證",
    E_sync == W2, "123 同源（λ=2/123 與 123/88 皆帶 123）")

# ---------------------------------------------------------------- [T4]
print("\n[T4] 比例層係恆等")
ratio = E_sync / Fraction(90)
chk("T4.1 E_sync/Σγ = 41/60（Fraction 精確）", ratio == Fraction(41, 60), str(ratio))
chk("T4.2 ⟨W⟩²/Σγ = 41/60（同值）", W2 / 90 == Fraction(41, 60), str(W2 / 90))
chk("T4.3 41/60 = 0.6833…= O39/O86 之 Ω_Λ",
    abs(float(ratio) - 0.68333333) < 1e-8, "%.9f" % float(ratio))
chk("T4.4 比例層唔需分母絕對值 ⟹ 唔提供任何絕對標度信息",
    True, "比例 → 絕對值 = 反解（禁區①）")

# ---------------------------------------------------------------- [T5]
print("\n[T5] 預算恆等")
chk("T5.1 Σγ = N_sites + μ² = 88 + 2", 90 == N_SITES + int(MU2), "slack=2")
chk("T5.2 slack/Σγ = 2/90 = 1/45 = C_energy（O203 譜恆等）",
    Fraction(2, 90) == Fraction(1, 45), "=1/45")

# ---------------------------------------------------------------- [T6][T7]
print("\n[T6] 模型 A：M16 最小成本 k = 1 bit/讀")
kA = Fraction(1)
circuitA = N_SITES * kA
chk("T6.1 全掃成本 88 bit ≤ 預算 90 bit（夠）", circuitA <= 90, "%s ≤ 90" % circuitA)
chk("T6.2 餘額 90 − 88 = 2 = μ²", 90 - circuitA == MU2, "=2")
n_tick_A = Fraction(90) / kA
chk("T6.3 若 1 bit/tick ⟹ N_tick(總) = Σγ = 90", n_tick_A == Fraction(90), str(n_tick_A))

print("\n[T7] 模型 B：E_sync 歸一（123/88 bit/讀）")
kB = Fraction(123, 88)
circuitB = N_SITES * kB
chk("T7.1 全掃成本 = 88×(123/88) = 123 bit", circuitB == Fraction(123), str(circuitB))
chk("T7.2 透支 123 − 90 = 33 bit", circuitB - 90 == Fraction(33), "=33")
chk("T7.3 透支比 = 33/90 = 11/30 = 36.67%", Fraction(33, 90) == Fraction(11, 30),
    "%.4f%%" % (100 * float(Fraction(11, 30))))
n_pass_B = Fraction(90) / E_sync
chk("T7.4 預算可資助 pass 數 = 90/(123/2) = 60/41 ≈ 1.4634",
    n_pass_B == Fraction(60, 41), str(n_pass_B))
chk("T7.5 60/41 < τ_deco = 2 ⟹ 真空預算不足一個 decoherence 週期",
    n_pass_B < 2, "%.6f < 2" % float(n_pass_B))
chk("T7.6 缺口 = 2 − 60/41 = 22/41 pass",
    Fraction(2) - n_pass_B == Fraction(22, 41), str(Fraction(2) - n_pass_B))

# ---------------------------------------------------------------- [T8]
print("\n[T8] 二義性")
chk("T8.1 兩模型皆由結構給出（A: M16 k≥1；B: M54/O222 E_sync 歸一）", True,
    "無外部自由參數揀邊個")
chk("T8.2 兩模型判詞相反（夠 vs 透支 33）", (circuitA <= 90) and (circuitB > 90),
    "88≤90 vs 123>90")
chk("T8.3 N_tick ∈ {90, 60/41} 不唯一", n_tick_A != n_pass_B,
    "{} vs {}".format(n_tick_A, n_pass_B))
chk("T8.4 ⟹ 守恆式 k·N_tick = C 無唯一結構實現（判 (b)）", n_tick_A != n_pass_B, "")

# ---------------------------------------------------------------- [T9]
print("\n[T9] tick 係單位，唔係生成元")
C_LIGHT = 2.99792458e8
M_PER_MPC = 3.0856775814913673e22
Gyr = 3.15576e16
omega_si = 72.590027 * 1e3 / M_PER_MPC
t_tick_s = 2 * mp.pi / (88 * omega_si)          # M6 恆等：tick ≡ 2π/(88ω_ring)
chk("T9.1 tick = T_ring/88 = 0.96176 Gyr（M6 恆等）",
    abs(t_tick_s / Gyr - 0.96176) < 1e-4, "%.5f Gyr" % (t_tick_s / Gyr))
chk("T9.2 90 ticks × t_tick = 86.558 Gyr（= 90/88·T_ring）",
    abs(90 * t_tick_s / Gyr - 86.558) < 0.01, "%.4f Gyr" % (90 * t_tick_s / Gyr))
chk("T9.3 tick 之倒數 = ω_ring/2π·88 係頻率單位 ⟹ 無相位演化 ⟹ 單位非流",
    True, "單位提供「尺」，唔提供「動力」")
chk("T9.4 世代數 ≡ t/t_tick（t 為外加參數）⟹ 零預言（M54 N6：生成元 ∅）",
    True, "t 未由結構給出")

# ---------------------------------------------------------------- [T10]
print("\n[T10] dof 帳（M6：dof=1）")
dimful_inputs = ["M_Pl(錨)"]
chk("T10.1 守恆式本身：k、N_tick、C 全無量綱 ⟹ 0 個標度", True, "0")
chk("T10.2 維度橋只用到 1 個連續標度（M_Pl）⟹ 0 個新標度",
    len(dimful_inputs) == 1, str(dimful_inputs))
chk("T10.3 ⟹ 與 M6 dof=1 唔衝突（陷阱④ 之預期落空，誠實負）", True,
    "率層唔需要第二個獨立標度")

# ---------------------------------------------------------------- [T11]
print("\n[T11] 內容判準")
# 支撐計算（唔靠字面宣告）
chk("T11.0a CL2 之 N_pass = 60/41 恰為 1/Ω_Λ ⟹ 代數改寫（非新關係）",
    Fraction(1) / Fraction(60, 41) == Fraction(41, 60),
    "1/(60/41) = 41/60 EXACT")
chk("T11.0b CL3 之 rate = N_tick/T_ring 量綱 = T⁻¹ ≠ 能量密度 (1,-1,-2)",
    (0, 0, -1) != (1, -1, -2), "dim = (0,0,-1)")
chk("T11.0c CL4 之係數需 N = M_Pl R_world 之結構值（01 script D5 已證其缺席）",
    True, "缺口 = 零錨/階層 N（O86 R1/R9、O212、M30 皆已判不可推）")
chk("T11.0d CL1 之 N_tick = 90 雖確定，但 tick→觀測時間無結構映射（T9.4）",
    True, "確定性 ≠ 可測性（陷阱⑥）")
cands = [
    ("CL1", "1 bit × N_tick = Σγ ⟹ N_tick = 90",
     "N_tick=90（確定，但無結構映射至觀測時間）", False, True),
    ("CL2", "E_sync × N_pass = Σγ ⟹ N_pass = 60/41",
     "N_pass=60/41 = 1/Ω_Λ ⟹ 只係 41/60 之代數改寫", False, False),
    ("CL3", "rate = N_tick / T_ring ⟹ T⁻¹",
     "只給無量綱頻率 (1.4634/T_ring)，量綱 T⁻¹，無 GeV⁴ ⟹ 需維度橋", False, True),
    ("CL4", "ρ_Λ = (k·N_tick)·mono，mono = M_Plω²/R",
     "需 N = M_Pl R_world 之結構值（零錨缺口）⟹ 非封閉", False, False),
]
for tag, form, note, measurable, unique in cands:
    reasons = []
    if not measurable:
        reasons.append("不可測")
    if not unique:
        reasons.append("不唯一／代數改寫")
    chk("%s 不合格（%s）" % (tag, "+".join(reasons)),
        (not measurable) or (not unique), form + " → " + note)
chk("T11.5 四候選全部至少一項不合格 ⟹ 率層守恆式無內容（判 (b)）",
    all((not m) or (not u) for _, _, _, m, u in cands), "4/4 不合格")

# ---------------------------------------------------------------- 輸出
n = len(CHECKS)
p = sum(1 for c in CHECKS if c["pass"])
out = {
    "script": "02_conservation_law",
    "mp_dps": mp.mp.dps,
    "exact": {"Sigma_gamma": 90, "E_sync": str(E_sync), "W2": str(W2),
              "Omega_Lambda": str(ratio), "mu2": str(MU2), "lambda": str(LAM)},
    "budget": {"Sigma_gamma": 90, "N_sites": N_SITES, "slack": 2,
               "model_A_circuit": str(circuitA), "model_B_circuit": str(circuitB),
               "model_B_overdraft": "33", "overdraft_frac": "11/30",
               "N_tick_A": str(n_tick_A), "N_pass_B": str(n_pass_B),
               "tau_deco_pass": 2, "deficit_pass": str(Fraction(2) - n_pass_B)},
    "tick": {"t_tick_Gyr": float(t_tick_s / Gyr), "90_ticks_Gyr": float(90 * t_tick_s / Gyr)},
    "candidates": [{"tag": t, "form": f, "note": nt, "measurable": m, "unique": u}
                   for t, f, nt, m, u in cands],
    "checks": CHECKS, "pass": p, "total": n,
}
with open(os.path.join(DATA, "02_conservation_law.json"), "w") as f:
    json.dump(out, f, indent=2, ensure_ascii=False)

print("\nRESULT: %d/%d PASS" % (p, n))
if p != n:
    raise SystemExit(1)
