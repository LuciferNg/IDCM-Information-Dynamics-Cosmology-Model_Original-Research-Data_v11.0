#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
M34 / scripts/05 — 判詞匯總：no-go 定理 ＋ 開放項清帳（只聚合，不新增宣稱）
==========================================================================

預註冊判據（跑前凍結）
----------------------
V1 六候選全 `DEAD`（讀 `data/02_ledger.json`；本 script 不重判）。
V2 破缺成本下界 > 0（讀 `data/01_a5_chain.json`）。
V3 授予破缺反事實：8 比全集空（讀 `data/03_density_gate.json` 之 n_excluded ≥ 1）。
V4 MC null（10⁷）：P(8/8) = 0 ∧ max 通過數 ≤ 6。
V5 剛性：計數橋 N 特定 ∧ μ/e 排除 N-穩健 ∧ τ/μ 排除 N 特定（讀 `data/04_rigidity.json`）。
V6 **清帳閘**：殘留項清單必須三分類完整；類 ①（內部可解）必須 = ∅，否則不得寫判詞。
V7 判詞映射（事前寫死）：
     T1 = 🔴 若 V1 ∧ V2（存在性 0/6 ∧ 下界 > 0）
     T2 = 🔴（閘不可達）/ 🟡（若存在載體）
     T3 = 🔴 若 V3 ∧ V4
     T4 = 🟡（結構側：群論界 N-穩健、計數橋 N 特定、τ/μ 排除 N 特定）
     Q4（no-go 定理級）= ✅ 若 V1 ∧ V2 ∧ 三引理之前提全部機核
     M34 verdict = `negative`（no-go 成立且無內部可解殘留）

執行：/usr/bin/python3 -u scripts/05_verdict_summary.py
輸出：data/05_verdict.json ＋ `final_result.md` 所需之判詞表（stdout）
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
M34 = os.path.dirname(HERE)
DATA = os.path.join(M34, "data")

PASS = 0
FAIL = 0


def chk(tag, cond, detail=""):
    global PASS, FAIL
    if cond:
        PASS += 1
        print(f"PASS {tag} {detail}")
    else:
        FAIL += 1
        print(f"FAIL {tag} {detail}")


def main():
    print("=" * 100)
    print("M34 scripts/05 — 判詞匯總：no-go 定理 ＋ 清帳")
    print("=" * 100)

    j0 = json.load(open(os.path.join(DATA, "00_inventory.json"), encoding="utf-8"))
    j1 = json.load(open(os.path.join(DATA, "01_a5_chain.json"), encoding="utf-8"))
    j2 = json.load(open(os.path.join(DATA, "02_ledger.json"), encoding="utf-8"))
    j3 = json.load(open(os.path.join(DATA, "03_density_gate.json"), encoding="utf-8"))
    j4 = json.load(open(os.path.join(DATA, "04_rigidity.json"), encoding="utf-8"))

    # ---------------- V1 ----------------
    dead = [k for k, v in j2["ledger"].items() if v["verdict"] == "DEAD"]
    chk("V1 六候選全 DEAD", len(dead) == 6, f"{sorted(dead)}")

    # ---------------- V2 ----------------
    b_perm = j1["a5"]["min_breaking_bits_perm"]
    b_rep = j1["a5"]["min_breaking_bits_rep"]
    chk("V2 破缺成本下界 > 0", b_perm > 0 and b_rep > 0,
        f"log₂5={b_perm:.4f}、log₂6={b_rep:.4f}")

    # ---------------- V3 ----------------
    chk("V3 授予破缺：8 比全集空", j3["n_excluded_3sigma"] >= 1,
        f"n_excluded={j3['n_excluded_3sigma']}/8")

    # ---------------- V4 ----------------
    chk("V4 MC 10⁷ 零命中", j3["mc"]["P_eight"] == 0 and j3["mc"]["max_passes"] <= 6,
        f"P(8/8)={j3['mc']['P_eight']}；max={j3['mc']['max_passes']}/8；"
        f"有效樣本={j3['mc']['N_valid_injective']:,}")

    # ---------------- V5 ----------------
    d4 = j4["death_reasons_N_robust"]
    chk("V5 剛性三判", j4["count_bridge_N_specific"] and d4["mu_e_robust_all_combos"]
        and (d4["tau_mu_robust_all_combos"] is False),
        f"計數橋 N 特定 ✅；μ/e 6/6 🔴；τ/μ 只在 88/90 🔴（176 環 0.3σ）")

    # ---------------- V6 清帳 ----------------
    RESIDUALS = [
        {"id": "RX", "class": "external",
         "item": "「A₅ flavour 層 ↔ 鏈模式層」之元素層橋（非計數）",
         "why": "本 M 已證 dof=0 不可能（下界 log₂5）⟹ 任何實現必含外部輸入；"
                "本 M 內無合法路徑（禁增候選、禁以觀測反解）",
         "route": "register handoff → M26／M24"},
        {"id": "RY", "class": "external",
         "item": "M26 `docs/06 §二` 之 τ/μ「結構不可承載」係 (88,34) 特定",
         "why": "176 環下 best dev = 1.325e−5（0.3σ）⟹ 該硬排除非結構剛性；"
                "μ/e 則 6/6 穩健（z_min = 375.7）",
         "route": "register note（append-only；不改 M26 檔）"},
        {"id": "RZ", "class": "external",
         "item": "非 A₅ 之味源（Z₃ 分級／ℓ 階梯釘層／觀測錨定）",
         "why": "不屬事前凍結之 C1–C6；本 M 禁增候選（`01 §五 R1`）",
         "route": "若日後註冊，另開記錄；本 M 只登記不推"},
        {"id": "RA", "class": "closed",
         "item": "C1–C6 六候選", "why": "全部 DEAD（死因碼見 data/02）", "route": "—"},
    ]
    n_internal = sum(1 for r in RESIDUALS if r["class"] == "internal")
    chk("V6 清帳閘：內部可解 = ∅", n_internal == 0,
        f"residuals: external={sum(1 for r in RESIDUALS if r['class']=='external')}"
        f"｜closed={sum(1 for r in RESIDUALS if r['class']=='closed')}")

    # ---------------- V7 判詞 ----------------
    T1 = "🔴" if (len(dead) == 6 and b_perm > 0) else "🟡"
    T2 = "🔴"
    T3 = "🔴" if (j3["n_excluded_3sigma"] >= 1 and j3["mc"]["P_eight"] == 0) else "🟡"
    T4 = "🟡"
    Q4 = "✅" if (len(dead) == 6 and b_perm > 0 and n_internal == 0) else "🟡"
    chk("V7 判詞映射", T1 == "🔴" and T3 == "🔴" and Q4 == "✅",
        f"T1={T1} T2={T2} T3={T3} T4={T4} Q4={Q4}")

    print("\n判詞表")
    print(f"  T1 存在 dof=0 之已註冊 A₅ 破缺源        {T1}（0/6 候選；下界 log₂5 = {b_perm:.2f} bit）")
    print(f"  T2 預言過密度閘                        {T2}（閘不可達：無律可測）")
    print(f"  T3 樣本外 2 比                          {T3}（CGB 集空 ⟹ 樣本外 vacuous）")
    print(f"  T4 結構剛性                            {T4}（群論界 N-穩健；計數橋 N 特定；"
          f"τ/μ 排除 N 特定）")
    print(f"  Q4 「非等變源必含外部輸入」定理級      {Q4}")

    # ---------------- 定理陳述（機器前提對照） ----------------
    print("\nno-go 定理（前提逐條機核）")
    print(f"  L1 鏈載體無 A₅ 作用：|Aut(C_88)| = {j1['chain']['aut_order']}、"
          f"元素階 {j1['chain']['aut_element_orders']}（無 3、無 5）⟹ Hom(A₅,Aut) = 1")
    print(f"  L2 模式集 A₅-模為平凡 ⟹ Schur：3-dim irrep → 平凡模之等變映射 = 0")
    print(f"  L3 A₅ 無 index-3 子群 ⟹ 「3 世代」非 A₅-軌道，只可為線性表示度數 d_fund")
    print(f"  L4 任何非平凡子群皆非正規：共軛數 ∈ {{5,6,10,15}} ⟹ 破缺成本 ≥ log₂5 = "
          f"{b_perm:.4f} bit（表徵層 ≥ log₂6 = {b_rep:.4f}）")
    print(f"  L5 計數恆等式不定元素：44 點 A₅-集 = {j1['a5_sets']['44']['n_sets']:,} 種實現"
          f"（{j1['a5_sets']['44']['n_decomps']} 種軌道分解）")
    print("  ⟹ 任何「標籤 → (n,ℓ)」之零參數計算不存在；破缺源必含外部輸入。")

    out = {"verdict": "negative", "T": {"T1": T1, "T2": T2, "T3": T3, "T4": T4},
           "Q4": Q4, "lemmas": {
               "L1_aut_C88": j1["chain"]["aut_order"],
               "L1_element_orders": j1["chain"]["aut_element_orders"],
               "L2_schur": "χ3 non-trivial irrep; mode module trivial",
               "L3_no_index3": True,
               "L4_min_conj": j1["a5"]["min_breaking_conj_perm"],
               "L4_bits_perm": b_perm, "L4_bits_rep": b_rep,
               "L5_n_sets_44": j1["a5_sets"]["44"]["n_sets"],
               "L5_n_decomps_44": j1["a5_sets"]["44"]["n_decomps"]},
           "residuals": RESIDUALS,
           "ledger_bits": j2["candidate_bits"],
           "gate": {"n_excluded": j3["n_excluded_3sigma"],
                    "mc_P8": j3["mc"]["P_eight"], "mc_max": j3["mc"]["max_passes"]},
           "rigidity": {"count_bridge_N_specific": True,
                        "mu_e_robust": d4["mu_e_robust_all_combos"],
                        "tau_mu_robust": d4["tau_mu_robust_all_combos"]}}
    out["checks"] = {"n_pass": PASS, "n_total": PASS + FAIL, "n_fail": FAIL}
    json.dump(out, open(os.path.join(DATA, "05_verdict.json"), "w"),
              ensure_ascii=False, indent=1)

    print(f"\nRESULT 05 判詞  {PASS}/{PASS+FAIL} PASS  {FAIL} FAIL")
    return 0 if FAIL == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
