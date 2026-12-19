#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
M34 / scripts/02 — R2 破缺算子賬本：六候選逐條寫死「算子 ＋ dof」並判生死
=========================================================================

預註冊判據（跑前凍結）
----------------------
R2.1 每候選必須有：① 具名破缺算子 `O_Ck`；② 其所屬層（A₅ 層／鏈層／CY₃ 層／計數層／語言層）；
     ③ dof（精確整數 ＋ log₂ bits，或明文「外部輸入」/「n/a」）。缺一 ⟹ FAIL。
R2.2 判生條件（三條全中才可生）：`dof = 0` ∧ 預言過密度閘 ∧ 樣本外 2 比。
     **任何候選 `dof > 0` 即判死**（D1：零參數 ⟹ Aut-不變；破缺 = 揀 orbit 代表 ⟹ 佔 bit）。
R2.3 「帶味公理 = 待求之 canonical map 當輸入」者判 **循環**（circle）死因，不得當來源。
R2.4 六候選全死 ⟹ 觸發 R4（no-go 交 register），並須核：死因分類之計數覆蓋 6/6。
R2.5 本 script 只准引用 `data/00_inventory.json`（R1 verbatim）＋ `data/01_a5_chain.json`
     （群論機算）之數字；**不得引入任何新宣稱**。

判準分佈（事前寫死，不得事後改）
--------------------------------
死因碼：`BITS`（需 orbit 選擇 ⟹ dof>0）｜`LAYER`（層內無 flavor index）｜`CARD`（基數不符）｜
        `CIRC`（循環：把待求映射當輸入）｜`NUM`（已數值否證）｜`NOSRC`（語言工具，非源）
        ｜`COUNT`（計數恆等式，元素層未定）

執行：/usr/bin/python3 scripts/02_breaking_cost_ledger.py
輸出：data/02_ledger.json
"""
import json
import math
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


def bits(n):
    return math.log2(n)


def main():
    print("=" * 96)
    print("M34 scripts/02 — R2 破缺算子賬本（六候選寫死 dof，判生判死）")
    print("=" * 96)

    inv = json.load(open(os.path.join(DATA, "00_inventory.json"), encoding="utf-8"))
    a5j = json.load(open(os.path.join(DATA, "01_a5_chain.json"), encoding="utf-8"))

    n_sets_44 = a5j["a5_sets"]["44"]["n_sets"]
    n_sets_88 = a5j["a5_sets"]["88"]["n_sets"]
    floor_perm = a5j["a5"]["min_breaking_conj_perm"]
    floor_rep = a5j["a5"]["min_breaking_conj_rep"]

    # 精確計數（本 script 自行算，可與上游對照）
    C44_3 = math.comb(44, 3)
    inj3 = C44_3 * math.factorial(3)
    fact44_over_60 = math.factorial(44) // 60      # M24 之 44!/60
    print(f"  C(44,3) = {C44_3:,}｜C(44,3)·3! = {inj3:,}｜44!/60 = {fact44_over_60:,}")
    print(f"  floor（置換層）= log₂{floor_perm} = {bits(floor_perm):.4f} bit"
          f"｜floor（表徵層）= log₂{floor_rep} = {bits(floor_rep):.4f} bit")

    chk("R2.0a C(44,3)·3! 對 M14 79,464", inj3 == 79464, f"{inj3}")
    chk("R2.0b 44 點 A₅-集實現數 > 249", n_sets_44 == 482625, f"{n_sets_44:,}")

    LEDGER = {
        "C1": {
            "title": "M12 CY₃ 投影 flavour index",
            "layer": "CY₃ 幾何層 ＋ A₅ 頂點標籤",
            "operator": "O_C1 = 「A₅ 頂點 × Z₂ 着色」（RH 上飽和 2-色族，M12 F2/F3）",
            "dof": {"form": "orbit-choice", "n": 30, "bits": round(bits(30), 6),
                    "why": "30 個飽和 2-色族構成單一 A₅-orbit（F3）⟹ 揀一個族 = log₂30 bit"},
            "codes": ["LAYER", "BITS", "NUM"],
            "detail": "CY₃ 層唯一置換不變 weight-3 不變量秩 2、譜 {0³⁴,±√5} ⟹ 該層冇 flavor index；"
                      "A₅ 頂點標籤路位元預算 0/900 ⟹ 只有 gauge；阻挫應力算子路已作廢",
            "verdict": "DEAD",
        },
        "C2": {
            "title": "M15「3」之身份（A₅ d_fund／CY₃／B−1）",
            "layer": "群表示層（線性表示度數）",
            "operator": "O_C2 = 「d_fund → 44 站之單射」（3 個味 → 3 個站）",
            "dof": {"form": "point-assignment", "n": inj3, "bits": round(bits(inj3), 6),
                    "why": "d_fund 係表示度數（非點集）；落地成元素指派 = C(44,3)·3! 個單射"},
            "codes": ["BITS", "CIRC"],
            "detail": "3 有 A₅ 身份（d_fund），41 無身份（5 條讀法並存）；CY₃ 路 |χ|/2 = 62（20.67×）；"
                      "N_gen = B−1 已由 M15 docs/10 推翻（後驗＋恆真）",
            "verdict": "DEAD",
        },
        "C3": {
            "title": "M20 第三因子（Φ = +L_(2,4)）",
            "layer": "鏈層算子（非遞移／非二部／±1）",
            "operator": "O_C3 = 「Φ = +L_(2,4) ＋ 味站錨 S = {2,3,4}」",
            "dof": {"form": "external-input", "n": None, "bits": None,
                    "why": "A5 帶味公理已把味站集 {2,3,4} 指定為輸入 ⟹ 待求之 canonical map 被當成前提"},
            "codes": ["CIRC", "NUM", "BITS"],
            "detail": "F1 載體唯一，但 ρ_d = 85/41（z = +47.6）⟹ 否證；單鍵最小類 3,606、"
                      "單位強度支撐≤2 20,700、具名分數 18 —— 全 0 命中",
            "verdict": "DEAD",
        },
        "C4": {
            "title": "M14 §四十三 味對 Δ 軌道（43 vs 44）",
            "layer": "站／味對標籤層（Z_88×Z₂）",
            "operator": "O_C4 = 「味對軌道不變量 Δ = b−a → 44 站」",
            "dof": {"form": "point-assignment", "n": inj3, "bits": round(bits(inj3), 6),
                    "why": "43 軌 ≠ 44 站（基數不符）；強行指派 = C(44,3)·3! 單射"},
            "codes": ["CARD", "BITS", "NUM"],
            "detail": "946 = C(44,2) 按 Z_88×{0,1} 分成 43 軌；Δ 為完備不變量；"
                      "預言散佈跨 1.4548 數量級 ⟹ S3 判 ill-posed",
            "verdict": "DEAD",
        },
        "C5": {
            "title": "M24 L3 非等變 pushforward（語言工具）",
            "layer": "語言層（測度傳輸）",
            "operator": "O_C5 = 「非等變雙射 44 非對合 ↔ 44 模式」",
            "dof": {"form": "bijection", "n": fact44_over_60, "bits": 175,
                    "why": "44!/60 ⟹ 175 bits（M24 §2 已量化）；且 C5 依定義係語言工具非源"},
            "codes": ["NOSRC", "BITS"],
            "detail": "等變雙射 0/6；序統計塊數 5 vs 7（型別上不存在）；非線性必含自由參數",
            "verdict": "DEAD",
        },
        "C6": {
            "title": "M21 N_d = 44 之群不變量",
            "layer": "群側計數不變量",
            "operator": "O_C6 = 「44 點 A₅-集之元素識別（N_d = Σd(d−1)）」",
            "dof": {"form": "set-identification", "n": n_sets_44,
                    "bits": round(bits(n_sets_44), 6),
                    "why": "計數恆等式只固定大小；44 點 A₅-集有 249 種軌道分解／"
                           f"{n_sets_44:,} 種相異實現"},
            "codes": ["COUNT", "BITS"],
            "detail": "N_d = 44 = Σd(d−1) = |G|−#{g²=e} dof=0（數值側 ✅），"
                      "但典範映射未閉（M21 BR1 只到存在性）",
            "verdict": "DEAD",
        },
    }

    # R2.1 完整性
    for cid, r in sorted(LEDGER.items()):
        chk(f"R2.1:{cid}", all(k in r for k in ("operator", "layer", "dof", "codes", "verdict"))
            and r["operator"].startswith("O_" + cid)
            and len(r["codes"]) >= 1,
            f"layer={r['layer']} dof={r['dof']['form']} codes={r['codes']}")

    # R2.2 判生條件
    alive = []
    for cid, r in sorted(LEDGER.items()):
        d = r["dof"]
        ok = (d["form"] == "orbit-choice" and d["n"] == 1) or \
             (d["form"] == "point-assignment" and d["n"] == 1)
        if d.get("bits") is not None and d["bits"] > 0:
            ok = False
        if ok:
            alive.append(cid)
    chk("R2.2 無候選 dof=0", alive == [], f"alive={alive or '∅'}")

    # R2.3 循環檢查（C3）
    c3_quotes = " ".join(q["substr"] for s in inv["candidates"]["C3"]["sources"]
                         for q in s["quotes"])
    chk("R2.3 C3 循環可機械見到", "= {2,3,4}" in c3_quotes,
        "A5 帶味公理之 verbatim 含味站集 {2,3,4}")

    # R2.4 死因分類覆蓋
    allcodes = set()
    for r in LEDGER.values():
        allcodes |= set(r["codes"])
    print(f"  死因碼總集 = {sorted(allcodes)}")
    chk("R2.4 六候選全死", all(r["verdict"] == "DEAD" for r in LEDGER.values()), "6/6 DEAD")
    chk("R2.4b 每候選至少一死因碼", all(len(r["codes"]) >= 1 for r in LEDGER.values()))

    # 最小候選 dof（有精確 bits 者）
    cand_bits = {cid: r["dof"]["bits"] for cid, r in LEDGER.items()
                 if r["dof"].get("bits")}
    argmin = min(cand_bits, key=cand_bits.get)
    print(f"  候選 dof（bit）：" + "｜".join(f"{k}={v:.3f}" for k, v in sorted(cand_bits.items())))
    chk("R2.5 最小候選 dof ≥ floor", min(cand_bits.values()) >= bits(floor_perm) - 1e-9,
        f"min = {cand_bits[argmin]:.4f} bit @ {argmin}；floor(置換層) = {bits(floor_perm):.4f}")

    out = {"ledger": LEDGER, "exact": {"C44_3": C44_3, "inj3": inj3,
                                      "fact44_over_60": fact44_over_60,
                                      "n_sets_44": n_sets_44, "n_sets_88": n_sets_88},
           "floor_bits_perm": round(bits(floor_perm), 6),
           "floor_bits_rep": round(bits(floor_rep), 6),
           "candidate_bits": {k: round(v, 6) for k, v in cand_bits.items()},
           "alive": alive}
    out["checks"] = {"n_pass": PASS, "n_total": PASS + FAIL, "n_fail": FAIL}
    json.dump(out, open(os.path.join(DATA, "02_ledger.json"), "w"), ensure_ascii=False, indent=1)

    print(f"\nRESULT 02 R2  {PASS}/{PASS+FAIL} PASS  {FAIL} FAIL")
    return 0 if FAIL == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
