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
    "N": {"scan": "not-scanable", "canon": "88", "role": "鏈長（88 站環鏈）",
          "alternates": [{"value": "176", "condition": "全譜和 Σ_{0..87} 4sin²(πn/88) = 2N",
                          "evidence": "代數恆等"}],
          "forbidden": [{"value": "44", "why": "44 = N_d（半維度），非鏈長"}]},
    "N_d": {"scan": "strict", "canon": "44", "role": "半維度（= N/2；γ_n + γ_{44−n} = 4 之對稱軸）",
            "alternates": [{"value": "45", "condition": "分母 61 之替代理論（已否證 8/8 整數身份）",
                            "evidence": "m3 docs/10_round10_omega_b_fork.md"},
                           {"value": "60", "condition": "鏈長敏感度測試 N = 120 ⟹ N_d = N/2 = 60（非正典鏈）",
                            "evidence": "m15 scripts/19:55"},
                           {"value": "2", "condition": "族參數義（N_d = 60 − s，inline 定義；建議改名 N_res）",
                            "evidence": "m21 final_result:303；m24 docs/30:4"}],
            "forbidden": [{"value": "88", "why": "鏈長係 N；此誤用見 M31 S15／S16（17 次／7 記錄）"}],
            "collision": "★ m21／m24 之族參數 `N_d = 60 − s`（inline 定義）係另一物件 ⟹ 建議改名 N_res"},
    "Sigma_gamma": {"scan": "strict", "canon": "90", "role": "環鏈（除數 88）",
                    "alternates": [{"value": "88", "condition": "Dirichlet ℓ²(Z₉₀)（除數 90）",
                                    "evidence": "M31 D8 §51.2；M26 docs/02 §三"},
                                   {"value": "55", "condition": "O5 之 9 模式受保護集 P={1,2,3,4,5,7,9,11,13}（Σγ = 55 = F₁₀）",
                                    "evidence": "m36 docs/01:24（引 v10 O137 §五）"},
                                   {"value": "8", "condition": "子集恆等 Σγ = 2γ_max = 8（同一子扇區內）",
                                    "evidence": "m15 docs/19:74"},
                                   {"value": "178", "condition": "全環分區和 = Σγ_odd(88) + Σγ_even(90)",
                                    "evidence": "m3 docs/01:18"},
                                   {"value": "28", "condition": "/30 Dirichlet 之完整半譜（M = 30，Σγ = (2M−4)/2 = 28，非截斷）",
                                    "evidence": "m14 01:116／scripts/28_sublattice_divisibility.py:106",
                                    "requires_cue": "／30|/30"},
                                   {"value": "10.0", "condition": "五元子集之部分和（非全鏈；該行同時輸出 Σcos）",
                                    "evidence": "m14 docs/49_final_push.md:989–991",
                                    "requires_cue": "Σcos"},
                                   {"value": "176", "condition": "全集 88 站之第一階矩 Σ_{n=1..88} γ_n = 2·90 − γ_44 = 176（γ_44 = 4）",
                                    "evidence": "M31 機核 2026-12-20（dps 40 精確整數）：88 站 176／528／1760；半鏈 1..44 為 90／272／912",
                                    "requires_cue": "全集|全 88 站|全環|並集|R8|奇扇區|r7|R7|88-site|88 站|k=1..88|n=1..88"},
                                   {"value": "528", "condition": "全集 88 站之第二階矩 Σγ² = 528（⟨γ²⟩ = C(4,2) = 6）",
                                    "evidence": "同上機核（M6／M40 R8 並集會計）",
                                    "requires_cue": "全集|全 88 站|全環|並集|R8|Σγ²"},
                                   {"value": "1760", "condition": "全集 88 站之第三階矩 Σγ³ = 1760（⟨γ³⟩ = C(6,3) = 20）",
                                    "evidence": "同上機核（M6／M40 R8 並集會計）",
                                    "requires_cue": "全集|全 88 站|全環|並集|R8|Σγ³"},
                                   {"value": "352", "condition": "並集（兩支求和）之 Σγ = B·N_sites（每站均值 4）—— 上游陳述，本 M 未機核",
                                    "evidence": "m6 docs/35_m40_union_accounting.md:11、scripts/35_m40_union_accounting.py:6",
                                    "requires_cue": "並集|兩支|N_sites"}],
                    "forbidden": []},
    "Sigma_gamma_odd": {"scan": "strict", "canon": "44", "role": "奇 n 對 × 4（s₂ 扇區）",
                        "alternates": [{"value": "46", "condition": "s₀ 扇區（ℤ₄ 橋：Σγ^(c) = N_d + (μ², −sec88, 0, +sec88)）",
                                        "evidence": "M31 記錄 §ℤ₄ 橋；m28／m3"},
                                       {"value": "88", "condition": "88-mode 分區（O163 寫法；44-mode 時為 44 —— 兩者皆對）",
                                        "evidence": "m3 docs/01_round1_partition_null.md:22"}],
                        "forbidden": []},
    "gamma_max": {"scan": "strict", "canon": "4", "role": "環鏈 γ₄₄ = 4（最大本徵值）",
                  "alternates": [{"value": "3.99512810052", "condition": "Dirichlet γ₄₄（除數 90）",
                                  "evidence": "m20 scripts/00_reproduction_gate.py"}],
                  "forbidden": []},
    "h11": {"scan": "strict", "canon": "36", "role": "CY₃ Hodge 數（鏈側推導）",
            "alternates": [], "forbidden": [{"value": "134", "why": "134 = h11 + h21；係除數誤配（regex 假陽性）"},
                                            {"value": "59", "why": "F2 失敗路線之輸出（除子數 Σ = |G|−1 = 59 ≠ 36）"}]},
    "h21": {"scan": "strict", "canon": "98", "role": "CY₃ Hodge 數",
            "alternates": [], "forbidden": [{"value": "134", "why": "134 = h11 + h21"}]},
    "N_gen": {"scan": "strict", "canon": "3", "role": "世代數 = B − 1 = γ_max − 1",
              "alternates": [{"value": "2", "condition": "判別力反事實（+40.8σ）"},
                             {"value": "4", "condition": "判別力反事實（−21.1σ）"}],
              "forbidden": []},
    "N_q": {"scan": "strict", "canon": "3", "role": "夸克數",
            "alternates": [{"value": "2", "condition": "MD1 定理條件（N_q = 2 時 χ = 0 ⟺ 譜在殼）",
                            "evidence": "m18 SESSION_START:125"}],
            "forbidden": []},
    "L9": {"scan": "strict", "canon": "76", "role": "Lucas 數 L₉", "alternates": [], "forbidden": []},
    "L7": {"scan": "strict", "canon": "29", "role": "Lucas 數 L₇", "alternates": [], "forbidden": []},
    "E_6": {"scan": "strict", "canon": "-631.576826694853", "role": "6 階鏈能和（7 模非 9 模）",
            "alternates": [], "forbidden": [{"value": "-546.319250994", "why": "舊 GPU V^{7→5} 值，已作廢（m14 docs/51）"}]},
    "E_7": {"scan": "strict", "canon": "+10325.58894", "role": "7 階鏈能和",
            "alternates": [], "forbidden": [{"value": "-199887.348002301500", "why": "E_8 舊值，非 E_7"}]},
    "m_h": {"scan": "strict", "canon": "78.9157048", "role": "希格斯質量（Layer D，= √8M₀）",
            "alternates": [], "forbidden": [{"value": "10.0629631", "why": "層 C 舊值（4M₀/√123），已作廢"},
                                            {"value": "13.9505", "why": "層 C／O37 歷史公約（v = √123/4 M₀），已標歷史"},
                                            {"value": "20.1259", "why": "層 C／O37 歷史公約，已標歷史"}],
            "collision": "★ m5／m11 之 `m_h` 指【強子質量】（表列 1.27、0.495、4.18 MeV 等），與希格斯 m_h 同符號不同義 ⟹ 掃描時須排除「強子／介子／表列」語境"},
    # ---- S31／S32：λ 三層 ／ Ω 三份額（由 scripts/33 同步寫入；此處為單一來源）----
    "λ_C": {"scan": "strict", "canon": "2/123", "role": "層 C 自耦合（O39／O201）",
            "alternates": [], "forbidden": [], "collision": "無（λ_C 專指層 C）"},
    "λ_B": {"scan": "strict", "canon": "1.4635254915624211362",
            "role": "層 B 場值層；精確式 (φ⁴−1)/4 = (5+3√5)/8（ℚ(√5)）",
            "alternates": [],
            "forbidden": [{"value": "0.03125", "why": "此為 λ_P（層 P）；λ_B 配之即三層互換"},
                          {"value": "2/123", "why": "此為 λ_C（層 C）；λ_B 配之即三層互換"}],
            "collision_values": ["1/512"],
            "collision": "★ m28 docs/11:30 之 λ_B = 1/512 係其【候選層 B】之 λ（同句自標「≠ 已註冊」）⟹ 符號碰撞，非倒置"},
    "λ_P": {"scan": "strict", "canon": "0.03125", "role": "層 P（= 1/32 = κ/2）",
            "alternates": [{"value": "1/32", "condition": "同一值之分數寫法", "evidence": "1/32 = 0.03125"}],
            "forbidden": [{"value": "2/123", "why": "此為 λ_C"},
                          {"value": "1.4635255", "why": "此為 λ_B"}], "collision": "無"},
    "Ω_b": {"scan": "strict", "canon": "3/60", "role": "重子份額（= 1/20）",
            "alternates": [{"value": "1/20", "condition": "約分寫法", "evidence": "3/60 = 1/20"},
                           {"value": "3", "condition": "以 /60 為單位之【分子】寫法", "evidence": "m22 docs/05:42",
                            "requires_cue": "/60|:.*Ω"},
                           {"value": "0.049302", "condition": "Planck 2018 觀測值（外部對照）", "evidence": "m16 final_result:34"},
                           {"value": "0.0493", "condition": "Planck 2018 觀測值（另一寫法）", "evidence": "m3 docs/14:5"},
                           {"value": "4/60", "condition": "反常規分支「若不減一」（已否證 z = +20.27σ）", "evidence": "m15 docs/17:62"},
                           {"value": "3/61", "condition": "N_d = 45／分母 61 分支（已判死）", "evidence": "m3 docs/10:14"},
                           {"value": "0.04918", "condition": "同上 3/61 分支之小數值", "evidence": "m3 scripts/10:7"}],
            "forbidden": [{"value": "16/60", "why": "此為 Ω_DM"}, {"value": "41/60", "why": "此為 Ω_Λ"}],
            "collision": "Ω_bh²（= 0.0227186）為另一量，勿混"},
    "Ω_DM": {"scan": "strict", "canon": "16/60", "role": "暗物質份額（= 4/15）",
             "alternates": [{"value": "4/15", "condition": "約分寫法", "evidence": "16/60 = 4/15"},
                            {"value": "16", "condition": "以 /60 為單位之【分子】寫法", "evidence": "m22 docs/05:44",
                             "requires_cue": "/60|:.*Ω|可達|1\\s*\\+\\s*15"}],
             "forbidden": [{"value": "3/60", "why": "此為 Ω_b"}, {"value": "41/60", "why": "此為 Ω_Λ"}],
             "collision": "無"},
    "Ω_Λ": {"scan": "strict", "canon": "41/60", "role": "暗能量份額",
            "alternates": [{"value": "41", "condition": "以 /60 為單位之【分子】寫法", "evidence": "m22 docs/05:43",
                            "requires_cue": "/60|:.*Ω"},
                           {"value": "0.6847", "condition": "Planck 2018 觀測值（外部對照）", "evidence": "m2 docs/01:103"}],
            "forbidden": [{"value": "3/60", "why": "此為 Ω_b"}, {"value": "16/60", "why": "此為 Ω_DM"}],
            "collision": "代數值 4/(φ⁴−1) 屬動力學角色（≠ 41/60，見 M14 docs/49）"},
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
        a5 = e.get("scan") in ("strict", "role-scoped", "not-scanable")
        a6 = all(("requires_cue" not in x) or bool(x.get("requires_cue")) for x in e["alternates"])
        st = all([a1, a2, a3, a4, a5, a6])
        ok &= st
        print(f"  [{'PASS' if st else 'FAIL'}] {sym:16s} [{e.get('scan','?'):12s}] canon {c:20s} alt {len(e['alternates'])}｜禁 {len(e['forbidden'])}｜{e['role']}")
        if not st:
            print(f"        A1={a1} A2={a2} A3={a3} A4={a4} A5={a5}")
    json.dump({"symbols": REG, "n": len(REG), "selfcheck_pass": ok},
              open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"\n{'PASS' if ok else 'FAIL'}｜符號 {len(REG)}｜written {OUT}")


if __name__ == "__main__":
    main()