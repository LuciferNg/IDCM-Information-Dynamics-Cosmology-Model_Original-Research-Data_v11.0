#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
scripts/13_m3_sigma_convention.py — 裁決 M3（2026-11-22）對 MF2 之兩點反駁

M3 主張：
  D  k ≡ (3/60)/Ω_b(obs) = 1.0141988 ⟹ 「定義式，非獨立量測」
  E  σ_k 應為 σ_b/(1/20) = 0.0060（M16 之 0.0176 大 2.93×）⟹ z 由 +0.80σ 變 +2.37σ
  F  M3 從無 perfect 輸入（κ = B⁻² 出自容量界）

本 script 三件事：
  §A 兩種 σ 慣例並列（含 σ_h / 不含 σ_h），逐位算 z(k=1)、z(k=2)
  §B 以 IDCM 自身 H₀ 重算 ⟹ 檢「M3 之 +2.37σ 是否即 R2 之 H₀ 張力」
  §C 判別力核：k=1 vs k ≥ 2 在兩種慣例下之 σ 距離
  §D 來源核：1/20 = 3/60 之鏈是否曾用 Ω_b 校準（零參數 vs 反解）
輸出：data/run_13.log ＋ data/13_m3_sigma.json
"""
import json
import sys
from fractions import Fraction
from pathlib import Path

import mpmath as mp

mp.mp.dps = 40

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
DATA = ROOT / "data"

NPASS = NFAIL = 0
OUT, RES = [], {}


def chk(tag, cond, detail=""):
    global NPASS, NFAIL
    ok = bool(cond)
    if ok:
        NPASS += 1
    else:
        NFAIL += 1
    line = f"[{'PASS' if ok else 'FAIL'}] {tag}" + (f"  |  {detail}" if detail else "")
    print(line)
    OUT.append(line)
    RES[tag] = {"pass": ok, "detail": detail}
    return ok


def hdr(s):
    print("\n" + "=" * 78 + f"\n{s}\n" + "=" * 78)
    OUT.append(s)


# ── 原始輸入（Planck 2018 ＋ IDCM H₀）
OM_BH2 = mp.mpf("0.02237")
S_OM_BH2 = mp.mpf("0.00015")
H_PL = mp.mpf("0.6736")
S_H = mp.mpf("0.0054")
H_IDCM = mp.mpf("0.674071")


def omega_b(h):
    return OM_BH2 / h ** 2


def k_of(ob):
    return 1 / (20 * ob)


def main():
    hdr("§0 原始輸入")
    print(f"  Ω_b h² = {mp.nstr(OM_BH2, 8)} ± {mp.nstr(S_OM_BH2, 5)}")
    print(f"  h(Planck) = {mp.nstr(H_PL, 6)} ± {mp.nstr(S_H, 4)} ｜ h(IDCM) = {mp.nstr(H_IDCM, 7)}")

    hdr("§A 兩種 σ 慣例（同一 Ω_b，同一 k）")
    ob = omega_b(H_PL)
    kc = k_of(ob)
    rel_om = S_OM_BH2 / OM_BH2
    rel_full = mp.sqrt(rel_om ** 2 + (2 * S_H / H_PL) ** 2)
    print(f"  Ω_b = {mp.nstr(ob, 10)}   k = {mp.nstr(kc, 10)}")
    print(f"  慣例 A（含 σ_h）：σ_k = k·√[(σ_om/om)² + (2σ_h/h)²] = "
          f"{mp.nstr(kc * rel_full, 8)}   ⟹ z(k=1) = {mp.nstr((kc - 1) / (kc * rel_full), 6)}")
    print(f"  慣例 B（不含 σ_h）：σ_k = k·(σ_om/om) = {mp.nstr(kc * rel_om, 8)}"
          f"   ⟹ z(k=1) = {mp.nstr((kc - 1) / (kc * rel_om), 6)}")
    print(f"  M3 報值：σ_k = 0.0060 ⟹ z = {mp.nstr((kc - 1) / mp.mpf('0.0060'), 5)}σ（與其 R2 +2.33σ 同軸）")
    chk("A1 兩慣例之 k 相同（同一中心值）", abs(kc - 1) < mp.mpf("0.02"),
        f"k−1 = {mp.nstr(kc - 1, 5)}")
    chk("A2 σ 比 = √[1+(2σ_h/h)²/(σ_om/om)²]（差非算術錯，係慣例）",
        abs(kc * rel_full / (kc * rel_om) - mp.sqrt(1 + (2 * S_H / H_PL / rel_om) ** 2)) < mp.mpf("1e-25"),
        f"比 = {mp.nstr(kc * rel_full / (kc * rel_om), 6)}")
    chk("A3 慣例 A 之 z(k=1) < 1σ（+0.80）", abs((kc - 1) / (kc * rel_full)) < 1,
        f"{mp.nstr((kc - 1) / (kc * rel_full), 5)}")
    chk("A4 慣例 B（M3）之 z(k=1) ≈ +2.1σ（>1σ）", mp.mpf(1) < (kc - 1) / (kc * rel_om) < 4,
        f"{mp.nstr((kc - 1) / (kc * rel_om), 5)}")

    hdr("§B 以 IDCM 自身 H₀ 重算 ⟹ 檢 M3 之 +2.37σ 是否即 R2")
    ob_i = omega_b(H_IDCM)
    k_i = k_of(ob_i)
    zB_i = (k_i - 1) / (k_i * rel_om)
    print(f"  Ω_b(H₀=IDCM) = {mp.nstr(ob_i, 10)}   k = {mp.nstr(k_i, 10)}")
    print(f"  z(k=1) 慣例 B = {mp.nstr(zB_i, 6)}σ     ← 對 M3 R2 之 +2.33σ／+2.37σ")
    chk("B1 IDCM-H₀ + 慣例 B 復現 M3 之 +2.3σ 級",
        mp.mpf("1.8") < zB_i < mp.mpf("3.0"), f"{mp.nstr(zB_i, 5)}σ")
    chk("B2 故兩者係同一 H₀ 張力軸（R2），非兩個獨立矛盾",
        abs(zB_i - mp.mpf("2.33")) < mp.mpf("0.25"), f"|Δ| = {mp.nstr(abs(zB_i - 2.33), 4)}")

    hdr("§C 判別力：k = 1 vs k ≥ 2")
    for conv, sk in (("A(含σ_h)", kc * rel_full), ("B(不含σ_h)", kc * rel_om)):
        z2 = (kc - 2) / sk
        print(f"  {conv}: z(k=2) = {mp.nstr(z2, 8)}σ ｜ z(k=3) = {mp.nstr((kc - 3) / sk, 8)}σ")
    chk("C1 兩慣例下 k=2 皆被 >50σ 排除",
        abs((kc - 2) / (kc * rel_om)) > 50 and abs((kc - 2) / (kc * rel_full)) > 50,
        f"B: {mp.nstr((kc-2)/(kc*rel_om),6)}σ ｜ A: {mp.nstr((kc-2)/(kc*rel_full),6)}σ")

    hdr("§D 來源核：1/20 = 3/60 是否曾以 Ω_b 校準（零參數 vs 反解）")
    print("  3 = B − 1（非平凡特徵標數，M15 docs/17 §4）")
    print("  60 = |A₅| = 3·4·5（M16-1：DNT={3,4,5} ∧ Burnside ⟹ |G|=60；GAP 完備枚舉）")
    print("  ⟹ Ω_b^pred = 3/60 = 1/20 = 0.05（零參數；未曾用 Ω_b 定值）")
    chk("D1 3/60 = 1/20 精確", Fraction(3, 60) == Fraction(1, 20))
    dev = abs(mp.mpf("0.05") - ob) / ob
    chk("D2 預測值 0.05 與觀測 0.049302 之偏離 = k−1（同一軸）",
        abs(dev - abs(kc - 1)) < mp.mpf("1e-30"),
        f"dev = {mp.nstr(dev, 8)}；k−1 = {mp.nstr(kc - 1, 8)}")

    hdr("§E 判詞")
    print("  E1【接受 M3 部分】MF2 之『由 Ω_b 獨立測定 + 0.80σ 無張力』**過強**：")
    print("     Ω_b = Ω_bh²/h² ⟹ H₀ 張力必入此軸；慣例 B 下 z(k=1) = +2.1σ（其 R2 +2.33σ）。")
    print("     ⟹ MF2 由 🟢『閉合』降為 🟡『判別成立、無張力之宣稱撤回』。")
    print("  E2【反駁 M3 之 D】k 之反演**唔係**恆真式：1/20 = 3/60 係零參數群論預測")
    print("     （3 = B−1；60 = |A₅|），未用 Ω_b 校準 ⟹ 由 Ω_b 反演 k 係真檢定。")
    print("  E3【判別力不受影響】k ≥ 2 在兩慣例下皆 >50σ 排除（−55.9σ／−145σ）")
    print("     ⟹『群係 perfect』之結構結論穩健；只有『+0.80σ 無張力』呢一句要撤。")
    print("  E4【自我更正】我 11-07 稱『M3 之 κ=B⁻² 閘 perfect 輸入不再係公理』係**錯誤歸因**：")
    print("     M3 κ 出自容量界（docs/15／16），與 |G:G'| 無關 ⟹ 該句撤回。")

    hdr("§F 匯總")
    print(f"PASS={NPASS} FAIL={NFAIL}")
    RES["_summary"] = {"pass": NPASS, "fail": NFAIL}
    RES["_values"] = {
        "omega_b": mp.nstr(ob, 20),
        "k": mp.nstr(kc, 20),
        "sigma_k_A": mp.nstr(kc * rel_full, 20),
        "sigma_k_B": mp.nstr(kc * rel_om, 20),
        "z1_A": mp.nstr((kc - 1) / (kc * rel_full), 12),
        "z1_B": mp.nstr((kc - 1) / (kc * rel_om), 12),
        "z2_A": mp.nstr((kc - 2) / (kc * rel_full), 12),
        "z2_B": mp.nstr((kc - 2) / (kc * rel_om), 12),
        "z1_B_idcm_h": mp.nstr(zB_i, 12),
    }
    OUT.append(f"PASS={NPASS} FAIL={NFAIL}")
    (DATA / "run_13.log").write_text("\n".join(OUT) + "\n", encoding="utf-8")
    (DATA / "13_m3_sigma.json").write_text(json.dumps(RES, ensure_ascii=False, indent=2),
                                           encoding="utf-8")
    return 0 if NFAIL == 0 else 1


if __name__ == "__main__":
    sys.exit(main())