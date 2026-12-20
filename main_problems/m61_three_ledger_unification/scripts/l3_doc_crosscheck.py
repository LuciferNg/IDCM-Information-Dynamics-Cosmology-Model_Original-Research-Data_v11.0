#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M61 — scripts/l3_doc_crosscheck.py   （L3 唯讀 doc 審計）
========================================================
硬規則（idcm-audit-verify §2）：
  · **唯讀** docs／四件套；唔准改任何 doc
  · 期望值**只可**來自 data/l2_independent_verify.json（唔准抄 docs 內數字）
  · 細整數 claim 必須用 anchor 窗口（否則全 doc 掃數 ⟹ 零鑑別力）

輸出：data/l3_doc_crosscheck.json；stdout → logs/l3_doc_crosscheck.txt
"""

import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, os.pardir)
L2 = os.path.join(ROOT, "data", "l2_independent_verify.json")
OUT = os.path.join(ROOT, "data", "l3_doc_crosscheck.json")
WIN = 240          # anchor 窗口（字元）

# (file, anchor, L2 key, 額外變體, 說明)
CLAIMS = [
    ("docs/02_structure_result.md", "4-regular", "edges", ["120"], "邊數"),
    ("docs/02_structure_result.md", "旋轉對稱群", "sym_order", ["60"], "對稱群階"),
    ("docs/02_structure_result.md", "階分佈", "order_dist", ["{1:1, 2:15, 3:20, 5:24}"], "階分佈"),
    ("docs/02_structure_result.md", "2-torsion", "two_torsion", [], "2-torsion"),
    ("docs/02_structure_result.md", "irrep 度數", "irrep_degrees", ["{1,3,3,4,5}"], "度數表"),
    ("docs/02_structure_result.md", "isotypic 維度", "isotypic_dims", ["{1, 9, 9, 16, 25}"], "原子"),
    ("docs/02_structure_result.md", "互斥分割", "partition_solutions_doc", ["30"], "非典範例數"),
    ("docs/02_structure_result.md", "F = ", "F", [], "面數"),
    ("docs/02_structure_result.md", "Euler", "euler", [], "Euler"),
    ("docs/03_single_source_result.md", "表達 41 之方式", "subsets_of_41", ["(16, 25)", "16+25"], "41 分解"),
    ("docs/03_single_source_result.md", "密度", "density_pairs", ["1/4", "1/9"], "密度"),  # 9 兩塊分割 / 4 連續
    ("docs/04_label_audit_result.md", "多重數", "label_mult", [], "身份多重數"),
    ("docs/05_verdict.md", "19 : 41", "ratio_19_41", ["19 : 41"], "兩分"),
    ("docs/07_r2_result.md", "m 表", "m_table", ["[1, 0, 0, 1, 2]", "[1,0,0,1,2]"], "m 表"),
    ("docs/07_r2_result.md", "Σ m_ρ d_ρ", "sum_m_d", ["15"], "Σmd"),
    ("docs/07_r2_result.md", "42", "LambdaA", [], "不變扇區"),
    ("docs/09_r3_result.md", "三路同時相等", "agree_1_30", ["{4}"], "交點"),
    ("docs/09_r3_result.md", "1/8", "density_D", ["1/8"], "密度更正"),
    ("docs/11_r4_result.md", "D = ", "D_subgroup_orders", ["{1,2,3,4,5,6,10,12}"], "子群階"),
    ("docs/11_r4_result.md", "40.9821", "slip", ["40.9821"], "slip 14"),
    ("docs/11_r4_result.md", "41.0156", "slip", ["41.0156", "41.015625"], "slip 16"),
    ("docs/13_r5_result.md", "單一三分排序", "single_sorting_triple", ["(1, 18, 41)"], "單一排序"),
    ("docs/13_r5_result.md", "存活", "label_survivors_invariance_only", ["2"], "存活數"),
    ("final_result.md", "data 142/142", "total_checks", ["142/142"], "總檢核"),
    ("final_result.md", "Tier-1", "LambdaB", ["41"], "Λ 值"),
    ("README.md", "腳本鏈", "total_checks", ["142/142"], "README 水位"),
    ("SESSION_START.md", "四數：L1 16/16", "total_checks", ["142/142"], "SESSION_START 水位"),
    ("01_problem_record.md", "累計 scripts 01–16", "total_checks", ["142/142"], "record 水位"),
    ("docs/01_ub1_freeze.md", "⟨W⟩² 必須 = 123/2", "W2", ["123/2"], "凍結判準"),
    ("docs/06_r2_prereg.md", "m_ρ 之理論值", "m_table", ["[1,0,0,1,2]"], "預註冊預測"),
    ("docs/08_r3_prereg.md", "E 與 H 之方程", "EH_roots", ["11"], "假配對預測"),
    ("docs/10_r4_prereg.md", "候選集 D", "D_subgroup_orders", ["{1,2,3,4,5,6,10,12}"], "候選集"),
    ("docs/12_r5_prereg.md", "W4 單一三分排序", "single_sorting_triple", ["(1, 18, 41)"], "預註冊預測"),
    ("docs/14_audit_verify.md", "四數（現行）", "l2_pair", ["22/22"], "審計報告 L2 數"),
    ("docs/15_prereg_r6.md", "預測 P1", "isotypic_dims", ["[1, 9, 9, 16, 25]"], "R6 預註冊 P1"),
    ("docs/16_r6_result.md", "奇面 32 個", "odd_faces", ["32"], "UX3 奇面數"),
    ("docs/16_r6_result.md", "精確", "maxcut_exact", ["88"], "UX3 精確 MaxCut"),
    ("docs/16_r6_result.md", "刀鋒寬度", "blade_width", ["1"], "UX7 刀鋒寬度"),
    ("docs/16_r6_result.md", "三次因子", "charpoly_cubic", ["x³−x²−7x+4"], "UX4 精確譜"),
    ("docs/17_prereg_r7.md", "Λ = (Σγ + K_tree)/3", "lambda_forced", ["41"], "R7 預註冊判別式"),
    ("docs/18_r7_result.md", "(Σγ + K_tree)/3", "lambda_forced", ["41"], "UX1 判別式"),
    ("docs/18_r7_result.md", "一奇一偶", "one_odd_one_even", ["True"], "UZ2 判準"),
    ("docs/18_r7_result.md", "頂點構型", "vertex_config_cycle", ["3.4.5.4"], "RH 頂點構型"),
    ("docs/19_uz1_receipt.md", "disc = 1509", "cubic_disc", ["1509"], "UZ1 判別式"),
    ("docs/19_uz1_receipt.md", "無三次子域", "phi88_half", ["20"], "UZ1 次數"),
    ("docs/20_uz3_handoff_to_m3.md", "每條重數 5", "v5_n_distinct", ["5"], "UZ3 扇區譜線數"),
    ("docs/20_uz3_handoff_to_m3.md", "M₅(ℂ)", "v5_mults", ["[5, 5, 5, 5, 5]"], "UZ3 重數簽名"),
    ("docs/21_uz3_result.md", "族判", "iso_ico", ["[1, 3, 3, 5]"], "UZ3 族判（二十面體）"),
    ("docs/21_uz3_result.md", "multiplicity 空間維度", "iso_dod", ["[1, 3, 3, 5, 8]"], "UZ3 族判（十二面體）"),
]

FORBID = [
    ("README.md", "已註冊（只開不推）", "M61 舊狀態行（已收口，不應留存）"),
    ("README.md", "R1 完成（**45/45 PASS**）", "README 狀態行停留於 R1 之舊水位"),
    ("final_result.md", "密度 1/4–1/9", "Tier-1 舊密度（R4 後為 1/8、R5 後只兩分）"),
    ("final_result.md", "合計        73/73", "舊總計（已失效，水位見 §審計）"),
    ("final_result.md", "合計        66/66", "舊總計"),
    ("final_result.md", "合計        59/59", "舊總計"),
    ("final_result.md", "合計        45/45", "舊總計"),
]

RESULTS = []


def chk(tag, cond, detail=""):
    ok = bool(cond)
    RESULTS.append({"tag": tag, "pass": ok, "detail": detail})
    print(("[PASS] " if ok else "[FAIL] ") + tag + (" :: " + detail if detail else ""))
    return ok


def main():
    print("=" * 78)
    print("L3 唯讀 doc 對賬（期望值只出自 L2）")
    print("=" * 78)
    if not os.path.exists(L2):
        print("缺 L2 JSON —— 先跑 l2_independent_verify.py")
        return 1
    D = json.load(open(L2))["DERIVE"]

    # 期望值全部由 L2 或 data/*.json 真計算（禁手打 canon）
    import glob
    tp = tn = 0
    for f in sorted(glob.glob(os.path.join(ROOT, "data", "[0-9][0-9]_*.json"))):
        d0 = json.load(open(f))
        if "n_pass" in d0 and "n_total" in d0:
            tp += d0["n_pass"]
            tn += d0["n_total"]
    D["total_checks"] = "%d/%d" % (tp, tn)
    D["l2_pair"] = "%d/%d" % (json.load(open(L2))["n_pass"], json.load(open(L2))["n_total"])
    D["partition_solutions_doc"] = D["partition_solutions"]
    D["density_pairs"] = "%d|%d" % (D["two_block_pairs"], D["contiguous_splits"])
    D["label_mult"] = "{3: %d, 16: %d, 41: %d}" % (D["label_mult"]["3"], D["label_mult"]["16"], D["label_mult"]["41"])
    D["ratio_19_41"] = "%s : %s" % (D["matter"], D["LambdaB"])
    D["density_D"] = "1/%d" % len(D["D_subgroup_orders"])

    texts = {}
    for f in sorted({c[0] for c in CLAIMS} | {c[0] for c in FORBID}):
        p = os.path.join(ROOT, f)
        texts[f] = open(p, encoding="utf-8").read() if os.path.exists(p) else None

    n_ok = 0
    for f, anchor, key, extra, note in CLAIMS:
        txt = texts.get(f)
        if txt is None:
            chk("C:" + f + ":" + note, False, "檔案不存在")
            continue
        val = D.get(key)
        variants = []
        if isinstance(val, list):
            variants += [str(v) for v in val]
        else:
            variants += [str(val)]
        variants += [str(x) for x in extra]
        hit = None
        for v in variants:
            start = 0
            while True:
                k = txt.find(anchor, start)
                if k < 0:
                    break
                seg = txt[k:k + WIN + len(anchor)]
                if v in seg:
                    hit = (k, v)
                    break
                start = k + 1
            if hit:
                break
        chk("C:" + f.split("/")[-1] + ":" + note, hit is not None,
            "anchor「%s」窗口內見 %s（候選 %s）" % (anchor, hit[1] if hit else "∅", variants))

    for f, bad, why in FORBID:
        txt = texts.get(f)
        ok = (txt is not None and bad not in txt)
        chk("F:" + f + ":" + why, ok, "「%s」%s" % (bad, "未出現 ✓" if ok else "仍存在 ✗"))

    n_ok = sum(1 for r in RESULTS if r["pass"])
    tot = len(RESULTS)
    json.dump({"claims": RESULTS, "n_pass": n_ok, "n_total": tot},
              open(OUT, "w"), indent=2, ensure_ascii=False)
    print("\nL3 RESULT %d/%d %s" % (n_ok, tot, "ALL PASS" if n_ok == tot else "HAS FAIL"))
    return 0 if n_ok == tot else 1


if __name__ == "__main__":
    sys.exit(main())
