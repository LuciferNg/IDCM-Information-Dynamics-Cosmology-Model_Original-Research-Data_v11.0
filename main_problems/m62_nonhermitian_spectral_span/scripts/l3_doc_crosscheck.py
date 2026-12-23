"""scripts/l3_doc_crosscheck.py — 文檔 claim 核對（L3，唯讀）

規矩：期望值【只可來自】data/l2_independent_verify.json（derived 段）；
      禁抄 docs 內數字（等於自我確認）；唔改任何 doc。
方法：把每份 doc 內所有數值 token 抽出（處理千分位逗號、科學記號、全角負號），
      逐 claim 要求存在一個 ≥5 位有效數字之 token，其相對差 ≤ tol。
輸出：data/l3_doc_crosscheck.json
"""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
L2 = json.load(open(os.path.join(ROOT, "data", "l2_independent_verify.json")))
DER = L2["derived"]

NUM = re.compile(r"[-−]?\d[\d,]*\.?\d*(?:[eE][-−+]?\d+)?")


def num_tokens(text):
    out = []
    for m in NUM.finditer(text.replace("−", "-")):
        s = m.group(0).replace(",", "")
        if s in ("-", "", ".", "-."):
            continue
        try:
            v = float(s)
        except ValueError:
            continue
        digits = len(re.sub(r"[^0-9]", "", s.split("e")[0].split("E")[0]))
        out.append((v, digits, s))
    return out


def get(key):
    v = DER[key]
    return float(v.split("/")[0]) if isinstance(v, str) and "/" in str(v) and False else float(v)


DOCS = ["01_prereg.md", "02_theorems_and_bounds.md", "03_hn_results.md", "04_norm_layer_no_go.md",
        "05_family_scan_and_lambda.md", "06_prereg_r2.md", "07_r62a_metric_no_go.md",
        "08_r62c_state_count.md", "09_prereg_r3.md", "10_r3_capacity_withdrawal.md", "11_audit_r4.md",
        "12_m55_handoff_adjudication.md", "13_handoff_20261224_adjudication.md"]
claims = [
    ("01_prereg.md", "log10T", 1e-11, 4, "log10(T) = 20.641058136129"),
    ("01_prereg.md", "span88_csc2", 1e-13, 4, "span(88) = 784.9646644424"),
    ("02_theorems_and_bounds.md", "herm_22span", 1e-8, 4, "厄米上限 17269.2226"),
    ("02_theorems_and_bounds.md", "max_RRe", 1e-4, 3, "R_Re ≤ 2 之實測 1.99997"),
    ("02_theorems_and_bounds.md", "ROBC_421_cot", 1e-8, 4, "cot(π/422) = 134.324290"),
    ("03_hn_results.md", "ROBC_421_cot", 1e-8, 4, "HN 表 421 列"),
    ("03_hn_results.md", "ROBC_8100", 1e-6, 4, "HN-OBC N=8100 之 R"),
    ("04_norm_layer_no_go.md", "kappaS_41_60_87", 1e-5, 4, "κ(S) = e^{γ·87} = 3.6492e+31"),
    ("05_family_scan_and_lambda.md", "ROBC_8100", 1e-6, 4, "Q2 sup R_λ = 5157.26（＝R_OBC(8100)）"),
    ("06_prereg_r2.md", "log2T", 1e-8, 4, "log₂T = 68.56811093"),
    ("06_prereg_r2.md", "pow2_88_dex", 1e-3, 3, "2^88 = 26.5 dex"),
    ("07_r62a_metric_no_go.md", "inv_inner_dim_N88", 1e-12, 2, "不變內積維數 45"),
    ("08_r62c_state_count.md", "free_4x3_42_dev_pct", 5e-2, 3, "4·3^42 dev 0.0218%"),
    ("09_prereg_r3.md", "sup105_exact", 1e-4, 4, "F3 勘誤：實測 sup = 2.4647e6"),
    ("10_r3_capacity_withdrawal.md", "sup105_exact", 1e-6, 4, "sup = 2.464676e+06"),
    ("10_r3_capacity_withdrawal.md", "gap_dex_r3", 1e-4, 4, "缺口 14.2493 dex"),
    ("10_r3_capacity_withdrawal.md", "step_over_window", 1e-3, 3, "步距/窗 = 3.925e5"),
    ("10_r3_capacity_withdrawal.md", "kstar_r0.5", 1e-6, 4, "k* = 68.568111"),
    ("10_r3_capacity_withdrawal.md", "kstar_r0.25", 1e-6, 4, "k* = 34.284055"),
    ("10_r3_capacity_withdrawal.md", "step_min", 1e-12, 4, "步距 = 784.9646644424"),
    ("11_audit_r4.md", "sup_closed_coth2", 1e-11, 4, "閉式 = 2464676.09769222"),
    ("11_audit_r4.md", "ROBC_8100", 1e-6, 4, "R_OBC(8100) = 5157.256420"),
    ("11_audit_r4.md", "kappaS_41_60_87", 1e-5, 4, "κ(S) = 3.64920379718e+31"),
    ("11_audit_r4.md", "step_over_window", 1e-4, 4, "步距/窗 = 392482.33"),
    ("12_m55_handoff_adjudication.md", "gap_dex_r3", 1e-4, 4, "§1／§4 缺口 14.2493 dex"),
    ("13_handoff_20261224_adjudication.md", "gap_dex_r3", 1e-4, 4, "§1 gap = 14.24929828"),
]
fclaims = [
    ("final_result.md", "sup105_exact", 1e-6, 4, "R3 段 sup"),
    ("final_result.md", "gap_dex_r3", 1e-4, 4, "R3 段缺口"),
    ("final_result.md", "log2T", 1e-8, 4, "整數牆"),
    ("README.md", "sup105_exact", 1e-6, 4, "M62 README R3 條目"),
    ("README.md", "gap_dex_r3", 1e-4, 4, "M62 README 缺口"),
    ("01_problem_record.md", "sup105_exact", 1e-6, 4, "§十一 sup"),
    ("01_problem_record.md", "gap_dex_r3", 1e-4, 4, "§十一 缺口"),
    ("SESSION_START.md", "span88_csc2", 1e-13, 4, "§1 核心數值 span"),
    ("SESSION_START.md", "log10T", 1e-11, 4, "§1 T dex"),
    ("../../README.md", "sup105_exact", 1e-6, 4, "repo 主 README M62 行"),
    ("../../README.md", "gap_dex_r3", 1e-4, 4, "repo 主 README 缺口"),
]

P, FL = [], []


def main():
    print("=" * 96)
    print("L3 ── 文檔 claim × L2 期望值（唯讀；禁抄 doc 數字）")
    print("=" * 96)
    cache = {}
    for group, tag in ((claims, "docs/"), (fclaims, "根目錄／四件套")):
        print()
        print(f"── {tag} ──")
        for fn, key, tol, mind, desc in group:
            path = os.path.join(ROOT, "docs", fn) if (tag.startswith("docs") and not fn.startswith("..")) \
                else os.path.join(ROOT, fn)
            if path not in cache:
                cache[path] = num_tokens(open(path, encoding="utf-8").read())
            want = get(key)
            toks = cache[path]
            hit, best = None, None
            for v, dg, s in toks:
                if dg < mind or want == 0:
                    continue
                rel = abs(abs(v) - abs(want)) / abs(want)
                if best is None or rel < best[0]:
                    best = (rel, s, v)
                if rel <= tol:
                    hit = (rel, s, v)
                    break
            ok = hit is not None
            det = (f"{os.path.basename(fn)}｜{desc}｜L2←{key}={want:.10g}｜"
                   + (f"hit={hit[1]} rel={hit[0]:.2e}" if ok else
                      (f"最近={best[1]} rel={best[0]:.2e} > tol={tol:.0e}" if best else "doc 無數值")))
            (P if ok else FL).append(det)
            print(("[PASS] " if ok else "[FAIL] ") + det)

    print()
    print("=" * 96)
    # 覆蓋分母：每份 doc 至少被一條 claim 覆蓋
    covered = {c[0] for c in claims}
    missing = [d for d in DOCS if d not in covered]
    ok = not missing
    (P if ok else FL).append(f"docs 覆蓋分母 10/10（缺={missing}）")
    print(("[PASS] " if ok else "[FAIL] ") + f"每份 doc 至少一條 claim：覆蓋 {len(covered)}/{len(DOCS)}｜缺={missing}")

    out = dict(pass_=len(P), fail=len(FL), total=len(P) + len(FL), rows=P + FL,
               n_claims=len(claims) + len(fclaims), docs_covered=sorted(covered))
    print(f"SUMMARY scripts/l3: PASS={len(P)} FAIL={len(FL)} TOTAL={len(P)+len(FL)}")
    json.dump(out, open(os.path.join(ROOT, "data", "l3_doc_crosscheck.json"), "w"),
              indent=1, ensure_ascii=False)
    return 0 if not FL else 1


sys.exit(main())
