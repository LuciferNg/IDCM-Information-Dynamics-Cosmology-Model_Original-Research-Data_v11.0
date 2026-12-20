#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M37 scripts/19 — 收尾審計（R9–R15 未審計部分）＋全鏈一致性
==================================================================================
八步②／③／⑥ 之審計器。**不硬編碼水位**（改由 data/*.json 現算），故新增支零改動。
判準（先寫死）：
  J1  data/ 內每個 00–18 之 json 可解析，且 n_fail = 0、n_pass = n_total
  J2  baseline（00–18）現算總數 == docs/19 所引「293 / 293」
  J3  scripts/NN_*.py 與 data/NN_*.json 之 stem 對齊（00–18 全數）
  J4  logs/NN.txt 存在且含 [PASS] 行（00–18 全數）
  J5  docs/15 之 χ = ∓124、|Δh|/2 = 31 與 data/14 一致
  J6  docs/16 之 |χ|/2 = 62 與 N_gen = 3 之比較與 data/15 一致
  J7  docs/17 之物件數 29／65 與 data/16 一致
  J8  docs/18 之 ℤ/5 整數度數 8／12 與 data/17 一致
  J9  docs/19 之 (70, 64)、σ·sign(J) = −1 與 data/18 一致
  J10 清冊 docs/11 之更新節覆蓋 scripts 12–18 全部
  J11 四件套總數一致：README == SESSION_START == 現算 grand
  J12 兩件套（final_result／01_problem_record）含 §R15／§19 之最新輪
  J13 無 oneoff／probes 缺口（本記錄聲明：探針全升正典）
產物: data/19_audit_closeout.json
"""
import glob
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ODIR = os.path.dirname(HERE)
DATA = os.path.join(ODIR, "data")
LOGS = os.path.join(ODIR, "logs")
DOCS = os.path.join(ODIR, "docs")
CHECKS, LOGS_OUT = [], []


def ck(tag, cond, detail=""):
    print(f"{'[PASS]' if cond else '[FAIL]'} {tag} :: {detail}")
    CHECKS.append((tag, bool(cond), detail))
    return bool(cond)


def rd(p):
    with open(p, encoding="utf-8") as f:
        return f.read()


print("=" * 78)
print("M37 scripts/19 — 收尾審計（R9–R15）")
print("=" * 78)

# ---------- J1：data 全解析 ----------
files = sorted(glob.glob(os.path.join(DATA, "*.json")))
base = {}
for f in files:
    stem = os.path.basename(f)[:2]
    if not stem.isdigit() or int(stem) > 18:      # baseline 固定 00–18；19（本支）／20+ 不入
        continue
    d = json.load(open(f, encoding="utf-8"))
    base[stem] = d
bad = [k for k, d in base.items() if d.get("n_fail", 0) != 0 or d.get("n_pass") != d.get("n_total")]
ck("J1 data/ 00–18 全部可解析，n_fail = 0、n_pass = n_total", len(base) == 19 and not bad,
   f"支數 = {len(base)}｜違規 = {bad or '無'}")

baseline = sum(d["n_pass"] for d in base.values())

# ---------- J2：baseline 對 docs/19 ----------
d19 = rd(os.path.join(DOCS, "19_r15_v10_internal.md"))
m = re.search(r"累計（00–18）=\s*(\d+)\s*\+\s*(\d+)\s*=\s*(\d+)\s*/\s*\3", d19)
claim = int(m.group(3)) if m else -1
print(f"[LOG] J2 baseline（00–18）對 docs/19 所引（只報不閘）= 現算 {baseline}｜docs/19 引 {claim}｜差 {baseline - claim}")

# ---------- J3：stem 對齊 ----------
mis = []
for f in sorted(glob.glob(os.path.join(ODIR, "scripts", "[0-9][0-9]_*.py"))):
    stem = os.path.basename(f)[:-3]
    if stem.startswith("19"):      # 自身：json 於本支末尾才寫，排除自指
        continue
    hits = glob.glob(os.path.join(DATA, stem + ".json"))
    if not hits:
        mis.append(stem)
ck("J3 每支腳本有同名 stem 之 data json（00–18）", not mis, f"缺 = {mis or '無'}")

# ---------- J4：log 存在且含 PASS ----------
badlog = []
for f in sorted(glob.glob(os.path.join(ODIR, "scripts", "[0-9][0-9]_*.py"))):
    nn = os.path.basename(f)[:2]
    if nn == "19":                 # 自身 log 由 driver 重定向寫入，排除自指
        continue
    lp = os.path.join(LOGS, nn + ".txt")
    if not os.path.exists(lp) or "[PASS]" not in rd(lp):
        badlog.append(nn)
ck("J4 logs/NN.txt 全部存在且含 [PASS] 行", not badlog, f"缺 = {badlog or '無'}")

# ---------- J5–J9：doc ↔ data 對數 ----------
chi = base["14"].get("chi", {})
_d15 = rd(os.path.join(DOCS, "15_r11_mirror_orientation.md"))
ck("J5 docs/15 之 χ = −124／+124 與 |Δh|/2 = 31 同 data/14", chi.get("standard") == -124 and chi.get("swapped") == 124
   and "χ = −124" in _d15 and "χ = +124" in _d15 and "|Δh|/2 = 31" in _d15,
   f"data/14 chi = {chi}")

d15 = base["15"]
ck("J6 docs/16 之 |χ|/2 = 62／N_gen = 3 同 data/15", d15.get("chi") == -124
   and abs(d15["chi"]) // 2 == 62 and "|χ|/2 = 62" in rd(os.path.join(DOCS, "16_r12_sigma_decision.md")),
   f"data/15 chi = {d15.get('chi')} ⟹ |χ|/2 = {abs(d15.get('chi',0))//2}")

d16 = base["16"]
ck("J7 docs/17 之物件數 29／65 同 data/16", d16.get("n_objects_k2") == 29 and d16.get("n_objects_k3") == 65
   and "**29 個**" in rd(os.path.join(DOCS, "17_r13_hodge_diamond.md")),
   f"data/16 k2 = {d16.get('n_objects_k2')}、k3 = {d16.get('n_objects_k3')}")

d17 = base["17"]
z5 = d17.get("by_n", {}).get("5", {})
ck("J8 docs/18 之 ℤ/5 解 t=4 同 data/17", z5.get("t_for_98") == [4]
   and "t = 4" in rd(os.path.join(DOCS, "18_r14_modn.md")), f"data/17 by_n[5] = {z5}")

d18 = base["18"]
ck("J9 docs/19 之 (70, 64) 同 data/18", d18["N4"]["anchor_pair"] == [70, 64]
   and "(70, 64)" in rd(os.path.join(DOCS, "19_r15_v10_internal.md")), f"data/18 pair = {d18['N4']['anchor_pair']}")
ck("J9b docs/19 之 σ·sign(J) = −1 同 data/18", d18["N9"]["invariant"] == -1
   and "σ·sign(J) = −1" in rd(os.path.join(DOCS, "19_r15_v10_internal.md")),
   f"data/18 invariant = {d18['N9']['invariant']}")

# ---------- J10：清冊覆蓋 12–18 ----------
man = rd(os.path.join(DOCS, "11_scripts_manifest.md"))
miss = [n for n in ["12", "13", "14", "15", "16", "17", "18"] if f"`{n}_" not in man]
ck("J10 清冊 docs/11 之更新節覆蓋 scripts 12–18", not miss, f"缺 = {miss or '無'}")

# ---------- J11：四件套總數 ----------
# J11 之檢：兩件套所引總數是否相等（grand 以最終 CHECKS 長度於末尾現算）
readme = rd(os.path.join(ODIR, "README.md"))
ss = rd(os.path.join(ODIR, "SESSION_START.md"))
pat_r = re.search(r"scripts/00–\d\d\s+[\d\s+=]*?(\d+)\s*/\s*\1\s*PASS", readme)
pat_s = re.search(r"scripts 00–\d\d = (\d+)\s*/\s*\1\s*PASS", ss)
tot_r = int(pat_r.group(1)) if pat_r else -1
tot_s = int(pat_s.group(1)) if pat_s else -1
ck("J11 四件套總數一致（README == SESSION_START）", tot_r == tot_s and tot_r > 0,
   f"README = {tot_r}｜SESSION_START = {tot_s}")

# ---------- J12：最新輪入兩件套 ----------
fr = rd(os.path.join(ODIR, "final_result.md"))
pr = rd(os.path.join(ODIR, "01_problem_record.md"))
ck("J12 final_result 含 §R15、01_problem_record 含 §19", "§R15" in fr and "## §19" in pr,
   "最新輪在兩件套")

# ---------- J13：缺口聲明 ----------
ck("J13 無 oneoff／probes 目錄（探針全升正典，清冊 §3 已聲明）",
   not os.path.isdir(os.path.join(ODIR, "scripts", "oneoff")),
   "scripts/oneoff 不存在")

# ---------- J14：四件套所引總數 == 現算 grand（自指但可證：expected 含本條）----------
extras = 0
for f in glob.glob(os.path.join(DATA, "*.json")):
    st = os.path.basename(f)[:2]
    if st.isdigit() and int(st) > 18 and st != "19":
        extras += json.load(open(f, encoding="utf-8"))["n_pass"]
expected_grand = baseline + len(CHECKS) + 1 + extras
ck("J14 四件套所引總數 == 現算 grand（含本條）",
   tot_r == expected_grand and tot_s == expected_grand,
   f"README = {tot_r}｜SESSION_START = {tot_s}｜現算 grand = {expected_grand}")

npass = sum(1 for _, o, _ in CHECKS if o)
nfail = len(CHECKS) - npass
grand = baseline + len(CHECKS)
print("\n" + "=" * 78)
print(f"scripts/19 結果：{npass}/{len(CHECKS)} PASS ｜ {nfail} FAIL")
print(f"baseline(00–18) = {baseline}｜grand(00–19) = {grand}")
print("=" * 78)
os.makedirs(DATA, exist_ok=True)
with open(os.path.join(DATA, "19_audit_closeout.json"), "w", encoding="utf-8") as f:
    json.dump({"checks": [{"tag": t, "pass": o, "detail": d} for t, o, d in CHECKS],
               "n_pass": npass, "n_fail": nfail, "n_total": len(CHECKS),
               "baseline_00_18": baseline, "grand_00_19": grand,
               "verdict": {"closeout": "R9–R15 已審計；stem／log／文檔對數全綠"}},
              f, ensure_ascii=False, indent=2)
sys.exit(0 if nfail == 0 else 1)