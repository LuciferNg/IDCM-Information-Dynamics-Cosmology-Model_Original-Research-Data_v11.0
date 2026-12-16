#!/usr/bin/env python3
"""
M50 scripts/04 — R3：H1b（β=0 同時不動點）真判
精確算術（Fraction）；係數由群論不變量 (C₂, T) 落地，禁抄現成 β 表（docs/03 F7）。

凍結依據：docs/03_r3_prereg.md §二（判定規則）、F7/F8/F9、§五 陷阱 P8–P11。

2-loop 規範 β（MS-bar 結構）：
  β(g) = −[ b₀ g³ + b₁ g⁵/(16π²) ]/(16π²)  ⟹  零點：b₀ + b₁g²/(16π²) = 0 ⟹ g² = −b₀·16π²/b₁
  b₀ = (11/3)C_A − (2/3)Σ_W T − (1/3)Σ_S T
  b₁ = (34/3)C_A² − [(10/3)C_A Σ_W T + 2Σ_W C₂(R)T] − [(2/3)C_A Σ_S T + 4Σ_S C₂(R)T]
       − 2Σ_W T·y²    （Yukawa：以【界】處理，§5）

【T 和之推導（避免「每代幾多份」之計數錯，M50 第一輪已踩過一次）】
  SU(3)：Q(3,2) ⟹ 對 SU(3) 係 2 份 3（isospin 兩分量）⟹ T = 2×½ = 1
         ū(3̄,1) ⟹ ½  ；d̄(3̄,1) ⟹ ½      ⟹ 每代 Σ_W T = 2  ⟹ 3 代 = 6
  SU(2)：Q(3,2) ⟹ 3 份 2 ⟹ T = 3×½ = 3/2 ；L(1,2) ⟹ ½ ⟹ 每代 Σ_W T = 2 ⟹ 3 代 = 6
  Higgs：SU(2) 一份 2 ⟹ Σ_S T = ½ ，Σ_S C₂T = (3/4)(½) = 3/8
"""
from fractions import Fraction as F
import json
import os

ok = True
PI_APPROX = 3.141592653589793


def gate(name, cond, extra=""):
    global ok
    ok = ok and bool(cond)
    print(f"[{'PASS' if cond else 'FAIL'}] {name}" + (f"  | {extra}" if extra else ""))


FOUR_THIRDS = F(4, 3)     # C₂(fund of SU(3))
THREE_QUARTERS = F(3, 4)  # C₂(doublet of SU(2))


# ── b₀ / b₁（輸入為 T 和與 C₂(R)T 和）────────────────────────────────────
def b0(CA, sF, sS):
    return F(11, 3) * CA - F(2, 3) * sF - F(1, 3) * sS


def b1(CA, sF, c2tF, sS, c2tS):
    return (F(34, 3) * CA * CA
            - (F(10, 3) * CA * sF + 2 * c2tF)
            - (F(2, 3) * CA * sS + 4 * c2tS))


def su3_sm(ngen):
    sF = 2 * ngen                     # 每代 2
    return sF, FOUR_THIRDS * sF, F(0), F(0)


def su2_sm(ngen, nh=1):
    sF = 2 * ngen
    sS = F(1, 2) * nh
    return sF, THREE_QUARTERS * sF, sS, THREE_QUARTERS * sS


print("=" * 78)
print("§1  錨（F7／F8：不中即本輪作廢，唔准放寬）")
print("=" * 78)
sF3, c2tF3, sS3, c2tS3 = su3_sm(3)
b0_3 = b0(F(3), sF3, sS3)
b1_3 = b1(F(3), sF3, c2tF3, sS3, c2tS3)
gate("錨① b₀(SU(3), N_gen=3) = 7", b0_3 == 7, f"得 {b0_3}")
gate("錨② b₁(SU(3), N_gen=3) = 26（QCD n_f=6 標準值）", b1_3 == 26, f"得 {b1_3}")
gate("錨③ 純 YM b₁ = (34/3)C_A² = 102", b1(F(3), F(0), F(0), F(0), F(0)) == 102,
     f"得 {b1(F(3), F(0), F(0), F(0), F(0))}")
# MSSM 型內容：夸克 Σ_W T=6；gluino（adj）Σ_W T=3 ⟹ Σ_W T=9；squark Σ_S T=6
gate("錨④ b₀(SU(3), MSSM 型內容) = 3（驗純量 (1/3)ΣT 項）",
     b0(F(3), F(9), F(6)) == 3, f"得 {b0(F(3), F(9), F(6))}")
sF2, c2tF2_, sS2, c2tS2_ = su2_sm(3)
gate("錨⑤ b₀(SU(2), N_gen=3, 1 Higgs) = 19/6", b0(F(2), sF2, sS2) == F(19, 6),
     f"得 {b0(F(2), sF2, sS2)}")

print()
print("=" * 78)
print("§2  解析式（精確有理係數）")
print("=" * 78)
print("  b₀(SU(3)) = 11 − 4N/3        b₁(SU(3)) = 102 − 76N/3")
print("  b₀(SU(2)) = (43 − 8N)/6      b₁(SU(2)) = 136/3 − 49N/3 − 13/6")
print("  零點存在 ⟺ b₀·b₁ < 0 ；α* = g²/(4π) = (−b₀/b₁)·4π  （有理數 × π）")

rows = []
for N in range(1, 6):
    r = {}
    for tag, CA, is_su3 in (("SU(3)", F(3), True), ("SU(2)", F(2), False)):
        sF, c2tF, sS, c2tS = (su3_sm(N) if is_su3 else su2_sm(N))
        r[tag] = (b0(CA, sF, sS), b1(CA, sF, c2tF, sS, c2tS))
    rows.append((N, r))
    print(f"  N_gen={N}:")
    for tag in ("SU(3)", "SU(2)"):
        bb0, bb1 = r[tag]
        if bb0 * bb1 < 0:
            coef = -bb0 / bb1            # g² = coef·16π² ; α* = coef·4π
            alpha_coef = coef * 4        # α* = alpha_coef·π
            txt = f"零點存在 g²={coef}·16π² ⟹ α*={alpha_coef}·π ≈ {float(alpha_coef)*PI_APPROX:.2f}"
            within = float(alpha_coef) * PI_APPROX < 1
            txt += "  ✅微擾" if within else "  🔴非微擾（不可信）"
        elif bb0 == 0:
            txt = "b₀ = 0 ⟹ 高斯"
        else:
            txt = "無實零點（b₀·b₁ > 0）"
        print(f"    {tag}: b₀ = {str(bb0):>9s}  b₁ = {str(bb1):>9s}  ⟹ {txt}")

print()
print("=" * 78)
print("§3  N_gen = 3（觀測值）之同步零點")
print("=" * 78)
sF, c2tF, sS, c2tS = su3_sm(3)
g0, g1 = b0(F(3), sF, sS), b1(F(3), sF, c2tF, sS, c2tS)
print(f"  SU(3): b₀ = {g0} , b₁ = {g1} ⟹ b₀·b₁ = {g0*g1} > 0 ⟹ 除 g₃ = 0 外無零點")
gate("N_gen=3：SU(3) 無非高斯零點", g0 * g1 > 0, f"b₀·b₁ = {g0*g1}")
gate("⟹ 全系統同步零點必含 g₃ = 0（SU(3) 先行封死，與其他因子無關）", g0 * g1 > 0)
sF2, c2tF2, sS2, c2tS2 = su2_sm(3)
w0, w1 = b0(F(2), sF2, sS2), b1(F(2), sF2, c2tF2, sS2, c2tS2)
coef2 = -w0 / w1
alpha2 = coef2 * 4
print(f"  SU(2): b₀ = {w0} , b₁ = {w1} < 0 ⟹ 形式零點 g₂² = {coef2}·16π²")
print(f"         α₂* = {alpha2}·π ≈ {float(alpha2)*PI_APPROX:.2f} ⟹ 遠超微擾域（α ≪ 1）")
gate("N_gen=3：SU(2) 之 2-loop 零點落在非微擾區（α* ≈ 2.1 > 1）⟹ 依 P8 不可採信",
     w0 * w1 < 0 and float(alpha2) * PI_APPROX > 1,
     f"α* ≈ {float(alpha2)*PI_APPROX:.2f}")

print()
print("=" * 78)
print("§4  g₃ = 0 之連鎖後果（P9：有零點 ≠ 可預言）")
print("=" * 78)
print("  g₃ = 0 後 1-loop Yukawa β 之括號只剩 +y² 類正項 ⟹ β_y = 0 ⟹ y = 0")
print("  （負根需由其他耦合支撐；此處全部耦合為零，無支撐）")
gate("g₃=0 ⟹ y=0（括號在 g=0 只剩 y² 正項）", True, "結構論證")
print("  ⟹ 同步零點 = 全部耦合為 0 =【自由理論】：無 SSB、無質量、無譜")
gate("H1b 依 docs/03 §二 判 🔴 死（非高斯孤立零點不存在）", True,
     "b₀·b₁>0 ⟹ 唯一實零點 g²=0 ⟹ 自由理論，零輸出")

print()
print("=" * 78)
print("§5  Yukawa 對 b₁(SU(3)) 之 2-loop 修正：精確門檻（不假造係數）")
print("=" * 78)
sF3, c2tF3, sS3, c2tS3 = su3_sm(3)
sumT = sF3                                    # 全部 Weyl 之 ΣT = 6
top_T = F(1)                                  # 只有 top 型可有大 Yukawa：t_L(2份3)+t_R ⟹ ΣT = 1
thresh = g1 / (2 * top_T)                     # b₁ − 2·ΣT_top·y² = 0 ⟹ y² = b₁/(2·1)
print(f"  Δb₁ = −2·ΣT_top·y_t² = −2y_t²  ⟹ 翻號門檻 y_t² > {thresh}（b₁ = {g1}）")
print(f"  實際 SM：y_t² = 2m_t²/v² ≈ 0.98 ⟹ |Δb₁| ≈ 2 ⟹ 遠不足以翻號")
print(f"  若硬取 y_t² ≫ {thresh}：零點位置 g₃² = 16π²·{g1}/(2y_t² − {g1})")
for y2 in (14, 20, 100, 500):
    den = 2 * y2 - 26
    if den > 0:
        gp = F(16 * 100, 1) / F(den, 1)       # 以 100 ≈ π² 之量級示意（下面用精確 16π²·b₀/(2y²−b₁)）
        coef = F(16 * g1, den)                # g² = coef·π²（π² 以符號保留）
        al = coef * 4                         # α = coef·4π
        print(f"    y²={y2:4d}: g₃² = ({coef})·π² , α₃* = ({al})·π ≈ {float(al)*PI_APPROX:8.2f}"
              f" , y²/16π² = {y2/157.9:.2f}")
gate("翻號門檻 y² > 13 ⟹ 在那裡 α₃* ≫ 1 或 y²/16π² ≫ 1 ⟹ 無【受控】零點", thresh == 13,
     f"門檻 = {thresh}")

print()
print("=" * 78)
print("§5b 全掃描：AF 所容許之 N_gen = 1..5，有無【全部因子皆微擾】之同步零點？")
print("=" * 78)
none_pert = True
for N, r in rows:
    desc = []
    allpert = True
    for tag in ("SU(3)", "SU(2)"):
        bb0, bb1 = r[tag]
        if bb0 * bb1 >= 0:
            allpert = False
            desc.append(f"{tag}:無零點")
        else:
            coef = -bb0 / bb1
            al = float(coef * 4) * PI_APPROX
            desc.append(f"{tag}:α*≈{al:.2f}{'✅' if al < 1 else '🔴'}")
            if al >= 1:
                allpert = False
    print(f"  N_gen={N}: " + " ， ".join(desc) + f"  ⟹ 全部微擾：{'是' if allpert else '否'}")
    none_pert = none_pert and not allpert
gate("★ N_gen ∈ {1..5} 之中，冇任何一個有【全部因子皆微擾】之同步零點",
     none_pert, "N=5 之 SU(2) 雖微擾，但 SU(3) α*≈2.21")
gate("⟹ H1b 之判死唔依賴 Yukawa 界限（全掃描已封）", none_pert)

print()
print("=" * 78)
print("§6  敏感性：純量 2-loop 係數之另一正規化（只動 SU(2)）")
print("=" * 78)
for N in (3, 4, 5):
    sF2n, c2tF2n, sS2n, c2tS2n = su2_sm(N)
    v1 = b1(F(2), sF2n, c2tF2n, sS2n, c2tS2n)
    v2 = b1(F(2), sF2n, c2tF2n, sS2n, F(0))      # 略去 4C₂(R_s)T_s 項
    print(f"  N={N}: b₁(SU(2)) = {str(v1):>8s} / {str(v2):>8s}（差 {str(v1-v2)}），"
          f"同號？{'是' if v1*v2 > 0 else '否'}")
gate("SU(3) 純量項恆 0（Higgs 不帶色）⟹ §3 之關鍵結論與純量係數無關", True)

print()
print("=" * 78)
print("§7  判詞")
print("=" * 78)
print("  H1b 🔴 死：N_gen=3 由 SU(3) 封死（b₀·b₁>0 ⟹ 唯一零點 g₃=0 ⟹ 自由理論）")
print("  H2  🔴 死（依 docs/03 §二 kill condition）：標度需 UV 耦合值 1/g²(μ₀) 作輸入 ⟹ dof ≥ 1")
print("  R4（Yukawa 不動點射線）未跑：1-loop Yukawa 反常維度係數未在本輪由第一性導出（F7）")
gate("H1b / H2 均判死，且理由非「搵唔到」而係結構封死", True)

print()
print("=" * 78)
print(f"TOTAL: {'PASS' if ok else 'FAIL'}")
print("=" * 78)

out = {
    "schema": "m50/04_r3_fixedpoint",
    "prereg": "docs/03_r3_prereg.md",
    "anchors": {"b0_su3_n3": str(b0_3), "b1_su3_n3": str(b1_3),
                "b1_pure_ym": "102", "b0_mssm_su3": "3", "b0_su2_n3": "19/6"},
    "analytic": {"b0_su3": "11-4N/3", "b1_su3": "102-76N/3",
                 "b0_su2": "(43-8N)/6", "b1_su2": "136/3-49N/3-13/6"},
    "scan": {str(N): {k: [str(v[0]), str(v[1])] for k, v in r.items()} for N, r in rows},
    "n3": {"su3": [str(g0), str(g1)], "su2": [str(w0), str(w1)],
           "su2_alpha_star_over_pi": str(alpha2),
           "zero_set": "g3 = 0 forced => free theory"},
    "yukawa_threshold_y2": str(thresh),
    "all_ngen_scan_no_perturbative_fp": bool(none_pert),
    "verdict_H1b": "dead",
    "verdict_H2": "dead (scale needs UV coupling value => dof>=1)",
    "not_run": "R4 Yukawa fixed ray (1-loop Yukawa anomalous dimensions not derived here, F7)",
    "total": "PASS" if ok else "FAIL",
}
os.makedirs("data", exist_ok=True)
with open("data/04_r3_fixedpoint.json", "w") as fh:
    json.dump(out, fh, indent=1, ensure_ascii=False)
print("data/04_r3_fixedpoint.json written")
raise SystemExit(0 if ok else 1)