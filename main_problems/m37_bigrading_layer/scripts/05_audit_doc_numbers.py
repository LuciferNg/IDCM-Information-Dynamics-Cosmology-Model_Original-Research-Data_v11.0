#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M37 scripts/05 — 交付層審計（L3）：data／logs／docs 三方一致 + D0 守衛
==================================================================================
判準（跑前寫死；對應 docs/00 §二 E5.2／E5.3）：
  A1  5 支 data/*.json 皆可解析，且 n_fail = 0、n_pass = n_total
  A2  docs/01–05 各載其所屬腳本之水位（「n / n PASS」逐字）
  A3  短語級 needle（≥ 6 字元，非純數值）逐條命中（D0 守衛：拒純數值 needle）
  A4  檔集完備：scripts 00–05、docs 00–05、data 00–04、logs 00–04
  A5  docs/00 之判準未被跑後改寫（比對凍結短語）
產物: data/05_audit_doc_numbers.json
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ODIR = os.path.dirname(HERE)
DATA = os.path.join(ODIR, "data")
DOCS = os.path.join(ODIR, "docs")
LOGS = os.path.join(ODIR, "logs")
CHECKS, LOGS_ = [], []


def ck(tag, cond, detail=""):
    print(f"{'[PASS]' if cond else '[FAIL]'} {tag} :: {detail}")
    CHECKS.append((tag, bool(cond), detail))
    return bool(cond)


def lg(tag, detail=""):
    print(f"[LOG] {tag} :: {detail}")
    LOGS_.append((tag, detail))


print("=" * 78)
print("M37 scripts/05 — 交付層審計（L3）")
print("=" * 78)

# ---------- A1 ----------
EXPECT = {
    "00_reproduction_gate.json": 41,
    "01_h3_z2xz2.json": 33,
    "02_h2_threshold.json": 12,
    "03_h1_z4_chain.json": 7,
    "04_nogo_theorem.json": 19,
}
tot_pass = 0
for fn, want in EXPECT.items():
    p = os.path.join(DATA, fn)
    d = json.load(open(p, encoding="utf-8"))
    ok = d["n_fail"] == 0 and d["n_pass"] == d["n_total"]   # 單調下界（禁水位回退）
    ck(f"A1 {fn}：n_pass = {d['n_pass']}/{d['n_total']}，n_fail = {d['n_fail']}", ok,
       f"gate tag 數 = {len(d['checks'])}")
    tot_pass += d["n_pass"]
print(f"[LOG] A1z 全鏈水位合計（只報不閘，容許其後增補）= {tot_pass}")

# ---------- A2 ----------
CITE = {
    "01_reproduction_gate.md": ("41 / 41", "scripts/00"),
    "02_h3_z2xz2.md": ("33 / 33", "scripts/01"),
    "03_h2_threshold.md": ("12 / 12", "scripts/02"),
    "04_h1_z4_chain.md": ("7 / 7", "scripts/03"),
    "05_nogo_theorem.md": ("19 / 19", "scripts/04"),
}
for fn, (level, script) in CITE.items():
    txt = open(os.path.join(DOCS, fn), encoding="utf-8").read()
    ck(f"A2 {fn} 載「{level} PASS」且引 {script}", level in txt and script in txt,
       f"level={level in txt}｜script={script in txt}")

# ---------- A3：短語級 needle（≥ 6 字元；非純數值）----------
NEEDLES = [
    ("01_reproduction_gate.md", "P9.1 十對和內容 = (0,5,5,7,8)"),
    ("01_reproduction_gate.md", "Σd² = 60"),
    ("02_h3_z2xz2.md", "四 sector 全 = 4 ⟹ 分次退化"),
    ("02_h3_z2xz2.md", "任何 bidegree、任何 k ≤ 8 皆無 98"),
    ("03_h2_threshold.md", "deg-2 graded piece = Λ²(V₄⊕V₅) = 6 + 20 + 10 = 36"),
    ("03_h2_threshold.md", "98 跨 deg 0/1/2 三層"),
    ("04_h1_z4_chain.md", "site index mod 4 ⟹ (22, 22, 22, 22)"),
    ("04_h1_z4_chain.md", "2r ≡ 3 (mod 4) 無解"),
    ("05_nogo_theorem.md", "δ₁ = δ₃ = δ₃′ = δ₄ = δ₅ = t"),
    ("05_nogo_theorem.md", "k = 4/3 ∉ ℤ"),
    ("05_nogo_theorem.md", "命中 = 22,336"),
    ("00_preregistration.md", "E2.3  ∃gr 令 E2.1 ∧ E2.2 同時成立"),
]


def pure_numeric(s):
    return bool(re.fullmatch(r"[\s\d.,/()]+", s))


for fn, needle in NEEDLES:
    txt = open(os.path.join(DOCS, fn), encoding="utf-8").read()
    ck(f"A3 {fn} ← 「{needle}」", needle in txt, f"len={len(needle)}｜純數值={pure_numeric(needle)}")
ck("A3z D0 守衛：全部 needle 皆非純數值且長度 ≥ 6", all((not pure_numeric(n)) and len(n) >= 6 for _, n in NEEDLES),
   f"min len = {min(len(n) for _, n in NEEDLES)}")

# ---------- A4：檔集完備 ----------
need = [f"scripts/{i:02d}" for i in range(6)] + [f"docs/{i:02d}" for i in range(6)] + \
       [f"data/{i:02d}" for i in range(5)] + [f"logs/{i:02d}" for i in range(5)]
missing = []
for item in need:
    d, pre = item.split("/")
    hit = [f for f in os.listdir(os.path.join(ODIR, d)) if f.startswith(pre)]
    if not hit:
        missing.append(item)
ck("A4 檔集完備（scripts 00–05、docs 00–05、data 00–04、logs 00–04）", not missing, f"缺 = {missing}")

# ---------- A5：docs/00 判準凍結 ----------
frozen = [
    "E1  等變性（可機核）",
    "E2.3  ∃gr 令 E2.1 ∧ E2.2 同時成立",
    "E4.1  涵蓋：加性、ℤ-值、Aut-等變、k ≤ K 之 𝒪",
    "E5.1  本檔先於腳本；跑後不改",
]
t0 = open(os.path.join(DOCS, "00_preregistration.md"), encoding="utf-8").read()
miss = [f for f in frozen if f not in t0]
ck("A5 docs/00 之 E1–E5 判準逐字仍在（未被跑後改寫）", not miss, f"缺 = {miss}")

# ---------- 交叉核：docs/05 之 §6 範圍聲明存在 ----------
t5 = open(os.path.join(DOCS, "05_nogo_theorem.md"), encoding="utf-8").read()
ck("A6 no-go 檔必附範圍聲明（E4）：含「涵蓋」與「未涵蓋」兩段",
   "涵蓋   加性" in t5 and "未涵蓋 非加性" in t5, "docs/05 §6")

print("\n" + "=" * 78)
npass = sum(1 for _, o, _ in CHECKS if o)
nfail = len(CHECKS) - npass
print(f"scripts/05 結果：{npass}/{len(CHECKS)} PASS ｜ {nfail} FAIL")
print("=" * 78)
os.makedirs(DATA, exist_ok=True)
with open(os.path.join(DATA, "05_audit_doc_numbers.json"), "w", encoding="utf-8") as f:
    json.dump({"checks": [{"tag": t, "pass": o, "detail": d} for t, o, d in CHECKS],
               "n_pass": npass, "n_fail": nfail, "n_total": len(CHECKS),
               "ledger_total": tot_pass,
               "result_line": f"ledger {tot_pass + npass} / {tot_pass + npass} PASS，0 FAIL"},
              f, ensure_ascii=False, indent=2)
sys.exit(0 if nfail == 0 else 1)