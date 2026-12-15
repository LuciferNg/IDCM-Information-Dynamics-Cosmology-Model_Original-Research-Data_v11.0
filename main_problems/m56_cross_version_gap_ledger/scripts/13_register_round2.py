#!/usr/bin/env /usr/bin/python3
# -*- coding: utf-8 -*-
"""M56 / register：第二輪（原文覆核）progress 記錄（idempotent）

state 維持 partial；只追加一條 progress，指向 docs/10_verify.md。
"""
import json
import os
import subprocess
import sys

PR = "/home/wsl/Projects/IDCM-Original/problem_register"
REG = os.path.join(PR, "register.jsonl")
REF = "../IDCM-v11.0--Reality-Architecture/main_problems/m56_cross_version_gap_ledger/docs/10_verify.md"
NOTE = ("第二輪 GN1+GN2 原文覆核：52 項逐項引原文、50 改判；四態 S53/D9/B3/X16＋"
        "A5/A2-45/U1；真缺口 146（高估 54.8%）；R_v10=16/11；環 11；42/42 審計。"
        "P9/O49 原判 X 撤回（原文已閉合）。")


def main():
    for line in open(REG, encoding="utf-8"):
        line = line.strip()
        if not line:
            continue
        r = json.loads(line)
        if r.get("pid") == "M56" and r.get("ref") == REF:
            print("· 已記錄，略")
            return 0
    r = subprocess.run([sys.executable, "register.py", "progress", "--pid", "M56",
                        "--verdict", "partial", "--ref", REF, "--note", NOTE],
                       cwd=PR, capture_output=True, text=True)
    print((r.stdout or "").strip() or (r.stderr or "").strip())
    return r.returncode


if __name__ == "__main__":
    sys.exit(main())
