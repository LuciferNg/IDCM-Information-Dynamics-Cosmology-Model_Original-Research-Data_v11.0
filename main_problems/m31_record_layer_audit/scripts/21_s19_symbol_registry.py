#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M31 scripts/21 — S19：符號值域註冊表（Symbol Domain Registry）

背景（S18 之結論）：符號多義普查【不能】直接當缺陷偵測器 —— 實測 FP 主因三類：
  ① 條件式定理（m18「N_q=2 時 χ=0 ⟺ 譜在殼」）
  ② 已判死之替代分支（m3「N_d=45 失敗 8/8」）
  ③ regex 誤配除數（m13「(h11+h21)/h11 = 134/36」被判 h11=134）
⟹ 改為建立【值域註冊】：每個符號列 canon ＋ 合法替代（附條件）＋ 禁用值（附理由），
   日後任何掃描器判「此賦值是否合法」時皆以此表為唯一依據（single source of truth）。

本腳本把該表落成機讀 json，並自檢：
  A1 每個符號必有 canon
  A2 每個 alternates 必有 condition（不得有空條件 —— 空條件即未證明之並存）
  A3 每個 forbidden 必有 why
  A4 canon 之值不得同時出現在 forbidden
輸出：data/21_symbol_domain.json
"""
import json
import os

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(HERE, "data", "21_symbol_domain.json")

REG = {
    "N": {"canon": "88", "role": "鏈長（88 站環鏈）",
          "alternates": [{"value": "176", "condition": "全譜和 Σ_{0..87} 4sin²(πn/88) = 2N",
                          "evidence": "代數恆等"}],
          "forbidden": [{"value": "44", "why": "44 = N_d（半維度），非鏈長"}]},
    "N_d": {"canon": "44", "role": "半維度（= N/2；γ_n + γ_{44−n} = 4 之對稱軸）",
            "alternates": [{"value": "45", "condition": "分母 61 之替代理論（已否證 8/8 整數身份）",
                            "evidence": "m3 docs/10_round10_omega_b_fork.md"}],
            "forbidden": [{"value": "88", "why": "鏈長係 N；此誤用見 M31 S15／S16（17 次／7 記錄）"}]},
    "Sigma_gamma": {"canon": "90", "role": "環鏈（除數 88）",
                    "alternates": [{"value": "88", "condition": "Dirichlet ℓ²(Z₉₀)（除數 90）",
                                    "evidence": "M31 D8 §51.2；M26 docs/02 §三"}],
                    "forbidden": []},
    "Sigma_gamma_odd": {"canon": "44", "role": "奇 n 對 × 4（s₂ 扇區）",
                        "alternates": [{"value": "46", "condition": "s₀ 扇區（ℤ₄ 橋：Σγ^(c) = N_d + (μ², −sec88, 0, +sec88)）",
                                        "evidence": "M31 記錄 §ℤ₄ 橋；m28／m3"}],
                        "forbidden": []},
    "gamma_max": {"canon": "4", "role": "環鏈 γ₄₄ = 4（最大本徵值）",
                  "alternates": [{"value": "3.99512810052", "condition": "Dirichlet γ₄₄（除數 90）",
                                  "evidence": "m20 scripts/00_reproduction_gate.py"}],
                  "forbidden": []},
    "h11": {"canon": "36", "role": "CY₃ Hodge 數（鏈側推導）",
            "alternates": [], "forbidden": [{"value": "134", "why": "134 = h11 + h21；係除數誤配（regex 假陽性）"}]},
    "h21": {"canon": "98", "role": "CY₃ Hodge 數",
            "alternates": [], "forbidden": [{"value": "134", "why": "134 = h11 + h21"}]},
    "N_gen": {"canon": "3", "role": "世代數 = B − 1 = γ_max − 1",
              "alternates": [{"value": "2", "condition": "判別力反事實（+40.8σ）"},
                             {"value": "4", "condition": "判別力反事實（−21.1σ）"}],
              "forbidden": []},
    "N_q": {"canon": "3", "role": "夸克數",
            "alternates": [{"value": "2", "condition": "MD1 定理條件（N_q = 2 時 χ = 0 ⟺ 譜在殼）",
                            "evidence": "m18 SESSION_START:125"}],
            "forbidden": []},
    "L9": {"canon": "76", "role": "Lucas 數 L₉", "alternates": [], "forbidden": []},
    "L7": {"canon": "29", "role": "Lucas 數 L₇", "alternates": [], "forbidden": []},
    "E_6": {"canon": "-631.576826694853", "role": "6 階鏈能和（7 模非 9 模）",
            "alternates": [], "forbidden": [{"value": "-546.319250994", "why": "舊 GPU V^{7→5} 值，已作廢（m14 docs/51）"}]},
    "E_7": {"canon": "+10325.58894", "role": "7 階鏈能和",
            "alternates": [], "forbidden": [{"value": "-199887.348002301500", "why": "E_8 舊值，非 E_7"}]},
    "m_h": {"canon": "78.9157048", "role": "希格斯質量（Layer D，= √8M₀）",
            "alternates": [], "forbidden": [{"value": "10.0629631", "why": "層 C 舊值（4M₀/√123），已作廢"}]},
}


def main():
    print("=" * 78)
    print("M31 S19 — 符號值域註冊表")
    print("=" * 78)
    ok = True
    for sym, e in REG.items():
        c = e["canon"]
        a1 = bool(c)
        a2 = all(x.get("condition") for x in e["alternates"])
        a3 = all(x.get("why") for x in e["forbidden"])
        a4 = all(x["value"] != c for x in e["forbidden"])
        st = all([a1, a2, a3, a4])
        ok &= st
        print(f"  [{'PASS' if st else 'FAIL'}] {sym:16s} canon {c:20s} alt {len(e['alternates'])}｜禁 {len(e['forbidden'])}｜{e['role']}")
        if not st:
            print(f"        A1={a1} A2={a2} A3={a3} A4={a4}")
    json.dump({"symbols": REG, "n": len(REG), "selfcheck_pass": ok},
              open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"\n{'PASS' if ok else 'FAIL'}｜符號 {len(REG)}｜written {OUT}")


if __name__ == "__main__":
    main()