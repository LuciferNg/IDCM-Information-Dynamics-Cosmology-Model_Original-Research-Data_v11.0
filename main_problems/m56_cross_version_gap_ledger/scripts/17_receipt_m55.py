#!/usr/bin/env /usr/bin/python3
# -*- coding: utf-8 -*-
"""M56 / 回執 M55（3 條：ZZ1 更正、ZZ5、ZZ6）—— idempotent"""
import json
import os
import subprocess
import sys

PR = "/home/wsl/Projects/IDCM-Original/problem_register"
REG = os.path.join(PR, "register.jsonl")
REF = "../IDCM-v11.0--Reality-Architecture/main_problems/m56_cross_version_gap_ledger/docs/12_sector_map.md"
NOTE = ("回執（3 條）：ZZ1 更正接受（scripts/16 三項一致：rel 1.37e−5／|1−x|2.67e−6）；"
        "判「一個計數、兩條缺口」：真空→O240 條件式閉環（O86/R1→A2）、"
        "質量 M₀/M_Pl→S 歸 M8。ZZ5/ZZ6 入帳（錨=G 已 B）。零錨環解 5→4。")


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
