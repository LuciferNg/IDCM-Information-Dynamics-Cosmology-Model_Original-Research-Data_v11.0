"""scripts/18 — 推導鏈清單審計（步驟 1／2 之基建）：腳本 ↔ log ↔ data ↔ doc 四向覆蓋

判據：
  I1 每支【計算】script 至少一個 log（具名例外見 EXEMPT）
  I2 每支寫 data/*.json 之 script 之 data 檔存在且 pass/fail 自洽
  I3 docs/ 每份 doc 被 README 或 01_problem_record 引用（無孤立 doc）
  I4 README／01_problem_record 引用之 docs/NN 全部存在（無斷鏈）
  I5 取代鏈完整：15→15b→15c、16→16b→16c（舊檔保留、終版有 log）
輸出：data/18_inventory.json
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DOCS = os.path.join(ROOT, "docs")
DATA = os.path.join(ROOT, "data")
LOGS = os.path.join(ROOT, "logs")

# 具名例外（每項附理由；缺理由即不可豁免）
EXEMPT = {
    "00_lib.py": "共用庫，非計算輪（零 log 正常）",
    "08_git_status_check.py": "內含 git 命令；本 session 用戶明禁 git ⟹ 不執行、不入 L1 集",
}
NO_DATA = {  # 只寫 log、不寫 data 之計算 script
    "09_doc_data_crosscheck.py", "08_git_status_check.py", "07_register_sync.py",
    "13_register_r2.py", "17_register_r3.py", "14_handoff_m30_r2.py",
    "11b_probe_free_family.py",
}

P, F = [], []


def ck(name, cond, detail=""):
    (P if cond else F).append((name, str(detail)))
    print(("[PASS] " if cond else "[FAIL] ") + name + ("  " + str(detail) if detail else ""))
    return bool(cond)


scripts = sorted(f for f in os.listdir(HERE) if f.endswith(".py"))
logs = os.listdir(LOGS)
docs = sorted(f for f in os.listdir(DOCS) if f.endswith(".md"))
reader = ""
for fn in ("README.md", "01_problem_record.md", "final_result.md"):
    reader += open(os.path.join(ROOT, fn), encoding="utf-8").read()

print("=" * 88)
print("§1 I1 ── 每支計算 script 有 log")
print("=" * 88)
missing = []
for f in scripts:
    if f in EXEMPT:
        print(f"  [SKIP] {f}｜{EXEMPT[f]}")
        continue
    stem = f[:-3]
    # log 名以「數字＋可選字母」token 開頭（07_register.txt ↔ 07_register_sync.py；
    # 15c_theoremH_r3.txt ↔ 15c_theoremH_final.py）；token 其後不可接字母（11 ≠ 11b）
    m = re.match(r"^(\d+[a-z]?)", stem)
    tok = m.group(1) if m else stem
    if not any(re.match(r"^" + tok + r"(?![0-9a-z])", lg) for lg in logs):
        missing.append(f)
print(f"  scripts={len(scripts)}｜log 檔={len(logs)}｜缺 log={missing}")
ck("I1 全部計算 script 有 log", not missing, f"缺={missing if missing else 0}")

print()
print("=" * 88)
print("§2 I2 ── data 檔存在且 pass/fail 自洽")
print("=" * 88)
jsonmap = {
    "02_thm_check.py": "02_thm_check.json", "02b_thm_check.py": "02b_thm_check.json",
    "03_hn_exact.py": "03_hn_exact.json", "04_nonnorm.py": "04_nonnorm.json",
    "05_family_scan.py": "05_family_scan.json", "06_audit.py": "06_audit.json",
    "10_r62a_metric.py": "10_r62a_metric.json", "11_r62c_count_scan.py": "11_r62c_counts.json",
    "11b_probe_free_family.py": "11b_probe.json", "12_audit_r2.py": "12_audit_r2.json",
    "15_theoremH_toeplitz.py": "15_theoremH.json", "15b_theoremH_revised.py": "15b_theoremH.json",
    "15c_theoremH_final.py": "15c_theoremH.json", "16_theoremHp_geometric.py": "16_theoremHp.json",
    "16b_theoremHp_revised.py": "16b_theoremHp.json", "16c_theoremHp_final.py": "16c_theoremHp.json",
}
bad, tot = [], 0
for s, j in jsonmap.items():
    p = os.path.join(DATA, j)
    if not os.path.exists(p):
        bad.append(f"{j} 缺")
        continue
    d = json.load(open(p))
    n_pass = d.get("pass_", d.get("n_pass"))
    n_fail = d.get("fail")
    n_tot = d.get("total", d.get("n_total"))
    if None in (n_pass, n_fail, n_tot):
        print(f"  [INFO] {j}：無 pass/fail/total 鍵（{sorted(d)[:6]}…）")
        continue
    tot += n_pass
    if n_pass + n_fail != n_tot:
        bad.append(f"{j} 自洽失敗 {n_pass}+{n_fail}≠{n_tot}")
print(f"  data 檔={len(jsonmap)}｜累計 pass={tot}｜問題={bad}")
ck("I2 data 齊全且計數自洽", not bad, f"問題={bad if bad else 0}")

print()
print("=" * 88)
print("§3 I3 ── 無孤立 doc；I4 ── 無斷鏈引用")
print("=" * 88)
orphan = [d for d in docs if d not in reader and ("docs/" + d[:2]) not in reader]
REFPAT = re.compile(r"docs/(\d\d[A-Za-z_0-9-]*\.md)")
refs, cross, dangling = set(), [], []
for fn in [os.path.join(DOCS, d) for d in docs] + [os.path.join(ROOT, x) for x in
                                                   ("01_problem_record.md", "final_result.md",
                                                    "README.md", "SESSION_START.md")]:
    txt = open(fn, encoding="utf-8").read()
    for ln in txt.splitlines():
        if ("不存在" in ln or "改正" in ln or "更正" in ln) and "docs/" in ln:
            continue                                   # 審計報告引用壞檔名作示例 ⟹ 自我命中，排除
        for m in REFPAT.finditer(ln):
            pre = ln[max(0, m.start() - 60):m.start()]
            name = m.group(1)
            if pre.rstrip().endswith("/"):             # 前接路徑（../m59_.../docs/…）⟹ 跨記錄
                cross.append(name)
                continue
            refs.add(name)
            if not os.path.exists(os.path.join(DOCS, name)):
                dangling.append(name)
cross = sorted(set(cross))
dangling = []
siblings = [d for d in os.listdir(os.path.dirname(ROOT))
            if os.path.isdir(os.path.join(os.path.dirname(ROOT), d))]
for name in sorted(refs):
    if os.path.exists(os.path.join(DOCS, name)):
        continue
    where = [s for s in siblings if os.path.exists(
        os.path.join(os.path.dirname(ROOT), s, "docs", name))]
    if where:                                  # 兄弟／上游記錄之同名 doc ⟹ 跨記錄引用（路徑簡寫）
        cross.append(f"{name}→{where[0]}")
    else:
        dangling.append(name)
cross = sorted(set(cross))
dangling = sorted(dangling)
print(f"  docs={len(docs)}｜未被引用={orphan}｜本記錄引用 {len(refs)} 份｜跨記錄 {len(cross)} 份｜斷鏈={dangling}")
ck("I3 全部 doc 被引用（全名或 docs/NN）", not orphan, f"孤立={orphan if orphan else 0}")
ck("I4 本記錄引用無斷鏈", not dangling, f"斷={dangling if dangling else 0}")
if cross:
    print(f"  [INFO] 跨記錄引用（指向 ../ 上游／兄弟記錄，非本記錄斷鏈）：{cross}")

print()
print("=" * 88)
print("§4 I5 ── 取代鏈完整（舊版保留，終版在跑集）")
print("=" * 88)
CHAIN = {"15_theoremH_toeplitz.py": "15c_theoremH_final.py",
         "15b_theoremH_revised.py": "15c_theoremH_final.py",
         "16_theoremHp_geometric.py": "16c_theoremHp_final.py",
         "16b_theoremHp_revised.py": "16c_theoremHp_final.py"}
okc = True
for old, new in CHAIN.items():
    o = os.path.exists(os.path.join(HERE, old))
    n = os.path.exists(os.path.join(HERE, new))
    ink = re.match(r"^(\d+[a-z]?)", new[:-3]).group(1)
    lg = any(re.match(r"^" + ink + r"(?![0-9a-z])", x) for x in logs)
    print(f"  {old} 存在={o} → {new} 存在={n} 有log={lg}")
    okc &= o and n and lg
ck("I5 取代鏈完整（4 條）", okc, "")

print()
print("=" * 88)
out = dict(pass_=len(P), fail=len(F), total=len(P) + len(F),
           rows=[["PASS" if True else "", *x] for x in P] +
                [["FAIL", *x] for x in F],
           n_scripts=len(scripts), n_docs=len(docs), n_logs=len(logs),
           n_data=len(os.listdir(DATA)), cumulative_pass=tot,
           exempt=EXEMPT, orphan_docs=orphan, dangling=dangling, missing_logs=missing)
print(f"SUMMARY scripts/18: PASS={len(P)} FAIL={len(F)} TOTAL={len(P)+len(F)}")
json.dump(out, open(os.path.join(DATA, "18_inventory.json"), "w"), indent=1, ensure_ascii=False)
sys.exit(0 if not F else 1)
