#!/usr/bin/env python3
"""
M50 scripts/58 — ③ 文檔數字漂移 ＋ 引用斷鏈審計
判準（見 docs/111 §③；與本輪八步記錄同檔，凍結序在腳本內）：
  L 類：文檔內所引 docs/NN_*.md｜scripts/NN_*.py｜data/NN_*.json 必須存在
        ★ R56 起 ALIAS 清零：data 檔名一律 = 腳本 basename（不再有短名例外）
  N 類：docs/96..110（審計域）內【高精度數字】（小數 ≥6 位 或 科學記數）
        必須能喺 data/*.json ＋ logs/*.txt 之聯集中找到（逐 string 搜）
        ⟹ 找唔到者 = 疑似漂移，逐條列出（可人工裁為「派生百分比」）
輸出：data/58_drift_audit.json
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


ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)

docs = sorted(glob.glob("docs/*.md")) + ["01_problem_record.md", "README.md",
                                         "final_result.md", "SESSION_START.md"]
docs = [d for d in docs if os.path.exists(d)]
print(f"掃 {len(docs)} 個文檔")

print()
print("=" * 88)
print("§L  引用斷鏈")
print("=" * 88)
REF = re.compile(r"(?<![\w./-])(?:docs|scripts|data)/([A-Za-z0-9_]+\.(?:md|py|json))")
missing, nref = [], 0
for d in docs:
    txt = io.open(d, encoding="utf-8", errors="ignore").read()
    for m in REF.finditer(txt):
        fn = m.group(1)
        nref += 1
        for base in ("docs", "scripts", "data"):
            p = os.path.join(base, fn)
            if os.path.exists(p):
                break
        else:
            missing.append((d, fn))
print(f"  引用總數 = {nref}｜斷鏈 = {len(missing)}")
for d, fn in missing[:20]:
    print(f"    ✗ {d} → {fn}")
gate("L1.1 ★ 引用斷鏈 = 0", len(missing) == 0, f"{len(missing)}")

# ★ R56：L1.2 由「ALIAS 例外容許」反轉為「stem 全對齊」——ALIAS 清零之證明閘
mis = []
for p in sorted(glob.glob("data/*.json") + glob.glob("data/*.txt")):
    stem = os.path.splitext(os.path.basename(p))[0]
    if not os.path.exists(os.path.join("scripts", stem + ".py")):
        mis.append(stem)
print(f"  data 檔 {len(glob.glob('data/*.json')) + len(glob.glob('data/*.txt'))} 個｜stem 未對齊 = {len(mis)}"
      + (f" ⟹ {mis}" if mis else ""))
gate("L1.2 ★ data stem 全對齊 scripts/<stem>.py（ALIAS 已清零）", len(mis) == 0, f"{len(mis)}")

print()
print("=" * 88)
print("§N  高精度數字漂移（docs/96..110）")
print("=" * 88)
corpus = []
# ★R72：排除審計自身之 run 檔（logs/audit_8step_run*.txt）—— 否則每輪新增審計輸出入 corpus，
#        令 data/58 之計數隨輪變動 ⟹ audit --compare-dir 永遠差一輪（docs/137）
for f in (glob.glob("data/*.json") + glob.glob("data/*.txt")
          + [p for p in glob.glob("logs/*.txt") if "audit_8step_run" not in os.path.basename(p)]):
    try:
        corpus.append(io.open(f, encoding="utf-8", errors="ignore").read())
    except Exception:
        pass
CORP = "\n".join(corpus)
print(f"  證據聯集：{len(corpus)} 檔／{len(CORP)} 字元")

NUM = re.compile(r"\d+\.\d{6,}|\d\.\d{3,}e[−-]\d+")
targets = []
for d in docs:
    m = re.match(r"docs/(\d+)_", d)
    if not m or int(m.group(1)) < 96:
        continue
    txt = io.open(d, encoding="utf-8", errors="ignore").read()
    for mo in NUM.finditer(txt):
        tok = mo.group(0)
        ctx = txt[max(0, mo.start() - 40):mo.end() + 10].replace("\n", " ")
        targets.append((d, tok, ctx))
print(f"  高精度數字 = {len(targets)} 條")

# 逐條核：① 原樣字串 ② 依有效位數之相對容差（5 位有效 ⟹ tol 5e−5）比對證據聯集之全部浮點
FNUM = re.compile(r"-?\d+(?:\.\d+)?(?:e[-−]?\d+)?")
corpus_vals = []
for tok in FNUM.findall(CORP):
    try:
        corpus_vals.append(abs(float(tok.replace("−", "-"))))
    except Exception:
        pass
print(f"  證據聯集浮點數 = {len(corpus_vals)}")


def sigdigits(s):
    d = re.sub(r"[eE].*$", "", s).replace("-", "").replace("−", "").replace(".", "")
    d = d.lstrip("0")
    return max(1, len(d))


def match_num(tok):
    v = abs(float(tok.replace("−", "-")))
    if v == 0:
        return True
    tol = 0.5 * 10 ** (1 - sigdigits(tok))
    for c in corpus_vals:
        if abs(c - v) <= tol * v:
            return True
    return False


def variants(t):
    return {t, t.replace("−", "-"), t.replace("-", "−")}


unmatched = []
for d, tok, ctx in targets:
    if any(v in CORP for v in variants(tok)):
        continue
    if match_num(tok):
        continue
    unmatched.append((d, tok, ctx))
print(f"  聯集中找不到 = {len(unmatched)} 條")
for d, tok, ctx in unmatched[:25]:
    print(f"    ? {d}: {tok}")
    print(f"        …{ctx}…")
gate("N1.1 ★ 高精度數字未命中 ≤ 8（其餘逐條列出待人工裁）", len(unmatched) <= 8, f"{len(unmatched)}")

print()
print("=" * 88)
print("§判詞")
print("=" * 88)
print(f"  斷鏈 {len(missing)}｜stem 未對齊 {len(mis)}｜高精度數字 {len(targets)}｜未命中 {len(unmatched)}")
print("  ※ 未命中者若屬『派生百分比／四捨五入顯示』，於 docs/111 逐條標註；其餘須修檔")
print()
print("=" * 88)
print(f"TOTAL: {'PASS' if ok else 'FAIL'}")
print("=" * 88)

out = {"schema": "m50/58_drift_and_link_audit",
       "docs_scanned": len(docs), "refs": nref, "broken_refs": [{"doc": d, "ref": f} for d, f in missing],
       "stem_misaligned": mis,
       "numeric_targets": len(targets), "numeric_unmatched": [{"doc": d, "token": t, "ctx": c}
                                                             for d, t, c in unmatched],
       "total": "PASS" if ok else "FAIL"}
with open("data/58_drift_and_link_audit.json", "w") as fh:
    json.dump(out, fh, indent=1, ensure_ascii=False)
print("data/58_drift_and_link_audit.json written")
raise SystemExit(0 if ok else 1)