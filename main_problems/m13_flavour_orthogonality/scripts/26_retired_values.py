#!/usr/bin/python3
"""26 — 已廢值登記（retired values registry）

用途：更正後仍會在文檔「更正附註」出現嘅舊值（skill ③：作廢值要麼落 data 作 legacy 鍵，
要麼完全不出現），統一登記於此，令文檔之「舊值 → 新值」句可追溯而唔會變孤兒。

內容：
  · 舊 σ 對（R27 前）：σ_ρd = 0.0351（M12 docs/38 §E）、σ_ρu = 0.03292（舊傳播）
  · 由該對推出之半格比：σ/(1/41) = 1.4391、1.34972（文檔曾引用）
  · 新版對照：σ_ρd = 0.04478517818528887、σ_ρu = 0.03358389885347946 ⟹ 1.836192306、1.3769399
只做算術，零推導輸入。
"""
import json
import sys
from pathlib import Path

import mpmath as mp

mp.mp.dps = 40
ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data/26_retired_values.json"
L2 = ROOT / "data/l2_independent_verify.json"


L2PATH = ROOT / "data/l2_independent_verify.json"


def _trace_stats():
    """由 L2 取 trace 與 σ(trace)、以及 σ(Ξ⁰)=0 時之最小 σ(trace)"""
    d = json.loads(L2PATH.read_text(encoding="utf-8"))["_derived"]
    return mp.mpf(d["trace"]["str"]), mp.mpf(d["sigma_trace"]["str"])


def _z_trace(target):
    tr, st = _trace_stats()
    return (tr - target) / st


def _ceiling(target):
    """σ(Ξ⁰)→0 之漸近天花板（受 σ(Ξ⁻)=0.07 限）：σ_min = trace·σΞ⁻/Δ_Ξ"""
    tr, _ = _trace_stats()
    st_min = tr * mp.mpf("0.07") / mp.mpf("6.85")
    return mp.fabs(tr - target) / st_min


def _sig0_needed(target, z):
    """初版口徑（等比縮放）：把 σ(Ξ⁰) 由 0.20 縮至令 σ(trace) = |target − 3/8|/z"""
    tr, st = _trace_stats()
    return mp.mpf("0.20") * (mp.fabs(target - mp.mpf(3) / 8) / z) / st


def main():
    grid = 1 / mp.mpf(41)
    old_sd = mp.mpf("0.0351")          # M12 docs/38 §E（R27 前）
    old_su = mp.mpf("0.03292")
    new = json.loads(L2.read_text(encoding="utf-8"))["_derived"]
    new_sd = mp.mpf(new["sigma_rho_d"]["str"])
    new_su = mp.mpf(new["sigma_rho_u"]["str"])
    reg = {
        "_meta": {
            "purpose": "已廢值登記（更正後文檔仍會引舊值，作 legacy 追溯用；禁作現行值引用）",
            "rule": "引用時必須同時寫新值；本檔只證明舊值有出處",
        },
        "sigma_rho_d": {"old": str(old_sd), "new": new["sigma_rho_d"]["str"],
                        "reason": "M12 docs/38 §E 舊值，R27 重算改協方差傳播"},
        "sigma_rho_u": {"old": str(old_su), "new": new["sigma_rho_u"]["str"],
                        "reason": "舊獨立相加傳播；正典含 corr(ρ_u,ρ_d) = -0.99635"},
        "sigma_over_half_cell_d": {"old": str(old_sd / grid), "new": str(new_sd / grid),
                                   "label": "σ_ρd ÷ (1/41)"},
        "sigma_over_half_cell_u": {"old": str(old_su / grid), "new": str(new_su / grid),
                                   "label": "σ_ρu ÷ (1/41)"},
        # 2026-11-30：trace 目標 4/10 = 0.4 之真身係 **15/4 族**（非 B=5）；下列數字皆屬該族
        "label_error_15_4_family": {
            "_why": "docs/18／docs/19 曾把 trace 0.4 之判掛名 B=5（誤植）；本塊保留其數值並正名",
            "trace_target": "4/10 = 0.4",
            "z_vs_trace": str(_z_trace(mp.mpf(4) / 10)),
            "ceiling_sigma": str(_ceiling(mp.mpf(4) / 10)),
            "sigma_Xi0_needed_3sigma": str(_sig0_needed(mp.mpf(4) / 10, 3)),
            "correct_owner": "族 α=(1,15/4,x²)、ρ_u=0 ⟹ ρ_d = 3/(2·15/4) = 0.4",
        },
        "corrupted_samples": {
            "_why": "2026-11-25 doc_trace_fixer 事故之字串樣本（值＋位移複本）；docs/21 §3.1 與 §27.3 引用，只作事故記錄",
            "0.377615281752181752": "0.377615281752 之複本尾",
            "3.99490422922222222": "3.99490422922 之複本尾",
            "3.30486": "線性窗下界誤寫（正解 3.3048372）",
            "0.188807640941": "Δ/N 比率末 6 位轉錄錯（正解 0.188807640876）",
        },
        # 2026-12-02：外部（M20）撤回值 —— docs/25 §一 引其原句，屬「有出處之已廢值」
        "foreign_retired_M20_slope_mismatch": {
            "_why": "M20 12-01 19:28 自行撤回之『類內斜率 −11.1883 vs 資料線 −0.7472（15×）』；"
                    "本 M docs/25 引其原句故須有出處",
            "value": "11.1883",
            "counterpart": "0.7472",
            "status": "retracted by M20（跨類兩點，48/119 屬 20,700 強度類）",
            "source": "M20 docs/10 §三–§四；register 2026-12-01T19:28:55 handed_off → M13",
        },
        "foreign_quoted_M12_trace": {
            "_why": "M12 12-04 回執自報之迹值與其反解 σ_t（本 M docs/27 §四引作對賬）；"
                    "與本 M 正典值同物件、差 4e−4 %（屬輸入位數），非新值",
            "value": "0.37761527964",
            "counterpart": "0.3776152817518248",
            "status": "foreign equivalent（same object, rel 4e−4 %）",
            "source": "M12 docs/61 §二 A 列；register 2026-12-04T01:01:35 handed_off → M13",
        },
        "foreign_quoted_M12_sigma_trace": {
            "_why": "同上：M12 由 corr = −0.99635 反解之 σ_t",
            "value": "0.01168110949",
            "counterpart": "0.01168105747",
            "status": "foreign equivalent（same object, rel 4e−4 %）",
            "source": "M12 docs/61 §二 A 列；register 2026-12-04T01:01:35 handed_off → M13",
        },
        "alpha_channel_obsolete": {"value": "1.239146", "sigma": "0.137534",
                                   "reason": "r/3 只在 ρ_u=0 分支成立；正解 1/(2·trace) = 1.32409895511",
                                   "source": "docs/17 §六"},
    }
    OUT.write_text(json.dumps(reg, ensure_ascii=False, indent=2), encoding="utf-8")
    print("retired values registry:")
    for k in ("sigma_over_half_cell_d", "sigma_over_half_cell_u"):
        print(f"  {reg[k]['label']}: {reg[k]['old']} → {reg[k]['new']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())