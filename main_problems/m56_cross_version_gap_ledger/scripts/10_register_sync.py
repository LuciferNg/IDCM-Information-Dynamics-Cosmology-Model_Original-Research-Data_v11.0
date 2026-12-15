#!/usr/bin/env /usr/bin/python3
# -*- coding: utf-8 -*-
"""M56 / register 同步（收口 + 回執）

· close M56（verdict=partial）
· 回執 M54（H2 入帳）、M55（ZZ1 入帳）⟹ 清「待承接」
可重跑：先讀 register.jsonl 尾段，已做即略。
"""
import json
import os
import subprocess
import sys

PR = "/home/wsl/Projects/IDCM-Original/problem_register"
REG = os.path.join(PR, "register.jsonl")
REF = "../IDCM-v11.0--Reality-Architecture/main_problems/m56_cross_version_gap_ledger/final_result.md"
REF54 = "../IDCM-v11.0--Reality-Architecture/main_problems/m56_cross_version_gap_ledger/docs/04_attribution.md"
REF55 = "../IDCM-v11.0--Reality-Architecture/main_problems/m56_cross_version_gap_ledger/docs/09_resistance.md"


def run(*args):
    r = subprocess.run([sys.executable, "register.py"] + list(args),
                       cwd=PR, capture_output=True, text=True)
    print("$ register.py " + " ".join(args))
    print((r.stdout or "").strip())
    if r.returncode != 0:
        print((r.stderr or "").strip())
        sys.exit(r.returncode)
    return r.stdout


def done(kind, target=None):
    with open(REG, encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            r = json.loads(line)
            if r.get("pid") != "M56" or r.get("kind") != kind:
                continue
            if target and r.get("target_pid") != target:
                continue
            return True
    return False


def main():
    if not done("closed"):
        run("close", "--pid", "M56", "--verdict", "partial", "--ref", REF,
            "--note", "帳已立：226=真缺口142(S129/D9/B4)+帳務55+已死18+待核11；"
                      "R_v10=1.36／R_v11=0；環5個；三件優先已出。38/38 審計。")
    else:
        print("· M56 已 closed，略")

    if not done("handed_off", "M54"):
        run("handoff", "--pid", "M56", "--target-pid", "M54", "--ref", REF54,
            "--note", "回執：H2 已入帳（時間／演化缺口=v11 無主，列 GN3；"
                      "零錨五處記帳合一）。帳本見 M56 docs/04 §六。")
    else:
        print("· M54 回執已發，略")

    if not done("handed_off", "M55"):
        run("handoff", "--pid", "M56", "--target-pid", "M55", "--ref", REF55,
            "--note", "回執：ZZ1 已入帳（率層≡零錨，H56-4；N=1.5728e60）。"
                      "R_v11=0/19 已記。帳本見 M56 docs/09。")
    else:
        print("· M55 回執已發，略")
    return 0


if __name__ == "__main__":
    sys.exit(main())
