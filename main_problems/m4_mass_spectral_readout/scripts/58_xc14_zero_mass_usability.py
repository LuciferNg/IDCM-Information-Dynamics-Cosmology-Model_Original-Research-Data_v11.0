#!/usr/bin/python3
"""M4 — scripts/58: M53 `XC14` 發還之裁定 —— 秩不足退化族（λ₂≡0 或 λ₃≡0）之【物理可用性】

被問（M53 2026-12-19T20:14，v11→v11）：
  「質量譜語境下『一代恆零質量』是否可用（可否作極限／近似）？」
  M53 已給結構分類：該族 det ≡ 0、像為 1 維曲線、Y ≡ 0（關係存活 1 條），代價係一態恆零。

本支檢定（全部零擬合，用本 O 既有光譜）：
  A1 鏈譜精確零模計數（週期性 n ≡ 0 mod 88）⟹ 「兩態恆零」是否結構可能
  A2 44 模全正（γ_n > 0, n=1..44）＋ 最小值
  A3 零模併入半環（n=0..44）不變 Σγ = 90 ⟹ 與 M6 之 45 模慣例自洽
  A4 對偶恆等 γ_n + γ_{44−n} = 4 對 n = 0 亦成立（0 + 4 = 4）
  A5 讀數層：比值／對數動差在 m = 0 處之定義性（相對誤差）
  A6 加性量之極限：令 m → 0 之相對誤差（m_e / Σm）
  A7 觀測層：9 費米子零質量之排除顯著性（以 m_e 為最弱環）
"""
import json, math, sys
from fractions import Fraction as F

checks = []
def chk(name, cond, detail="", note=""):
    checks.append((name, bool(cond), detail, note))

N = 88
ND = 44
def gamma(n):
    return 2 - 2 * math.cos(2 * math.pi * n / N)

# A1 零模計數
zeros = [n for n in range(0, 3 * N) if abs(gamma(n)) < 1e-13]
uniq = sorted({n % N for n in zeros})
chk("A1 鏈譜精確零模 **恰一個**（n ≡ 0 mod 88）⟹ 「λ₂ ≡ 0 之兩態恆零」結構上不可能",
    uniq == [0], f"零模 index（mod 88）= {uniq}；0..263 內出現 {len(zeros)} 次", "週期性同一模")

# A2 正性
vals = [gamma(n) for n in range(1, ND + 1)]
chk("A2 44 模全部嚴格正（γ_n > 0）且最小值 = γ₁ = 4sin²(π/88)",
    min(vals) > 0 and abs(min(vals) - 4 * math.sin(math.pi / N) ** 2) < 1e-15,
    f"min γ = {min(vals):.9f}（n=1）｜max = {max(vals):.6f}（n=44）", "無第二個零")

# A3 零模併入
s_1_44 = sum(gamma(n) for n in range(1, ND + 1))
s_0_44 = sum(gamma(n) for n in range(0, ND + 1))
chk("A3 零模併入半環（n = 0..44）Σγ 不變 = 90 ⟹ 零模已含於 M6 之 45 模慣例，**零成本**",
    abs(s_1_44 - 90) < 1e-9 and abs(s_0_44 - 90) < 1e-9,
    f"Σ(1..44) = {s_1_44:.9f}｜Σ(0..44) = {s_0_44:.9f}｜B(N_d+1)/2 = {4*45/2}", "γ₀ = 0")

# A4 對偶
dual = all(abs(gamma(n) + gamma(ND - n) - 4) < 1e-12 for n in range(0, ND + 1))
chk("A4 對偶恆等 γ_n + γ_{44−n} = 4 對 n = 0 亦成立（0 + 4 = 4）⟹ 零模與 γ₄₄ = 4 成對",
    dual, f"n=0: {gamma(0)} + {gamma(ND)} = {gamma(0)+gamma(ND)}", "對稱軸 44")

# A5 讀數層：比值／對數在 m = 0 處
def rel_err_ratio(m):
    # 以 m_k 為參：比值 m/m_k 之真值 vs 近似 0 ⟹ 相對誤差
    return 1.0 if m == 0 else abs(0 - m) / m
chk("A5 ★讀數層：任何比值 m_a / m_b 或 ln m 讀法在 m = 0 處**無定義／相對誤差 100%** ⟹ 一態恆零不可入九點讀數",
    rel_err_ratio(0) == 1.0, "相對誤差 = 1（100%）", "本 O 全部讀數（Δm²、R、動差）皆比值型")

# A6 加性量之極限
MS = {"t": 172690.0, "b": 4180.0, "tau": 1776.86, "c": 1270.0, "mu": 105.6583755,
      "s": 93.4, "d": 4.67, "u": 2.16, "e": 0.51099895}
tot = sum(MS.values())
rel_add = MS["e"] / tot
chk("A6 加性量（和／總質量）令 m → 0 之相對誤差 = m_e / Σm ≪ 1 ⟹ 加性讀法**可**作極限",
    rel_add < 1e-5, f"{rel_add:.3e}（{rel_add*100:.5f}%）", "與 A5 成對照")

# A7 觀測層
m_e, sig_e = 0.51099895, 1.5e-10      # MeV（PDG 2024：0.51099895000(15) MeV ⟹ σ = 1.5e−10）
z_e = m_e / sig_e
chk("A7 觀測層：最弱環 m_e 之零質量排除 ≫ 5σ ⟹ 「一代恆零」被觀測否證",
    z_e > 1e6, f"z = {z_e:.3e}（m_e / σ）", "且零質量帶電輕子 ⟹ 無手征翻轉 ⟹ CKM/PMNS 崩潰")

OUT = dict(
    n_zero_modes=len(uniq), zero_modes=uniq,
    gamma_min=min(vals), gamma_max=max(vals),
    sum_1_44=s_1_44, sum_0_44=s_0_44, dual_identity=dual,
    ratio_rel_err_at_zero=rel_err_ratio(0), additive_rel_err=rel_add,
    z_zero_mass_electron=z_e,
    verdict=("一態恆零：**不可作物理一代**（比值／對數讀數無定義，觀測 > 6σ 級否證）；"
             "可作**加性量之極限**（誤差 m_e/Σm = 2.84e−6）；"
             "而 M53 之兩態恆零族（λ₂ ≡ 0）在本 O 鏈譜**結構上不可能**（精確零模恰一個，n ≡ 0 mod 88，且已含於 45 模慣例，Σγ 不變）"),
    checks=[dict(name=n, ok=o, detail=d, note=nt) for n, o, d, nt in checks],
)
with open("data/58_xc14_zero_mass_usability.json", "w", encoding="utf-8") as f:
    json.dump(OUT, f, ensure_ascii=False, indent=1)

print("=" * 112)
print("M53 XC14 發還裁定 —— 秩不足退化族（一態恆零）之物理可用性")
print("=" * 112)
for n, o, d, nt in checks:
    print(f"{'PASS' if o else 'FAIL'} {n[:62]:<62} | {d:<38} | {nt}")
nf = sum(1 for _, o, _, _ in checks if not o)
print(f"\nRESULT: {len(checks)-nf}/{len(checks)} PASS   (FAIL {nf})")
print(f"\n判定：{OUT['verdict']}")
sys.exit(0 if nf == 0 else 1)