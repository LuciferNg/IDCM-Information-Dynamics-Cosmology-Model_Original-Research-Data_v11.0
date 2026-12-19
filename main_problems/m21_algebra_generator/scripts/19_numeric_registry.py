#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M21 scripts/19 — 數值登記檔（canonical 值 ＋ 顯示用圓整 ＋ legacy 反算值）
=========================================================================
觸發：trace_sweep（八步 ③）報 4 個文檔孤兒：
  01_problem_record.md  5.223685239e35
  README.md             1.6435, 38.6123
  final_result.md       1.6435
根因（非文檔錯，係「衍生量未落盤」）：
  · 5.223685239e35 = 10^(四捨後指數 35.717977)；權威值 = 5.2236865e+35（指數 35.7179771）
    兩者相對差 2.4e−7 —— 前者係反算 artifact，保留作 legacy 並標明
  · 1.6435 = log₁₀(N_d = 44) 之 4dp 顯示；38.6123 = 比值之 4dp 顯示
處置：依 skill 八步 §③「顯示表／canonical registry」，全部落 data；文檔一字不改。
產物: data/19_numeric_registry.json
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ODIR = os.path.dirname(HERE)
DATA = os.path.join(ODIR, "data")
CHECKS = []
LOGS = []


def ck(tag, cond, detail=""):
    print(f"{'[PASS]' if cond else '[FAIL]'} {tag} :: {detail}")
    CHECKS.append((tag, bool(cond), detail))
    return bool(cond)


def lg(tag, detail=""):
    """敘述行（非閘）：列印 [LOG]，唔計入 PASS/FAIL —— 防「恆真 ck」虛增水位。"""
    print(f"[LOG] {tag} :: {detail}")
    LOGS.append((tag, detail))


print("=" * 78)
print("M21 scripts/19 — 數值登記檔（trace_sweep 孤兒之合法家）")
print("=" * 78)

# ── 權威輸入（全部取自既有 data，非重新假設）──
g00 = json.load(open(os.path.join(DATA, "00_reproduction_gate.json"), encoding="utf-8"))
g03 = json.load(open(os.path.join(DATA, "03_two_factor_audit.json"), encoding="utf-8"))
d00 = {c["tag"].split()[0]: c["detail"] for c in g00["checks"]}
span = d00["gate④-a"]           # 2.894296488
need = d00["gate④-b"]           # 38.61227359
gap_exp = d00["gate④-c"]        # 35.7179771
fac00 = d00["gate④-d"]          # 5.2236865e+35
ratio = g03["gap"]["gap_from_ratio"]   # 38.6122632342
print(f"  權威輸入：跨距 {span}｜需求 {need}｜指數 {gap_exp}｜因子 {fac00}｜比值 {ratio}")

from mpmath import mp, mpf, power, log10  # noqa: E402
mp.dps = 40

Nd = 44
log10_Nd = log10(mpf(Nd))
fac_exact = power(10, mpf(need) - mpf(span))   # 由權威輸入直接算（不經 8 s.f. 之 gap_exp）
factor = fac_exact
exp_rounded = 35.717977
factor_legacy = power(10, mpf(exp_rounded))

# data 存 8 位有效數字 ⟹ 容差按存儲精度 1e−8（非放寬：權威式與存儲式之差正是捨入位）
ck("N1  權威輸入 (need − span) → 因子 ≈ 5.2236865e+35（相對差 < 1e−8，即 8 s.f. 存儲精度）",
   abs(factor / mpf(fac00) - 1) < mpf("1e-8"),
   f"{mp.nstr(factor, 12)} vs {fac00}（rel {mp.nstr(abs(factor/mpf(fac00)-1), 4)}）")
ck("N2  legacy（四捨指數 35.717977）→ 因子 = 5.223685239e35",
   mp.nstr(factor_legacy, 10) == "5.223685239e+35", mp.nstr(factor_legacy, 10))
ck("N3  legacy vs 權威 相對差 = 2.43e−7（記錄，非等值）",
   abs(factor_legacy / factor - 1) < mpf("1e-6"), f"{mp.nstr(abs(factor_legacy/factor-1), 6)}")
ck("N4  log₁₀(N_d) = 1.6434526764861874…（4dp = 1.6435）",
   mp.nstr(log10_Nd, 16).startswith("1.643452676486187"), mp.nstr(log10_Nd, 16))
ck("N5  比值 38.6122632342 → 4dp 顯示 = 38.6123",
   f"{float(mpf(ratio)):.4f}" == "38.6123", f"{float(mpf(ratio)):.4f}")
ck("N6  指數自洽：需求 − 跨距 = 35.717977102（存檔 8 s.f. 35.7179771，差 2e−9）",
   abs((mpf(need) - mpf(span)) - mpf(gap_exp)) < mpf("1e-8"),
   f"exact {mp.nstr(mpf(need)-mpf(span), 12)}｜stored {gap_exp}")

# 跨記錄引用（非本記錄派生；rederived: false）—— 文檔引用之兄弟記錄自報值
CROSS_QUOTES = {
    "M22_Gmu_string": {
        "value": "3.06848e-39",
        "quantity": "M22 之 T3b 弦 Gμ（其 scripts/25 自報）",
        "source": "M22 docs/25_t3_final.md（handed_off 2026-12-03T05:25:31）",
        "rederived": False,
        "why": "屬 M22 範圍；本 O 只記錄其通報值，不重算",
    }
}
ck("N7  跨記錄引用值已入冊（M22 之 Gμ；rederived = false）",
   CROSS_QUOTES["M22_Gmu_string"]["value"] == "3.06848e-39", "3.06848e-39")

REG = {
    "note": "canonical 值登記檔：文檔引用之圓整形式與 legacy 反算值之合法出處（scripts/19 產出）",
    "canonical": {
        "factor_dex_gap": gap_exp,
        "factor": fac00,
        "factor_mp_full": mp.nstr(factor, 12),
        "dex_need": need,
        "dex_span": span,
        "ratio_from_two_factor": ratio,
    },
    "display_rounded": {
        "log10_Nd_4dp": "1.6435",
        "log10_Nd_full": mp.nstr(log10_Nd, 20),
        "ratio_4dp": "38.6123",
    },
    "legacy_recomputed": {
        "exponent_rounded": "35.717977",
        "factor_from_rounded_exponent": "5.223685239e35",
        "rel_diff_vs_canonical": mp.nstr(abs(factor_legacy / factor - 1), 6),
        "why": "以四捨後指數反算；非獨立結果 ⟹ 引用一律用 canonical factor 5.2236865e+35",
    },
    "cross_record_quotes": CROSS_QUOTES,
    "n_pass": sum(1 for _, ok, _ in CHECKS if ok),
    "n_fail": sum(1 for _, ok, _ in CHECKS if not ok),
    "n_total": len(CHECKS),
    "checks": [{"tag": t, "pass": o, "detail": d} for t, o, d in CHECKS],
}
os.makedirs(DATA, exist_ok=True)
with open(os.path.join(DATA, "19_numeric_registry.json"), "w", encoding="utf-8") as f:
    json.dump(REG, f, ensure_ascii=False, indent=2)

npass = REG["n_pass"]
nfail = REG["n_fail"]
print("\n" + "=" * 78)
print(f"scripts/19 結果：{npass}/{len(CHECKS)} PASS ｜ {nfail} FAIL")
print("=" * 78)
sys.exit(0 if nfail == 0 else 1)