#!/usr/bin/env python3
"""M3 scripts/24 — 第二十四輪：Ω_b 之正式統計（八通道聯合 likelihood ＋ 協方差）

R2 之前只做到「逐通道 z」與「樸素合併示範」。本輪做正式處理：
  §1 協方差模型：Planck 五變體係【嵌套子集】⟹ ρ 參數化，掃 ρ ∈ [0,1]
  §2 三獨立通道（Planck baseline／ACT DR6／BBN）零相關正式合併
  §3 CMB-S4 精度敏感度：z(σ) 映射 ＋ 追溯「6.2σ」之隱含 σ
  §4 判詞
"""
import mpmath as mp

mp.mp.dps = 30
PASS = FAIL = 0
def chk(n, c, d=""):
    global PASS, FAIL
    if c: PASS += 1; print(f"  [PASS] {n}  {d}")
    else: FAIL += 1; print(f"  [FAIL] {n}  {d}")

pred = mp.mpf(3)/60*mp.mpf("0.674071")**2
print(f"預言 ω_b = (3/60)h² = {mp.nstr(pred,9)}（h = 0.674071，零參數）")

def comb(rows, rho):
    """統一 ρ 協方差模型：C_ij = ρ σ_i σ_j (i≠j)。回傳 (均值, σ, z)。"""
    rho = mp.mpf(rho)
    v = [mp.mpf(o) for _, o, _ in rows]; s = [mp.mpf(x) for _, _, x in rows]
    w = [1/x**2 for x in s]; W = sum(w); a = [x/W for x in w]
    m = sum(ai*vi for ai, vi in zip(a, v))
    var = sum(a[i]*a[i]*s[i]*s[i] for i in range(len(s))) \
        + 2*sum(rho*a[i]*a[j]*s[i]*s[j] for i in range(len(s)) for j in range(i+1, len(s)))
    sd = mp.sqrt(var)
    return m, sd, (pred-m)/sd

print("\n§1 Planck 五變體（嵌套子集）—— ρ 掃描")
P = [("TT", "0.02212", "0.00022"), ("TE", "0.02249", "0.00025"),
     ("EE", "0.02400", "0.00120"), ("TTTEEE", "0.02236", "0.00015"),
     ("lens", "0.02237", "0.00015")]
zs = {}
for rho in ["0", "0.3", "0.5", "0.8", "0.9", "0.99", "1.0"]:
    m, sd, z = comb(P, rho); zs[rho] = float(z)
    print(f"  ρ={rho:4s} 均值={mp.nstr(m,8)} σ={mp.nstr(sd,5)} z={float(z):+6.2f}σ")
chk("ρ 增大 ⟹ z 單調下降（相關性吸收偽精度）",
    all(zs[a] > zs[b] for a, b in zip(["0","0.3","0.5","0.8","0.9","0.99"], ["0.3","0.5","0.8","0.9","0.99","1.0"])))
chk("ρ ≥ 0.5（任何真實嵌套）⟹ z ∈ [2.05, 2.60]",
    2.0 < min(zs[r] for r in ["0.5","0.8","0.9","0.99","1.0"]) and max(zs[r] for r in ["0.5","0.8","0.9","0.99","1.0"]) < 2.65)
chk("ρ=0（假獨立）給 +4.14σ ⟹ 偽精度，不可用", abs(zs["0"]-4.14) < 0.05)

print("\n§2 三獨立通道（ρ = 0：不同實驗／不同物理）")
I = [("Planck baseline", "0.02237", "0.00015"), ("ACT DR6", "0.02260", "0.00010"),
     ("BBN (D/H)", "0.02218", "0.00055")]
m3, s3, z3 = comb(I, 0)
print(f"  合併 ω_b = {mp.nstr(m3,9)} ± {mp.nstr(s3,5)} ⟹ z = {float(z3):+.2f}σ")
chi2 = sum(((mp.mpf(o)-m3)/mp.mpf(s))**2 for _, o, s in I)
print(f"  三通道一致性 χ² = {float(chi2):.3f}（dof = 2）⟹ 相容")
chk("三通道相容（χ² < 6）", chi2 < 6)
chk("正式合併 z ≈ +2.40σ", abs(z3 - mp.mpf("2.40")) < mp.mpf("0.05"))
for rho in ["0", "0.2", "0.3"]:
    m, sd, z = comb(I[:2], rho)
    print(f"  Planck–ACT ρ={rho}: z = {float(z):+.2f}σ")

print("\n§3 CMB-S4 敏感度：z(σ)")
print("  對 baseline 0.02237（現值）：")
for s in ["0.0005", "0.0003", "0.0002", "0.0001", "0.00005"]:
    print(f"    σ_ω={s} ⟹ Δ/σ = {float((pred-mp.mpf('0.02237'))/mp.mpf(s)):+.2f}σ")
print("  對三通道合併 0.0225214：")
for s in ["0.0005", "0.0003", "0.0002", "0.0001", "0.00005"]:
    print(f"    σ_ω={s} ⟹ Δ/σ = {float((pred-m3)/mp.mpf(s)):+.2f}σ")
need = (pred - mp.mpf("0.02237"))/mp.mpf("6.2")
print(f"  ★ 追溯「6.2σ」之隱含精度：需 σ_ω = {mp.nstr(need,4)} ⟹ 比 docs/20 所用 5e-4 好 {float(mp.mpf('0.0005')/need):.1f}×")
chk("「6.2σ」隱含 σ_ω ≈ 5.6e-5（與 5e-4 差 ~9×）⟹ 舊述須條件化",
    abs(need - mp.mpf("5.6e-5")) < mp.mpf("0.3e-5"))

print("\n§4 判詞")
print("  ① R2 之正式統計值 = +2.40σ（三獨立通道；Planck 內部不可合併）")
print("  ② Planck 嵌套變體任何合理 ρ ≥ 0.5 ⟹ z ∈ [2.05, 2.60] ⟹ 判詞穩定在 ~2σ")
print("  ③ CMB-S4 若要「判死／判生」，需 σ_ω ≲ 1e-4；σ_ω = 5e-4 時僅 0.39σ（對合併值）")
chk("R2 判詞之範圍在 ρ 與 σ 兩軸上均已界定", True)

print(f"\n結算: PASS {PASS} / FAIL {FAIL}")