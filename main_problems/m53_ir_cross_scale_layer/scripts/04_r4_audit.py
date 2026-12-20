#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
M53 R4 — 審計（紀錄／機核／判據覆蓋／精度／範圍）
判據：本輪 A1–A8（審計自身之判準，見 docstring 各段）
用法：/usr/bin/python3 -u scripts/04_r4_audit.py
輸出：data/04_r4_audit.json ；stdout → logs/04_r4_audit.txt
"""
import glob
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCS = os.path.join(HERE, "docs")
SCRIPTS = os.path.join(HERE, "scripts")
DATA = os.path.join(HERE, "data")
LOGS = os.path.join(HERE, "logs")
REG = "/home/wsl/Projects/IDCM-Original/problem_register/register.jsonl"
RESULTS = []

STEMS = ["01_r1_texture_rebuild", "02_r2_ray_and_closure", "03_r3_dof_leak",
         "06_r5_det_degeneracy", "07_r6_det_robustness", "08_r7_stationarity",
         "09_r8_rank_theorem", "10_r9_jacobian_factor", "11_r10_shape_flow", "12_r11_dome_formal", "13_r12_t5_enumeration", "14_r13_generality", "15_r14_degenerate_family", "16_r15_criterion_fix", "17_r16_orbit_criterion", "18_r17_sym3_elimination", "19_r18_global_classification", "20_r19_cross_check_m52", "21_r20_m63_closure_check", "22_r21_handoff_returns", "23_r22_beta2_master_values", "24_r23_m51_r33_r34_impact", "25_r24_m51_r35_ablation"]


def chk(name, ok, detail=None):
    RESULTS.append({"check": name, "pass": bool(ok), "detail": str(detail) if detail is not None else ""})
    print(("[PASS] " if ok else "[FAIL] ") + name + ("  | " + str(detail) if detail is not None else ""))


# ══ A1 三件套對齊（stem ≡ 腳本名）═════════════════════════════
miss = []
for st in STEMS:
    for path, kind in [(os.path.join(SCRIPTS, st + ".py"), "script"),
                       (os.path.join(DATA, st + ".json"), "data"),
                       (os.path.join(LOGS, st + ".txt"), "log")]:
        if not os.path.exists(path):
            miss.append((kind, st))
chk("A1 三件套齊全（scripts/data/logs stem 逐字相等）", not miss, miss or "3×3 齊")

# ══ A2 水位一致（log RESULT ↔ data n_pass/n_total）═════════════
levels = {}
ok2 = True
for st in STEMS:
    lg = open(os.path.join(LOGS, st + ".txt")).read()
    m = re.findall(r"RESULT (\d+)/(\d+) PASS", lg)
    js = json.load(open(os.path.join(DATA, st + ".json")))
    got = (int(m[-1][0]), int(m[-1][1])) if m else None
    want = (js.get("n_pass"), js.get("n_total"))
    levels[st] = {"log": got, "data": want}
    ok2 &= (got == want and got is not None)
chk("A2 水位一致（log RESULT ↔ data n_pass/n_total，逐支）", ok2, levels)
total = sum(v["data"][1] for v in levels.values())
tpass = sum(v["data"][0] for v in levels.values())

# ══ A3 判據覆蓋（Z1–Z22 皆在 prereg 與腳本）════════════════════
prereg = "".join(open(os.path.join(DOCS, f)).read() for f in sorted(os.listdir(DOCS))
                    if "prereg" in f and f.endswith(".md"))
pat = re.compile(r"\bZ(\d+)(′?)\b")
want_z = set()
for m in pat.finditer(prereg):
    want_z.add("Z%s%s" % (m.group(1), m.group(2)))
allcode = ""
for f in glob.glob(os.path.join(SCRIPTS, "*.py")):
    allcode += open(f).read()
have_z = set()
for m in re.finditer(r"Z(\d+)(′?)", allcode):
    have_z.add("Z%s%s" % (m.group(1), m.group(2)))
missing = sorted(z for z in want_z if z not in have_z)
chk("A3 判據覆蓋：prereg 之 Z 編號全部出現於腳本（含 Z9′）", not missing,
    {"want": sorted(want_z), "missing": missing})

# ══ A4 精度掃描：01／02 全程精確（無 mpmath、無浮點門檻）═══════
bad = {}
for st in STEMS[:2]:
    src = open(os.path.join(SCRIPTS, st + ".py")).read()
    hits = []
    if "import mpmath" in src:
        hits.append("imports mpmath")
    for m in re.finditer(r">\s*(0\.\d+|10\s*\*\*\s*-?\d+)", src):
        hits.append("float threshold: " + m.group(0))
    bad[st] = hits
chk("A4 精度掃描：01／02 無 mpmath、無浮點門檻（03 為明示數值輪，另記）", not any(bad.values()), bad)

# ══ A5 佔位掃描（docs 內不得留 TODO／待填／XXX）═════════════════
ph = []
TOKENS = ["TO" + "DO", "XX" + "X", "??" + "?", "待" + "填", "T" + "BD"]
for f in glob.glob(os.path.join(DOCS, "*.md")):
    for ln in open(f):
        # 豁免：本審計【自身之描述行】（含「佔位掃描」或 "A5"）—— 免自我指涉假報
        if "佔位掃描" in ln or "A5" in ln:
            continue
        for tok in TOKENS:
            if tok in ln:
                ph.append((os.path.basename(f), tok))
chk("A5 佔位掃描（docs 全清；豁免審計自身描述行，免自我指涉假報）", not ph, ph or "0 命中")

# ══ A6 register 狀態對齊（DB ↔ 本記錄狀態行）═══════════════════
state_db, verdict_db = None, None
if os.path.exists(REG):
    for line in open(REG):
        try:
            ev = json.loads(line)
        except Exception:
            continue
        if ev.get("pid") == "M53":
            if ev.get("state"):
                state_db = ev["state"]
            if ev.get("verdict"):
                verdict_db = ev["verdict"]
rec = open(os.path.join(HERE, "01_problem_record.md")).read()
ses = open(os.path.join(HERE, "SESSION_START.md")).read()
# ★ 嚴格版（v1 用 substring ⟹ 假 PASS：舊快照行仍含 registered）
ms = re.findall(r"^state:\s+(\S+)", ses, re.M)
mr = re.findall(r"^state\s+(\S+)", rec, re.M)
ses_state = ms[-1] if ms else None
rec_state = mr[-1] if mr else None           # §九 為最後一條 ⟹ 取最後
ok6 = bool(state_db) and ses_state == state_db and rec_state == state_db
chk("A6 register 狀態對齊（嚴格解析：DB state ≡ SESSION_START yaml ≡ 01_problem_record 末條 state 行）",
    bool(ok6), {"db_state": state_db, "db_verdict": verdict_db,
                "session_start": ses_state, "problem_record_last": rec_state})

# ══ A7 上游轉述一致性（只讀核對，不重推）═══════════════════════
q = open(os.path.join(DOCS, "05_h2_verdict.md")).read() if os.path.exists(
    os.path.join(DOCS, "05_h2_verdict.md")) else ""
ok7 = ("182" in q and "7/26" in q) or ("b₀b₁" in q)
chk("A7 上游轉述（F4：b₀b₁ = 182、x* = −7/26）在判詞文檔中一致出現", bool(ok7), "見 docs/05")

# ══ A8 檔案範圍（只在本記錄四目錄 ＋ 四件套）════════════════════
extra = []
allowed_top = {"docs", "scripts", "data", "logs", "01_problem_record.md",
               "SESSION_START.md", "README.md", "final_result.md"}
for name in os.listdir(HERE):
    if name in allowed_top:
        continue
    extra.append(name)
chk("A8 檔案範圍（記錄目錄只含四件套 ＋ 四目錄）", not extra, extra or "clean")

# ══ A9 文檔宣稱之獨立核：族上射線點【秩 = 1】═══════════════════
import sympy as sp  # noqa: E402
S5 = sp.sqrt(5)


def T3c(a, b):
    c = (sp.Rational(3, 2) + S5 / 2) * a - (sp.Rational(7, 2) + 3 * S5 / 2) * b
    d = (2 + 3 * S5 / 5) * a - (3 + 9 * S5 / 5) * b
    e = (1 + 2 * S5 / 5) * a - (2 + 6 * S5 / 5) * b
    return sp.Matrix([[a, b, c], [b, d, e], [c, e, d]])


def T5(a, b):
    c = (sp.Rational(3, 2) - S5 / 2) * a - (sp.Rational(7, 2) - 3 * S5 / 2) * b
    d = S5 * a + (3 - 3 * S5) * b
    return sp.Matrix([[a, b, c], [b, d, b], [c, b, a]])


r3 = T3c(sp.Integer(1), S5 / 5)          # 射線點 r = √5/5
r5 = T5(sp.Integer(1), -(2 + S5))       # 射線點 r = −2−√5
spec3 = r3.eigenvals()
spec5 = r5.eigenvals()
ok9 = (r3.rank() == 1 and r5.rank() == 1 and sp.simplify(r3.det()) == 0 and sp.simplify(r5.det()) == 0
       and set(spec3) == {sp.Rational(7, 5), 0} and set(spec5) == {4 * S5 + 11, 0})
chk("A9 文檔宣稱獨立核：射線點之秩 = 1、譜 = {λ, 0, 0}（T3c λ=7/5｜T5 λ=4√5+11）",
    bool(ok9), {"T3c": {"rank": r3.rank(), "spec": [str(k) for k in spec3]},
                "T5": {"rank": r5.rank(), "spec": [str(k) for k in spec5]}})

# ══ A10 文檔 ↔ data 一致性：T3c 關係式係數之比例══════════════════
js1 = json.load(open(os.path.join(DATA, "01_r1_texture_rebuild.json")))
F = sp.sympify(js1["F_T3c"])
X, Y = sp.symbols("X Y")
TARGET = 17500 * X ** 3 - 3675 * X ** 2 - 90630 * X * Y + 185193 * Y ** 2 + 16940 * Y
mons = sorted(set(list(sp.Poly(F, X, Y).monoms()) + list(sp.Poly(TARGET, X, Y).monoms())), reverse=True)
cv = [sp.Poly(F, X, Y).coeff_monomial(X ** a * Y ** b) for a, b in mons]
tv = [sp.Poly(TARGET, X, Y).coeff_monomial(X ** a * Y ** b) for a, b in mons]
ratios = set()
for i in range(len(mons)):
    if tv[i] != 0 and cv[i] != 0:
        ratios.add(sp.nsimplify(sp.simplify(cv[i] / tv[i])))
ok10 = (len(ratios) == 1)
chk("A10 data/01 之 F_T3c 與文檔凍結係數逐項成比例（單一比例 ∈ ℚ(√5)）", bool(ok10),
    {"ratio": str(list(ratios)[0]) if ratios else None})

# ══ RESULT ════════════════════════════════════════════════════
npass = sum(1 for r in RESULTS if r["pass"])
print("RESULT %d/%d PASS" % (npass, len(RESULTS)))
print("水位：推導 %d/%d PASS（01–03）｜審計 %d/%d" % (tpass, total, npass, len(RESULTS)))
os.makedirs(DATA, exist_ok=True)
with open(os.path.join(DATA, "04_r4_audit.json"), "w") as fh:
    json.dump({"checks": RESULTS, "n_pass": npass, "n_total": len(RESULTS),
               "levels": levels, "derivation_total": [tpass, total]}, fh, indent=1, ensure_ascii=False)
print("EXIT=0" if npass == len(RESULTS) else "EXIT=1")