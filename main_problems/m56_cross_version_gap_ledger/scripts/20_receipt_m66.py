#!/usr/bin/env /usr/bin/python3
# -*- coding: utf-8 -*-
"""M56 / 第五輪回執 M66（VB7／VA9-VA10：G9／G10 編排判詞）—— idempotent"""
import json
import os
import subprocess
import sys

PR = "/home/wsl/Projects/IDCM-Original/problem_register"
REG = os.path.join(PR, "register.jsonl")
REF = "../IDCM-v11.0--Reality-Architecture/main_problems/m56_cross_version_gap_ledger/docs/14_g9_g10_orchestration.md"
NOTE = ("回執 VB7／VA9-VA10：G9 宣告不開（①O243 closed 三線 no-go ②V_Λ 恆等式無 dof⟹w(z)≡−1 "
        "③M54 forcer∅；觸發器 T1 時變Λeff／T2 新算子／T3 O243 重開）；"
        "G10 不另開——v10 O260@P16(negative)＋P1＋O168 已有 worker，v11 開＝重複記帳。見 docs/14。")


def main():
    for line in open(REG, encoding="utf-8"):
        line = line.strip()
        if not line:
            continue
        r = json.loads(line)
        if r.get("pid") == "M56" and r.get("ref") == REF:
            print("· 已回執，略")
            return 0
    r = subprocess.run([sys.executable, "register.py", "handoff", "--pid", "M56",
                        "--target-pid", "M66", "--ref", REF, "--note", NOTE],
                       cwd=PR, capture_output=True, text=True)
    print((r.stdout or "").strip() or (r.stderr or "").strip())
    return r.returncode


if __name__ == "__main__":
    sys.exit(main())
