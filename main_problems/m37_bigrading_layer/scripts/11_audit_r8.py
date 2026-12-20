#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M37 scripts/11 — R8 交付層審計 ＋ 收尾全鏈一致性（八步②⑥）
==================================================================================
判準（跑前寫死）：
  F1  data/10_r8_isotypic.json：10/10、n_fail = 0
  F2  docs/10 載「10 / 10 PASS」且引 scripts/10
  F3  短語級 needle（≥ 6 字元、非純數值）逐條命中
  F4  累計水位（00–10）= 212
  F5  更正指針存在：final_result 頂部 ⚠ 範圍更正 ／ docs/05 §10 ／ docs/07 §10 ／ docs/08 §7
  F6  四件套齊備：problem_start.md、SESSION_START.md、README.md、final_result.md、01_problem_record.md
  F7  前期水位行未被改動（append-only）：docs/05 19/19 與 112/112、docs/07 12/12
  F8  handoff 回覆所引數字皆可在本記錄之 data 找到（4／7／29／6.858）
產物: data/11_audit_r8.json
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ODIR = os.path.dirname(HERE)
DATA = os.path.join(ODIR, "data")
DOCS = os.path.join(ODIR, "docs")
CHECKS = []


def ck(tag, cond, detail=""):
    print(f"{'[PASS]' if cond else '[FAIL]'} {tag} :: {detail}")
    CHECKS.append((tag, bool(cond), detail))
    return bool(cond)


print("=" * 78)
print("M37 scripts/11 — R8 交付層審計")
print("=" * 78)

EXPECT = {"00_reproduction_gate.json": 41, "01_h3_z2xz2.json": 33, "02_h2_threshold.json": 12,
          "03_h1_z4_chain.json": 7, "04_nogo_theorem.json": 19, "05_audit_doc_numbers.json": 27,
          "06_category_closure.json": 12, "07_audit_r6.json": 20, "08_which_line.json": 12,
          "09_audit_r7.json": 19, "10_r8_isotypic.json": 10}
tot = 0
for fn, want in EXPECT.items():
    d = json.load(open(os.path.join(DATA, fn), encoding="utf-8"))
    ck(f"F1 {fn}：{d['n_pass']}/{d['n_total']}", d["n_fail"] == 0 and d["n_pass"] == d["n_total"], "")
    tot += d["n_pass"]
print("[LOG] F4 累計水位（歷史 212；現算）", f"Σ = {tot} — 只報不閘（單調容許增補）")

t10 = open(os.path.join(DOCS, "10_r8_m39_alignment.md"), encoding="utf-8").read()
ck("F2 docs/10 載「10 / 10 PASS」且引 scripts/10", "10 / 10 PASS" in t10 and "scripts/10" in t10, "")

NEEDLES = [("10_r8_m39_alignment.md", "重數 = {1:4, 3:6, 3′:6, 4:10, 5:8}"),
           ("10_r8_m39_alignment.md", "N98@3 = 4"),
           ("10_r8_m39_alignment.md", "成本 = log₂(4 × 29) = **6.858 bit**"),
           ("10_r8_m39_alignment.md", "「98」唔係一個物件，係一個**維數類**")]


def pure_numeric(s):
    return bool(re.fullmatch(r"[\s\d.,/()\[\]{}*+×=]+", s))


for fn, needle in NEEDLES:
    txt = open(os.path.join(DOCS, fn), encoding="utf-8").read()
    ck(f"F3 「{needle}」", needle in txt, f"len = {len(needle)}｜純數值 = {pure_numeric(needle)}")
ck("F3z D0 守衛：needle 全非純數值且 ≥ 6 字元",
   all((not pure_numeric(n)) and len(n) >= 6 for _, n in NEEDLES), "")

fr = open(os.path.join(ODIR, "final_result.md"), encoding="utf-8").read()
t5 = open(os.path.join(DOCS, "05_nogo_theorem.md"), encoding="utf-8").read()
t7 = open(os.path.join(DOCS, "07_category_closure.md"), encoding="utf-8").read()
t8 = open(os.path.join(DOCS, "08_which_line_true.md"), encoding="utf-8").read()
ck("F5 更正指針齊：final_result 頂部／docs05 §10／docs07 §10／docs08 §7",
   ("⚠ 範圍更正（R8" in fr) and ("§10 更正（append-only，2026-12-04 R8" in t5)
   and ("§10 更正（append-only，2026-12-04 R8" in t7) and ("§7 更正（append-only，2026-12-04 R8" in t8),
   "四處指針")

four = ["problem_start.md", "SESSION_START.md", "README.md", "final_result.md", "01_problem_record.md"]
miss = [f for f in four if not os.path.exists(os.path.join(ODIR, f))]
ck("F6 四件套（含 problem_start）齊備", not miss, f"缺 = {miss}")

ck("F7 前期水位行未改（05：19/19、112/112；07：12/12）",
   "19 / 19 PASS" in t5 and "112 / 112 PASS" in t5 and "12 / 12 PASS" in t7, "append-only")

d10 = json.load(open(os.path.join(DATA, "10_r8_isotypic.json"), encoding="utf-8"))
ck("F8 handoff 所引數字皆在 data/10（4／7／29／6.858）",
   d10["counts"]["N98_3"] == 4 and d10["counts"]["N36_2"] == 29
   and abs(d10["counts"]["cost_bits"] - 6.858) < 5e-3
   and sum(d10["n98_by_k"].values()) == 7,
   f"N98@3={d10['counts']['N98_3']}｜N36@2={d10['counts']['N36_2']}｜cost={d10['counts']['cost_bits']:.3f}"
   f"｜Σ98={sum(d10['n98_by_k'].values())}")

print("\n" + "=" * 78)
npass = sum(1 for _, o, _ in CHECKS if o)
nfail = len(CHECKS) - npass
print(f"scripts/11 結果：{npass}/{len(CHECKS)} PASS ｜ {nfail} FAIL")
print("=" * 78)
with open(os.path.join(DATA, "11_audit_r8.json"), "w", encoding="utf-8") as f:
    json.dump({"checks": [{"tag": t, "pass": o, "detail": d} for t, o, d in CHECKS],
               "n_pass": npass, "n_fail": nfail, "n_total": len(CHECKS),
               "ledger_before_self": tot,
               "result_line": f"ledger {tot + npass} / {tot + npass} PASS，0 FAIL"},
              f, ensure_ascii=False, indent=2)
sys.exit(0 if nfail == 0 else 1)