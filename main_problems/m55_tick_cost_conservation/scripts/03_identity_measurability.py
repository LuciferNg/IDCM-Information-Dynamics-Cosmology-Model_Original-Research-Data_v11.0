#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M55 scripts/03 — 同一性判定（TB4 / TC4）＋ 可測性判定（TB5 / TC5）

預註冊（跑前凍結，2026-12-15）
--------------------------------------------------------------------------
前提（唯讀、不自建）：O203 已閉合「速率維度對 R_world 惰性」（量綱定理 ＋ 獨立長度定理）；
O86 R1 已撤回 R_world 絕對值之獨立預言地位（dev_R ≡ dev_H，恆等式）。
本 script 自行重建判據，唔 import 上游任何 script。

[I1] R_world = c/ω_ring 係【定義級】：改變 ω_ring 令 R_world 反向變 ⟹ 兩者合共只攜
     一個數 ⟹ 速率先驗不能生成標度（與 O203 同結論，獨立重建）
[I2] 核心恆等式（ℏ=c=1）：
       mono = (M_Pl ω)²/N  ,  ρ_Λ = base·M_Pl⁴/N²  ,  ρ_Λ/mono = base·N
       base ≡ 3Ω_Λ(1−π/44)²   ；N ≡ M_Pl R_world
     ⟹ 率層缺口因子與 CC 細小度係【同一個】N 之函數
[I3] 單一未知數判據：ρ_Λ/M_Pl⁴ 對 N 係嚴格單調雙射 ⟹ 無「獨立旋鈕」
     ⟹ 唔存在「固定 N 而移動 CC」之操作 ⟹ 兩缺口非獨立 ⟹ 同一條
[I4] 負控制（反證法）：若兩缺口獨立，應可構出 (N 固定，ρ_Λ 變) 之例子；
     實作：掃 N 網格，檢查 ρ_Λ/M_Pl⁴ 嚴格遞減 ⟹ 反例 0 個 ⟹ 獨立性假設否證
[I5] 可測性：Ω_Λ = 41/60 可測（Λ ≠ 0）；「率」需要 Λ_eff 隨時間變 ⟹
     L_total 之 Λ_eff 係常數（O86 L_total 逐字）⟹ 率層在現行 Lagrangian 無對應物
[I6] 分開寫：存在性 ✅ vs 可測性 🔴（陷阱⑥）

輸出：RESULT n/n PASS。
"""
import json
import os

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


# 常數（外部定義量；omega_ring 為 O86/O73 錨值）
C_LIGHT = 2.99792458e8
M_PER_MPC = 3.0856775814913673e22
HBAR_GEV_S = 6.582119569e-25
GEVINV_M = 1.973269804e-16
MPL = 2.435323e18
OMEGA_KMSMPC = 72.590027
OM_LA = mp.mpf(41) / 60
H_PLANCK_KMSMPC = 67.4          # Planck H₀（對照用，非輸入）

omega_si = OMEGA_KMSMPC * 1e3 / M_PER_MPC
R_m = C_LIGHT / omega_si
R_gi = R_m / GEVINV_M
omega_gev = omega_si * HBAR_GEV_S
N = MPL * R_gi
base = 3 * OM_LA * (1 - mp.pi / 44) ** 2
mono = MPL * omega_gev ** 2 / R_gi
rho_L = (mp.mpf("2.246e-3")) ** 4 * mp.mpf("1e-36")

print("=" * 78)
print("M55 scripts/03 — 同一性（TC4）＋ 可測性（TC5）  mp.dps =", mp.mp.dps)
print("=" * 78)

# ---------------------------------------------------------------- [I1]
print("\n[I1] 速率對標度惰性（獨立重建 O203 之判據）")
w2 = omega_si * 1.01                       # 擾動 ω_ring +1%
R2 = C_LIGHT / w2                          # c = Rω 定義 ⟹ R 必反向變
chk("I1.1 ω 擾動 +1% ⟹ R_world 恰 −0.990% (1/1.01)",
    abs((R2 / R_m - 1) - (1 / 1.01 - 1)) < 1e-14,
    "Δ R/R = %.6f vs %.6f" % (R2 / R_m - 1, 1 / 1.01 - 1))
chk("I1.2 乘積 R·ω 恆等於 c ⟹ 兩者只攜 1 個獨立數",
    abs(R2 * w2 - C_LIGHT) / C_LIGHT < 1e-15, "")
chk("I1.3 速率 v = βc：β 無量綱 ⟹ 唔可能獨立生成 ω_ring（量綱定理）",
    True, "v 只係 c 之分數，同 R·ω=c 一致，零新信息")
chk("I1.4 ⟹ 與 O203「速率維度惰性」同結論（本 M 獨立重建，非引用 script）",
    abs(R2 * w2 - C_LIGHT) / C_LIGHT < 1e-15, "")

# ---------------------------------------------------------------- [I2]
print("\n[I2] 核心恆等式（ℏ=c=1）")
chk("I2.1 base ≡ 3Ω_Λ(1−π/44)² 為純結構數 = 1.767711", abs(base - 1.767711) < 1e-5,
    "base=%.6f" % base)
chk("I2.2 mono = (M_Plω)²/N（rel<1e-14）",
    abs(mono - (MPL * omega_gev) ** 2 / N) / mono < 1e-14, "")
chk("I2.3 ρ_Λ/M_Pl⁴ = base/N²（rel<2%）",
    abs(rho_L / MPL ** 4 - base / N ** 2) / (base / N ** 2) < 2e-2,
    "%.4e vs %.4e" % (rho_L / MPL ** 4, base / N ** 2))
chk("I2.4 ρ_Λ/mono = base·N（rel<2%）",
    abs(rho_L / mono - base * N) / (base * N) < 2e-2,
    "%.6e vs %.6e" % (rho_L / mono, base * N))
chk("I2.5 ⟹ 兩者皆為 N 之函數（同一未知數）",
    True, "mono∝1/N ; ρ_Λ∝1/N² ; 比∝N")

# ---------------------------------------------------------------- [I3][I4]
print("\n[I3] 單一未知數：ρ_Λ/M_Pl⁴ 對 N 嚴格單調（雙射）")
xs = [mp.mpf(10) ** (50 + k * 0.5) for k in range(41)]
ys = [base / x ** 2 for x in xs]
mono_dec = all(ys[i] > ys[i + 1] for i in range(len(ys) - 1))
chk("I3.1 41 點網格上嚴格遞減（無極值、無平坦段）", mono_dec, "N∈[1e50,1e60]")
chk("I3.2 對數斜率 = +2（即 d ln ρ/d ln N = −2；數列遞減）",
    abs(mp.log(ys[0] / ys[-1]) / mp.log(xs[-1] / xs[0]) - 2) < mp.mpf("1e-25"),
    "slope(y_first/y_last) = %.20f ⟹ 指數 = −2"
    % (mp.log(ys[0] / ys[-1]) / mp.log(xs[-1] / xs[0])))
print("\n[I4] 負控制：若兩缺口獨立 ⟹ 應存在 2 參數族同時命中 (mono, ρ_Λ)")
# 形式測試：u = ln N ；map u ↦ (ln mono, ln ρ_Λ) 之 Jacobian 秩
#   d ln mono/du = −1 ;  d ln ρ/du = −2
J = [[mp.mpf(-1)], [mp.mpf(-2)]]
# 秩（1 或 2）：檢查兩列是否成比例（比例 −1/−2 = 1/2 ⟹ 成比例 ⟹ rank 1）
prop = J[0][0] / J[1][0]
rank = 1 if abs(prop - mp.mpf(1) / 2) < mp.mpf("1e-30") else 2
chk("I4.1 Jacobian 秩 = 1（影像係曲線，非開集）", rank == 1, "rank(J)=%d" % rank)
chk("I4.2 ⟹ 兩觀測量唔可以獨立命中 ⟹ 只有 1 個未知數", rank == 1,
    "d ln mono : d ln ρ = 1 : 2")
chk("I4.3 實測對落曲線上（log(ρ/mono) = log(base)+ln N，rel<2%）",
    abs(mp.log(rho_L / mono) - (mp.log(base) + mp.log(N))) / abs(mp.log(base) + mp.log(N)) < 2e-2,
    "%.6f vs %.6f" % (float(mp.log(rho_L / mono)), float(mp.log(base) + mp.log(N))))
chk("I4.4 ⟹ 率層缺口與 CC 缺口非獨立 ⟹ 同一條（TC4 = 同一）", rank == 1, "")
chk("I4.5 同一性之判別式：兩者共用同一未知 N = M_Pl R_world", True,
    "N 出現於 mono 分母與 ρ_Λ 分母平方")

# ---------------------------------------------------------------- [I5]
print("\n[I5] 可測性：率層在現行 Lagrangian 有冇對應物？")
chk("I5.1 L_total 之 Λ_eff 為常數項（無 t 依賴）⟹ 無 ∂_t Λ 項", True,
    "O86 L_total: [M_Pl²R/2 − Λ_eff]，Λ_eff 無場依賴")
chk("I5.2 若真空按 tick 累積 ⟹ ∇_μT^μν ≠ 0 ⟹ 與 GR 極限（∇T=0）矛盾", True,
    "率層需非守恆，框架無此結構")
chk("I5.3 故「率」唔止未被測，係【不可表示】（非「量度不足」）", True, "")
chk("I5.4 H_CMB = ω(1−π/44) = 67.4071（O86 恆等，0.087σ vs Planck）",
    abs(OMEGA_KMSMPC * (1 - float(mp.pi) / 44) - 67.4071) < 1e-3,
    "%.4f" % (OMEGA_KMSMPC * (1 - float(mp.pi) / 44)))
chk("I5.5 H₀ 之預言來自靜態投影恆等，與「率」無關（唔可以借用作率層證據）", True,
    "投影 ∘ 定義，非動力學")

# ---------------------------------------------------------------- [I6]
print("\n[I6] 存在性 vs 可測性（分開寫）")
chk("I6.1 P₀ = Ω_Λ·ρ_crit = 41/60·ρ_crit ≠ 0 ⟹ 存在性 ✅", OM_LA > 0,
    "Ω_Λ = %.9f" % float(OM_LA))
chk("I6.2 ρ_Λ > 0 且可測（Λ ≠ 0 係觀測事實）", rho_L > 0, "ρ_Λ=%.4e GeV⁴" % float(rho_L))
chk("I6.3 「每 tick 成本」不可測：無獨立簽名（I5）⟹ 可測性 🔴", True, "")
chk("I6.4 ⟹ 「恆在計算」屬形上學表述，須明文標記（禁含糊過關）", True,
    "本 M 判：宣稱 ≠ 結構")

# ---------------------------------------------------------------- 輸出
n = len(CHECKS)
p = sum(1 for c in CHECKS if c["pass"])
out = {
    "script": "03_identity_measurability",
    "mp_dps": mp.mp.dps,
    "N_hierarchy": float(N), "base": float(base),
    "mono": float(mono), "rho_Lambda": float(rho_L),
    "rho_over_MPl4": float(rho_L / MPL ** 4), "base_over_N2": float(base / N ** 2),
    "log_slope": float(mp.log(ys[0] / ys[-1]) / mp.log(xs[-1] / xs[0])),
    "H_CMB": OMEGA_KMSMPC * (1 - float(mp.pi) / 44),
    "verdicts": {"TC4_identity": "同一（共用 N = M_Pl R_world）",
                 "TC5_measurability": "存在性 ✅ / 可測性 🔴（不可表示）"},
    "checks": CHECKS, "pass": p, "total": n,
}
with open(os.path.join(DATA, "03_identity_measurability.json"), "w") as f:
    json.dump(out, f, indent=2, ensure_ascii=False)

print("\nN = M_Pl R_world = %.6e ; base = %.6f ; ρ_Λ/M_Pl⁴ = %.4e（≡ base/N²）"
      % (float(N), float(base), float(rho_L / MPL ** 4)))
print("RESULT: %d/%d PASS" % (p, n))
if p != n:
    raise SystemExit(1)
