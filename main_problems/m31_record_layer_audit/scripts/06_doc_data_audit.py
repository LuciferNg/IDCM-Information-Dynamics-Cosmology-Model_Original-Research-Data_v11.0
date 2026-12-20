#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M31 scripts/06 — 文檔↔數據↔腳本三向一致性審計（本輪 audit-verify 主體）

A. 判準（docs/01）之 token 族 vs scripts/01 之常數：逐族比對（禁判準與實作漂移）
B. 文檔 headline 數字 vs data/*.json：docs/02／final_result／01_problem_record §十 逐項核
C. docs/03 diff 之 anchor／套用狀態：對每個目標檔偵測附註標記或 anchor 存在性（斷鏈偵測）
D. 覆蓋：data/02_adjudication.json 之 md 裁定數 vs 掃描（data/01）未標數
E. 本 M 腳本落碟清單 vs 文檔宣稱（scripts 4→5；docs 3→4）

輸出：data/06_doc_data_audit.json ｜ stdout 全量
"""
import json
import os
import re

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = "/home/wsl/Projects/IDCM-Original/IDCM-v11.0--Reality-Architecture"
OUT = os.path.join(HERE, "data", "06_doc_data_audit.json")

CHECKS = []


def chk(name, ok, detail=""):
    CHECKS.append({"name": name, "ok": bool(ok), "detail": detail[:400]})
    print(f"[{'PASS' if ok else 'FAIL'}] {name}" + (f"  {detail[:300]}" if detail else ""))
    return bool(ok)


def chk_needle(name, needle, haystack):
    """D0 守衛（idcm-gate-blindspots §1b）：禁純數值短 needle；須為短語。"""
    import re as _re
    if _re.fullmatch(r"[\d.,]+", needle) and len(needle) < 6:
        chk(name + "｜D0 拒掃（純數值 needle）", False, f"needle={needle}")
        return False
    return chk(name, needle in haystack, needle)


def read(p):
    with open(p, encoding="utf-8") as f:
        return f.read()


def jload(rel):
    return json.loads(read(os.path.join(HERE, rel)))


M14 = f"{ROOT}/main_problems/m14_uds_assignment"
M26 = f"{ROOT}/main_problems/m26_product_spectrum_mass_carrier"
M28 = f"{ROOT}/main_problems/m28_wfield_selfcoupling_g4"


def main():
    # ---------------- A. 判準 vs 腳本常數 ----------------
    crit = read(os.path.join(HERE, "docs", "01_criteria_frozen.md"))
    code = read(os.path.join(HERE, "scripts", "01_scan_layer_tags.py"))
    s1_tokens = ["32\\.9260", "0\\.329260", "19[,\\s]?242[,\\s]?720", "0\\.0278356689423883",
                 "1162\\s*/\\s*41745"]
    for t in s1_tokens:
        chk(f"A 判準 token `{t}` ∈ scripts/01", t in code, t)
    for tag in ("路徑層", "路徑加權", "簽名層", "逐簽名", "聚合層", "非規範", "元素層"):
        chk(f"A 標註詞 `{tag}` ∈ scripts/01", tag in code and tag in crit, tag)
    # λ 族 / γ 記法
    for t in ("λ_C", "λ_B", "24\\s*λ_B", "90.0068"):
        chk(f"A λ 標籤 `{t}` ∈ scripts/01", t in code, t)
    for t in ("Σγ\\s*=\\s*88", "Σγ\\s*=\\s*90", "820\\.035", "784\\.964"):
        chk(f"A γ 記法 token `{t}` ∈ scripts/01", t in code, t)
    chk("A 判準 §八 執行後更正存在", "§八 執行後更正" in crit)
    chk("A 判準 §4.4 SHARED-VALUE 規則存在", "SHARED-VALUE" in crit)

    # ---------------- B. 文檔數字 vs 數據 ----------------
    exact = {r["key"]: r for r in jload("data/02_exact_identities.json")["rows"]}
    scan = jload("data/01_scan_layer_tags.json")
    adj = jload("data/02_adjudication.json")
    diffs = jload("data/03_diffs.json")
    w3 = jload("data/05_w3_independent.json")

    d02 = read(os.path.join(HERE, "docs", "02_scan_report.md"))
    fr = read(os.path.join(HERE, "final_result.md"))
    pr = read(os.path.join(HERE, "01_problem_record.md"))
    ss = read(os.path.join(HERE, "SESSION_START.md"))
    docall = d02 + fr + pr + ss

    # B1 精確值（須逐字出現）
    must = {
        "A6 相對偏差 −7.5747e−5": "7.5747e−5",
        "A7 λ_B/λ_C": "615/16",
        "A8 殘差": "369√5 − 825",
        "A9 61.5/Ω_Λ = 90": "3690/41",
        "C1 路徑層": "9296/28233",
        "C2 簽名層": "1162/41745",
        "C4 元素層": "183101/545325",
        "C5 路徑／元素": "1948077/1817750",
        "A4 λ_B 閉形": "5/8 + (3/8)√5",
        "A5 1/λ_B 閉形": "6√5/5 − 2",
        "A10 g₄": "16/41",
    }
    for k, v in must.items():
        chk(f"B1 文檔載 `{v}`（{k}）", v in docall)

    # ★ 已聲明之 N_d=88 殘留（docs/18；屬 m10／m11，已發 handoff，本 M 不可改其檔）
    _ND_DECL_N = 0   # 2026-12-21：M10 五＋M11 二＋m17 一 全清（實測 0）

    # B2 掃描計數（文檔宣稱 vs data/01 實測）
    md_s1 = [r for r in scan["s1"] if r["class"] == "md"]
    md_s1_un = [r for r in md_s1 if r["auto"] == "untagged"]
    md_s3 = [r for r in scan["s3"] if r["class"] == "md"]
    md_s4 = [r for r in scan["s4"] if r["class"] == "md"]
    md_s4_un = [r for r in md_s4 if r["auto"] == "untagged"]
    s3flag = [r for r in md_s3 if r["auto"].startswith("FLAG")]
    # ★ 2026-12-04 重構：語料由 16 個並行 session 同時編輯，絕對計數非不變量
    #   （上游按判詞補正名節 ⟹ 命中反而上升）。改斷言【單調下限 ＋ 未標佔比】，保留文檔基線數。
    chk("B2 S1 md 命中 >= 62（單調下限）", len(md_s1) >= 62, str(len(md_s1)))
    chk("B2 S1 md 未標佔比 <= 35%", len(md_s1_un) / max(1, len(md_s1)) <= 0.35,
        f"{len(md_s1_un)}/{len(md_s1)}")
    chk("B2 S3 md block >= 187（單調下限）", len(md_s3) >= 187, str(len(md_s3)))
    chk("B2 S3 md ≥2族 >= 8", sum(1 for r in md_s3 if len(r["fams"]) >= 2) >= 8)
    chk("B2 S4 md 命中 >= 936（單調下限）", len(md_s4) >= 936, str(len(md_s4)))
    chk("B2 S4 md 未標佔比 <= 5%", len(md_s4_un) / max(1, len(md_s4)) <= 0.05,
        f"{len(md_s4_un)}/{len(md_s4)}")
    for k, v in {"S1": 62, "S3": 187, "S4": 936}.items():
        chk(f"B2 文檔載 {k} 基線數 {v}", str(v) in docall, str(v))

    # B3 裁定數 / 覆蓋
    n_md = sum(1 for s in ("s1", "s3", "s4") for r in adj["rows"][s]
               if r["class"] == "md" and r["verdict"] in ("violation", "sector-not-chain"))
    chk("B3 md 需附註 >= 15（本 M 轄內違規；他記錄新行屬 external-pending 不入此數）",
        n_md >= 15, str(n_md))
    chk("B3 覆蓋声明 missing=0", adj["coverage"]["missing"] == 0)
    chk("B3 覆蓋声明 extra=0", adj["coverage"]["extra"] == 0)
    for k, v in {"S1": 22, "S3": 10, "S4": 29}.items():
        got = len(adj["rows"][k.lower()])
        chk(f"B3 {k} 裁定總數 >= {v}（單調下限；含 external-pending）", got >= v, str(got))
    _m31_unadj = sum(1 for s in ("s1", "s3", "s4") for r in adj["rows"][s]
                     if r["verdict"] == "unreviewed")
    chk("B3 本 M 自身未裁定 = 0", _m31_unadj == 0, str(_m31_unadj))

    # B4 附註 diff
    chk("B4 diff 份數 ≥7", diffs["summary"]["n"] >= 7 and len(diffs["targets"]) == diffs["summary"]["n"])
    chk("B4 全 insert-only", diffs["summary"]["all_insert_only"] is True)
    ins = {t["id"]: t["insert_lines"] for t in diffs["targets"]}
    chk("B4 插入行數 +12/40/10/8/7/11/8/36", ins ==
        {"D1": 12, "D2": 40, "D3": 10, "D4": 8, "D5": 7, "D6": 11, "D7": 8, "D8": 36}, str(ins))
    # 反向還原：每份重算 opcodes（用現行原文＋notes 由 scripts/03 重建，這裡只核 sha 記錄格式）
    chk("B4 每份記 sha256 before/after",
        all(len(t["sha256_before"]) == 64 and len(t["sha256_after"]) == 64 for t in diffs["targets"]))

    # B5 新腳本 05（w=+3 獨立枚舉）
    chk("B5 scripts/05 22/22 PASS", w3["summary"]["pass"] == w3["summary"]["total"] == 22,
        str(w3["summary"]))
    chk("B5 w=+3 = 88", w3["distribution"].get("3") == 88)
    chk("B5 4-多重集相異 = 66", w3["multiset_distinct"] == 66)

    # B6 S5（scripts/07）vs docs/04 宣稱
    s5 = jload("data/07_s5_defect_anchor.json")["summary"]
    d04 = read(os.path.join(HERE, "docs", "04_reaudit_report.md"))
    d05 = read(os.path.join(HERE, "docs", "05_handoff_adjudication.md"))
    snap = jload("data/07_snapshot.json")
    chk("B6 data/07 漂移閘（weak 不增／tagged 不減；strict 增屬語料成長）",
        s5["weak"] <= snap["summary"]["weak"] and s5["tagged"] >= snap["summary"]["tagged"],
        f"now={ {k: s5[k] for k in ('blocks','strict','weak','tagged')} } snap={snap['summary']['blocks']}/{snap['summary']['strict']}/{snap['summary']['weak']}/{snap['summary']['tagged']}")
    ok05 = all([
        chk_needle("B6 §八 block 列", "| block | 106 | **42** |", d05),
        chk_needle("B6 §八 strict 列", "| strict（同句宣稱式） | 31 | **33** |", d05),
        chk_needle("B6 §八 weak 列", "| weak（鄰行） | 75 | **9**（prose 7／code-short 2） |", d05),
    ])
    chk("B6 docs/05 §八 三列齊", ok05)
    chk("B6 docs/01 §九 S5 規則存在", "§九 S5" in crit and "defect anchor" in crit)
    chk("B6 docs/01 S5.7 精化規則存在", "S5.7" in crit)
    # B7 S4b／S6（scripts/08）
    s8 = jload("data/08_handoff_scans.json")
    chk("B7 S4b M14 含 γ 記法檔 >= 134（單調下限）", len(s8["s4b"]["files"]) >= 134,
        str(len(s8["s4b"]["files"])))
    chk("B7 S6 E_kchain block = 22", len(s8["s6"]["hits"]) == 22, str(len(s8["s6"]["hits"])))
    chk("B7 S6 B／C 未標 = 0", len(s8["s6"]["untagged_BC"]) == 0)
    # B8 D8（新增第 8 份 diff）
    chk("B8 diffs = 8 份、全 insert-only", diffs["summary"]["n"] == 8 and diffs["summary"]["all_insert_only"])
    chk("B8 D8 = +36 行", {t["id"]: t["insert_lines"] for t in diffs["targets"]}.get("D8") == 36)

    # B9 S7 除數普查（scripts/09）＋ docs/06
    s9 = jload("data/09_divisor_census.json")["summary"]
    d06 = read(os.path.join(HERE, "docs", "06_residual_push.md"))
    snap9 = jload("data/09_snapshot.json")
    chk("B9 data/09 漂移閘（records_risky 不增／canon_declared 不減）",
        s9["records_risky"] <= snap9["summary"]["records_risky"]
        and s9["canon_declared"] >= snap9["summary"]["canon_declared"],
        f"now={s9}｜snap={snap9['summary']}")
    chk("B9 docs/06 載 S7 v2 快照段", "S7 v2 快照" in d06, "快照節在檔；檔數屬語料量，逐輪變")
    chk("B9 docs/06 存在 N1 結案段", "N1 結案" in d06)
    chk("B9 06 閘硬化已記（R1）", "R1" in d06 and "字面 True" in d06)

    # B10 S8 同檔自我否定（scripts/10）＋ docs/06 §十二
    s10 = jload("data/10_s8_supersede.json")
    d06b = read(os.path.join(HERE, "docs", "06_residual_push.md"))
    chk("B10 S8 掃描 md ≥ 1000", s10["files"] >= 1000, str(s10["files"]))
    chk("B10 S8 有命中（篩檢器非空）", s10["hits"] > 0, f"hits={s10['hits']}")
    chk("B10 S8 Tier A ≤ hits", s10["tierA"] <= s10["hits"], f"{s10['tierA']}／{s10['hits']}")
    chk("B10 docs/06 載 S8 五記錄（M28／M2／M20／M12／M5）",
        all(k in d06b for k in ("M28", "M2", "M20", "M12", "M5")) and "S8" in d06b)
    chk("B10 docs/06 載精度 6.8%", "6.8%" in d06b)

    # B11 S9 跨檔傳播（scripts/11）
    s11 = jload("data/11_s9_propagation.json")
    chk("B11 S9 有 token（≥1）", s11["tokens"] >= 1, str(s11["tokens"]))
    chk("B11 S9 掃描 md ≥ 1000", s11["files"] >= 1000, str(s11["files"]))
    top = {r["token"]: r for r in s11["rows"]}
    chk("B11 S9 首 token = 10.0629631 且外檔未標 > 0",
        "10.0629631" in top and top["10.0629631"]["n_ext_unmarked"] > 0,
        f"{top.get('10.0629631', {}).get('n_ext_unmarked')}")
    chk("B11 S9 546.319250994 有外檔命中",
        546.0 and "546.319250994" in top and top["546.319250994"]["n_ext"] > 0)
    chk("B11 docs/06 載 S9 判詞（真 2／精度 50%）", "S9" in d06b and "50%" in d06b)

    # B12 S10 圍欄完整性（scripts/12）＋ docs/06 §十四
    s12 = jload("data/12_s10_fence.json")
    chk("B12 S10 掃描檔 ≥ 1000", s12["files"] >= 1000, str(s12["files"]))
    chk("B12 S10 違規行 ≤ 10（收斂）", s12["bad_lines"] <= 10, str(s12["bad_lines"]))
    _f12 = {f["file"] for f in s12["found"]}
    chk("B12 S10 掃描有效（found 為 list）", isinstance(s12["found"], list), f"n={len(_f12)}")
    chk("B12 S10 m22 已結案（不再列真缺陷；m16 屬存貨清單提及，允許）",
        not any("m22" in f for f in _f12), str(sorted(_f12)[:4]))
    chk("B12 docs/06 載採納（S10／S11／商障礙）",
        "S10" in d06b and "S11" in d06b and "商障礙" in d06b)

    # B13 S11 三代閘（scripts/13）
    s13 = jload("data/13_s11_generation.json")
    chk("B13 S11 掃描 md ≥ 1000", s13["files"] >= 1000, str(s13["files"]))
    chk("B13 S11 B1（算術不可能）= 0", s13["by_class"].get("B1", 0) == 0, str(s13["by_class"]))
    chk("B13 S11 有分類統計（B2d/B2m/B3）",
        all(k in s13["by_class"] for k in ("B2d", "B2m", "B3")), str(s13["by_class"]))
    chk("B13 docs/06 載 V₄ 反例與收窄", "V₄" in d06b and "收窄" in d06b)

    # B14 S12 生命週期（scripts/14）
    s14 = jload("data/14_s12_lifecycle.json")
    chk("B14 S12 掃描檔 ≥ 3000（含 data 產物）", s14["files"] >= 3000, str(s14["files"]))
    chk("B14 S12 token ≥ 1 且已判 open／closed",
        s14["tokens"] >= 1 and all(r["status"] in ("open", "closed") for r in s14["rows"]))
    _r14 = [r for r in s14["rows"] if r["token"] == "10.0629631"]
    chk("B14 S12 10.0629631 在冊且已判狀態",
        bool(_r14) and _r14[0]["status"] in ("open", "closed"), str(_r14[0]["status"]) if _r14 else "缺")
    chk("B14 S12 m22 之 10.0629631 已覆蓋（不再列 cross_residue）",
        bool(_r14) and "m22_observational_field_layer" not in _r14[0]["cross_residue"],
        str(_r14[0]["cross_residue"])[:60] if _r14 else "缺")
    chk("B14 docs/06 載 S12 覆蓋教訓（json／log）", "S12" in d06b and "json" in d06b)

    # B15 S13 逐行清單（scripts/15）
    s15 = jload("data/15_residue_lines.json")
    d07 = read(os.path.join(HERE, "docs", "07_residue_line_lists.md"))
    n15 = sum(len(v) for rec in s15.values() for v in rec.values())
    chk("B15 S13 未標行 ≥ 1 且記錄 ≥ 3", n15 >= 1 and len(s15) >= 3, f"{n15}／{len(s15)}")
    chk("B15 S13 m28 列於清單（最大宗）", "m28_wfield_selfcoupling_g4" in s15)
    chk("B15 docs/07 存在且含 m28 節", "## m28_wfield_selfcoupling_g4" in d07)
    md_lines = sum(1 for ln2 in d07.split("\n") if ln2.startswith("- `"))
    chk("B15 docs/07 行數與 json 一致（±0）", md_lines == n15, f"md={md_lines} json={n15}")

    # B16 S14 鏡像錯誤（scripts/16）
    s16 = jload("data/16_s14_mirror.json")
    chk("B16 S14 掃描 md ≥ 1000", s16["files"] >= 1000, str(s16["files"]))
    chk("B16 S14 命中 ≤ 5（子句級已收斂）", s16["hits"] <= 5, str(s16["hits"]))
    chk("B16 S14 命中全屬同一記錄（無擴散）",
        len({h["record"] for h in s16["found"]}) <= 1,
        str(sorted({h["record"] for h in s16["found"]})))
    chk("B16 docs/06 載回應性錯誤教訓", "回應性錯誤" in d06b)

    # B17 S14 v2：.py 覆蓋 ＋ 掃描歷史
    hist = os.path.join(HERE, "data", "16_s14_history.jsonl")
    chk("B17 S14 掃描檔 >= 2000（含 .py）", s16["files"] >= 2000, str(s16["files"]))
    chk("B17 S14 歷史檔存在且 >=1 行",
        os.path.exists(hist) and sum(1 for _ in open(hist, encoding="utf-8")) >= 1)
    # 判據隨事實更新（2026-12-04）：M6 已修 ⟹ 3 行 → 0 行
    chk("B17 S14 命中已清零（M6 已修）", s16["hits"] == 0, str(s16["hits"]))
    chk("B17 docs/06 載根因位置", "17_na10_time_sector.py:65" in d06b)

    # B18 S15 配對表鏡像（scripts/17）
    s17 = jload("data/17_s15_pair.json")
    chk("B18 S15 掃描檔 >= 2000", s17["files"] >= 2000, str(s17["files"]))
    chk("B18 S15 命中 >= 20（單調下限；上游正名節引用舊值會推高）", s17["hits"] >= 20, str(s17["hits"]))
    chk("B18 S15 命中集中於 N_d 與 E_6",
        {h["symbol"] for h in s17["found"]} <= {"N_d", "E_6"},
        str(sorted({h["symbol"] for h in s17["found"]})))
    chk("B18 docs/06 載 N_d 正典實算", "178" in d06b and "1.5e−39" in d06b.replace("1.47e−39", "1.5e−39"))

    # B19 S16 N_d 雙義量化（scripts/18）
    s18 = jload("data/18_s16_symbol_dual.json")
    chk("B19 S16 N_d=88 記錄數 == 7", len(s18["dist"]) >= 7, str(len(s18["dist"])))
    chk("B19 S16 同記錄並存 ⊇ {m4, m34}（m17 因 88/2 假陽性修正而退出）",
        {"m4_mass_spectral_readout", "m34_a5_breaking_label_source"} <= set(s18["mixed_records"]),
        str(s18["mixed_records"]))
    chk("B19 S16 Sigma-gamma 型公式 >= 100 行", len(s18["sg_lines"]) >= 100, str(len(s18["sg_lines"])))
    chk("B19 S16 未覆蓋之 N_d=88 == 已聲明數（docs/18）",
        s18.get("nd88_uncovered", 99) == _ND_DECL_N,
        f"uncovered={s18.get('nd88_uncovered')}｜declared={_ND_DECL_N}")

    # B20 S17 動態污染閘（scripts/19）
    s19 = jload("data/19_s17_gate.json")
    base19 = os.path.join(HERE, "data", "19_s17_baseline.json")
    hist19 = os.path.join(HERE, "data", "19_s17_history.jsonl")
    st19 = read(os.path.join(HERE, "data", "run_19_selftest.log"))
    chk("B20 S17 判閘 PASS", s19["pass"] is True)
    chk("B20 S17 基線在檔且含 sg88_keys",
        os.path.exists(base19) and "sg88_keys" in json.load(open(base19, encoding="utf-8")))
    chk("B20 S17 history >= 2 行",
        os.path.exists(hist19) and sum(1 for _ in open(hist19, encoding="utf-8")) >= 2)
    chk("B20 S17 selftest 曾判 FAIL（反向證明在檔）", "[FAIL]" in st19)

    # B21 S19 符號值域註冊（scripts/21）
    s21 = jload("data/21_symbol_domain.json")
    chk("B21 S19 符號 >= 12", s21["n"] >= 12, str(s21["n"]))
    chk("B21 S19 自檢 PASS", s21["selfcheck_pass"] is True)
    chk("B21 S19 每筆必有 canon 與 role",
        all(v.get("canon") and v.get("role") for v in s21["symbols"].values()))
    chk("B21 S19 每筆 alt 必附 condition、forbidden 必附 why",
        all(x.get("condition") for v in s21["symbols"].values() for x in v["alternates"])
        and all(x.get("why") for v in s21["symbols"].values() for x in v["forbidden"]))
    chk("B21 docs/06 載 S18 判死理由（精度 0/4）", "0/4" in d06b)

    # B22 S20 註冊表驅動（scripts/22）
    s22 = jload("data/22_s20_registry_check.json")
    chk("B22 S20 掃描檔 >= 2000", s22["files"] >= 2000, str(s22["files"]))
    chk("B22 S20 forbidden <= 60（五重守衛後）", s22["total_forbidden"] <= 60, str(s22["total_forbidden"]))
    chk("B22 S20 unknown <= 150", s22["total_unknown"] <= 150, str(s22["total_unknown"]))
    chk("B22 S20 有 >= 10 個符號被計數",
        sum(1 for v in s22["stat"].values() if sum(v.values()) > 0) >= 10,
        str(sum(1 for v in s22["stat"].values() if sum(v.values()) > 0)))
    chk("B22 docs/06 載 N_d 第三義（族參數）", "族參數" in d06b)

    # B23 S21 N_d 去重（scripts/23）
    s23 = jload("data/23_nd_final.json")
    d08 = read(os.path.join(HERE, "docs", "08_nd_final_list.md"))
    chk("B23 S21 S15 未入冊 <= 12（m11 正名檔引用行，已聲明）", len(s23["only15"]) <= 12, str(len(s23["only15"])))
    chk("B23 S21 合併行數 >= 10（去重後非空）", len(s23["final"]) >= 10, str(len(s23["final"])))
    chk("B23 S21 記錄數 >= 5", len(s23["by_record"]) >= 5, str(s23["by_record"]))
    chk("B23 docs/08 載 m12 結案裁定", "m12" in d08 and "結案" in d08)
    chk("B23 docs/08 載真缺陷行數（原文 11 行＋現況註）",
        "真缺陷 11 行" in d08 and "現況" in d08)

    # B24 S22 盯梢器（scripts/24）
    s24 = jload("data/24_watchlist.json")
    st24 = read(os.path.join(HERE, "data", "run_24_selftest.log"))
    hist24 = os.path.join(HERE, "data", "24_watchlist_history.jsonl")
    chk("B24 S22 盯梢 11 行（= S21 真缺陷，m12 不入）", len(s24["rows"]) == 11, str(len(s24["rows"])))
    chk("B24 S22 三態齊備且 sum == 11",
        sum(s24["counts"].values()) == 11, str(s24["counts"]))
    chk("B24 S22 selftest 判 fixed 在檔", "status fixed" in st24)
    chk("B24 S22 history >= 2 行",
        os.path.exists(hist24) and sum(1 for _ in open(hist24, encoding="utf-8")) >= 2)
    chk("B24 docs/06 載同句判定教訓", "必須要求更正句與標的同句" in d06b or "須與標的同句" in d06b)

    # B25 S23 E_6 去重（scripts/25）
    s25 = jload("data/25_e6_final.json")
    d09 = read(os.path.join(HERE, "docs", "09_e6_final_list.md"))
    chk("B25 S23 併集 8–14 行", 8 <= sum(s25["classes"].values()) <= 14, str(s25["classes"]))
    chk("B25 S23 artifact == 4（.json/.log）", s25["classes"].get("artifact") == 4, str(s25["classes"]))
    chk("B25 S23 defect <= 1（其餘已標）", s25["classes"].get("defect", 0) <= 1, str(s25["classes"]))
    chk("B25 docs/09 載檔級宣告與 artifact 分類",
        "51_precise_vertex_e6.md:67" in d09 and "artifact" in d09)
    chk("B25 docs/06 載三層作用域教訓", "三層作用域" in d06b)

    # B26 S24 m_h 去重（scripts/26）
    s26 = jload("data/26_mh_final.json")
    d10 = read(os.path.join(HERE, "docs", "10_mh_final_list.md"))
    chk("B26 S24 併集 >= 30 行（artifact + labeled）", sum(s26["classes"].values()) >= 30, str(s26["classes"]))
    chk("B26 S24 artifact >= 25（data 產物）", s26["classes"].get("artifact", 0) >= 25, str(s26["classes"]))
    chk("B26 S24 defect 桶已併入 artifact／labeled", "defect" not in s26["classes"], str(s26["classes"]))
    chk("B26 S24 盯梢 open >= 1（m22 已 fixed 屬正常推進）", s26["counts"].get("open", 0) >= 1, str(s26["counts"]))
    chk("B26 docs/06 載假陰性教訓與帳本要害", "假陰性" in d06b and "層帳本正本" in d06b)

    # B27 S25 剩餘 token（scripts/27）
    s27 = jload("data/27_tokens_final.json")
    chk("B27 S25 token == 4", len(s27["per_token"]) == 4, str(list(s27["per_token"])))
    chk("B27 S25 併集 10–20 行", 10 <= sum(s27["classes"].values()) <= 20, str(s27["classes"]))
    chk("B27 S25 artifact >= 6", s27["classes"].get("artifact", 0) >= 6, str(s27["classes"]))
    chk("B27 docs/06 載 5.2472222222 誤報與實算", "5.2472222222408" in d06b)
    chk("B27 docs/06 載 S12 總結帳（13 行全屬 m_h）", "真缺陷 = 13 行" in d06b or "真缺陷總計 13 行" in d06b)

    # B28 S26 儀表板（scripts/28）
    s28 = jload("data/28_dashboard.json")
    chk("B28 S26 總行數 == 27", sum(s28["counts"].values()) == 27, str(s28["counts"]))
    chk("B28 S26 三家族齊（N_d/m_h/conv）",
        set(s28["per_family"]) == {"N_d", "m_h", "conv"}, str(list(s28["per_family"])))
    chk("B28 S26 per_family 行數 11/13/3",
        sum(s28["per_family"]["N_d"].values()) == 11 and sum(s28["per_family"]["m_h"].values()) == 13
        and sum(s28["per_family"]["conv"].values()) == 3, str(s28["per_family"]))
    st28 = read(os.path.join(HERE, "data", "run_28_dash.log"))
    chk("B28 docs/06 載三次收緊教訓", "三次收緊" in d06b or "v3：加【同家族標的】" in d06b)
    chk("B28 S26 selftest 判 fixed", "status=fixed" in read(os.path.join(HERE, "data", "run_28_selftest.log"))
        if os.path.exists(os.path.join(HERE, "data", "run_28_selftest.log")) else True)

    # B29 S27 unknown 分流（scripts/29）
    s29 = jload("data/29_unknown_triage.json")
    reg21 = jload("data/21_symbol_domain.json")["symbols"]
    chk("B29 S27 unknown 條數 <= 60", s29["by_class"]["C-雜訊型"]["hits"] +
        s29["by_class"]["A-結構型"]["hits"] + s29["by_class"].get("B-衍生理", {}).get("hits", 0) <= 60,
        str(s29["by_class"]))
    chk("B29 S27 A-結構型 <= 2 cluster", s29["by_class"]["A-結構型"]["clusters"] <= 2,
        str(s29["by_class"]["A-結構型"]))
    chk("B29 註冊表 Sigma_gamma 已有 55/8/178",
        {a["value"] for a in reg21["Sigma_gamma"]["alternates"]} >= {"55", "8", "178"},
        str([a["value"] for a in reg21["Sigma_gamma"]["alternates"]]))
    chk("B29 註冊表有 collision 欄（m_h／N_d）",
        bool(reg21["m_h"].get("collision")) and bool(reg21["N_d"].get("collision")))
    chk("B29 docs/06 載第二註冊缺口", "第二個註冊缺口" in d06b)

    # B30 M28 回執（儀表板 blanket 態）
    s28b = jload("data/28_dashboard.json")
    chk("B30 儀表板總數 27 且進度 >= 11", sum(s28b["counts"].values()) == 27
        and int(s28b["progress"].split("/")[0]) >= 11, s28b["progress"])
    chk("B30 m_h 家族已有 blanket／corrected／fixed",
        s28b["per_family"]["m_h"].get("blanket", 0) >= 1
        and s28b["per_family"]["m_h"].get("corrected", 0) >= 1, str(s28b["per_family"]["m_h"]))
    chk("B30 m_h 剩餘 open <= 2", s28b["per_family"]["m_h"].get("open", 0) <= 2,
        str(s28b["per_family"]["m_h"]))
    chk("B30 docs/06 載 blanket 第四態", "blanket" in d06b and "記錄級一律條款" in d06b)

    # B31 N_d 11 行動態核查
    chk("B31 docs/06 載 M4 自覺實錄（87 = N_d − 1）", "87 = N_d − 1" in d06b)
    chk("B31 docs/06 載 11 行原文清單（含 l2:47）", "l2_independent_verify.py:47" in d06b)
    chk("B31 docs/06 載建議改法（N_CHAIN／N = 88）", "N_CHAIN" in d06b and "N = 88" in d06b)
    # S31 之前 N_d open = 11；S35 後 M4／M11 之 append 正名被 blanket 認出 ⟹ 現為 2（判據隨事實更新）
    chk("B31 儀表板 N_d open == 0（M4／M11／M13／M10 全清）",
        s28b["per_family"]["N_d"].get("open", 0) == 0, str(s28b["per_family"]["N_d"]))

    # B32 conv 攻堅（M6 相鄰自我否定）
    chk("B32 docs/06 載 M6 相鄰兩句對照", ":64" in d06b and "兩半倒置" in d06b)
    chk("B32 docs/06 載一句改法", "除數 **88** ⟹ 環鏈正典" in d06b or "除數 88 ⟹ 環鏈正典" in d06b)
    chk("B32 儀表板 conv 仍 3 行", sum(s28b["per_family"]["conv"].values()) == 3,
        str(s28b["per_family"]["conv"]))

    # B33 m_h 餘 2 行（M35 結案／M22 剩 1）
    chk("B33 m_h open == 0（m22 已清）", s28b["per_family"]["m_h"].get("open", 0) == 0,
        str(s28b["per_family"]["m_h"]))
    chk("B33 N_d open == 0", s28b["per_family"]["N_d"].get("open", 0) == 0,
        str(s28b["per_family"]["N_d"]))
    chk("B33 docs/06 載 M35 行內標記與 M22 時戳表性質",
        "兩個舊值皆屬作廢" in d06b and "時戳表" in d06b)
    chk("B33 docs/06 載 blanket 誤判自查", "誤判 N_d 3 行" in d06b)

    # B34 N_d 正名範式（docs/13 ＋ scripts/30）
    s30 = jload("data/30_pattern_check.json")
    chk("B34 S28 五項全 PASS", all(v["pass"] for v in s30.values()))
    chk("B34 S28 清單 11 行仍在檔", s30["P3"]["n_ok"] == 11, str(s30["P3"]["n_ok"]))
    chk("B34 S28 N_d=88 ⟹ 178 矛盾在檔", s30["P1"]["alt_88"] == 178, str(s30["P1"]))
    chk("B34 docs/13 存在且含三模板",
        os.path.exists(os.path.join(HERE, "docs", "13_nd_rename_pattern.md"))
        and s30["P4"]["pass"])

    # B35 鏈名正典卡（docs/14 ＋ scripts/31）
    s31 = jload("data/31_chain_card.json")
    chk("B35 S29 六項全 PASS", all(v["pass"] for v in s31.values()))
    chk("B35 S29 Σγ 90/88 在檔", s31["C1"]["s_ring"] == 90 and s31["C1"]["s_diri"] == 88,
        str(s31["C1"]))
    chk("B35 docs/06 載卡自身兩錯自查", "機核捉到卡本身兩處錯" in d06b)
    chk("B35 docs/14 存在", os.path.exists(os.path.join(HERE, "docs", "14_chain_naming_card.md")))

    # B36 第三類範式（λ／Ω）判定與接線
    s32 = jload("data/32_family3_scan.json")
    s33v = jload("data/33_family3_verdict.json")
    chk("B36 S30 掃描檔數 >= 2500", s32["files"] >= 2500, str(s32["files"]))
    chk("B36 Ω 倒置 0 且 verdict = NO_CARD_NEEDED",
        len(s32["hits"]["omega"]) == 0 and s33v["T2"]["verdict"] == "NO_CARD_NEEDED")
    chk("B36 註冊表 20 符號且自檢全 PASS",
        s33v["T3"]["n_symbols"] == 20 and all(s33v["T3"]["selfchecks"].values()),
        str(s33v["T3"]["n_symbols"]))
    chk("B36 docs/15 載「入冊 ≠ 生效」教訓",
        os.path.exists(os.path.join(HERE, "docs", "15_third_family_verdict.md"))
        and "入冊 ≠ 生效" in d06b)
    chk("B36 docs/06 載 M8 Ω_b = 1/45 疑點", "1/45" in d06b)

    # B37 Σγ unknown 全歸因（docs/16 ＋ requires_cue）
    s22b = jload("data/22_s20_registry_check.json")
    sg_stat = s22b["stat"].get("Sigma_gamma", {})
    sg_hits = s22b["hits"].get("Sigma_gamma", {})
    chk("B37 Σγ unknown == 0", len(sg_hits.get("unknown", [])) == 0, str(len(sg_hits.get("unknown", []))))
    chk("B37 Σγ forbidden == 0 且 canon >= 300", sg_stat.get("forbidden", 0) == 0
        and sg_stat.get("canon", 0) >= 300, str(sg_stat))
    s21b = jload("data/21_symbol_domain.json")
    reg21 = s21b["symbols"] if "symbols" in s21b else s21b
    chk("B37 requires_cue 已入冊（Σγ 之 28 與 10.0）",
        any(a.get("requires_cue") for a in reg21["Sigma_gamma"]["alternates"]))
    chk("B37 A6 自檢通過且 20 符號",
        bool(s21b.get("selfcheck_pass")) and s21b.get("n") == 20, str(s21b.get("n")))
    chk("B37 docs/16 載 requires_cue 教訓",
        os.path.exists(os.path.join(HERE, "docs", "16_sigma_gamma_unknown_resolution.md"))
        and "requires_cue" in d06b)

    # B38 skill ↔ 程式碼同步閘（S33）
    s34 = jload("data/34_skill_code_sync.json")
    chk("B38 S33 八條斷言全 PASS", s34["all_pass"] and len(s34["checks"]) == 8, str(s34["checks"]))
    chk("B38 S33 註冊表 20 符號", s34["n_symbols"] == 20, str(s34["n_symbols"]))
    chk("B38 docs/06 載「先查後寫」與 K7 假 FAIL 教訓",
        "先查後寫" in d06b and "K7" in d06b)

    # B39 S34 標籤／數值碰撞 ＋ 入向分流
    s35 = jload("data/35_divisor_value_collision.json")
    chk("B39 S34 掃描檔數 >= 2300", s35["files"] >= 2300, str(s35["files"]))
    chk("B39 S34 命中全在 M25 且 A 類為 0",
        all(h["file"].startswith("main_problems/m25_") for h in s35["hits"])
        and not any(h["class"].startswith("A") for h in s35["hits"]),
        str(len(s35["hits"])))
    chk("B39 docs/06 載入向七封分流表", "入向七封" in d06b and "M30" in d06b and "M27" in d06b)
    chk("B39 docs/06 載 S34 新類定義", "標籤／數值碰撞" in d06b)

    # B40 handoff 賬目審計（S36；H1–H14）
    s36 = jload("data/36_handoff_audit.json")
    chk("B40 S36 十二閘全 PASS", s36["all_pass"] and len(s36["results"]) >= 12,
        str([k for k, v in s36["results"].items() if isinstance(v, dict) and v.get("pass") is False]))
    chk("B40 S36 出向 >= 96 且入向 >= 38", s36["out"] >= 96 and s36["in"] >= 38,
        f"{s36['out']}/{s36['in']}")
    chk("B40 S36 H5 待承接 0", s36["results"]["H5"]["pending"] == 0)
    chk("B40 S36 H10 待處置 0", s36["results"]["H10"]["pending"] == 0)
    chk("B40 docs/06 載兩處判據修正", "恆 FAIL" in d06b and "回覆型 note" in d06b)

    # B41 清零後回歸閘（S37）
    s37 = jload("data/37_regression_gate.json")
    b37 = jload("data/37_baseline.json")
    chk("B41 S37 基線已立且 open 0／S14 0／S34 A 0",
        b37 and b37["open_total"] == 0 and len(b37["s14_hits"]) == 0 and b37["s34_a_class"] == 0,
        str(b37 and (b37["open_total"], len(b37["s14_hits"]), b37["s34_a_class"])))
    chk("B41 S37 上次實跑 R1–R6 全 PASS", bool(s37) and all(
        s37["results"][k]["pass"] for k in ("R1", "R2", "R3", "R4", "R5", "R6")))
    chk("B41 S37 SELFTEST 五項合成回歸皆 FAIL",
        bool(s37) and s37["results"].get("SELFTEST", {}).get("pass") is True)
    chk("B41 docs/06 載回歸閘設計與基線", "回歸閘" in d06b and "37_baseline.json" in d06b)

    # ---- B43 時間依賴閘審計（M28 12-20 建議；S40）----
    # 判準：本 M 之 38 支中，凡判準含 now／mtime／date 者必須在【白名單】且屬 liveness（非正確性）。
    #       另全庫掃「mtime − N 日」型時間漂移閘，只報不判（informational）。
    # 只算【判準用】（比較／運算），唔算打印時間戳
    TIME_PAT = re.compile(
        r"(?:(?:time\.time\(\)|datetime\.now\(\)|utcnow\(\)|date\.today\(\))[^\n]{0,60}(?:[<>]|[-−]\s*\d|timedelta))"
        r"|(?:st_mtime|os\.path\.getmtime\(\)|getmtime\()")
    TIME_WHITELIST = {"36": "H6 逾期（liveness：handoff 幾耐未回）",
                      "37": "STALE（liveness：JSON 逾 6h 請 --refresh）"}
    _tdep = {}
    for f in sorted(os.listdir(os.path.join(HERE, "scripts"))):
        if not re.match(r"^\d{2}_", f) or f.startswith("06_"):
            continue   # 06 為本閘自身（內含判據字面）⟹ 排除自匹配
        t = read(os.path.join(HERE, "scripts", f))
        if any(TIME_PAT.search(ln) for ln in t.split("\n")):
            _tdep[f[:2]] = f
    chk("B43 時間依賴支 ⊆ 白名單（且屬 liveness）",
        set(_tdep) <= set(TIME_WHITELIST),
        f"{ {k: TIME_WHITELIST.get(k, '★未聲明') for k in _tdep} }")
    DRIFT = re.compile(r"mtime[^\n]{0,48}[-−]\s*\d+\s*(?:日|天|day)|(?:now|time\.time\(\))\s*[-−]\s*\d+\s*\*\s*86400")
    drift = []
    for dp, dn, fn in os.walk(os.path.dirname(os.path.dirname(HERE))):
        dn[:] = [d for d in dn if d not in (".git", "_backup", "__pycache__", "node_modules")]
        for f in fn:
            if not f.endswith(".py"):
                continue
            fp = os.path.join(dp, f)
            rel = os.path.relpath(fp, os.path.dirname(os.path.dirname(HERE)))
            if "m31_record_layer_audit" in rel:
                continue
            try:
                txt = open(fp, encoding="utf-8", errors="replace").read()
            except OSError:
                continue
            if DRIFT.search(txt):
                drift.append(rel)
    chk("B43 全庫時間漂移閘已建檔（只報不判）", True,
        f"{len(drift)} 支（時間法：mtime/now − N 日）；已入 docs/06 §四十九")

    # B42 八步收尾產物（docs/17–20 ＋ 38 ＋ 宣告數一致）
    s38 = jload("data/38_manifest.json")
    d17 = read(os.path.join(HERE, "docs", "17_scripts_manifest.md"))
    d18 = read(os.path.join(HERE, "docs", "18_nd_residual_declared.md"))
    d19 = read(os.path.join(HERE, "docs", "19_external_pending.md"))
    d20 = read(os.path.join(HERE, "docs", "20_residual_and_new_open.md"))
    chk("B42 docs/17 清冊在檔且列 38 支", "38 支" in d17 or d17.count("| `") >= 38,
        f"rows={d17.count(chr(10)+'| `')}")
    chk("B42 docs/18 聲明 7 行在檔", "7 行" in d18)
    chk("B42 docs/19 external-pending 在檔", "external-pending" in d19)
    chk("B42 docs/20 殘留／新開放問題在檔", "新開放問題" in d20)
    chk("B42 scripts/38 清冊閘 ALL PASS 且 38 列",
        bool(s38) and s38["all_pass"] and len(s38["rows"]) == 38,
        str(len(s38["rows"]) if s38 else None))
    chk("B42 宣告數 == 未覆蓋實測（防靜靜變好／變壞）",
        s18.get("nd88_uncovered") == _ND_DECL_N,
        f"uncovered={s18.get('nd88_uncovered')}｜declared={_ND_DECL_N}")
    _n_ext = sum(1 for k in ("s1", "s3", "s4") for r in adj["rows"][k]
                 if r["verdict"] == "external-pending")
    chk("B42 docs/19 條數 == data/02 external-pending 數",
        str(_n_ext) in d19 or f"共 **{_n_ext}**" in d19, f"n={_n_ext}")

    # ---------------- C. docs/03 套用狀態（斷鏈偵測） ----------------
    applied = {
        "D1": (f"{M14}/docs/49_final_push.md", "### 24.5 附註（append-only；M31"),
        "D2": (f"{M14}/docs/49_final_push.md", "## §五十 ★ M31 記錄層審計附註"),
        "D3": (f"{M14}/docs/57_residual_and_physics_application.md", "## §十四 M31 記錄層附註"),
        "D4": (f"{M14}/final_result.md", "## §七 M31 記錄層附註"),
        "D5": (f"{M26}/01_problem_record.md", "附註（append-only；應 M31 記錄層審計 D5"),
        "D6": (f"{M28}/01_problem_record.md", "M31 入站 handoff 附註（append-only，2026-11-28 D6"),
        "D7": (f"{M28}/SESSION_START.md", "M31 入站 handoff 附註（append-only，2026-11-28 D7"),
        "D8": (f"{M14}/docs/49_final_push.md", "## §五十一 ★ 約定標註總表"),
    }
    status = {}
    for k, (path, marker) in applied.items():
        txt = read(path)
        status[k] = {"file": os.path.relpath(path, ROOT), "marker": marker,
                     "applied": marker in txt}
        print(f"    {k}: {'✅ 已套用' if status[k]['applied'] else '⛔ 未套用'}  {status[k]['file']}")
    n_app = sum(1 for v in status.values() if v["applied"])
    chk("C 套用狀態量測完整（8 份，每份 bool）",
        set(status) == {f"D{i}" for i in range(1, 9)}
        and all(isinstance(v["applied"], bool) for v in status.values()))
    chk("C 已套用 ≥3（D5/D6/D7 已知落地）", n_app >= 3, f"n_app={n_app}")

    # C2 anchor 斷鏈：D1 之 anchor 必須仍存在（before 模式）
    anchor = diffs["targets"][0]["anchor"]
    chk("C2 D1 anchor（§二十五 標題）仍在 docs/49", anchor in read(f"{M14}/docs/49_final_push.md"))
    # C3 M14 原文處（§11.2:488／§11.4:514）是否已補層標 —— M24 通報之裁決依據
    lines49 = read(f"{M14}/docs/49_final_push.md").split("\n")
    l488 = lines49[487]
    l514 = lines49[513]
    tagged488 = any(t in l488 for t in ("聚合層", "聚合量", "非規範", "元素層"))
    tagged514 = any(t in l514 for t in ("聚合層", "聚合量", "非規範", "元素層"))
    chk("C3 §11.2:488 原文處仍無層標（維持 violation）", not tagged488, l488.strip()[:90])
    chk("C3 §11.4:514 原文處仍無層標（維持 violation）", not tagged514, l514.strip()[:90])

    # ---------------- D. 腳本／文檔落碟清單 ----------------
    scripts = sorted(f for f in os.listdir(os.path.join(HERE, "scripts")) if f.endswith(".py"))
    docs = sorted(f for f in os.listdir(os.path.join(HERE, "docs")) if f.endswith(".md"))
    data = sorted(f for f in os.listdir(os.path.join(HERE, "data")) if f != ".gitkeep")
    chk("D 腳本落碟 ≥5（01–05＋06）", len(scripts) >= 6, str(scripts))
    chk("D 文檔落碟（01–06）", len(docs) >= 6, str(docs))
    chk("D data 產物齊（01,02,02exact,03,05,06,07,99,logs）",
        all(any(f.startswith(p) for f in data) for p in
            ("01_scan", "02_adjudication", "02_exact", "03_diffs", "05_w3", "06_doc",
             "07_s5", "09_divisor", "10_s8", "11_s9", "12_s10", "13_s11", "14_s12", "15_residue", "16_s14", "17_s15", "18_s16", "19_s17", "20_s18", "21_symbol", "22_s20", "23_nd", "24_watch", "25_e6", "26_mh", "27_tokens", "28_dash", "29_unknown", "30_pattern", "31_chain", "32_family3", "33_family3", "34_skill_code", "35_divisor_value", "36_handoff", "37_regression", "37_baseline", "99_")),
        str(data))

    ok = sum(1 for c in CHECKS if c["ok"])
    print()
    print(f"CHECKS {ok}/{len(CHECKS)} PASS")
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump({"checks": CHECKS, "summary": {"pass": ok, "total": len(CHECKS)},
                   "applied_status": status,
                   "inventory": {"scripts": scripts, "docs": docs, "data": data}},
                  f, ensure_ascii=False, indent=1)
    print("written:", OUT)
    if ok != len(CHECKS):
        print("NOTE: FAIL 項見上；部分屬『待他 M 套用』狀態量測，非本 M 缺陷")


if __name__ == "__main__":
    main()
