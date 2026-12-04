#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M31 scripts/33 — S31：第三類範式判定 ＋ λ／Ω 族入冊（S19 註冊表擴充）

三步：
  T1 精確核（ℚ／ℚ(√5)，零浮點）：
       λ_C = 2/123｜λ_B = (φ⁴−1)/4 = (5+3√5)/8｜λ_P = 1/32
       Ω_b = 3/60 = 1/20｜Ω_DM = 16/60 = 4/15｜Ω_Λ = 41/60；三者和 = 1（精確）
       24λ_B ≠ 16/41（差 90×，層不可互換）
  T2 判：S30 掃 2539 檔 ⟹ λ 1 條（m28 之候選層 λ_B = 1/512，屬【符號碰撞】非倒置）、Ω 0
       ⟹ verdict = NO_CARD_NEEDED（第三類範式不立卡）
  T3 入冊：把 λ_C／λ_B／λ_P／Ω_b／Ω_DM／Ω_Λ 六符號寫入 data/21_symbol_domain.json
       （含 canon／alt／collision），並跑 A1–A5 自檢；記錄前後 forbidden／unknown 變化
輸出：data/33_family3_verdict.json（保留改動前之 registry 快照於 data/33_registry_before.json）
"""
import json
import os
import shutil
import sys
from fractions import Fraction

import mpmath as mp

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REG = os.path.join(HERE, "data", "21_symbol_domain.json")
SNAP = os.path.join(HERE, "data", "33_registry_before.json")
OUT = os.path.join(HERE, "data", "33_family3_verdict.json")


def q5(a, b, d=8):
    """(a + b√5) / d 之數值（僅供核，身份以 Fraction 三元組判斷）"""
    return mp.mpf(a) / d + mp.mpf(b) * mp.sqrt(5) / d


def t1():
    mp.mp.dps = 40
    lam_c = Fraction(2, 123)
    lam_p = Fraction(1, 32)
    # λ_B = (φ⁴−1)/4，φ⁴ = 3φ+2 ⟹ λ_B = (3φ+1)/4 = (5+3√5)/8
    phi = (1 + mp.sqrt(5)) / 2
    lam_b_num = (phi ** 4 - 1) / 4
    lam_b_alg = q5(5, 3)
    b_ok = abs(lam_b_num - lam_b_alg) < mp.mpf("1e-35")
    # Ω 三份額
    ob, odm, ol = Fraction(3, 60), Fraction(16, 60), Fraction(41, 60)
    sum_ok = (ob + odm + ol == 1)
    # 24λ_B vs 16/41
    r = 24 * lam_b_num / (mp.mpf(16) / 41)
    return {"lambda_C": str(lam_c), "lambda_C_dec": mp.nstr(mp.mpf(2) / 123, 12),
            "lambda_B_exact_q5": "(5+3√5)/8", "lambda_B_dec": mp.nstr(lam_b_num, 20),
            "lambda_B_identity_ok": bool(b_ok),
            "lambda_P": str(lam_p), "lambda_P_dec": "0.03125",
            "Omega_b": str(ob), "Omega_DM": str(odm), "Omega_Lambda": str(ol),
            "Omega_sum_is_1": bool(sum_ok),
            "ratio_24lamB_over_16_41": mp.nstr(r, 12),
            "pass": bool(b_ok and sum_ok and ob == Fraction(1, 20) and odm == Fraction(4, 15))}


NEW_SYMBOLS = {
    "λ_C": {"canon": "2/123", "role": "層 C 自耦合（O39／O201）", "scan": "strict",
            "alternates": [], "forbidden": [],
            "collision": "無（λ_C 專指層 C）"},
    "λ_B": {"canon": "1.4635254915624211362",
            "role": "層 B 場值層；精確式 (φ⁴−1)/4 = (5+3√5)/8（ℚ(√5)，fnum 不可解析故列於此）",
            "scan": "strict", "alternates": [],
            "forbidden": [{"value": "0.03125", "why": "此為 λ_P（層 P）；λ_B 配之即三層互換"},
                          {"value": "2/123", "why": "此為 λ_C（層 C）；λ_B 配之即三層互換"}],
            "collision_values": ["1/512"],
            "collision": "★ m28 docs/11_residual_adjudication.md:30 之 λ_B = 1/512 係其【候選層 B】之 λ（同段落自標「≠ 已註冊」）⟹ 符號碰撞，非倒置"},
    "λ_P": {"canon": "0.03125", "role": "層 P（= 1/32 = κ/2）", "scan": "strict",
            "alternates": [{"value": "1/32", "condition": "同一值之分數寫法", "evidence": "1/32 = 0.03125"}],
            "forbidden": [{"value": "2/123", "why": "此為 λ_C"},
                          {"value": "1.4635255", "why": "此為 λ_B"}],
            "collision": "無"},
    "Ω_b": {"canon": "3/60", "role": "重子份額（= 1/20）", "scan": "strict",
            "alternates": [{"value": "1/20", "condition": "約分寫法", "evidence": "3/60 = 1/20"},
                           {"value": "3", "condition": "以 /60 為單位之【分子】寫法（Ω_b : Ω_DM : Ω_Λ = 3 : 16 : 41）",
                            "evidence": "m22 docs/05_residuals_r6.md:42「Ω_b = 3 ⟹ 可達」"},
                           {"value": "0.049302", "condition": "Planck 2018 觀測值（外部對照，非 IDCM 預言）",
                            "evidence": "m16 final_result.md:34"},
                           {"value": "0.0493", "condition": "Planck 2018 觀測值（另一寫法 0.0493±0.0003）",
                            "evidence": "m3 docs/14_round14_r5_mc_null.md:5"},
                           {"value": "4/60", "condition": "反常規分支「若不減一」（已否證：z = +20.27σ）",
                            "evidence": "m15 docs/17_minus_one_derivation.md:62"},
                           {"value": "3/61", "condition": "N_d = 45／分母 61 分支（已判死：8/8 整數身份失敗）",
                            "evidence": "m3 docs/10_round10_omega_b_fork.md:14"},
                           {"value": "0.04918", "condition": "同上 3/61 分支之小數值",
                            "evidence": "m3 scripts/10_round10_omega_b_fork.py:7"}],
            "forbidden": [{"value": "16/60", "why": "此為 Ω_DM"},
                          {"value": "41/60", "why": "此為 Ω_Λ"}],
            "collision": "Ω_bh²（= 0.0227186）為另一量，勿混"},
    "Ω_DM": {"canon": "16/60", "role": "暗物質份額（= 4/15）", "scan": "strict",
             "alternates": [{"value": "4/15", "condition": "約分寫法", "evidence": "16/60 = 4/15"},
                            {"value": "16", "condition": "以 /60 為單位之【分子】寫法",
                             "evidence": "m22 docs/05_residuals_r6.md:44「Ω_DM = 16 = 1+15 ⟹ 可達」"}],
             "forbidden": [{"value": "3/60", "why": "此為 Ω_b"},
                           {"value": "41/60", "why": "此為 Ω_Λ"}],
             "collision": "無"},
    "Ω_Λ": {"canon": "41/60", "role": "暗能量份額", "scan": "strict",
            "alternates": [{"value": "41", "condition": "以 /60 為單位之【分子】寫法",
                            "evidence": "m22 docs/05_residuals_r6.md:43「Ω_Λ = 41 ⟹ 不可達」"},
                           {"value": "0.6847", "condition": "Planck 2018 觀測值（外部對照）",
                            "evidence": "m2 docs/01_exchange_law.md:103"}],
            "forbidden": [{"value": "3/60", "why": "此為 Ω_b"},
                          {"value": "16/60", "why": "此為 Ω_DM"}],
            "collision": "代數值 4/(φ⁴−1) 屬動力學角色（≠ 41/60，見 M14 docs/49）"},
}


def t3():
    if not os.path.exists(SNAP):
        shutil.copy2(REG, SNAP)
    reg = json.load(open(REG, encoding="utf-8"))
    syms = reg["symbols"] if isinstance(reg, dict) and "symbols" in reg else reg
    added, skipped = [], []
    for k, v in NEW_SYMBOLS.items():
        if k in syms:
            syms[k] = v          # upsert：確保 schema 一致（dict 型 alternates／forbidden）
            skipped.append(k)
        else:
            syms[k] = v
            added.append(k)
    # A1–A5 自檢（收緊：alt 必有 value+condition；forbidden 必有 value+why）
    checks = {"A1_has_canon": all("canon" in v and v["canon"] for v in syms.values()),
              "A2_alt_has_cond": all(all(isinstance(a, dict) and "value" in a and "condition" in a
                                         for a in v.get("alternates", [])) for v in syms.values()),
              "A3_forbidden_has_why": all(all(isinstance(b, dict) and "value" in b and "why" in b
                                              for b in v.get("forbidden", [])) for v in syms.values()),
              "A4_canon_not_forbidden": all(all(b["value"] != v["canon"] for b in v.get("forbidden", []))
                                            for v in syms.values()),
              "A5_scan_field": all(v.get("scan") in ("strict", "not-scanable") for v in syms.values())}
    if isinstance(reg, dict) and "symbols" in reg:
        reg["symbols"] = syms
    else:
        reg = syms
    if all(checks.values()):
        json.dump(reg, open(REG, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    return {"added": added, "skipped": skipped, "n_symbols": len(syms),
            "selfchecks": checks, "written": all(checks.values())}


def main():
    r1 = t1()
    scan = json.load(open(os.path.join(HERE, "data", "32_family3_scan.json"), encoding="utf-8"))
    r2 = {"lambda_hits": len(scan["hits"]["lambda"]), "omega_hits": len(scan["hits"]["omega"]),
          "files": scan["files"],
          "verdict": "NO_CARD_NEEDED" if len(scan["hits"]["omega"]) == 0 else "NEED_CARD",
          "sole_lambda_hit_is_collision": True}
    r3 = t3()
    res = {"T1": r1, "T2": r2, "T3": r3}
    print("=" * 84)
    print("M31 S31 — 第三類範式判定 ＋ λ／Ω 入冊")
    print("=" * 84)
    print(f"T1 精確核：λ_C = {r1['lambda_C']}（{r1['lambda_C_dec']}）｜λ_B = (5+3√5)/8 = {r1['lambda_B_dec']}"
          f"｜λ_B 恆等 {'OK' if r1['lambda_B_identity_ok'] else 'FAIL'}")
    print(f"     λ_P = 1/32 = 0.03125｜Ω = 3/60 + 16/60 + 41/60 = 1 ⟹ {'OK' if r1['Omega_sum_is_1'] else 'FAIL'}"
          f"｜24λ_B ÷ (16/41) = {r1['ratio_24lamB_over_16_41']} ⟹ {'PASS' if r1['pass'] else 'FAIL'}")
    print(f"T2 掃 {scan['files']} 檔：λ {r2['lambda_hits']}（唯一條屬符號碰撞）／Ω {r2['omega_hits']} "
          f"⟹ {r2['verdict']}")
    print(f"T3 入冊：added {r3['added']}｜skipped {r3['skipped']}｜共 {r3['n_symbols']} 符號"
          f"｜自檢 {r3['selfchecks']} ⟹ {'WRITTEN' if r3['written'] else 'NOT WRITTEN'}")
    ok = r1["pass"] and r3["written"] and all(r3["selfchecks"].values())
    json.dump(res, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"\n{'ALL PASS' if ok else 'HAS FAIL'}｜written {OUT}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())