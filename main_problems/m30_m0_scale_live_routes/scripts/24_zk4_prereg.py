#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M30 scripts/24 — ZK4 預註冊：三條 M₀-無關比值之機核 ＋ 誤差預算 ＋ 盲窗

docs/13 §3 之手算三比值（663.1522697／11.54532535／57.43902831）原本無腳本承載。
本支：① 由 O142 機制重算 Λ/M₀（ρ = 3/11、γ₂₀ = 4cos²(ρπ)、λ_max = 36 − 1/γ₂₀）
      ② 由 (ħc/a₀ = 18.73876 M₀, t = 0.0282571 M₀) 重算三比值
      ③ 誤差預算（輸入末位不確定度 → 比值相對誤差）
      ④ 結構恆等：r₁ = r₂·r₃（因為 (A/t) = (A/Λ)(Λ/t)）
      ⑤ 預註冊盲窗：外部改動 ≥1e−4 ⟹ 重算；判死門檻 = 3σ 或相對差 > 1e−3
"""
import json, os, sys
import mpmath as mp

mp.mp.dps = 40
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")
P, F = [], []


def chk(tag, cond, detail=""):
    (P if cond else F).append(tag)
    print(f"{'PASS' if cond else 'FAIL'}  {tag}  {detail}")


# ① Λ/M₀（O142 機制式，非反解）
rho = mp.mpf(3) / 11
g20 = 4 * mp.cos(rho * mp.pi) ** 2
lam_max = 36 - 1 / g20
LM = rho * mp.sqrt(lam_max)
print(f"  γ₂₀ = {mp.nstr(g20,12)}｜λ_max = {mp.nstr(lam_max,12)}｜Λ/M₀ = {mp.nstr(LM,14)}")
chk("A1 γ₂₀ = 4cos²(3π/11) = 1.715370323（docs/13 §3 對照；dev < 1e−9）",
    abs(g20 / mp.mpf("1.715370323") - 1) < mp.mpf("1e-9"), mp.nstr(g20, 12))
chk("A2 λ_max = 36 − 1/γ₂₀ = 35.4170355（dev < 1e−8）",
    abs(lam_max / mp.mpf("35.4170355") - 1) < mp.mpf("1e-8"), mp.nstr(lam_max, 12))
chk("A3 Λ/M₀ = ρ√λ_max = 1.623060367（dev < 1e−9）",
    abs(LM / mp.mpf("1.623060367") - 1) < mp.mpf("1e-9"), mp.nstr(LM, 14))

# ② 三比值
A = mp.mpf("18.73876")        # ħc/a₀ in M₀ units（M5 校準）
tt = mp.mpf("0.0282571")      # t in M₀ units
r1, r2, r3 = A / tt, A / LM, LM / tt
print(f"  r₁=(ħc/a₀)/t = {mp.nstr(r1,14)}")
print(f"  r₂=(ħc/a₀)/Λ = {mp.nstr(r2,14)}")
print(f"  r₃=Λ/t       = {mp.nstr(r3,14)}")
chk("B1 r₁ = 663.1522697（dev < 1e−9）", abs(r1 / mp.mpf("663.1522697") - 1) < mp.mpf("1e-9"), mp.nstr(r1, 12))
chk("B2 r₂ = 11.54532535（dev < 1e−9）", abs(r2 / mp.mpf("11.54532535") - 1) < mp.mpf("1e-9"), mp.nstr(r2, 12))
chk("B3 r₃ = 57.43902831（dev < 1e−9）", abs(r3 / mp.mpf("57.43902831") - 1) < mp.mpf("1e-9"), mp.nstr(r3, 12))

# ③ 結構恆等 r₁ = r₂·r₃
chk("C1 結構恆等 r₁ ≡ r₂·r₃（恆真，攜 0 bit：三者只兩獨立）",
    abs(r1 / (r2 * r3) - 1) < mp.mpf("1e-30"), mp.nstr(r1 / (r2 * r3), 12))

# ④ 誤差預算：輸入末位不確定度
uA = mp.mpf("0.000005") / A        # 18.73876 末位 1e−5
ut = mp.mpf("0.00000005") / tt     # 0.0282571 末位 1e−7
uL = mp.mpf("5e-10") / LM          # Λ/M₀ 由 1.623060367 之 9 位
ur1 = mp.sqrt(uA ** 2 + ut ** 2)
ur2 = mp.sqrt(uA ** 2 + uL ** 2)
ur3 = mp.sqrt(uL ** 2 + ut ** 2)
print(f"  相對誤差：r₁ {mp.nstr(ur1,3)}｜r₂ {mp.nstr(ur2,3)}｜r₃ {mp.nstr(ur3,3)}")
chk("D1 三比值之相對誤差皆 < 1e−5 ⟹ 可用於 1e−4 級判別",
    all(u < mp.mpf("1e-5") for u in (ur1, ur2, ur3)),
    f"{mp.nstr(max(ur1,ur2,ur3),3)}")

# ⑤ 預註冊
prereg = {
    "r1_hcA0_over_t": mp.nstr(r1, 12),
    "r2_hcA0_over_Lambda": mp.nstr(r2, 12),
    "r3_Lambda_over_t": mp.nstr(r3, 12),
    "inputs": {"hcA0_over_M0": str(A), "t_over_M0": str(tt), "Lambda_over_M0": mp.nstr(LM, 14)},
    "rel_uncertainty": {"r1": mp.nstr(ur1, 3), "r2": mp.nstr(ur2, 3), "r3": mp.nstr(ur3, 3)},
    "identity": "r1 ≡ r2·r3（只兩獨立，0 bit）",
    "recompute_trigger": "任何上游校準值（M5 之 18.73876／M6 之 0.0282571）改動 ≥1e−4 相對 ⟹ 三比值必重算",
    "falsification": "外部獨立測定任一比值，相對差 > 1e−3（或 3σ）⟹ rank-1（全量 = c_i·M₀）判死",
    "residual": "三比值不含 M₀ ⟹ 不繼承 defect anchor；但係數 18.73876／0.0282571 之結構性繼承 M5／M6，非本記錄所證",
    "pass": len(P), "fail": len(F), "failed": F,
}
json.dump(prereg, open(os.path.join(DATA, "24_zk4_prereg.json"), "w"), ensure_ascii=False, indent=1)
print(f"\n=== M30/24 ZK4 預註冊：{len(P)} PASS / {len(F)} FAIL ===")
sys.exit(0 if not F else 1)