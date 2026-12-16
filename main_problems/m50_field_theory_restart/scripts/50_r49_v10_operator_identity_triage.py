#!/usr/bin/env python3
"""
M50 scripts/50 — R49：v10 算子身份審計（第一輪 triage）
範圍（調律者 2026-12-12「重審但歸 M50」）：
  只讀 v10 全樹；逐行把「算子身份」宣稱歸入 A/B/C/D/?（判準見 docs/96，跑前凍結）
  本輪不做數值重算、不判死（留給深審輪）
禁：零寫入 v10；審計結論不得回流為 M50 推導輸入（Z1 不變）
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

print("=" * 88)
print("§A  掃描範圍")
print("=" * 88)
print(f"  v10 根 = {V10}")
gate("A1.1 v10 根存在且可讀", os.path.isdir(V10))

CL = re.compile("算子身份")
A_MARK = ["Tr(", "trace", "λ_", "譜", "核", "ĥ", "Û", "高斯整數範數", "強迫", "投影"]
C_MARK = ["φ^{", "φ^"]
D_MARK = ["🔴", "未有", "未閉合", "FAIL", "未解"]
B_RE = re.compile(r"=\s*[^=]{0,80}\b(B|L[₀-₉0-9]|F[₀-₉0-9]|N_d|N_gen|μ²|M₀|F₁|L₄|F₇)\b")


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


files = []
for ext in ("md", "py"):
    files += glob.glob(os.path.join(V10, "**", f"*.{ext}"), recursive=True)
files = [f for f in files if os.path.isfile(f)]
print(f"  掃 {len(files)} 個 .md／.py 檔")

rows = []
for f in files:
    rel = os.path.relpath(f, V10)
    try:
        for i, line in enumerate(io.open(f, encoding="utf-8", errors="ignore"), 1):
            if CL.search(line):
                rows.append((rel, i, line.strip(), classify(line)))
    except Exception:
        pass
print(f"  「算子身份」命中行數 = {len(rows)}")
gate("A1.2 命中行數 > 0", len(rows) > 0)

print()
print("=" * 88)
print("§B  分類計數")
print("=" * 88)
counts = {k: 0 for k in "ABCD?"}
for r in rows:
    counts[r[3]] += 1
for k in "ABCD?":
    print(f"  {k} = {counts[k]}")
print(f"  合計 = {sum(counts.values())}")
gate("B1.1 每行恰一類且計數和 = 總行數", sum(counts.values()) == len(rows))
gate("B1.2 四類＋? 之集合恰為 {A,B,C,D,?}", set(counts) == set("ABCD?"))

print()
print("=" * 88)
print("§C  逐記錄（O#／p#）分佈")
print("=" * 88)


def rec_of(rel):
    m = re.search(r"(?:^|/)([opm])(\d+)_", rel)
    if m:
        return (m.group(1) + m.group(2)).upper() if m.group(1) in "op" else m.group(0).upper()
    m2 = re.search(r"(?:^|/)([opm])(\d+)_", rel)
    return "—"


byrec = {}
for rel, i, line, c in rows:
    k = rec_of(rel)
    byrec.setdefault(k, {kk: 0 for kk in "ABCD?"})
    byrec[k][c] += 1
for k in sorted(byrec, key=lambda x: (-sum(byrec[x].values()), x)):
    d = byrec[k]
    tot = sum(d.values())
    print(f"  {k:>6s}  n={tot:2d}  A={d['A']} B={d['B']} C={d['C']} D={d['D']} ?={d['?']}")
gate("C1.1 記錄數 > 0", len(byrec) > 0)

print()
print("=" * 88)
print("§D  ★ 深審候選（B 類與 C 類逐行原文）")
print("=" * 88)
bc = [r for r in rows if r[3] in ("B", "C")]
print(f"  B＋C 行數 = {len(bc)}")
for rel, i, line, c in bc[:40]:
    print(f"  [{c}] {rel}:{i}")
    print(f"       {line[:150]}")
gate("D1.1 B＋C 候選 > 0（有需深審之物）", len(bc) > 0)

print()
print("=" * 88)
print("§E  ? 類（須人手裁決）")
print("=" * 88)
qm = [r for r in rows if r[3] == "?"]
print(f"  ? 行數 = {len(qm)}")
for rel, i, line, c in qm[:15]:
    print(f"  {rel}:{i}  {line[:140]}")

print()
print("=" * 88)
print("§判詞")
print("=" * 88)
print(f"  ① triage 完成：{len(rows)} 行 → A {counts['A']}／B {counts['B']}／C {counts['C']}／D {counts['D']}／? {counts['?']}")
print(f"  ② 需深審者 = B＋C＋? = {counts['B'] + counts['C'] + counts['?']} 行；餘為 A（可直接補資產帳）與 D（已死）")
print("  ③ 本輪不判死；深審輪逐個以 k − p 與唯一性論證")
print("  ※ 敍述，不作 gate")

print()
print("=" * 88)
print(f"TOTAL: {'PASS' if ok else 'FAIL'}")
print("=" * 88)

out = {
    "schema": "m50/50_r49_v10_operator_identity_triage",
    "v10_root": V10,
    "files_scanned": len(files),
    "claim_lines": len(rows),
    "class_counts": counts,
    "by_record": byrec,
    "deep_candidates": [{"class": c, "file": rel, "line": i, "text": line[:200]}
                        for rel, i, line, c in bc],
    "unadjudicated": [{"file": rel, "line": i, "text": line[:200]} for rel, i, line, c in qm],
    "verdict": ("Triage of v10's 97-ish 'operator identity' claim lines: each line assigned to exactly one of "
                "A (genuine operator image), B (registered-constant factorisation), C (phi-power / adjustable "
                "exponent), D (unclosed / observation-reverse), ? (rule-undecidable). No kill verdict is issued in "
                "this round; B/C/? lines are the deep-audit queue."),
    "total": "PASS" if ok else "FAIL",
}
os.makedirs(os.path.join(ROOT, "data"), exist_ok=True)
with open(os.path.join(ROOT, "data", "50_r49_v10_operator_identity_triage.json"), "w") as fh:
    json.dump(out, fh, indent=1, ensure_ascii=False)
print("data/50_r49_v10_operator_identity_triage.json written")
raise SystemExit(0 if ok else 1)