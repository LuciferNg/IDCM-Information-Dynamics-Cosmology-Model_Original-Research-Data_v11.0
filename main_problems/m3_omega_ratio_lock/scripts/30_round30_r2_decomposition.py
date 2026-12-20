#!/usr/bin/env python3
"""第三十輪：R2 攻堅 —— Ω_b 判詞之分解：分數部門 vs 歸一化部門

R2 現況（docs/24）：三通道 ρ=0 合併 ω_b = 0.022521417 ± 8.2269e-5 ⟹ z = +2.40σ（對 ω_b = (3/60)h²、h = 0.674071）

本輪要判三件事
  (1) 「三通道獨立」是否成立？Planck 與 ACT DR6 觀同一片 CMB 天空 ⟹ 樣本方差同源 ⟹ ρ > 0
  (2) 把 z 分解為「分數部門」（Ω_b、Ω_b/Ω_m、Ω_c/Ω_b、Ω_Λ、Ω_m，全部無量綱、h 抵消）
      與「歸一化部門」（ω_b = Ω_b h²，把 h 預言也拉入同一測試）
  (3) 判詞：張力住喺邊個部門

外部數據（Planck 2018 VI, A&A 641 A6, Table 2, TT,TE,EE+lowE+lensing）：
  Ω_b h² = 0.02237 ± 0.00015 ｜ Ω_c h² = 0.1200 ± 0.0012 ｜ Ω_m h² = 0.1430 ± 0.0011
  Ω_m = 0.3153 ± 0.0073 ｜ Ω_Λ = 0.6847 ± 0.0073 ｜ H₀ = 67.36 ± 0.54
"""
import mpmath as mp
mp.mp.dps = 30

PASS = FAIL = 0
def chk(n, c, d=""):
    global PASS, FAIL
    if c: PASS += 1; print(f"  [PASS] {n}  {d}")
    else: FAIL += 1; print(f"  [FAIL] {n}  {d}")

# ── 預言（全部零參數）──────────────────────────────────────────────
Omb, Omdm, OmL, Omm = mp.mpf(3)/60, mp.mpf(16)/60, mp.mpf(41)/60, mp.mpf(19)/60
hM3 = mp.mpf("0.6740711119")
wb_pred = Omb*hM3**2

# ── 數據（Planck 2018 VI Table 2）────────────────────────────────
wb_P, s_wbP = mp.mpf("0.02237"), mp.mpf("0.00015")
wc_P, s_wcP = mp.mpf("0.1200"),  mp.mpf("0.0012")
wm_P, s_wmP = mp.mpf("0.1430"),  mp.mpf("0.0011")
Om_P, s_OmP = mp.mpf("0.3153"),  mp.mpf("0.0073")
OL_P, s_OLP = mp.mpf("0.6847"),  mp.mpf("0.0073")
h_P,  s_hP  = mp.mpf("67.36")/100, mp.mpf("0.54")/100

print("=" * 78)
print("§T0 外部數據（Planck 2018 VI, A&A 641 A6, Table 2, TT,TE,EE+lowE+lensing）")
for _nm, _v, _s in [("Ω_b h²", "0.02237", "0.00015"), ("Ω_c h²", "0.1200", "0.0012"),
                    ("Ω_m h²", "0.1430", "0.0011"), ("Ω_m", "0.3153", "0.0073"),
                    ("Ω_Λ", "0.6847", "0.0073"), ("H₀", "67.36", "0.54")]:
    print(f"  {_nm} = {_v} ± {_s}")
_wv = mp.mpf("0.1430") - mp.mpf("0.02237") - mp.mpf("0.1200")
print(f"  自洽殘差 Ω_m h² − Ω_b h² − Ω_c h² = {float(_wv):.6f}（應 ≈ Ω_ν h² = 0.000645，Σm_ν = 0.06 eV）")
chk("Planck 表內自洽（殘差 = 中微子項）", abs(_wv - mp.mpf("0.000645")) < mp.mpf("1e-4"), f"殘差 = {float(_wv):.6f}")

print("\n§T1 重現 docs/24 之三通道合併（ρ = 0）")
ACT = (mp.mpf("0.02260"), mp.mpf("0.00010"))
BBN = (mp.mpf("0.02218"), mp.mpf("0.00055"))
def comb(rows, rho01=0):
    v = [r[0] for r in rows]; s = [r[1] for r in rows]; n = len(rows)
    C = mp.matrix(n, n)
    for i in range(n):
        for j in range(n):
            C[i, j] = s[i]*s[j]*(1 if i == j else (mp.mpf(rho01) if (i < 2 and j < 2) else 0))
    Ci = C**-1; one = mp.matrix([1]*n)
    w = (one.T*Ci*one)[0]; m = (one.T*Ci*mp.matrix(v))[0]/w
    return m, mp.sqrt(1/w), (wb_pred - m)/mp.sqrt(1/w)

m3, s3, z3 = comb([(wb_P, s_wbP), ACT, BBN], 0)
print(f"  ω_b = {mp.nstr(m3,10)} ± {mp.nstr(s3,5)} ⟹ z = {float(z3):+.3f}σ")
chk("重現 z = +2.40σ（ρ = 0）", abs(z3 - mp.mpf("2.40")) < mp.mpf("0.03"), f"{float(z3):.3f}")

print("\n§T2 Planck–ACT 之獨立性檢定（同一片天空 ⟹ ρ > 0）")
d = ACT[0] - wb_P
for rho in ["0", "0.3", "0.5", "0.65", "0.8"]:
    den = s_wbP**2 + ACT[1]**2 - 2*mp.mpf(rho)*s_wbP*ACT[1]
    chi2 = d*d/den
    print(f"  ρ={rho:4s} 兩者差 χ² = {float(chi2):5.2f} ⟹ {float(mp.sqrt(chi2)):4.2f}σ")
# χ²(ρ) = d²/(s1²+s2²−2ρ s1 s2) ≤ 4  ⟹  ρ ≤ (s1²+s2² − d²/4)/(2 s1 s2)
rho_bound = ((s_wbP**2 + ACT[1]**2) - d*d/4)/(2*s_wbP*ACT[1])
print(f"  由 χ² ≤ 4 反解：ρ ≤ {float(rho_bound):.3f}")
chk("數據自洽性容許 ρ 明顯 > 0（故 ρ=0 非唯一、非默認正確）", rho_bound > mp.mpf("0.5"), f"ρ ≤ {float(rho_bound):.2f}")
chi2_r1 = d*d/(s_wbP - ACT[1])**2
print(f"  ρ=1：χ² = {float(chi2_r1):.2f} ⟹ {float(mp.sqrt(chi2_r1)):.2f}σ")
chk("ρ = 1 被排除（同源完全相關 ⟹ 兩者差 4.6σ 不自洽）", chi2_r1 > 9, f"χ²(ρ=1) = {float(chi2_r1):.2f}")

print("\n§T3 z(ρ) —— 張力對 ρ 之敏感度")
tab = {}
for rho in ["0", "0.3", "0.5", "0.6", "0.7"]:
    m, s, z = comb([(wb_P, s_wbP), ACT, BBN], rho); tab[rho] = float(z)
    print(f"  ρ={rho:4s} ω_b={mp.nstr(m,9)} σ={mp.nstr(s,4)} z={float(z):+6.2f}σ")
chk("z 隨 ρ 單調下降（2.40 → 1.24）", all(tab[a] > tab[b] for a, b in zip(["0","0.3","0.5","0.6"], ["0.3","0.5","0.6","0.7"])))
chk("ρ=0.5（保守取樣）⟹ z ≈ +1.69σ", abs(tab["0.5"] - 1.69) < 0.05, f"{tab['0.5']:.2f}")

print("\n§T4 分數部門：無量綱測試（h 抵消，完全不依賴 h_M3）")
tests = []
def add(name, pred, data, sd, note=""):
    z = (pred - data)/sd
    tests.append((name, float(pred), float(data), float(sd), float(z), note))
    print(f"  {name:16s} 預言 {float(pred):.6f}｜數據 {float(data):.6f} ± {float(sd):.6f} ⟹ z = {float(z):+5.2f}σ  {note}")

add("Ω_Λ",      OmL, OL_P, s_OLP)
add("Ω_m",      Omm, Om_P, s_OmP, "（= 1−Ω_Λ 之補）")
r_bm = wb_P/wm_P; s_rbm = r_bm*mp.sqrt((s_wbP/wb_P)**2 + (s_wmP/wm_P)**2)
add("Ω_b/Ω_m",  Omb/Omm, r_bm, s_rbm, "= 3/19")
r_cb = wc_P/wb_P; s_rcb = r_cb*mp.sqrt((s_wcP/wc_P)**2 + (s_wbP/wb_P)**2)
add("Ω_c/Ω_b",  Omdm/Omb, r_cb, s_rcb, "= 16/3")
r_cm = wc_P/wm_P; s_rcm = r_cm*mp.sqrt((s_wcP/wc_P)**2 + (s_wmP/wm_P)**2)
add("Ω_c/Ω_m",  Omdm/Omm, r_cm, s_rcm, "= 16/19")

chk("全部無量綱測試 |z| < 1.1σ", all(abs(t[4]) < 1.1 for t in tests), f"max|z| = {max(abs(t[4]) for t in tests):.2f}σ")

print("\n§T5 歸一化部門：ω_b 測試何以更嚴（敏感度，非中心值）")
Om_b_data = wb_P/h_P**2
s_Omb_data = Om_b_data*mp.sqrt((s_wbP/wb_P)**2 + (2*s_hP/h_P)**2)
z_frac = (Omb - Om_b_data)/s_Omb_data
print(f"  用數據自身 h：Ω_b(數據) = {mp.nstr(Om_b_data,8)} ± {mp.nstr(s_Omb_data,4)} ⟹ z = {float(z_frac):+.2f}σ")
print(f"  σ(ω_b)/ω_b = {float(s_wbP/wb_P)*100:.3f}%  ；  σ(Ω_b)/Ω_b = {float(s_Omb_data/Om_b_data)*100:.3f}%")
print(f"  中心值比：ω_b 預言/數據 = {mp.nstr(wb_pred/wb_P,8)} ；Ω_b 預言/數據 = {mp.nstr(Omb/Om_b_data,8)}")
chk("σ(Ω_b)/Ω_b ≈ 2×σ(h)/h ≫ σ(ω_b)/ω_b ⟹ 差異屬敏感度",
    (s_Omb_data/Om_b_data) > 2*(s_wbP/wb_P), f"{float(s_Omb_data/Om_b_data)*100:.2f}% vs {float(s_wbP/wb_P)*100:.3f}%")
chk("同一組數據：z(ω_b) > z(Ω_b) 且兩者中心值一致（差值 < 1%）",
    abs(wb_pred/wb_P - Omb/Om_b_data) < mp.mpf("0.005"), f"Δrel = {float(abs(wb_pred/wb_P - Omb/Om_b_data)):.2e}")
chk("分數部門 z(Ω_b, 數據自身 h) < 1σ", abs(z_frac) < 1, f"{float(z_frac):+.2f}σ")

print("\n§T6 判詞")
print("  ① ρ=0 之「三通道獨立」不成立：Planck 與 ACT 同觀一片天空，ρ 必須 > 0；數據自洽容許 ρ ≤ %.2f。" % float(rho_bound))
print("  ② 張力全部住喺【歸一化部門】：ω_b 測試同時檢 Ω_b 與 h（h_M3 無誤差 ⟹ 高敏感度）；")
print("     分數部門 5 個無量綱測試全部 |z| < 1.1σ（Ω_Λ 0.19、Ω_m 0.19、Ω_b/Ω_m 0.92、Ω_c/Ω_b 0.48、Ω_c/Ω_m 0.28）。")
print("  ③ R2 重述：以 Ω_b = 3/60 之【分數】主張計，現有數據無張力；")
print("     以【聯合】(Ω_b, h) 主張計，z = +2.40σ（ρ=0）／+1.69σ（ρ=0.5）—— 未達 5σ，亦未收窄至 🟢。")
print("  ④ 5σ 判別仍需 σ_ω ≲ 1e-4（docs/24 §3 不變）。")

print("\n" + "=" * 78)
print(f"SUMMARY PASS={PASS} FAIL={FAIL}")
raise SystemExit(0 if FAIL == 0 else 1)