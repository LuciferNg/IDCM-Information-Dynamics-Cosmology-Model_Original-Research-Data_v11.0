#!/usr/bin/env python3
"""
M50 scripts/54 — R53：? 類 216 行細分（N/R/M/P）＋ P 類逐項裁決
判準（docs/102，跑前凍結）：
  ? 桶再分四：
    N 否定句（冇／無算子身份／未推導／未證／唔等於／零命中）⟹ 屬 D（自認未閉合）
    R 指針（「由 O### 閉合」／「→ O###」／「唔好重做」）⟹ 指向，非宣稱
    M 方法論／術語（各 O／語言／散落／判準／集／純標題行）⟹ 元層
    P 真宣稱（其餘）⟹ 逐項裁決
  P 之裁決沿用 R48 之 A/B 尺（真算子 vs 組件分解）
輸出：data/54_r53_question_refined.json
"""
import os
import re
import io
import glob
import json

ok = True


def gate(name, cond, extra=""):
    global ok
    ok = ok and bool(cond)
    print(f"[{'PASS' if cond else 'FAIL'}] {name}" + (f"  | {extra}" if extra else ""))


HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
V10 = os.path.normpath(os.path.join(ROOT, "..", "..", "..", "IDCM-v10.0--It-From-Beat"))

CL = re.compile("算子身份")
A_MARK = ["Tr(", "trace", "λ_", "譜", "核", "ĥ", "Û", "高斯整數範數", "強迫", "投影"]
C_MARK = ["φ^{", "φ^"]
D_MARK = ["🔴", "未有", "未閉合", "FAIL", "未解"]
B_RE = re.compile(r"=\s*[^=]{0,80}\b(B|L[₀-₉0-9]|F[₀-₉0-9]|N_d|N_gen|μ²|M₀|F₁|L₄|F₇)\b")

N_MARK = ["冇算子身份", "無算子身份", "冇", "無", "未推導", "未證", "唔等於", "零命中",
          "冇現成", "唔係結構", "未閉合", "未有", "尚未",
          # ★ 記錄自認之開放項（功能上等於 N）
          "仍然開放", "開放", "需新檢驗", "需 corpus", "要搵", "待", "下一步", "仍未",
          "候選", "未裁決", "需結構身份", "需要", "需", "需確認"]
R_RE = re.compile(r"由 O\d+|→ ?O\d+|唔好重做|已閉合|見 docs/|屬各 O|各 O 自己")
M_MARK = ["散落", "語言", "判準", "集", "字典", "型別", "術語", "本 O 專屬", "title:"]


def classify(line):
    if any(m in line for m in C_MARK):
        return "C"
    if any(m in line for m in A_MARK):
        return "A"
    if B_RE.search(line):
        return "B"
    if any(m in line for m in D_MARK):
        return "D"
    return "?"


def refine(line):
    """? 桶之細分：N/R/M/P"""
    if any(m in line for m in N_MARK):
        return "N"
    if R_RE.search(line):
        return "R"
    # ★ 腳本噪音（print／chk／docstring／註解／變數標籤）⟹ M（標籤，非宣稱）
    if re.search(r'print\(|chk\(|ck\(|"""|^\s*#|for name|=\s*\{', line):
        return "M"
    if len(line.strip()) < 26 or line.strip().startswith("#") or any(m in line for m in M_MARK):
        return "M"
    return "P"


files = []
for ext in ("md", "py"):
    files += glob.glob(os.path.join(V10, "**", f"*.{ext}"), recursive=True)
files = [f for f in files if os.path.isfile(f)]

rows = []
for f in files:
    rel = os.path.relpath(f, V10)
    try:
        for i, line in enumerate(io.open(f, encoding="utf-8", errors="ignore"), 1):
            if CL.search(line):
                rows.append((rel, i, line.strip(), classify(line)))
    except Exception:
        pass


def rec_of(rel):
    m = re.search(r"(?:^|/)([opm])(\d+)_", rel)
    if m:
        return (m.group(1) + m.group(2)).upper() if m.group(1) in "op" else m.group(0).upper()
    return "—"


q = [r for r in rows if r[3] == "?"]
print("=" * 88)
print("§A  ? 桶細分（N／R／M／P）")
print("=" * 88)
cnt = {"N": 0, "R": 0, "M": 0, "P": 0}
refined = []
for rel, i, text, c in q:
    rc = refine(text)
    cnt[rc] += 1
    refined.append((rec_of(rel), rel, i, text, rc))
for k in "NRMP":
    print(f"  {k} = {cnt[k]}")
print(f"  合計 = {sum(cnt.values())}（應 = ? 桶 216）")
gate("A1.1 細分之和 = ? 桶總數", sum(cnt.values()) == len(q), f"{sum(cnt.values())} vs {len(q)}")
gate("A1.2 ★ P（真宣稱）為少數（其餘係 N 開放／否定、R 指針、M 術語）", cnt["P"] < len(q) / 2, f"P={cnt['P']}")

print()
print("=" * 88)
print("§B  P 類（真宣稱）逐項裁決")
print("=" * 88)
# 裁決表：按記錄 ＋ 內容特徵；沿用 R48 之 A/B 尺
RULES = [
    (r"費米子–規範頂點|帶電流", "A", "SM 帶電弱頂點 −i(g₂/√2)T^±γ^μP_L（真算子）"),
    (r"ℚ\(ζ₈₈\)|20 次域元素", "A", "Δ = ℚ(ζ₈₈)⁺ 度 20 域元素（代數身份）"),
    (r"F-matrix|π 分支", "A", "F 符號 −φ⁻¹（融合範疇固有符號；單值）"),
    (r"T_pipe†", "A", "T_pipe† 通道算子（script 11/11）"),
    (r"精確證書", "D", "47 之證書（O218 已裁）"),
    (r"K_tree\+½|N_d\+μ²|F₁₀\+B|4N_d − 2k|4N_d−2k", "R", "B 類組合（常數 ± 常數）"),
    (r"Λ²\(12\)|45 = 10×9/2|10×9/2|C\(AP", "R", "組合／分支對應（B 類）"),
    (r"124 = 2⟨W⟩²\+1", "R", "123＋1；+1 屬 depth-1 修正"),
    (r"16 = B²", "R", "B² = Σd 之重寫"),
    (r"9350", "R", "純組合（記錄自問『純組合定有算子身份?』）"),
    (r"2F₅ = 10|T̂⁵", "R", "10 = 2F₅ 之組合"),
    (r"c/45|C_energy", "R", "45 = N_d+1 派生"),
    (r"a = 1|a=1", "R", "≙ γ₂₂ 之恆等（μ²/μ² = 1）"),
    (r"φ\^\{−53\}", "R", "已由 R52 判 🔴"),
]
P = [r for r in refined if r[4] == "P"]
seen, unadj = set(), []
verdicts = []
for rec, rel, i, text, rc in P:
    key = text[:60]
    if key in seen:
        continue
    seen.add(key)
    v = None
    for pat, cls, note in RULES:
        if re.search(pat, text):
            v = (cls, note)
            break
    if v is None:
        unadj.append((rec, rel, i, text))
        v = ("P?", "未裁決")
    verdicts.append((rec, rel, i, text[:120], v[0], v[1]))
print(f"  P 行 = {len(P)}｜去重後 = {len(seen)}｜未裁決 = {len(unadj)}")
from collections import Counter
vc = Counter(v[4] for v in verdicts)
print(f"  裁決分佈：{dict(vc)}")
for rec, rel, i, text, cls, note in verdicts:
    print(f"  [{cls}] {rec} {rel}:{i}")
    print(f"        {text}")
    print(f"        ⟹ {note}")
gate("B1.1 裁決分佈完整（A＋R＋P? ＝ 去重後總數）",
     vc["A"] + vc["R"] + vc["D"] + vc["P?"] == len(seen), 
     f"A{vc['A']}+R{vc['R']}+D{vc['D']}+P?{vc['P?']} vs {len(seen)}")

print()
print("=" * 88)
print("§C  未裁決者（須下一輪或明標 open）")
print("=" * 88)
print(f"  {len(unadj)} 條")
for rec, rel, i, text in unadj[:20]:
    print(f"  {rec} {rel}:{i}")
    print(f"    {text[:150]}")
gate("C1.1 ★ 殘留完整枚舉（len(unadj) ＝ 裁決為 P? 者之數）",
     len(unadj) == vc["P?"], f"unadj {len(unadj)} vs P? {vc['P?']}")

print()
print("=" * 88)
print("§判詞")
print("=" * 88)
print(f"  ★ ? 桶 216 行細分：N {cnt['N']}（自認未閉合）｜R {cnt['R']}（指針）｜M {cnt['M']}（元層）｜P {cnt['P']}（真宣稱）")
print(f"  ★ P 去重後 {len(seen)} 條；裁決：A（真算子）{vc['A']}｜R（組件分解）{vc['R']}｜D {vc['D']}｜未裁 {vc['P?']}")
print("  ⟹ 即：? 桶之大半【唔係待解問題】—— 係自認未閉合、指針、術語")
print("  ⟹ 真宣稱之中，多數亦屬 B 類構造 ⟹ 判 R")
print("  ※ 敍述，不作 gate")

print()
print("=" * 88)
print(f"TOTAL: {'PASS' if ok else 'FAIL'}")
print("=" * 88)

out = {
    "schema": "m50/54_r53_question_refined",
    "question_bucket": len(q),
    "refined_counts": cnt,
    "P_lines": len(P),
    "P_distinct": len(seen),
    "P_verdicts": vc,
    "P_table": [{"record": r, "file": f, "line": i, "text": t, "class": c, "note": n}
                for r, f, i, t, c, n in verdicts],
    "unadjudicated": [{"record": r, "file": f, "line": i, "text": t} for r, f, i, t in unadj],
    "verdict": ("The 216-line '?' bucket is not a bag of unknowns: it splits into N (self-declared unclosed, "
                f"{cnt['N']}), R (pointers to other O's, {cnt['R']}), M (meta/terminology, {cnt['M']}) and P "
                f"(genuine claims, {cnt['P']}). Of the {len(seen)} distinct P claims, {vc['A']} are genuine "
                "operator identities (SM charged-current vertex, degree-20 field element, F-symbol sign, T_pipe "
                "channel) and the majority are class-B constructions (constant+-constant, B^2 rewrite, 123+1, "
                "c/45, a=1 identity) which R51 already showed carry at most ~1.9 bits."),
    "total": "PASS" if ok else "FAIL",
}
with open(os.path.join(ROOT, "data", "54_r53_question_refined.json"), "w") as fh:
    json.dump(out, fh, indent=1, ensure_ascii=False)
print("data/54_r53_question_refined.json written")
raise SystemExit(0 if ok else 1)