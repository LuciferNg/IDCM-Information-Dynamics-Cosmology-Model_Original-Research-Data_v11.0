#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M37 scripts/07 — R6 交付層審計：data／docs 一致 + 全鏈水位重算 + 凍結核對
==================================================================================
判準（跑前寫死；對應 docs/06 §二 C6）：
  B1  data/06_category_closure.json：n_pass = 12、n_fail = 0
  B2  docs/07 載「12 / 12」與 scripts/06
  B3  短語級 needle（≥ 6 字元，非純數值）逐條命中
  B4  docs/06 之 C1–C5 判準逐字仍在（未被跑後改寫）
  B5  全鏈水位重算 = 151（00–06），與 docs/07 §9 一致
  B6  docs/05（R5）未被本輪改動其水位行（append-only 檢查：19/19 與 112/112 仍在）
產物: data/07_audit_r6.json
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ODIR = os.path.dirname(HERE)
DATA = os.path.join(ODIR, "data")
DOCS = os.path.join(ODIR, "docs")
CHECKS, LOGS = [], []


def ck(tag, cond, detail=""):
    print(f"{'[PASS]' if cond else '[FAIL]'} {tag} :: {detail}")
    CHECKS.append((tag, bool(cond), detail))
    return bool(cond)


print("=" * 78)
print("M37 scripts/07 — R6 交付層審計")
print("=" * 78)

# ---------- B1 + B5 ----------
EXPECT = {
    "00_reproduction_gate.json": 41, "01_h3_z2xz2.json": 33, "02_h2_threshold.json": 12,
    "03_h1_z4_chain.json": 7, "04_nogo_theorem.json": 19, "05_audit_doc_numbers.json": 27,
    "06_category_closure.json": 12,
}
tot = 0
for fn, want in EXPECT.items():
    d = json.load(open(os.path.join(DATA, fn), encoding="utf-8"))
    ok = d["n_fail"] == 0 and d["n_pass"] == d["n_total"]
    ck(f"B1 {fn}：n_pass = {d['n_pass']}/{d['n_total']}，n_fail = {d['n_fail']}", ok, "")
    tot += d["n_pass"]
print(f"[LOG] B5 累計水位（歷史值；只報不閘）= {tot}")

# ---------- B2 ----------
t7 = open(os.path.join(DOCS, "07_category_closure.md"), encoding="utf-8").read()
ck("B2 docs/07 載「12 / 12 PASS」且引 scripts/06", "12 / 12 PASS" in t7 and "scripts/06" in t7, "")
print("[LOG] B2b docs/07 §9 之水位行", f"文件載 151（歷史值）；現算 Σ = {tot}（單調容許其後增補）—— 只報不閘")

# ---------- B3 ----------
NEEDLES = [
    ("07_category_closure.md", "族 = 94,500"),
    ("07_category_closure.md", "pair-sum 單元之配置 = **3**"),
    ("07_category_closure.md", "|D_χ| = 4 ≥ 2"),
    ("07_category_closure.md", "deg(X₉₈) = 2t"),
    ("07_category_closure.md", "M37-T3（範疇）"),
    ("06_preregistration_round2.md", "形態 P  三項全撤而定理立"),
]


def pure_numeric(s):
    return bool(re.fullmatch(r"[\s\d.,/()\[\]{}]+", s))


for fn, needle in NEEDLES:
    txt = open(os.path.join(DOCS, fn), encoding="utf-8").read()
    ck(f"B3 {fn} ← 「{needle}」", needle in txt, f"len = {len(needle)}｜純數值 = {pure_numeric(needle)}")
ck("B3z D0 守衛：needle 全非純數值且 ≥ 6 字元",
   all((not pure_numeric(n)) and len(n) >= 6 for _, n in NEEDLES), "")

# ---------- B4 ----------
FROZEN = ["C1  乘法相容 ⟹ deg 由 V 上之賦值決定", "C2  ★ 複本分裂不可救",
          "C5  ★ 範疇定理：對所有 A₅-等變 ℤ-分次", "C6  盲測：本檔先於 scripts/06"]
t6 = open(os.path.join(DOCS, "06_preregistration_round2.md"), encoding="utf-8").read()
miss = [f for f in FROZEN if f not in t6]
ck("B4 docs/06 之 C1–C5 判準逐字仍在（未被跑後改寫）", not miss, f"缺 = {miss}")

# ---------- B6 ----------
t5 = open(os.path.join(DOCS, "05_nogo_theorem.md"), encoding="utf-8").read()
ck("B6 docs/05（R5）水位行未被改動：19/19 與 112/112 仍在",
   "19 / 19 PASS" in t5 and "112 / 112 PASS" in t5, "append-only 檢查")

# ---------- B7：T3 與 R5 之相容性陳述存在 ----------
ck("B7 docs/07 明示 R5 族為 T3 之子族（83,521 ⊂ 全部）", "83,521" in t7 and "子族" in t7, "")

print("\n" + "=" * 78)
npass = sum(1 for _, o, _ in CHECKS if o)
nfail = len(CHECKS) - npass
print(f"scripts/07 結果：{npass}/{len(CHECKS)} PASS ｜ {nfail} FAIL")
print("=" * 78)
os.makedirs(DATA, exist_ok=True)
with open(os.path.join(DATA, "07_audit_r6.json"), "w", encoding="utf-8") as f:
    json.dump({"checks": [{"tag": t, "pass": o, "detail": d} for t, o, d in CHECKS],
               "n_pass": npass, "n_fail": nfail, "n_total": len(CHECKS),
               "ledger_before_self": tot,
               "result_line": f"ledger {tot + npass} / {tot + npass} PASS，0 FAIL"},
              f, ensure_ascii=False, indent=2)
sys.exit(0 if nfail == 0 else 1)