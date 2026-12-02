#!/usr/bin/python3
"""25 — 文獻輸入登記（可追溯性：把 docs 引用之**外部輸入**落碟）

用途：docs/08 引用 NA48（FANTI 00）之 Ξ⁰ 原始量測（1314.82 ± 0.06 ± 0.20）與實驗條件。
該批數字屬**外部輸入**而非本記錄計算結果 ⟹ 不入 `run_*.json`（會與計算產物混淆），
另立本登記檔，令文檔引用可追溯至明確 provenance（並記 vendored PDG 之 OUR FIT 值作對照）。
零計算推導；只讀 vendored PDG。
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PDG = ROOT.parent / "m12_cy3_flavour_operator/data/pdg2024/mass_width_2024.txt"
OUT = ROOT / "data/25_inputs_literature.json"


def pdg_row(pid):
    for line in PDG.read_text(encoding="utf-8", errors="replace").splitlines():
        if line.startswith("*") or len(line) < 70:
            continue
        cols = [line[0:8], line[8:16], line[16:24], line[24:32]]
        if any(c.strip() == pid for c in cols):
            return line
    return None


def main():
    row = pdg_row("3322")
    fit_val = float(row[33:51]) * 1000 if row else None
    fit_err = float(row[51:60]) * 1000 if row else None
    reg = {
        "_meta": {
            "purpose": "外部文獻輸入登記（非本記錄計算結果）",
            "provenance": "docs/08_precision_budget.md §七（2026-10-30 由 web 文獻核）",
            "rule": "凡 docs 引用之外部量測一律登記在此，禁與 run_*.json 之計算產物混用",
        },
        "Xi0": {
            "pdg2024_our_fit": {"value": fit_val, "sigma": fit_err,
                                "source": "PDG 2024 mass_width_2024.txt (MC 3322) OUR FIT"},
            "na48_fanti00": {
                "value": 1314.82, "stat": 0.06, "syst": 0.20,
                "events": 3120, "beam": "p Be 450 GeV",
                "source": "NA48 FANTI 00（PDG 2024 之唯一輸入）；docs/08 §七",
            },
            "note": "PDG OUR FIT 之 σ 即該單一實驗之系統誤差 ⟹ 精度瓶頸屬 26 年未更新",
        },
        "besiii_context": {
            "dataset": "1e10 J/psi（全集）",
            "sigma_stat_mev": 0.0015, "sigma_syst_mev": 0.013,
            "source": "docs/08 §七（BESIII 粲／超子重建能力，非 Ξ⁰ 質量論文）",
        },
    }
    OUT.write_text(json.dumps(reg, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"PDG OUR FIT Ξ⁰ = {fit_val} ± {fit_err}")
    print(f"literature registry → {OUT.name}")
    return 0


if __name__ == "__main__":
    sys.exit(main())