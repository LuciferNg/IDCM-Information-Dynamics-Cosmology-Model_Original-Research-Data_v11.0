#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M31 scripts/22 — S20：註冊表驅動之賦值檢查（S15 之泛化版）

S15 只硬編碼 5 組符號；本腳本改為【查 data/21_symbol_domain.json】⟹ 一次覆蓋 14 個符號，
且分類為四態：canon（正典）／alt（合法替代，須有條件）／forbidden（禁用 → 缺陷）／unknown（未註冊）。

三類結構性 FP 之處理（S18 教訓）：
  ① 條件式定理：行內含「時／若／定理／條件」且該值屬 alt ⟹ 歸 alt，不計缺陷
  ② 已判死分支：行內含「失敗／撤回／否證／作廢／禁」⟹ 歸 refuted_mention，不計缺陷
  ③ 除數誤配：符號前一字元為「/」或「（」內為分母 ⟹ 跳過

輸出：data/22_s20_registry_check.json｜data/22_s20_history.jsonl
"""
import collections
import datetime
import json
import os
import sys
import re

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _cov import covered  # 更正語境判別（正名／讀作／歷史記載／原文不動…）
ROOT = os.path.join("/home/wsl/Projects/IDCM-Original", "IDCM-v11.0--Reality-Architecture")
SELF = "main_problems/m31_record_layer_audit/"
REG = os.path.join(HERE, "data", "21_symbol_domain.json")
OUT = os.path.join(HERE, "data", "22_s20_registry_check.json")
HIST = os.path.join(HERE, "data", "22_s20_history.jsonl")

PAT = {
    "N": r"(?<![A-Za-z0-9_/])N\s*[=＝]\s*(-?\d+(?:\.\d+)?)",
    "N_d": r"(?<![A-Za-z0-9_/])N_?d\s*[=＝]\s*(-?\d+(?:\.\d+)?)",
    "Sigma_gamma": r"(?:Σγ|Σ_gamma)\s*[=＝]\s*(-?\d+(?:\.\d+)?)",
    "Sigma_gamma_odd": r"Σγ_?odd\s*[=＝]\s*(-?\d+(?:\.\d+)?)",
    "gamma_max": r"γ_?max\s*[=＝]\s*(-?\d+(?:\.\d+)?)",
    "h11": r"(?<![A-Za-z0-9_/])h11\s*[=＝]\s*(-?\d+(?:\.\d+)?)",
    "h21": r"(?<![A-Za-z0-9_/])h21\s*[=＝]\s*(-?\d+(?:\.\d+)?)",
    "N_gen": r"N_?gen\s*[=＝]\s*(-?\d+(?:\.\d+)?)",
    "N_q": r"N_?q\s*[=＝]\s*(-?\d+(?:\.\d+)?)",
    "L9": r"(?<![A-Za-z0-9_/])L9\s*[=＝]\s*(-?\d+(?:\.\d+)?)",
    "L7": r"(?<![A-Za-z0-9_/])L7\s*[=＝]\s*(-?\d+(?:\.\d+)?)",
    "E_6": r"E_6\s*[=＝]\s*([−+-]?\d+(?:\.\d+)?)",
    "E_7": r"E_7\s*[=＝]\s*([−+-]?\d+(?:\.\d+)?)",
    "m_h": r"m_h\s*[=＝]\s*([−+-]?\d+(?:\.\d+)?)",
    # ---- S31：λ 三層 ／ Ω 三份額（分數容許）----
    "λ_C": r"λ_?\{?C\}?\s*[=＝]\s*([−+-]?\d+(?:\.\d+)?(?:/\d+)?)",
    "λ_B": r"λ_?\{?B\}?\s*[=＝]\s*([−+-]?\d+(?:\.\d+)?(?:/\d+)?)",
    "λ_P": r"λ_?\{?P\}?\s*[=＝]\s*([−+-]?\d+(?:\.\d+)?(?:/\d+)?)",
    "Ω_b": r"Ω_?\{?b\}?\s*[=＝]\s*([−+-]?\d+(?:\.\d+)?(?:/\d+)?)",
    "Ω_DM": r"Ω_?\{?DM\}?\s*[=＝]\s*([−+-]?\d+(?:\.\d+)?(?:/\d+)?)",
    "Ω_Λ": r"Ω_?\{?Λ\}?\s*[=＝]\s*([−+-]?\d+(?:\.\d+)?(?:/\d+)?)",
}
NEGCTX = re.compile(r"失敗|撤回|否證|作廢|禁|已排除|不成立|錯|誤|更正|讀作|已改|補正|崩|不可達")
CONDCTX = re.compile(r"時|若|定理|條件|情形|case")


def fnum(s):
    s = s.replace("−", "-").replace("＋", "+").replace(" ", "")
    if "/" in s:
        a, b = s.split("/", 1)
        try:
            return float(a) / float(b)
        except ZeroDivisionError:
            print(f"[SKIP] 零分母捕獲：{s!r}（多為排版碎片，非賦值）")
            return float("nan")
    return float(s.replace("+", ""))


def close(a, b):
    if a == b:
        return True
    d = max(abs(a), abs(b), 1.0)
    return abs(a - b) / d < 1e-6


def main():
    reg = json.load(open(REG, encoding="utf-8"))["symbols"]
    stat = collections.defaultdict(lambda: collections.Counter())
    hits = collections.defaultdict(lambda: collections.defaultdict(list))
    files = 0
    for dp, dn, fn in os.walk(ROOT):
        dn[:] = [d for d in dn if d not in (".git", "_backup")]
        for f in fn:
            if not (f.endswith(".md") or f.endswith(".py")):
                continue
            p = os.path.join(dp, f)
            rel = os.path.relpath(p, ROOT)
            if rel.startswith(SELF):
                continue
            files += 1
            try:
                lines = open(p, encoding="utf-8", errors="replace").read().split("\n")
            except OSError:
                continue
            for i, ln in enumerate(lines):
                for sym, pat in PAT.items():
                    if sym not in reg:
                        continue
                    e = reg[sym]
                    if e.get("scan") != "strict":
                        stat[sym]["skipped_not_scanable"] += 1
                        continue
                    for m in re.finditer(pat, ln):
                        raw = m.group(1)
                        # ⑨ 比值表：`Ω_b : Ω_DM : Ω_Λ = 3 : 16 : 41` ⟹ 非賦值
                        if re.search(r"[:：]\s*Ω", ln):
                            continue
                        # ④ 複合式誤配：數值後緊接字母／運算子（如 `Σγ = 2N_c + μ²`、`B·N_gen = 12`）
                        UNIT = re.compile(r"(MeV|GeV|TeV|keV|eV|fm|Mpc|Gyr|K\b|%|s\b|Hz)")
                        tail = ln[m.end(1):m.end(1) + 4].lstrip()
                        if tail and (tail[0] in "·×+−-*/^_（(√∛∑⟨%％"):
                            continue
                        if tail and tail[0].isalpha() and not UNIT.match(tail):
                            continue
                        # ⑤ 非左端運算元：符號前 3 字內有運算子（如 `Σγ − N_gen = 87`）
                        pre = ln[max(0, m.start() - 3):m.start()]
                        if any(ch in pre for ch in "−-+·×/^"):
                            continue
                        # ⑥ 係數前綴：符號前一字為數字（如 `2Σγ = 180` ⟹ Σγ = 90）
                        j2 = m.start() - 1
                        if j2 >= 0 and ln[j2].isdigit():
                            continue
                        # ⑦ 元組解包：捕獲值後接「, 數」（如 `B, Nd = 4, 44`）
                        after = ln[m.end():m.end() + 12]
                        if re.match(r"\s*,\s*-?\d", after):
                            continue
                        # ⑧ 範圍：值後接 `..` 或 `–`（如 `N_d=40..49`）
                        if re.match(r"\s*(?:\.\.|–|~|…|至|到)", after):
                            continue
                        # ③ 除數誤配：符號前（跳空白）為 / ／ ÷
                        j = m.start() - 1
                        if j >= 0 and ln[j] in "/／÷":
                            continue
                        pre_s = ln[:m.start()].rstrip()
                        if pre_s[-1:] in ("/", "／", "÷"):
                            continue
                        v = fnum(raw)
                        if v != v:            # NaN ⟹ 零分母碎片，直接跳過（不計入任何態）
                            continue
                        kind = "unknown"
                        if close(v, fnum(e["canon"])):
                            kind = "canon"
                        elif any(close(v, fnum(a["value"])) and
                                 (("requires_cue" not in a) or re.search(a["requires_cue"], ln))
                                 for a in e["alternates"]):
                            kind = "alt"
                        elif any(close(v, fnum(b["value"])) for b in e["forbidden"]):
                            kind = "forbidden"
                        elif any(close(v, fnum(c)) for c in e.get("collision_values", [])):
                            kind = "collision"   # 同符號不同量（已判定，非缺陷）
                        # ①② 上下文降級（含 unknown：否定語境屬「提及」而非「主張」）
                        if kind in ("alt", "forbidden", "unknown") and NEGCTX.search(ln):
                            kind = "refuted_mention"
                        elif kind == "alt" and CONDCTX.search(ln):
                            kind = "alt_conditional"
                        # ★ 覆蓋判別（2026-12-04）：上游正名節必然引用舊值 ⟹ 引述非缺陷
                        if kind in ("forbidden", "unknown") and covered(lines, i):
                            stat[sym]["covered_mention"] += 1
                        else:
                            stat[sym][kind] += 1
                        if kind in ("forbidden", "unknown") and len(hits[sym][kind]) < 40:
                            hits[sym][kind].append({"file": rel, "line": i + 1,
                                                    "value": raw, "text": ln.strip()[:150]})
    print("=" * 80)
    print("M31 S20 — 註冊表驅動之賦值檢查（14 符號）")
    print("=" * 80)
    print(f"掃描檔 = {files}\n")
    print(f"{'符號':16s} {'canon':>6s} {'alt':>5s} {'altcond':>8s} {'refuted':>8s} {'FORBID':>7s} {'unk':>5s}")
    tot_f = tot_u = tot_c = 0
    for sym in PAT:
        c = stat[sym]
        if not c:
            continue
        tot_f += c["forbidden"]
        tot_u += c["unknown"]
        tot_c += c["covered_mention"]
        print(f"{sym:16s} {c['canon']:6d} {c['alt']:5d} {c['alt_conditional']:8d} "
              f"{c['refuted_mention']:8d} {c['forbidden']:7d} {c['unknown']:5d}")
    print(f"\n合計：forbidden {tot_f}｜unknown {tot_u}｜已覆蓋引述 {tot_c}（正名／讀作／歷史記載語境）")
    for sym in hits:
        for kind in ("forbidden", "unknown"):
            if hits[sym].get(kind):
                print(f"\n[{sym} / {kind}] {len(hits[sym][kind])} 例：")
                for h in hits[sym][kind][:4]:
                    print(f"   {h['file']}:{h['line']}  {h['value']}  {h['text'][:110]}")
    json.dump({"files": files,
               "stat": {k: dict(v) for k, v in stat.items()},
               "hits": {k: {kk: vv for kk, vv in v.items()} for k, v in hits.items()},
               "total_forbidden": tot_f, "total_unknown": tot_u,
               "total_covered_mention": tot_c},
              open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    with open(HIST, "a", encoding="utf-8") as fh:
        fh.write(json.dumps({"ts": datetime.datetime.now().astimezone().isoformat(timespec="seconds"),
                             "files": files, "forbidden": tot_f, "unknown": tot_u},
                            ensure_ascii=False) + "\n")
    print("\nwritten:", OUT)


if __name__ == "__main__":
    main()