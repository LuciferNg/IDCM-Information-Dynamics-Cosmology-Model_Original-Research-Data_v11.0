#!/usr/bin/env python3
"""γ 族全掃（參數化譜之同類錯）：半角／錯因子在 M1 全部腳本中有無第二例
—— data/67_spectrum_family_sweep.json

背景
    scripts/00 曾有 `2 - 2cos(nπ/N)`（半角）之錯，令 spectrum(88) 之 Σγ = 32.98341 ≠ 90。
    本支對 scripts/ 與 scripts/oneoff/ 全部 .py 作機器掃描：
      ① 抽出所有 γ 式（cos／sin 含 π 之除式）
      ② 形狀分類：OK-DOUBLE（2−2cos(2πn/·)）｜OK-SIN（4sin²(πn/·)）｜OK-SIN-GEN（B·sin²(πn/2N)）
                  ｜BAD-HALF（2−2cos(πn/·)，即 4sin²(πn/2N) 之半角錯）
      ③ 逐式數值評估（n = 1,7,22,44 與 Σ_{1..44}）與 canon γ_n = 4sin²(nπ/88) 比對
      ④ 報告「參數化族但無正典點回歸閘」之腳本
"""
import json
import os

from mpmath import mp, mpf, cos, sin, pi, nstr

mp.dps = 40
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE) if os.path.basename(HERE) == "oneoff" else HERE
if not os.path.isdir(os.path.join(ROOT, "data")):
    ROOT = os.path.dirname(ROOT)
SC = os.path.join(ROOT, "scripts")

CANON = {n: 4 * sin(mpf(n) * pi / 88) ** 2 for n in range(1, 45)}
CANON_SUM = sum(CANON.values())

MARKERS = ("2 - 2 * cos", "2-2*cos", "4 * sin", "4*sin", "B * sin", "B*sin", "Bc * sin", "Bc*sin")


def take_expr(line, start):
    """由 start（已定位於標記）起，取至對應右括號（含 **2 尾巴）"""
    i = line.find("(", start)
    if i < 0:
        return None
    depth, j = 0, i
    while j < len(line):
        if line[j] == "(":
            depth += 1
        elif line[j] == ")":
            depth -= 1
            if depth == 0:
                break
        j += 1
    expr = line[start:j + 1]
    tail = line[j + 1:j + 8].replace(" ", "")
    if tail.startswith("**2"):
        expr += "**2"
    return expr


def classify(expr, dev):
    """以**數值**判類（文字形狀只作標籤）：dev ≈ 0 ⟹ 正典；dev ≈ 1 ⟹ 半角錯；
    式內無 n ⟹ 常數閘（如 γ₁ 檢查），非族生成器"""
    if "n" not in expr.replace("sin", "").replace("cos", ""):
        return "CONST-GATE"
    if dev is None:
        return "UNPARSED"
    if dev < mpf("1e-30"):
        e = expr.replace(" ", "")
        if e.startswith("2-2*cos"):
            return "OK-DOUBLE"
        if e.startswith("4*sin"):
            return "OK-SIN"
        return "OK-SIN-GEN" if (e.startswith("B*sin") or e.startswith("Bc*sin")) else "OK-OTHER"
    if mpf("0.4") < dev < mpf("1.6"):
        return "HALF-ANGLE"
    return "OTHER-DEV"


def evaluate(expr):
    """canon 參數評估：N=88、ND=44、B=Bc=4"""
    env = {"cos": cos, "sin": sin, "pi": pi, "mpf": mpf,
           "N": mpf(88), "NN": mpf(88), "ND": mpf(44), "B": mpf(4), "Bc": mpf(4)}
    core = expr.replace("mp.", "").replace("mpmath.", "")
    try:
        vals = {n: mpf(eval(core, {"__builtins__": {}}, dict(env, n=mpf(n)))) for n in (1, 7, 22, 44)}
        tot = sum(mpf(eval(core, {"__builtins__": {}}, dict(env, n=mpf(m)))) for m in range(1, 45))
    except Exception:
        return None, None
    return vals, tot


rows, bad, no_gate = [], [], []
files = []
for sub in (SC, os.path.join(SC, "oneoff")):
    for fn in sorted(os.listdir(sub)):
        if fn.endswith(".py"):
            files.append(os.path.join(sub, fn))

for path in files:
    rel = os.path.relpath(path, ROOT)
    txt = open(path, encoding="utf-8").read()
    parametrized = ("/ N" in txt) or ("/N" in txt) or ("/ (2 * ND)" in txt)
    has_gate = (("spectrum88_equals_canon" in txt) or ("spectrum88_sum90" in txt)
                or ("正典點回歸閘" in txt) or ("canon gate" in txt))
    for idx, line in enumerate(txt.splitlines(), 1):
        for mk in MARKERS:
            p = line.find(mk)
            if p < 0:
                continue
            expr = take_expr(line, p)
            if not expr:
                continue
            vals, tot = evaluate(expr)
            dev = max(abs(vals[n] - CANON[n]) for n in (1, 7, 22, 44)) if vals else None
            cls = classify(expr, dev)
            intentional = ("_wrong_sum" in line) or ("wrong_spectrum" in line)
            rec = {"file": rel, "line": idx, "class": cls, "expr": expr[:70],
                   "intentional_wrong_signature": bool(intentional),
                   "max_dev_vs_canon": nstr(dev, 4) if dev is not None else None,
                   "sum_gamma": nstr(tot, 8) if tot is not None else None}
            rows.append(rec)
            if not intentional and cls in ("HALF-ANGLE", "OTHER-DEV", "UNPARSED"):
                bad.append(rec)
            break
    if parametrized and not has_gate:
        no_gate.append(rel)

from collections import Counter
print(f"[INFO] 掃 {len(files)} 檔、{len(rows)} 個 γ 式；分類 {dict(Counter(r['class'] for r in rows))}")
for r in rows:
    print(f"  {r['class']:<11} {r['file']}:{r['line']:<4} dev={r['max_dev_vs_canon']}  Σγ={r['sum_gamma']}")
print(f"[INFO] 偏離 canon 者：{len(bad)}")
for r in bad:
    print("  [BAD]", r)
print(f"[INFO] 參數化族而無 canon 回歸閘：{len(no_gate)} → {no_gate}")

out = {
    "kind": "spectrum_family_sweep",
    "question": "γ 族之半角／錯因子錯在 M1 全部腳本中有無第二例",
    "canon": "γ_n = 4sin²(nπ/88)",
    "canon_sum_gamma": nstr(CANON_SUM, 8),
    "n_files": len(files), "n_exprs": len(rows),
    "by_class": dict(Counter(r["class"] for r in rows)),
    "rows": rows, "deviations": bad,
    "parametrized_without_canon_gate": no_gate,
    "n_dev": len(bad), "n_no_gate": len(no_gate),
}
with open(os.path.join(ROOT, "data", "67_spectrum_family_sweep.json"), "w", encoding="utf-8") as fh:
    json.dump(out, fh, ensure_ascii=False, indent=1)
print(f"RESULT 偏離 {len(bad)}｜無閘 {len(no_gate)}")
raise SystemExit(0 if len(bad) == 0 else 1)
