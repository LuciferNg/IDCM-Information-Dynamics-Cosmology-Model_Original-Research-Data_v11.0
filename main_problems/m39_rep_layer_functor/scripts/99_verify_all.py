#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M39 scripts/99 — 水位總核（verify-all）
======================================
重跑 scripts/01–05，核對「PASS 數」與 docs/03 所記水位一致：
    01: 16/16｜02: 13/15｜03: 4/5｜04: 9/10｜05: 5/7
差異 ⟹ 記錄與機核不一致，必須修正（不得只改文檔）。

同時核每支腳本之 data/*.json 已寫出。零 import 上游。
"""
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ODIR = os.path.dirname(HERE)

EXPECT = {
    "01_reconstruction_gate.py": (16, 16),
    "02_block_structure.py": (13, 15),
    "03_grading_gate.py": (4, 5),
    "04_natural_bigrading_and_zoo.py": (9, 10),
    "05_complete_pool.py": (5, 7),
    "06_m37_compat.py": (5, 5),
    "07_sign_side.py": (10, 11),
    "08_dim134_split.py": (1, 3),
    "09_natural_selection.py": (5, 6),
    "10_natural_idempotent_and_carrier.py": (3, 3),
    "11_schur_pool_official.py": (4, 5),
    "12_n8_joint_precheck.py": (3, 3),
}
DATA = {
    "01_reconstruction_gate.py": "01_reconstruction_gate.json",
    "02_block_structure.py": "02_block_structure.json",
    "03_grading_gate.py": "03_grading_gate.json",
    "04_natural_bigrading_and_zoo.py": "04_natural_bigrading_and_zoo.json",
    "05_complete_pool.py": "05_complete_pool.json",
    "06_m37_compat.py": "06_m37_compat.json",
    "07_sign_side.py": "07_sign_side.json",
    "08_dim134_split.py": "08_dim134_split.json",
    "09_natural_selection.py": "09_natural_selection.json",
    "10_natural_idempotent_and_carrier.py": "10_natural_idempotent_and_carrier.json",
    "11_schur_pool_official.py": "11_schur_pool_official.json",
    "12_n8_joint_precheck.py": "12_n8_joint_precheck.json",
}

rows = []
ok_all = True
for s, (ep, et) in EXPECT.items():
    path = os.path.join(HERE, s)
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    r = subprocess.run(["/usr/bin/python3", path], capture_output=True, text=True, env=env, timeout=600)
    # ★ 以 data JSON 之 n_pass／n_total 為準（唔可以只比 EXPECT 自己）
    dp = os.path.join(ODIR, "data", DATA[s])
    np_, nt_ = None, None
    if os.path.isfile(dp):
        with open(dp, encoding="utf-8") as f:
            j = json.load(f)
        np_, nt_ = j.get("n_pass"), j.get("n_total")
    ok = (np_ == ep and nt_ == et)
    rows.append({"script": s, "rc": r.returncode, "actual": f"{np_}/{nt_}", "expect": f"{ep}/{et}", "ok": ok})
    print(f"[{'OK  ' if ok else 'FAIL'}] {s:<34} rc={r.returncode}｜實跑 {np_}/{nt_}｜期望 {ep}/{et}")
    if not ok:
        ok_all = False
    if r.returncode not in (0, 1):
        print("    stderr:", r.stderr[-800:])

print("\n── data 檔核對 ──")
for s, d in DATA.items():
    p = os.path.join(ODIR, "data", d)
    exists = os.path.isfile(p)
    print(f"[{'OK  ' if exists else 'MISS'}] {d}")
    if exists:
        with open(p, encoding="utf-8") as f:
            j = json.load(f)
        print(f"        n_pass = {j.get('n_pass')}/{j.get('n_total')}｜verdict = {str(j.get('verdict'))[:60]}")
    if not exists:
        ok_all = False

print("\n" + "=" * 70)
print("verify-all：" + ("全綠（水位與 docs/03 一致）" if ok_all else "有差異，須修正"))
print("=" * 70)
sys.exit(0 if ok_all else 1)