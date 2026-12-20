#!/usr/bin/env python3
"""第三十一輪：R7 攻堅 —— v10 O163 之 χ² = 9.63 之身份判定

O163 `docs/17 §二` 印出：
  TT, TE, EE 加權平均 = 0.022313 ± 0.000164
  χ² = 9.63 (dof = 2)  → p ≈ 0.008 → ~2.19σ 分散
  TT −0.88σ ｜TE +0.71σ ｜EE +1.41σ

本輪用 Planck 2018 VI Table 2（TT+lowE／TE+lowE／EE+lowE）原文值重算，判三件事：
  Q1 其「加權均值 ＋ 逐通道 σ 偏差」是否可重現（若能 ⟹ 其 σ 欄即 Table 2 之值）
  Q2 由**其自己印出嘅三個偏差**計 χ²（若 ≠ 9.63 ⟹ χ² 行與其餘數字自相矛盾）
  Q3 反解 9.63 所需之 σ 集（判其出處，並檢查是否任何 Planck 版本）
"""
import mpmath as mp
mp.mp.dps = 30

PASS = FAIL = 0
def chk(n, c, d=""):
    global PASS, FAIL
    if c: PASS += 1; print(f"  [PASS] {n}  {d}")
    else: FAIL += 1; print(f"  [FAIL] {n}  {d}")

# Planck 2018 VI Table 2（A&A 641 A6）：TT+lowE／TE+lowE／EE+lowE
TT = (mp.mpf("0.02212"), mp.mpf("0.00022"))
TE = (mp.mpf("0.02249"), mp.mpf("0.00025"))
EE = (mp.mpf("0.02400"), mp.mpf("0.00120"))
rows = [("TT", *TT), ("TE", *TE), ("EE", *EE)]

print("=" * 78)
print("§Q0 輸入（Planck 2018 VI Table 2 原文）")
for n, x, s in rows:
    print(f"  {n}+lowE : Ω_b h² = {x} ± {s}")

w = [1/s**2 for _, _, s in rows]
mean = sum(wi*xi for wi, (_, xi, _) in zip(w, rows))/sum(w)
sd = mp.sqrt(1/sum(w))
print(f"\n§Q1 重算加權均值")
print(f"  本 M：{mp.nstr(mean,10)} ± {mp.nstr(sd,6)}")
print(f"  O163：0.022313 ± 0.000164")
chk("加權均值可重現（rel < 5e-5）", abs(mean-mp.mpf("0.022313"))/mp.mpf("0.022313") < mp.mpf("5e-5"),
    f"Δrel = {float(abs(mean-mp.mpf('0.022313'))/mean):.2e}")
chk("σ 可重現（與三位有效數字 0.000164 之捨入窗一致）", abs(sd-mp.mpf("0.000164")) <= mp.mpf("5e-7"),
    f"|{mp.nstr(sd,9)} − 0.000164| = {mp.nstr(abs(sd-mp.mpf('0.000164')),4)}")
print("  ⟹ 其 σ 欄 = Planck 2018 Table 2 之值（非其他版本）")

print("\n§Q2 由【其自己印出之三個偏差】計 χ²")
devs = [(x-mean)/s for _, x, s in rows]
for (n, _, s), d in zip(rows, devs):
    print(f"  {n} : {mp.nstr(d,5)}σ")
print(f"  O163 印出： −0.88σ ｜ +0.71σ ｜ +1.41σ")
chk("三個偏差逐個對上（|Δ| < 5e-3）",
    all(abs(d-mp.mpf(o)) < mp.mpf("5e-3") for d, o in zip(devs, ("-0.88", "0.71", "1.41"))),
    str([round(float(d), 3) for d in devs]))
chi2 = sum(d**2 for d in devs)
print(f"  χ² = Σ d² = {mp.nstr(chi2,8)}")
print(f"  O163 印出： 9.63")
chk("χ² 與 9.63 不相容（差 > 6）", abs(chi2-mp.mpf("9.63")) > 6,
    f"|{mp.nstr(chi2,6)} − 9.63| = {mp.nstr(abs(chi2-mp.mpf('9.63')),6)}")
print("  ⟹ O163 之 χ² 行與其同一段之三個 σ 偏差【自相矛盾】")

print("\n§Q3 反解 9.63 所需之 σ 集")
factor = mp.sqrt(mp.mpf("9.63")/chi2)
print(f"  χ² ∝ 1/σ² ⟹ 需把全部 σ 縮小 {mp.nstr(factor,6)} 倍")
implied = [(n, x, s/factor) for n, x, s in rows]
for n, x, s in implied:
    print(f"  {n} : σ 須為 {mp.nstr(s,5)}（Table 2 為 {dict((a, c) for a, _, c in rows)[n]}）")
chk("反解 σ 集 ≠ Planck 2018 Table 2（逐項不同）", all(s != dict((a, c) for a, _, c in rows)[n] for n, x, s in implied), "")
chk("反解之 EE σ ≈ 7e-4（Planck 2015 級別，非 2018）", abs(implied[2][2]-mp.mpf("7e-4")) < mp.mpf("5e-5"),
    f"{mp.nstr(implied[2][2],4)}")
print("  ⟹ 9.63 對應一組約 1.72 倍更緊之 σ，非本表所列；屬【舊迭代殘留】")

print("\n§Q4 正確之分散顯著度")
p = mp.e**(-chi2/2)
sig = mp.sqrt(2)*mp.erfinv(1-p)
print(f"  χ² = {mp.nstr(chi2,6)}，dof = 2 ⟹ p = {mp.nstr(p,5)} ⟹ {mp.nstr(sig,4)}σ（雙尾）")
chk("正確分散 ≈ 1.29σ，非 O163 之 2.19σ", abs(sig-mp.mpf("1.29")) < mp.mpf("0.03"), f"{mp.nstr(sig,4)}σ")
chk("O163 高估倍數 = 2.19/1.29 ≈ 1.70", abs(mp.mpf("2.19")/sig - mp.mpf("1.70")) < mp.mpf("0.03"),
    f"{mp.nstr(mp.mpf('2.19')/sig,4)}×")

print("\n§Q5 對 M3 之影響")
print("  M3 之 R2 統計（docs/24／docs/30）用 Planck baseline ＋ ACT DR6 ＋ BBN，不用 O163 之 χ²。")
print("  O163 該段之用途係【辯護性類比】：「Planck 自身分散 2.19σ ≈ IDCM 偏差 2.32σ」。")
print("  修正後：分散 1.29σ ≪ 2.32σ ⟹ 該類比失效（防守方不再成立），但不改 M3 任何數字。")

print("\n§Q6 判詞")
print("  R7 判死（缺陷已定位）：「χ² = 9.63」為舊 σ 集之殘留，與同段 σ 欄矛盾；")
print("  正確值 3.247（dof 2, p = 0.197, 1.29σ）。屬 v10 記錄，本 M 不改其檔，只記錄。")

print("\n" + "=" * 78)
print(f"SUMMARY PASS={PASS} FAIL={FAIL}")
raise SystemExit(0 if FAIL == 0 else 1)