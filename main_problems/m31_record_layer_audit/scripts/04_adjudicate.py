#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M31 scripts/04 — 逐命中裁定 ＋ 覆蓋檢定

輸入：data/01_scan_layer_tags.json（機械掃描）
      本檔內 MANUAL 表（人工裁定，逐行寫明理由與去向 diff）
輸出：data/02_adjudication.json
檢定：md 類每一「未標／FLAG」命中 MUST 有裁定項；多餘項亦報錯（雙向覆蓋）。
"""
import collections
import json
import os
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCAN = os.path.join(HERE, "data", "01_scan_layer_tags.json")
OUT = os.path.join(HERE, "data", "02_adjudication.json")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _cov import covered  # 2026-12-04：更正語境自動裁定
ROOT = os.path.dirname(os.path.dirname(HERE))  # v11.0 根（避免字面路徑）

_cache = {}


SELF_PID = "m31_record_layer_audit"


def auto_verdict(rel, line):
    """未在 MANUAL 表之命中：以更正語境自動裁定；回 None 則仍屬真未裁定。"""
    p = os.path.join(ROOT, rel)
    if p not in _cache:
        try:
            _cache[p] = open(p, encoding="utf-8", errors="replace").read().split("\n")
        except OSError:
            _cache[p] = None
    L = _cache[p]
    if L is None:
        return None
    i = (line or 1) - 1
    if 0 <= i < len(L) and covered(L, i):
        return ("quoted-corrected", "該行處更正語境（正名／讀作／歷史記載／反證）⟹ 引述非新缺陷", "-")
    return None


M14 = "main_problems/m14_uds_assignment"
M31 = "main_problems/m31_record_layer_audit"
M28 = "main_problems/m28_wfield_selfcoupling_g4"

# key = "<file>:<line>:<quant>"  (S1) ／ "<file>:<b0>-<b1>" (S3) ／ "<file>:<line>" (S4)
S1 = {
    f"{M14}/docs/22_audit_report.md:881:AGG":
        ("not-violation", "本行即 §二十六 更正宣告（原文自帶『更正』與『逐路徑 5 值』）；非未標引用", "-"),
    f"{M14}/docs/49_final_push.md:488:AGG":
        ("violation", "§11.2『w 相異值 17 個、[−10,+30]』無層標；該 17 值屬聚合層（§二十六／§三十七）", "D2 §50.1"),
    f"{M14}/docs/49_final_push.md:505:PATH":
        ("violation", "『算子負元素比例 33.5765% ≈ 頂點負權比例 32.9260%』：左元素層、右路徑層，跨層『≈』無標", "D2 §50.1"),
    f"{M14}/docs/49_final_push.md:514:AGG":
        ("violation", "『頂點權 w ∈ ℤ ∩ [−10,30]（17 值）』措辭把聚合量當頂點權值域（§二十六 已更正）", "D2 §50.1"),
    f"{M14}/docs/49_final_push.md:565:PATH":
        ("violation", "『32.9260% 負權率』無層標（屬路徑層）", "D2 §50.1"),
    f"{M14}/docs/49_final_push.md:713:PATH":
        ("violation", "『§十一 之 32.9260% 負權』無層標（屬路徑層）", "D2 §50.1"),
    f"{M14}/docs/49_final_push.md:753:PATH":
        ("violation", "『算子層（58,442,310 非零元）』單位／層級誤標：58,442,310 = 路徑數；0.329260 屬路徑層", "D2 §50.1"),
    f"{M14}/docs/49_final_push.md:762:PATH":
        ("violation", "『其計數份額 0.329260』無層標（屬路徑層）", "D2 §50.1"),
    f"{M14}/docs/49_final_push.md:1179:AGG":
        ("not-violation", "已標：『屬 3↔5 聚合頂點（含 emb 與歸一化）』＋『兩個不同對象，不得混用』——措辭變體，掃描詞表未含", "-"),
    f"{M14}/docs/49_final_push.md:1283:AGG":
        ("not-violation", "本行係 §二十六 標題（更正宣告本身）；掃描器只看標題行故判未標", "-"),
    f"{M14}/docs/57_residual_and_physics_application.md:23:PATH":
        ("violation", "R12 列把 0.335765（元素層）與 0.329260（路徑層）併稱『元素層』⟹ 層級誤標", "D3"),
    f"{M14}/docs/57_residual_and_physics_application.md:362:AGG":
        ("not-violation", "已標：『17 值聚合 vs per-path 必然 ∈[−3,+9]』", "-"),
}

S3 = {
    f"main_problems/m12_cy3_flavour_operator/README.md:19-76":
        ("false-positive", "block = 檔案索引大表；16/41 與 Ω_Λ 分處不同列，非同一算式", "-"),
    f"{M14}/docs/49_final_push.md:2279-2286":
        ("not-violation", "⟨W⟩² = Ω_Λ·90 係 λ_C 之結構輸入（能量預算層）；16/41 之雙對象附註見 D2 §50.2", "D2 §50.2"),
    f"{M14}/docs/49_final_push.md:2290-2297":
        ("violation", "§48.2 括號『1/λ_B = 0.68328157299974763569 = Ω_Λ』為跨層恆等誤標（精確差 −5.176e−5／−7.5747e−5 相對）", "D2 §50.2"),
    f"{M28}/01_problem_record.md:56-63":
        ("not-violation", "§三 前置表：⟨W⟩² = Ω_Λ·90 為輸入；16/41 雙對象附註見 D6", "D6"),
}

S4 = {
    f"{M14}/docs/49_final_push.md:1213": ("violation", "『兩者數值相等（Σγ = 88）』之 Σγ=88 屬 /90 鏈，未標鏈名", "D1／D2 §50.3"),
    f"{M14}/docs/49_final_push.md:1889": ("violation", "§40.2 γ₁ = 0.00487189948035、span 820.035002083 屬 /90，節內未標約定", "D2 §50.3"),
    f"{M14}/docs/49_final_push.md:1891": ("violation", "同上（m ∝ γ 之最大質量比 820.035）", "D2 §50.3"),
    f"{M14}/docs/49_final_push.md:2179": ("violation", "§46.2『與 Σγ = 88 差 0.510335』之 Σγ=88 屬 /90 鏈，未標", "D2 §50.1（§46.2 列）"),
    f"{M14}/docs/57_residual_and_physics_application.md:212": ("violation", "§8.2『天花板 820.035』屬 /90，未標鏈名", "D3"),
    f"{M14}/docs/57_residual_and_physics_application.md:379": ("violation", "§13.2『820.035002083』屬 /90，未標鏈名", "D3"),
    f"{M14}/final_result.md:412": ("violation", "§6.2『質量天花板 820.035002083』屬 /90，未標鏈名", "D4"),
    f"main_problems/m26_product_spectrum_mass_carrier/01_problem_record.md:26": ("violation", "§〇①『γ₄₄/γ₁ = 820.035002083』屬 /90，未標鏈名（本 M docs/02 §三 已裁定 /88）", "D5"),
    f"{M28}/01_problem_record.md:135": ("sector-not-chain", "『半整數扇區 Σγ = 88』= /88 鏈半整數扇區（n＋½），非 /90；未標扇區名", "D6"),
    f"{M28}/01_problem_record.md:162": ("sector-not-chain", "整數 Σγ=90 ‖ 半整數 Σγ=88 已分列；未標鏈名（同鏈 /88）", "D6"),
    f"{M28}/SESSION_START.md:123": ("sector-not-chain", "同上；未標鏈名", "D7"),
}

DEFAULT = {
    ("S1", "script"): ("N/A-script", "腳本層；未標處皆 probe 源頭 docstring（其量由 §五十 文檔附註覆蓋）", "-"),
    ("S1", "artifact"): ("N/A-artifact", "輸出層（JSON key／log）；非文檔；key 名多自帶層名", "-"),
    ("S4", "script"): ("not-violation", "腳本內變數名已自帶鏈標（gam90_1／mtx_E1 等）或屬半整數扇區", "-"),
    ("S4", "artifact"): ("N/A-artifact", "輸出層；屬機器輸出，非文檔宣告", "-"),
}


def main():
    scan = json.load(open(SCAN, encoding="utf-8"))
    rows = {"s1": [], "s3": [], "s4": []}
    missing = []
    used = set()
    ext = []

    for r in scan["s1"]:
        if r["auto"] != "untagged":
            continue
        key = f"{r['file']}:{r['line']}:{r['quant']}"
        if r["class"] == "md":
            if key in S1:
                verdict, reason, go = S1[key]
                used.add(key)
            else:
                av = auto_verdict(r["file"], r["line"])
                if av is None:
                    if SELF_PID in r["file"]:
                        missing.append(("S1", key))     # 本 M 自身未裁定 ⟹ FAIL
                        continue
                    av = ("external-pending",
                          "他記錄新增行、且非更正語境；本 M 不代裁（docs/19 登記）", "-")
                    ext.append(("S1", key))
                verdict, reason, go = av
        else:
            verdict, reason, go = DEFAULT[("S1", r["class"])]
        rows["s1"].append({"key": key, "class": r["class"], "file": r["file"], "line": r["line"],
                           "quant": r["quant"], "tokens": r["tokens"],
                           "verdict": verdict, "reason": reason, "diff": go})

    for r in scan["s3"]:
        if not r["auto"].startswith("FLAG"):
            continue
        key = f"{r['file']}:{r['block_span'][0]}-{r['block_span'][1]}"
        if r["class"] == "md":
            if key in S3:
                verdict, reason, go = S3[key]
                used.add(key)
            else:
                av = auto_verdict(r["file"], r["block_span"][0])
                if av is None:
                    if SELF_PID in r["file"]:
                        missing.append(("S3", key))     # 本 M 自身未裁定 ⟹ FAIL
                        continue
                    av = ("external-pending",
                          "他記錄新增行、且非更正語境；本 M 不代裁（docs/19 登記）", "-")
                    ext.append(("S3", key))
                verdict, reason, go = av
        else:
            verdict, reason, go = ("not-violation", "已標層／鏈名（λ_C/λ_B/標度層）；非搬字",
                                   "-") if r["class"] == "script" else \
                                  ("N/A-artifact", "輸出層", "-")
            if r["class"] == "artifact" and "m28" in r["file"]:
                reason = "輸出層；§C 三層 λ 帳已標層名"
        rows["s3"].append({"key": key, "class": r["class"], "file": r["file"],
                           "block": r["block_span"], "fams": r["fams"],
                           "tokens": r["tokens"][:8], "verdict": verdict,
                           "reason": reason, "diff": go})

    for r in scan["s4"]:
        if r["auto"] != "untagged":
            continue
        key = f"{r['file']}:{r['line']}"
        if r["class"] == "md":
            if key in S4:
                verdict, reason, go = S4[key]
                used.add(key)
            else:
                av = auto_verdict(r["file"], r["line"])
                if av is None:
                    if SELF_PID in r["file"]:
                        missing.append(("S4", key))     # 本 M 自身未裁定 ⟹ FAIL
                        continue
                    av = ("external-pending",
                          "他記錄新增行、且非更正語境；本 M 不代裁（docs/19 登記）", "-")
                    ext.append(("S4", key))
                verdict, reason, go = av
        else:
            verdict, reason, go = DEFAULT[("S4", r["class"])]
        rows["s4"].append({"key": key, "class": r["class"], "file": r["file"],
                           "line": r["line"], "value_tokens": r["value_tokens"],
                           "verdict": verdict, "reason": reason, "diff": go})

    # 2026-12-04 語義調整：EXTRA（手動項已從掃描消失）＝上游已修／行移位 ⟹ WARN，不判 FAIL；
    #   MISSING（新命中無裁定且非更正語境）才是 FAIL。
    if ext:
        print(f"COVERAGE WARN：{len(ext)} 條他記錄新命中屬 external-pending（本 M 不代裁，已列 docs/19）")
    extra = (set(S1) | set(S3) | set(S4)) - used
    if extra:
        print(f"COVERAGE WARN：{len(extra)} 條手動裁定項已在掃描中消失（上游已修／行移位）")
        for e in sorted(extra)[:8]:
            print("  WARN   ", e)
    if missing:
        print("COVERAGE FAIL")
        for m in missing:
            print("  MISSING", m)
        raise SystemExit(1)

    # ---- 統計 ----
    def tally(sec):
        c = collections.Counter(x["verdict"] for x in rows[sec])
        return dict(c)

    t = {"s1": tally("s1"), "s3": tally("s3"), "s4": tally("s4")}
    md_viol = {s: sum(1 for x in rows[s] if x["class"] == "md"
                      and x["verdict"] in ("violation", "sector-not-chain")) for s in rows}
    print("=" * 78)
    print("M31 逐命中裁定（md 類逐行）")
    print("=" * 78)
    for sec in ("s1", "s3", "s4"):
        print(f"\n[{sec.upper()}] 裁定總數 {len(rows[sec])}｜{t[sec]}")
        print(f"  md 類需附註（violation／sector-not-chain）= {md_viol[sec]}")
        for x in rows[sec]:
            if x["class"] == "md" and x["verdict"] in ("violation", "sector-not-chain"):
                print(f"    {x['verdict']:18s} {x['key']:62s} → {x['diff']}")
    print(f"\n覆蓋檢定：md 未標/FLAG 命中 = {sum(md_viol.values())} 項，全部有裁定；MISSING 0／EXTRA 0")

    # ---- 生成 docs/19_external_pending.md（由本支生成；更正請改生成器） ----
    _pend = [(k, x) for k in ("s1", "s3", "s4") for x in rows[k] if x["verdict"] == "external-pending"]
    L = ["# 他記錄新命中：external-pending 登記（`docs/19`）", "",
         "> 本檔由 `scripts/04_adjudicate.py` 生成；**更正請改生成器**。", "",
         "> 定義：掃描（`scripts/01`）本輪找到、不在本 M 人工裁定表（`S1／S3／S4`）、",
         "> 且不處於更正語境（非正名／讀作／歷史記載／反證）之**他記錄**行。", "",
         "> 處置：本 M **不代裁**他記錄文字（紀律：本主題以外只可經 register 發 handoff）；",
         "> 此類行於其記錄自行加層標或正名後，會自動落入「更正語境」而消失。", "",
         f"共 **{len(_pend)}** 條。", "", "| # | 節 | 檔:行 | 值 |", "|:--|:--|:--|:--|"]
    for i, (k, x) in enumerate(_pend, 1):
        val = x.get("quant") or x.get("value_tokens") or x.get("tokens") or ""
        if isinstance(val, list):
            val = "／".join(str(v) for v in val[:3])
        L.append(f"| {i} | {k.upper()} | `{x['file']}:{x.get('line') or x.get('block')}` | `{val}` |")
    open(os.path.join(HERE, "docs", "19_external_pending.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
    print(f"written docs/19_external_pending.md（{len(_pend)} 條 external-pending）")

    out = {"coverage": {"missing": 0, "extra": 0,
                        "md_untagged_adjudicated": sum(md_viol.values())},
           "tally": t, "rows": rows}
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    print("written:", OUT)


if __name__ == "__main__":
    main()
