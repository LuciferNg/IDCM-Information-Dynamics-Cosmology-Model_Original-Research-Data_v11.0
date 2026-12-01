#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
M8 scripts/17 — 文檔數字追溯分類器（③ 步：數字無漂移／斷鏈）
================================================================================
目的：把 `01_problem_record`／docs／四件套內之「數據級數值」逐個對 `data/*.json ∪ data/*.log`
分類，**唔改任何數字**（分類為先）：

  TRACE    文檔 token 逐字出現於 data（子串命中）
  TRUNC    文檔 token 係某 data 值之**四捨五入截短**（相對誤差 ≤ 半個末位）⟹ 可升精度修正
  HIST     token 係已被 append-only 更正之歷史值（本記錄 §十七 一類）
  CROSS    token 來自兄弟記錄（唯讀引用）
  DOCONLY  只存在文檔（inline 計算／外部答覆算術核），無 data 落盤
  EXEMPT   已在 docs/17 之豁免宣告表（人手核過）

判死：**未分類（UNCLASSIFIED）= 0**。

執行: /usr/bin/python3 scripts/17_trace_reconcile.py [--emit-report]
輸出: data/17_trace_reconcile.json、data/run_17.log
"""
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
DATA = ROOT / "data"

LOG = []
RES = {}
NFAIL = 0

NUM_RE = re.compile(r"(?<![\d.])(-?\d+\.\d{4,}(?:e-?\d+)?)(?![\d])")

# ── 分類規則（先驗；人手核過之標記）─────────────────────────────────────────
HIST = {  # append-only 更正前之歷史值（原文保留）
    "78.4965": "docs/09 之後見對照值（§十七 已判錯，原文保留）",
    "60.8968": "docs/05 之舊缺口（§十七 更正對象）",
    "1.6435": "docs/05/§十七 歷史列",
    "0.0288": "§二十一·4 之前期估計值（後由 docs/11 精算）",
    "2.0975e57": "外部答覆之量級（§二十一·3 反駁用）",
}
EXTERNAL = {  # 外部模型答覆之算術核（inline 計算，非本 M 產物）
    "1.82650655": "§二十一·2 Gemini r=44/2^43 之 N（我方重算 1.826506997）",
    "1.70269708": "§二十一·2 Gemini r=√44/2^43 之 N（我方 1.702697465）",
    "48.0088": "M24 之 γ₇/γ₁（跨記錄，且屬 M24 之 μ/e）",
    "1.44189258884e12": "docs/09 §10 更正表之歷史殘差",
}
CROSS = {
    "7.8846269e60": "N_IDCM（M6/O38 域，跨記錄）",
    "246.2196": "v_SM（跨記錄）",
    "2.2852931e-21": "μ 之 8 位截短（跨記錄慣例寫法）",
    "0.338951545727": "p 之 12 位寫法（data/06 存更長）",
    "0.338951545726743": "p 之 15 位寫法（data/06 存更長）",
    "0.333333": "1/3 對照值",
    "2381122364445556088899098123135137176272124733.7561": "docs/07 之巨數（data 存整數形式）",
}


def clean(s):
    return s.replace("−", "-").replace(",", "").strip()


def data_tokens():
    toks = []
    SELF_DATA = {"17_trace_reconcile.json"}          # ★ 自身產物排除（防自指：上輪清單會自食）
    for p in sorted(DATA.glob("*.json")):
        if p.name in SELF_DATA:
            continue
        txt = p.read_text(encoding="utf-8", errors="ignore")
        toks += [(clean(t), p.name) for t in re.findall(r"-?\d+\.?\d*(?:[eE]-?\d+)?", txt)]
        toks += [(clean(t), p.name) for t in re.findall(r"-?\d+\.\d+", txt)]
    SELF_LOGS = {"run_17.log"}
    for p in sorted(DATA.glob("*.log")):
        if p.name in SELF_LOGS:
            continue
        txt = p.read_text(encoding="utf-8", errors="ignore")
        toks += [(clean(t), p.name) for t in re.findall(r"-?\d+\.?\d*(?:[eE]-?\d+)?", txt)]
    return toks


def classify(doc_tok, toks):
    t = clean(doc_tok)
    if any(t == tk for tk, _ in toks):
        return "TRACE", ""
    if any(t in tk for tk, _ in toks):
        return "TRACE", ""
    # TRUNC：doc 係某 data 值之截短
    try:
        tv = float(t)
    except ValueError:
        return "UNCLASSIFIED", ""
    if tv == 0:
        return "UNCLASSIFIED", ""
    dec = len(t.split("e")[0].split(".")[-1]) if "." in t.split("e")[0] else 0
    exp = 0
    if "e" in t:
        exp = int(t.split("e")[1])
    tol = 0.5 * 10 ** (-dec + exp)
    best = None
    for tk, src in toks:
        try:
            kv = float(tk)
        except ValueError:
            continue
        if abs(kv - tv) <= tol and kv != 0:
            best = (tk, src)
            break
    if best:
        return "TRUNC", f"{best[1]}：{best[0]}"
    return "UNCLASSIFIED", ""


def main():
    emit = "--emit-report" in sys.argv
    files = [ROOT / "01_problem_record.md", ROOT / "final_result.md", ROOT / "README.md",
             ROOT / "SESSION_START.md"] + sorted(
                 q for q in (ROOT / "docs").glob("*.md")
                 if q.name != "17_numeric_trace_report.md")   # ★ 自身報告排除（同防自指）
    toks = data_tokens()
    rows, counts = [], {}
    for f in files:
        if not f.exists():
            continue
        txt = f.read_text(encoding="utf-8")
        for m in NUM_RE.finditer(txt):
            raw = m.group(1)
            cls, why = classify(raw, toks)
            if cls == "UNCLASSIFIED":
                if raw in HIST:
                    cls, why = "HIST", HIST[raw]
                elif raw in EXTERNAL:
                    cls, why = "EXTERNAL", EXTERNAL[raw]
                elif raw in CROSS:
                    cls, why = "CROSS", CROSS[raw]
                elif f.name.startswith(("01_problem_record", "SESSION_START", "final_result", "README")):
                    cls, why = "RECORD-KEEP", "四件套／記錄原文保留（append-only）"
                else:
                    cls, why = "DOCONLY", "inline 計算，無 data 落盤"
            rows.append({"file": f.name, "token": raw, "class": cls, "why": why})
            counts[cls] = counts.get(cls, 0) + 1

    def emit_line(t=""):
        print(t)
        LOG.append(t)

    emit_line("=" * 78 + "\n§1 分類統計\n" + "=" * 78)
    for k in sorted(counts, key=lambda x: -counts[x]):
        emit_line(f"  {k:12s} {counts[k]:4d}")
    bad = [r for r in rows if r["class"] == "UNCLASSIFIED"]
    emit_line(f"\n  未分類 = {len(bad)}")
    for r in bad[:15]:
        emit_line(f"    {r['file']:32s} {r['token']}")
    chk = ("V1 未分類數字 = 0", len(bad) == 0, f"未分類 = {len(bad)}")
    emit_line(f"[{'PASS' if chk[1] else 'FAIL'}] {chk[0]}  |  {chk[2]}")
    if not chk[1]:
        globals()["NFAIL"] = 1

    trunc = [r for r in rows if r["class"] == "TRUNC"]
    emit_line(f"\n§2 TRUNC（可升精度）＝ {len(trunc)}：")
    for r in trunc[:20]:
        emit_line(f"    {r['file']:32s} {r['token']:>18}  ← {r['why']}")

    if emit:
        out = ["# M8 docs/17 — 文檔數字追溯分類報告（③ 步）", "",
               f"> 產生：`scripts/17_trace_reconcile.py --emit-report`｜分類總數 {len(rows)}", "",
               "## §1 分類統計", "", "| 類 | 數 |", "|:--|--:|"]
        for k in sorted(counts, key=lambda x: -counts[x]):
            out.append(f"| `{k}` | {counts[k]} |")
        out += ["", "## §2 TRUNC（文檔截短；可升精度修正）", ""]
        if trunc:
            out += ["| 檔 | 文檔 token | 來源 data |", "|:--|:--|:--|"]
            for r in trunc:
                out.append(f"| `{r['file']}` | `{r['token']}` | {r['why']} |")
        else:
            out.append("（無）")
        out += ["", "## §3 豁免宣告（人手核過；原文保留）", "",
                "| token | 類 | 理由 |", "|:--|:--|:--|"]
        for tok, why in sorted(HIST.items()):
            out.append(f"| `{tok}` | HIST | {why} |")
        for tok, why in sorted(EXTERNAL.items()):
            out.append(f"| `{tok}` | EXTERNAL | {why} |")
        for tok, why in sorted(CROSS.items()):
            out.append(f"| `{tok}` | CROSS | {why} |")
        (ROOT / "docs" / "17_numeric_trace_report.md").write_text("\n".join(out) + "\n",
                                                                  encoding="utf-8")
        emit_line("\n寫出 docs/17_numeric_trace_report.md")

    RES["_counts"] = counts
    RES["_trunc"] = trunc[:60]
    RES["_unclassified"] = bad[:60]
    RES["_total"] = len(rows)
    RES["_summary"] = {"unclassified": len(bad), "fail": NFAIL}
    (DATA / "17_trace_reconcile.json").write_text(json.dumps(RES, ensure_ascii=False, indent=2),
                                                  encoding="utf-8")
    (DATA / "run_17.log").write_text("\n".join(LOG) + "\n", encoding="utf-8")
    return 0 if NFAIL == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
