#!/usr/bin/env /usr/bin/python3
# -*- coding: utf-8 -*-
"""M56 / 第四輪回執 M55（5 條：RP2、ZZ7、ZZ8、ZZ10、ZZ11）—— idempotent"""
import json
import os
import subprocess
import sys

PR = "/home/wsl/Projects/IDCM-Original/problem_register"
REG = os.path.join(PR, "register.jsonl")
REF = "../IDCM-v11.0--Reality-Architecture/main_problems/m56_cross_version_gap_ledger/docs/13_return_handling.md"
NOTE = ("回執（5 條）：RP2 收；本帳從未記 N_tick 二義（grep 0 命中）⟹ 無需更正，60/41 定論已記。"
        "ZZ8 已核（M62 falsified／M63 negative／M59 falsified 吻合）⟹ ZA1 不掛牌。"
        "ZZ11 採納：O86/R1 A2→I 恆等式型；真空非缺口非閉環；真缺口 145 不變。"
        "μ≡M₀/M_Pl,unred=2.2852626e−21 與 M63 一致；red/unred 比=√(8π)。")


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
                        "--target-pid", "M55", "--ref", REF, "--note", NOTE],
                       cwd=PR, capture_output=True, text=True)
    print((r.stdout or "").strip() or (r.stderr or "").strip())
    return r.returncode


if __name__ == "__main__":
    sys.exit(main())
