#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M59 scripts/25 — R5 開輪 ref 更正（register append-only）

首跑 `15_r2_register.py --round R5` 時 PREREG 地圖尚未含 R5 ⟹ reopen 之 --ref 回落至
docs/05_r2_prereg.md（事件不改）；此處補記正確 ref 為 docs/11_r5_prereg.md。
"""
import sys, os, subprocess

REG = "/home/wsl/Projects/IDCM-Original/problem_register"
REF = "../IDCM-v11.0--Reality-Architecture/main_problems/m59_discrete_rg_mera_scale_flow"
NOTE = ("R5 開輪 ref 更正：R5 reopen 事件之 --ref 因腳本地圖未列 R5 而回落至 docs/05_r2_prereg.md；"
        "正確應為 docs/11_r5_prereg.md（凍結族：16 條典範 Δ^m 譜律 ＋ 31 個被逼整數）。事件不改。")

r = subprocess.run([sys.executable, "register.py", "note", "--pid", "M59",
                    "--ref", REF + "/docs/11_r5_prereg.md", "--note", NOTE],
                   cwd=REG, capture_output=True, text=True)
print((r.stdout or "").strip() or (r.stderr or "").strip())
r2 = subprocess.run([sys.executable, "register.py", "check"], cwd=REG, capture_output=True, text=True)
print("M59:", [l for l in (r2.stdout or '').splitlines() if 'M59' in l] or "零 drift")
print("DRIFT:", [l for l in (r2.stdout or '').splitlines() if l.startswith('HARD DRIFT')])
sys.exit(0 if r.returncode == 0 else 1)
