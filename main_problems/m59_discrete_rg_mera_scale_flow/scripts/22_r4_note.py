#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M59 scripts/22 — R4 收口更正（register append-only）

首跑 `15_r2_register.py --round R4 --close` 之 close note 因地圖未列 R4 而回落至 R2 文案
（事件已寫，不改）；此處以 note 補正，並記明該 fallback。
"""
import sys, os, subprocess

REG = "/home/wsl/Projects/IDCM-Original/problem_register"
REF = "../IDCM-v11.0--Reality-Architecture/main_problems/m59_discrete_rg_mera_scale_flow"
NOTE = ("R4 收口補正（前一日之 close note 因地圖未列 R4 而回落至 R2 文案；事件不改）："
        "窗反推 h* = log2(N_need) = 35.93555159 ∉ Z；h11 = 36 精確（8+3+1+24 = N_d−2B = 3^2·4 = 6^2）"
        "⟹ 無 4％ 鬆動；q* = 0.04368911987 之修正族 2,867 個 ⟹ 0 bit；類別屬位元型需 68.56811 bit ∉ Z。"
        "2^{h11} 讀法死；R3 門 A 維持封閉。水位 27 檢查（L1 15／L3 12）⟹ 累計 266。")

r = subprocess.run([sys.executable, "register.py", "note", "--pid", "M59",
                    "--ref", REF + "/docs/10_r4_results.md", "--note", NOTE],
                   cwd=REG, capture_output=True, text=True)
print((r.stdout or "").strip() or (r.stderr or "").strip())
r2 = subprocess.run([sys.executable, "register.py", "check"], cwd=REG, capture_output=True, text=True)
print("M59:", [l for l in (r2.stdout or '').splitlines() if 'M59' in l] or "零 drift")
print("DRIFT:", [l for l in (r2.stdout or '').splitlines() if l.startswith('HARD DRIFT')])
sys.exit(0 if r.returncode == 0 else 1)
