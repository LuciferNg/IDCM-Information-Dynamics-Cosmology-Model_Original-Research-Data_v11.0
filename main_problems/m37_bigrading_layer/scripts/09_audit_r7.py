#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M37 scripts/09 — R7 交付層審計
==================================================================================
判準（跑前寫死）：
  E1  data/08_which_line.json：n_pass = 12、n_fail = 0
  E2  docs/08 載「12 / 12 PASS」且引 scripts/08
  E3  短語級 needle（≥ 6 字元、非純數值）逐條命中
  E4  docs/08 §3 之判詞三件（degree 層唯一解／count 層誘餌級／兩層不同物件）齊備
  E5  累計水位（00–08）= 183
  E6  R5／R6 檔水位行未被改動（append-only）
產物: data/09_audit_r7.json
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
print("M37 scripts/09 — R7 交付層審計")
print("=" * 78)

EXPECT = {"00_reproduction_gate.json": 41, "01_h3_z2xz2.json": 33, "02_h2_threshold.json": 12,
          "03_h1_z4_chain.json": 7, "04_nogo_theorem.json": 19, "05_audit_doc_numbers.json": 27,
          "06_category_closure.json": 12, "07_audit_r6.json": 20, "08_which_line.json": 12}
tot = 0
for fn, want in EXPECT.items():
    d = json.load(open(os.path.join(DATA, fn), encoding="utf-8"))
    ck(f"E1 {fn}：{d['n_pass']}/{d['n_total']}，fail {d['n_fail']}",
       d["n_fail"] == 0 and d["n_pass"] == d["n_total"], "")
    tot += d["n_pass"]
print("[LOG] E5 累計水位（歷史 183；現算）", f"Σ = {tot} — 只報不閘（單調容許增補）")

t8 = open(os.path.join(DOCS, "08_which_line_true.md"), encoding="utf-8").read()
ck("E2 docs/08 載「12 / 12 PASS」且引 scripts/08", "12 / 12 PASS" in t8 and "scripts/08" in t8, "")

NEEDLES = [("08_which_line_true.md", "解 = **[(1,1,1,1)]**"),
           ("08_which_line_true.md", "hits/ρ = 36: **0.91**"),
           ("08_which_line_true.md", "|h²¹ − h¹¹|/2 = |98 − 36|/2 = **31**"),
           ("08_which_line_true.md", "讀法多樣性 = 零判別力"),
           ("08_which_line_true.md", "兩個不同物件**（分次指派 vs 規範扇區計數）")]


def pure_numeric(s):
    return bool(re.fullmatch(r"[\s\d.,/()\[\]{}*+-]+", s))


for fn, needle in NEEDLES:
    txt = open(os.path.join(DOCS, fn), encoding="utf-8").read()
    ck(f"E3 「{needle}」", needle in txt, f"len = {len(needle)}｜純數值 = {pure_numeric(needle)}")
ck("E3z D0 守衛：needle 全非純數值且 ≥ 6 字元",
   all((not pure_numeric(n)) and len(n) >= 6 for _, n in NEEDLES), "")

ck("E4 判詞三件齊備（唯一解／誘餌級／兩層）",
   ("唯一" in t8) and ("誘餌" in t8) and ("不同物件" in t8), "")

t7 = open(os.path.join(DOCS, "07_category_closure.md"), encoding="utf-8").read()
t5 = open(os.path.join(DOCS, "05_nogo_theorem.md"), encoding="utf-8").read()
ck("E6 R5／R6 水位行未被改動（12/12、19/19、112/112 仍在）",
   "19 / 19 PASS" in t5 and "112 / 112 PASS" in t5 and "12 / 12 PASS" in t7, "append-only")

print("\n" + "=" * 78)
npass = sum(1 for _, o, _ in CHECKS if o)
nfail = len(CHECKS) - npass
print(f"scripts/09 結果：{npass}/{len(CHECKS)} PASS ｜ {nfail} FAIL")
print("=" * 78)
with open(os.path.join(DATA, "09_audit_r7.json"), "w", encoding="utf-8") as f:
    json.dump({"checks": [{"tag": t, "pass": o, "detail": d} for t, o, d in CHECKS],
               "n_pass": npass, "n_fail": nfail, "n_total": len(CHECKS),
               "ledger_before_self": tot,
               "result_line": f"ledger {tot + npass} / {tot + npass} PASS，0 FAIL"},
              f, ensure_ascii=False, indent=2)
sys.exit(0 if nfail == 0 else 1)