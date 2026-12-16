#!/usr/bin/env python3
"""
M50 scripts/60 — R56：ALIAS 清零（殘留 A）—— 檔名對齊 ＋ 文檔引用機械更新
判準（docs/114，跑前凍結）：
  R1  data 檔名一律 = scripts/<stem>.py 之 basename（零例外）
  R2  文檔內舊名引用 = 0（逐檔改寫；只改路徑 token，不改任何結論句）
  R3  改寫後 data 內容 byte-identical（由呼叫端 md5 核，已於本輪前置完成）
  R4  舊名 → 新名 之對照表留存（docs/106 附註 ＋ 本腳本之 MAP）
輸出：data/60_r56_alias_stem_closure.json
"""
import os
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

# 舊名 → 新名（只列曾用短名者；54 之新名與舊名同 stem 但多 r53）
MAP = {
    "01_content_dof.json": "01_r1_content_dof.json",
    "02_anomaly_lattice.json": "02_r2_anomaly_lattice.json",
    "03_operator_inventory.json": "03_r2_operator_inventory.json",
    "53_question_lines.json": "53_r53_dump_question_lines.json",
    "53_question_lines.txt": "53_r53_dump_question_lines.txt",
    "54_question_refined.json": "54_r53_question_refined.json",
    "55_a_lines.json": "55_r50_dump_a_lines.json",
    "55_a_lines.txt": "55_r50_dump_a_lines.txt",
    "58_drift_audit.json": "58_drift_and_link_audit.json",
}

print("=" * 88)
print("§R1  data stem 對齊（一律 = 腳本 basename）")
print("=" * 88)
mis = []
files = sorted(glob.glob("data/*.json") + glob.glob("data/*.txt"))
for p in files:
    stem = os.path.splitext(os.path.basename(p))[0]
    if not os.path.exists(os.path.join("scripts", stem + ".py")):
        mis.append(stem)
print(f"  data 檔 {len(files)} 個｜未對齊 = {len(mis)}" + (f" ⟹ {mis}" if mis else ""))
gate("R1.1 ★ data 檔 %d 個全部對齊 scripts/<stem>.py" % len(files), len(mis) == 0, f"{len(mis)}")

print()
print("=" * 88)
print("§R2  文檔舊名引用改寫（只改路徑 token）")
print("=" * 88)
docs = sorted(glob.glob("docs/*.md")) + [f for f in ("01_problem_record.md", "README.md",
                                                     "SESSION_START.md", "final_result.md")
                                         if os.path.exists(f)]
total = 0
changed = []
for d in docs:
    txt = io.open(d, encoding="utf-8").read()
    orig = txt
    n = 0
    for old, new in MAP.items():
        for pref in ("data/", ""):
            a, b = pref + old, pref + new
            if a in txt:
                n += txt.count(a)
                txt = txt.replace(a, b)
    if txt != orig:
        io.open(d, "w", encoding="utf-8").write(txt)
        changed.append((d, n))
        total += n
print(f"  改寫 {len(changed)} 檔｜共 {total} 處")
for d, n in changed:
    print(f"    · {d}  ({n})")
gate("R2.1 掃描覆蓋：文檔數 > 0（改寫量本身不設閘 —— 幂等重跑為 0 屬正常）",
     len(docs) > 0, f"{len(docs)} 檔")

# 驗：改寫後不得再有【帶 data 前綴】之舊名
left = []
for d in docs:
    txt = io.open(d, encoding="utf-8").read()
    for old in MAP:
        if "data/" + old in txt:
            left.append((d, old))
print(f"  殘留（data 前綴形式）= {len(left)}" + (f" ⟹ {left[:5]}" if left else ""))
gate("R2.2 ★ 殘留舊名（data 前綴）= 0", len(left) == 0, f"{len(left)}")

print()
print("=" * 88)
print("§R4  對照表留存")
print("=" * 88)
for old, new in MAP.items():
    exists = os.path.exists(os.path.join("data", new))
    print(f"  {old:<34s} → {new:<34s} {'✓' if exists else '✗'}")
gate("R4.1 全部新名實體存在", all(os.path.exists(os.path.join("data", n)) for n in MAP.values()))

print()
print("=" * 88)
print(f"TOTAL: {'PASS' if ok else 'FAIL'}")
print("=" * 88)

out = {"schema": "m50/60_r56_alias_stem_closure",
       "data_files": len(files), "stem_misaligned": mis,
       "docs_scanned": len(docs), "residual_old_refs": len(left),
       "map": MAP,
       "total": "PASS" if ok else "FAIL"}
with open("data/60_r56_alias_stem_closure.json", "w") as fh:
    json.dump(out, fh, indent=1, ensure_ascii=False)
print("data/60_r56_alias_stem_closure.json written")
raise SystemExit(0 if ok else 1)