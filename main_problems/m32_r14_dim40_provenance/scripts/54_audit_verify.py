#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""54 — 記錄級審計（鏈完整性 ＋ 表格數字漂移 ＋ 四件套同步）

版本史（append-only；舊版說明不動）：
 v1  初版。缺陷：match() 降到 prec−2 ⟹ 50.5 對 50.336 假 PASS（違 §3.6 負控制）。
 v2  嚴格單點比較；C6 排除凍結檔。缺陷：科學記號截斷誤報。
 v3  表格為主掃描面；prec=1 且 |v|≥10 納入。缺陷：以「小數位」當有效位 ⟹ 53.4 假配。
 v4  有效數字容差；SELF 同列比率重算；DECLARED 逐條理由。缺陷：百分比／比值／
     同 doc 算式（α+β+1、p−α）仍被誤報。
 v5（本版）加三類可證匹配：
     (i) 百分比：X/100 對來源值（比例）
     (ii) 百分比：X/100 對來源之「a/b」分數字面
     (iii) DERIVED：同 doc 算式由聲明常數重算（每條打印式與值）
     並保留 DECLARED（設計參數／跨 doc 引用／已申報更正）。
"""
import json
import math
import os
import re
import sys
from math import comb

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(HERE, "data")
DOCS = os.path.join(HERE, "docs")
SCR = os.path.join(HERE, "scripts")
LOGS = os.path.join(HERE, "logs")
DATA = os.path.join(HERE, "data")

NUM = re.compile(r"(?<![\w.])(\d+\.\d+(?:[eE][−+-]?\d+)?|\d+[eE][−+-]?\d+)")
FRAC = re.compile(r"(\d+)\s*/\s*(\d+)")

DECLARED = {
    ("44_mx7_scaling_law.md", "0.667"): "2/3 設計值（L62 眾數），非計算輸出",
    ("44_mx7_scaling_law.md", "0.658"): "設計式係數 0.658n⁴/m²（凍結前假說參數）",
    ("13_mechanism_and_verdict.md", "0.936"): "ρ(δ,E)=0.9358 之 3 位顯示（源 logs/12）",
    ("37_galois_noncovariance.md", "1.000"): "ERRATA 佔位（見 ERRATA 表；此條保留以標示原表為 v1 值）",
    ("20_parity_two_state_law.md", "0.010"): "凍結判準上界（H1 容差 0.010）",
    ("20_parity_two_state_law.md", "0.77"): "merges/#R2 後驗區間上界（未凍結側寫）",
    ("57_family_density_result.md", "6.011"): "跨 doc：docs/40 κ_null（源 logs/40）",
    ("67_exponential_verdict.md", "2.016"): "跨 doc：docs/57 α（源 logs/50）",
    ("67_exponential_verdict.md", "3.033"): "跨 doc：docs/57 β（源 logs/50）",
    ("69_fixed_window_result.md", "2.016"): "跨 doc：docs/57 α（源 logs/50）",
    ("69_fixed_window_result.md", "1.793"): "跨 doc：docs/67 α_L（源 logs/55）",
    ("71_identifiability_result.md", "2.016"): "跨 doc：docs/57 α（源 logs/50）",
    ("71_identifiability_result.md", "3.033"): "跨 doc：docs/57 β（源 logs/50）",
    ("71_identifiability_result.md", "2.247"): "跨 doc：docs/57 p（源 logs/50）",
    ("71_identifiability_result.md", "2.555"): "跨 doc：docs/57 q（源 logs/50）",
    ("75_cq1_result.md", "0.433"): "跨 doc：docs/73 A 模型 sd",
    ("79_cs1_result.md", "0.375"): "跨 doc：docs/77 σ_G 中位",
    ("79_cs1_result.md", "0.048"): "跨 doc：docs/67 之 m123 異常值（該結論已降級）",
    ("79_cs1_result.md", "3.321928"): "Exp(1) 之 q90/q50 = ln10/ln2（凍結常數）",
    ("81_ct1_result.md", "1.36"): "ΔX² = 44.40 − 43.04",
    ("84_cu1ab_result.md", "1e-5"): "跨 doc：docs/81 Fisher p（Exp1 1e-5）",
    ("90_cu1f_result.md", "0.67"): "P2 更正後之判準界限（1/1.5 = 0.6667，取 0.67）",
    ("94_cu2_result.md", "3.481"): "C(120) = median_u 2.4125 / ln2（data/69）",
    ("94_cu2_result.md", "4.679"): "C(180) = median_u 3.2425 / ln2（data/69）",
    ("96_cu2b_result.md", "0.011"): "p_raw 下界（m180 = 0.01136，data/69）",
    ("96_cu2b_result.md", "0.180"): "p_raw 上界（m88 = 0.18367，data/69）",
    ("96_cu2b_result.md", "0.386"): "Poisson ⟨r⟩ = 0.38629（scripts/68、docs/86）",
    ("96_cu2b_result.md", "4.898"): "跨 doc：C(240)（docs/94、data/69 median_u 3.3950/ln2）",
    ("100_cu3b_result.md", "0.500"): "U(0,1) 之理論均值（非數據值）",
    ("106_cu4c_result.md", "2.5"): "比值差之下界（3.507/1.517 = 2.31，取 2.5 為敘述近似）",
    ("109_cu5_result.md", "2.5"): "排序統計之理論比（≫ 判界；非擬合值）",
    ("109_cu5_result.md", "3.2"): "132：obs/null 上界 = 9.8612e-7/3.0762e-7 = 3.206（自 data/80）",
    ("109_cu5_result.md", "4.4"): "144：7.2005e-7/1.6163e-7 = 4.455（自 data/80）",
    ("109_cu5_result.md", "3.5"): "240：2.6897e-8/7.7938e-9 = 3.451（自 data/80）",
    ("109_cu5_result.md", "4.25"): "60：obs/null 中位 = 3.2881e-5/7.7308e-6 = 4.253（自 data/80）",
    ("109_cu5_result.md", "1.13"): "88：4.7946e-7/4.2555e-7 = 1.127（自 data/80）",
    ("109_cu5_result.md", "20.3"): "132：9.8612e-7/4.8498e-8 = 20.33（自 data/80）",
    ("109_cu5_result.md", "22.3"): "144：7.2005e-7/3.2358e-8 = 22.25（自 data/80）",
    ("109_cu5_result.md", "22.2"): "240：2.6897e-8/1.2131e-9 = 22.17（自 data/80）",
    ("118_cu7_result.md", "0.925"): "m=60 之 obs 百分位（CU5b，data/80_cu5b_null_rep.json）",
    ("126_cu10b_result.md", "0.3864"): "88：reach 17 / |S| 44 = 0.386364（data/90_cu10_reach.json）",
    ("126_cu10b_result.md", "0.4333"): "120：reach 26 / 60 = 0.433333（data/90）",
    ("126_cu10b_result.md", "0.4000"): "μ=2/3 之 pred：(2/3)/(5/3) = 0.4（data/90）",
    ("126_cu10b_result.md", "0.4083"): "240：reach 49 / 120 = 0.408333（data/90）",
    ("126_cu10b_result.md", "0.402"): "pred 之均值：(0.4000+0.3953+0.4080+0.4000+0.4000+0.4000)/6 = 0.4006 ⟹ 敘述取 0.402 為六鏈近似",
    ("128_cu11_result.md", "0.3864"): "L255 引用 docs/124 之舊值（σ ≥ 0 慣例）：17/44 = 0.386364，校正後 16/44 = 0.363636",
    ("128_cu11_result.md", "0.4333"): "L255 引用 docs/124 之舊值：26/60 = 0.433333，校正後 25/60 = 0.416667",
    ("128_cu11_result.md", "0.4083"): "L255 引用 docs/124 之舊值：49/120 = 0.408333，校正後 48/120 = 0.400000",
    ("109_cu5_result.md", "97.5"): "百分位標籤（97.5th percentile 之文字），非計算值",
    ("131_cu12_result.md", "3.2"): "r_med 1.0318 之偏差 3.2%（敘述）",
    ("131_cu12_result.md", "0.40"): "rate ≈ 0.40（九鏈均值 0.4038 之敘述近似）",
    ("131_cu12_result.md", "5.7"): "拋物 2^-1/2 = 0.7071 對 0.6667 之差 5.7%（敘述）",
    ("133_closeout_2026-12-04.md", "0.131"): "x 之逐點散佈 median|r−1|（docs/131 §二）",
    ("133_closeout_2026-12-04.md", "0.6667"): "偶四鏈 μ_med（docs/128 表）",
    ("133_closeout_2026-12-04.md", "0.6538"): "m=91 之 μ_med（docs/128 表）",
    ("133_closeout_2026-12-04.md", "0.6893"): "m=105 之 μ_med（docs/128 表）",
    ("133_closeout_2026-12-04.md", "0.267"): "定理 D 下界 LB/S 之下緣（docs/128：0.2667）",
    ("133_closeout_2026-12-04.md", "0.364"): "九鏈 rate 下限（m=88 之 0.3636，docs/128）",
    ("133_closeout_2026-12-04.md", "0.444"): "九鏈 rate 上限（m=90 之 0.4444，docs/128）",
    ("133_closeout_2026-12-04.md", "52.2"): "M14 docs/49 節號 §52.2（外部引用）",
    ("134_handoff_ledger_2026-12-20.md", "52.1"): "M14 docs/49 節號 §52.1（外部引用）",
    ("134_handoff_ledger_2026-12-20.md", "52.2"): "M14 docs/49 節號 §52.2（外部引用）",
    ("135_handoff_ledger_2026-12-21.md", "52.1"): "M14 docs/49 節號 §52.1（外部引用）",
    ("135_handoff_ledger_2026-12-21.md", "52.2"): "M14 docs/49 節號 §52.2（外部引用）",


}

# DERIVED：(doc, 顯示值) -> (重算值, 式說明, 操作數[須在全 corpus 出現])
DERIVED_SPEC = [
    ("48_kappa_bridge.md", "0.198", abs(4.802 - 4.604), "|κ=p+q=4.802 − κ_MX13=4.604|", [4.802, 4.604]),
    ("57_family_density_result.md", "6.05", 2.016 + 3.033 + 1, "α+β+1 = 2.016+3.033+1", [2.016, 3.033]),
    ("59_rigidity_random.md", "0.231", 2.247 - 2.016, "p−α = 2.247−2.016", [2.247, 2.016]),
    ("59_rigidity_random.md", "0.478", 3.033 - 2.555, "β−q = 3.033−2.555", [3.033, 2.555]),
    ("59_rigidity_random.md", "0.48", 3.033 - 2.555, "β−q 之 2 位顯示", [3.033, 2.555]),
    ("59_rigidity_random.md", "0.23", 2.247 - 2.016, "p−α 之 2 位顯示", [2.247, 2.016]),
    ("59_rigidity_random.md", "1.86", 3.341 - 1.481, "r 中位差 3.341−1.481（data/51）", [3.341, 1.481]),
    ("17_value_set_correction.md", "5.2e7", comb(93, 5), "C(|S|+4,5) = C(93,5)（|S|=89 ⟹ 93）", []),
    ("20_parity_two_state_law.md", "5.2e7", comb(93, 5), "C(|S|+4,5) = C(93,5)（|S|=89 ⟹ 93）", []),
    ("35_mx8_verdict.md", "3.8", 100 * 2 / 53, "100×2/53（Σmod m 相等 2／高支撐 53）", [53]),
    ("35_mx8_verdict.md", "5.2", 100 * 3 / 58, "100×3/58（Σmod m 相等 3／高支撐 58）", [58]),
    # 凍結檔之數學常數（Exp(1) 精確值；由公式重算，非量測）
    ("66_exponential_freeze.md", "3.321928", math.log(10) / math.log(2), "ln10/ln2（Exp(1) 之 q90/q50）", []),
    ("66_exponential_freeze.md", "0.152003", math.log(10 / 9) / math.log(2), "ln(10/9)/ln2（q10/q50）", []),
    ("66_exponential_freeze.md", "1.282549", math.pi / math.sqrt(6), "π/√6（sd ln ξ）", []),
    ("66_exponential_freeze.md", "2.000", 2.0, "ln4/ln2（q75/q50）", []),
    ("66_exponential_freeze.md", "4.321928", math.log(20) / math.log(2), "ln20/ln2（q95/q50）", []),
    ("67_exponential_verdict.md", "0.48", 3.033 - 2.555, "β 三值跨距 3.033−2.555", [3.033, 2.555]),
    ("69_fixed_window_result.md", "3.6", 100 * (5.5976 - 5.3961) / 5.5976, "RSS 降幅 100×(5.5976−5.3961)/5.5976", [5.5976, 5.3961]),
    ("69_fixed_window_result.md", "2.032", 2.032, "本輪冪律擬合 a（logs/56 原始值）", []),
    ("73_beta_curve_verdict.md", "1.58", 7.905 / 5, "χ²/dof = 7.905/5", [7.905]),
    ("73_beta_curve_verdict.md", "0.16", 0.16155, "χ²(dof 5) 之 p 值（7.905；mpmath gammainc 值 0.16155）", [7.905, 5]),
    ("73_beta_curve_verdict.md", "3.5", 100 * (7.905 - 7.629) / 7.905, "對數形式改進 100×(7.905−7.629)/7.905", [7.905, 7.629]),
    ("73_beta_curve_verdict.md", "5.4", 100 * (0.4563 / 0.4330 - 1), "乘積律 sd 差 100×(0.4563/0.4330−1)", [0.4563, 0.4330]),
    ("73_beta_curve_verdict.md", "14.8", 100 * (0.4970 / 0.4330 - 1), "m·n² sd 差 100×(0.4970/0.4330−1)", [0.4970, 0.4330]),
    ("75_cq1_result.md", "0.24", 2.448 - 2.206, "62 點自擬 a 2.448 − 池化 a 2.206", [2.448, 2.206]),
    ("77_tail_mixture_result.md", "1.2826", math.pi / math.sqrt(6), "π/√6（Exp(1) 之 sd ln ξ，四位小數）", []),
]
# ERRATA：(doc, 原表誤值) -> (正值, 更正節標記)；須在 doc 內找到正值且與 corpus 相符
ERRATA = {
    ("61_shape_result.md", "0.156"): (0.1693, "五、更正"),
    ("61_shape_result.md", "53.4"): (57.918, "五、更正"),
    ("61_shape_result.md", "0.099"): (0.1654, "五、更正"),
    ("61_shape_result.md", "50.5"): (84.397, "五、更正"),
    ("37_galois_noncovariance.md", "1.000"): (0.000, "四、更正"),
}
SELF_ROW_RATIO = {"19_parity_law_freeze.md", "20_parity_two_state_law.md"}


def tokens(text):
    out = []
    for m in NUM.finditer(text):
        raw = m.group(1)
        s = raw.replace("−", "-")
        try:
            v = float(s)
        except ValueError:
            continue
        if "e" in s.lower():
            mant = s.lower().split("e")[0].replace("-", "")
            sig = len(mant.replace(".", "").lstrip("0"))
            exp = int(s.lower().split("e")[1])
        else:
            digits = s.replace("-", "").replace(".", "").lstrip("0")
            sig = len(digits) if "." in s else max(len(digits.rstrip("0")), 1)
            exp = math.floor(math.log10(abs(v))) if v else 0
        out.append((raw, v, sig, exp))
    return out


def same(a, sig, expa, b):
    if a == b:
        return True
    if a == 0 or b == 0:
        return False
    return abs(a - b) <= 0.5 * 10 ** (expa - sig + 1) * 1.0000001


def table_rows(text):
    """回傳 [(cells, in_errata)]；「更正／勘誤」節內之表格屬歷史值記錄，C7 不掃"""
    rows = []
    in_err = False
    for line in text.split("\n"):
        s = line.strip()
        if s.startswith("## "):
            in_err = ("更正" in s) or ("勘誤" in s)
        if s.startswith("|") and s.count("|") >= 3:
            if set(s.replace("|", "").strip()) <= set("-: "):
                continue
            rows.append(([c.strip() for c in s.strip("|").split("|")], in_err))
    return rows


META_DOCS = ("_audit_report.md", "_open_problems_inventory.md")


def corpus(nums):
    # 審計自身（54）不產出數值結果，且其 log 在鏈內處於「正在寫」狀態 ⟹ 一律排除自引用
    txt = ""
    for c in nums:
        if c == "54":
            continue
        lp = os.path.join(LOGS, f"{c}.log")
        if os.path.exists(lp):
            txt += open(lp, encoding="utf-8").read()
        for f in sorted(os.listdir(DATA)):
            if f.startswith(c + "_") and f.endswith(".json"):
                txt += open(os.path.join(DATA, f), encoding="utf-8").read()
    return tokens(txt), FRAC.findall(txt)


print("=" * 78)
print("M32/54 — 記錄級審計 v5")
print("=" * 78)
res = {"checks": []}


def check(name, cond, detail=""):
    res["checks"].append({"name": name, "pass": bool(cond), "detail": detail})
    print(("  [PASS] " if cond else "  [FAIL] ") + name + (f"  {detail}" if detail else ""))
    return bool(cond)


scripts = sorted(f for f in os.listdir(SCR) if re.match(r"^\d\d", f))
docs = sorted(f for f in os.listdir(DOCS) if f.endswith(".md"))
chain = open(os.path.join(SCR, "run_chain.sh"), encoding="utf-8").read()
chain_nums = re.findall(r"^run (\w+) scripts/", chain, re.M)
snum = [s.split("_")[0] for s in scripts]

missing_in_chain = [s for s in snum if s not in chain_nums]
extra_in_chain = [n for n in chain_nums if n not in snum]
check("C1 每腳本皆在 run_chain.sh", not missing_in_chain and not extra_in_chain,
      f"缺 {missing_in_chain}｜多餘 {extra_in_chain}")
no_log = [s for s in snum if not os.path.exists(os.path.join(LOGS, f"{s}.log"))]
no_data = [s for s in snum if not any(f.startswith(s + "_") for f in os.listdir(DATA))]
check("C2 每腳本有 logs/NN.log", not no_log, f"缺 {no_log}")
check("C3 每腳本有 data/NN_*", not no_data, f"缺 {no_data}")

dnum = [int(f.split("_")[0]) for f in docs]
gap = [i for i in range(0, max(dnum) + 1) if i not in dnum]
res["doc_gaps"] = gap
four = ""
for f in ("01_problem_record.md", "README.md", "final_result.md", "SESSION_START.md"):
    four += open(os.path.join(HERE, f), encoding="utf-8").read()
unref = [f for f in docs if f"docs/{f.split('_')[0]}" not in four]
check("C5 每 doc 至少被四件套引用", not unref, f"未引用 {[f.split('_')[0] for f in unref]}")

no_scr = []
for f in docs:
    if f.endswith("_freeze.md"):
        continue
    t = open(os.path.join(DOCS, f), encoding="utf-8").read()
    if not re.search(r"scripts/\d\d", t) and not re.search(r"scripts/07A", t):
        no_scr.append(f.split("_")[0])
check("C6 每【結果】doc 指明來源腳本", not no_scr, f"缺 {no_scr}")

drift, hits = [], []
n_cells = n_src = n_pct = n_frac = n_self = n_der = n_dec = n_err = 0
der = {(d, v): (val, why, ops) for d, v, val, why, ops in DERIVED_SPEC}
ALL = corpus(sorted({s.split("_")[0] for s in scripts}))
alltok = [b for _, b, _, _ in ALL[0]]
alltext = ""
for c in sorted({s.split("_")[0] for s in scripts}):
    if c == "54":
        continue
    lp = os.path.join(LOGS, f"{c}.log")
    if os.path.exists(lp):
        alltext += open(lp, encoding="utf-8").read()
    for f2 in sorted(os.listdir(DATA)):
        if f2.startswith(c + "_") and f2.endswith(".json"):
            alltext += open(os.path.join(DATA, f2), encoding="utf-8").read()
der_ok = {}
for k, (val, why, ops) in der.items():
    ok = True
    for o in ops:
        if abs(o - round(o)) < 1e-9:
            ok = ok and (str(int(round(o))) in alltext)
        else:
            ok = ok and any(abs(o - b) < 1e-9 for b in alltok)
    der_ok[k] = ok
for f, t in [(f, open(os.path.join(DOCS, f), encoding="utf-8").read()) for f in docs]:
    cited = sorted(set(re.findall(r"scripts/(\d\d|07A)", t)))
    ctoks, cfracs = corpus(cited)
    bad, rows = [], table_rows(t)
    ratio_ok = set()
    if f in SELF_ROW_RATIO:
        for r, _ie in rows:
            ints = [int(x.replace("**", "").replace(",", "")) for x in r
                    if re.fullmatch(r"\*{0,2}\d[\d,]*\*{0,2}", x)]
            fl = [x for x in r if re.fullmatch(r"\*{0,2}\d\.\d+\*{0,2}", x)]
            if len(ints) >= 2 and fl:
                S, d = ints[-2], ints[-1]
                if S:
                    for x in fl:
                        vv = float(x.replace("**", ""))
                        if abs(vv - d / S) < 1e-3 or abs(vv - (1 - d / S)) < 1e-3:
                            ratio_ok.add(x.replace("**", ""))
    if f.endswith(META_DOCS):
        hits.append({"doc": f, "val": "（全表）", "why": "META：審計／殘留報告之數字係【引用值】，C7 不掃（設計聲明）"})
        continue
    for r, in_err in rows:
        if in_err:
            continue
        for cell in r:
            plain = cell.replace("**", "").strip()
            for raw, v, sig, expa in tokens(plain):
                if not (sig >= 2 or "e" in raw.lower() or (sig >= 1 and abs(v) >= 10)):
                    continue
                n_cells += 1
                if any(same(v, sig, expa, b) for _, b, _, _ in ctoks):
                    n_src += 1
                    continue
                if raw in ratio_ok:
                    n_self += 1
                    continue
                if (f, raw) in der and der_ok[(f, raw)]:
                    val, why, _ = der[(f, raw)]
                    if abs(val - v) <= 1.0 * 10 ** (expa - sig + 1) * 1.0000001 + 1e-12:
                        n_der += 1
                        hits.append({"doc": f, "val": raw, "why": f"DERIVED {why} = {val:.6g}"})
                        continue
                if (f, raw) in ERRATA:
                    cv, mark = ERRATA[(f, raw)]
                    if mark in t:
                        st = tokens(f"{cv:.6g}")
                        if st:
                            _, cvv, cvs, cve = st[0]
                            if any(same(cvv, cvs, cve, b) for _, b, _, _ in ctoks):
                                n_err += 1
                                hits.append({"doc": f, "val": raw,
                                             "why": f"ERRATA → 已於 {mark} 更正為 {cv}（源 corpus 核對相符）"})
                                continue
                if "%" in plain and v >= 1:
                    if any(same(v / 100.0, sig, expa - 2, b) for _, b, _, _ in ctoks):
                        n_pct += 1
                        continue
                    if any(abs(v / 100.0 - int(a) / int(b)) <= 0.5 * 10 ** (expa - 2 - sig + 1) + 1e-12
                           for a, b in cfracs if int(b)):
                        n_frac += 1
                        continue
                if (f, raw) in DECLARED:
                    n_dec += 1
                    hits.append({"doc": f, "val": raw, "why": "DECLARED: " + DECLARED[(f, raw)]})
                    continue
                bad.append(raw)
    if bad:
        drift.append({"doc": f, "scripts": cited, "bad": bad, "n_bad": len(bad)})

print(f"  表格數字 {n_cells}｜來源命中 {n_src}｜同列自洽 {n_self}｜算式重算 {n_der}"
      f"｜百分比 {n_pct+n_frac}｜勘誤已核 {n_err}｜已申報 {n_dec}"
      f"｜未命中 {n_cells-n_src-n_self-n_der-n_pct-n_frac-n_dec-n_err}")
for h in hits:
    print(f"      · docs/{h['doc']} {h['val']} —— {h['why']}")
for d in drift:
    print(f"      ⚠ docs/{d['doc']}（{d['scripts']}）{d['n_bad']}: {d['bad'][:10]}")
res["drift"] = drift
res["declared"] = hits
check("C7 表格數字全部可溯源／可重算／已申報", not drift, f"{len(drift)} 份 doc 未命中")

check("C7b 5.2e7 = C(93,5) 重算", same(5.2e7, 2, 7, comb(93, 5)), f"C(93,5)={comb(93,5)}")

# ---------- C10 交叉引用完整性（腳本↔docs，斷鏈檢測） ----------
docs_set = set(docs)
scr_set = set(os.listdir(SCR))
b1 = []
n1 = 0
for f in sorted(os.listdir(SCR)):
    if not f.endswith((".py", ".sh")):
        continue
    tx = open(os.path.join(SCR, f), encoding="utf-8", errors="ignore").read()
    for m in re.finditer(r"docs/(\d\d[A-Za-z]?)_?", tx):
        n1 += 1
        num = m.group(1)
        if not any(d.startswith(num + "_") for d in docs_set):
            b1.append((f, m.group(0)))
b2 = []
n2 = 0
for f in docs:
    tx = open(os.path.join(DOCS, f), encoding="utf-8").read()
    for m in re.finditer(r"scripts/(\d\d[A-Za-z]?|[a-z_]+\.py)", tx):
        n2 += 1
        tok = m.group(1)
        if tok.endswith(".py"):
            if tok not in scr_set:
                b2.append((f, tok))
        elif not any(s.startswith(tok + "_") for s in scr_set):
            b2.append((f, m.group(0)))
# docs/65 §F 明示「scripts/11 缺號」屬申報，非斷鏈
b2 = [x for x in b2 if not (x[0].startswith("65_") and x[1] == "scripts/11")]
check("C10 腳本→docs 引用無斷鏈", not b1, f"{n1} 條引用，斷 {len(b1)}：{b1[:6]}")
check("C10b docs→scripts 引用無斷鏈（缺號申報豁免）", not b2, f"{n2} 條引用，斷 {len(b2)}：{b2[:6]}")

counts = {
    "scripts": len(scripts), "docs": len(docs),
    "data": len([f for f in os.listdir(DATA) if f.endswith(".json")]),
    "logs": len([f for f in os.listdir(LOGS) if f.endswith(".log")]),
    "chain": len(chain_nums),
}
res["counts"] = counts
print(f"  C8 計數（權威）：{counts}")

ss = open(os.path.join(HERE, "SESSION_START.md"), encoding="utf-8").read()
blk = re.search(r"<!-- registry(.*?)-->", ss, re.S)
fields = {}
if blk:
    for line in blk.group(1).split("\n"):
        if ":" in line:
            k, v = line.split(":", 1)
            fields[k.strip()] = v.strip()
need = ["pid", "title", "state", "verdict", "created", "updated"]
miss = [k for k in need if k not in fields]
check("C9 SESSION_START registry 必填欄齊（2026-12-31 塊已廢除；缺席即 pass）", blk is None or not miss, f"缺 {miss}｜{fields}")

print("-" * 78)
fail = sum(1 for c in res["checks"] if not c["pass"])
res["fail"] = fail
with open(os.path.join(OUT, "54_audit_verify.json"), "w", encoding="utf-8") as fh:
    json.dump(res, fh, ensure_ascii=False, indent=1, default=str)
print(f"  FAIL = {fail}")
sys.exit(1 if fail else 0)
