#!/usr/bin/env /usr/bin/python3
# -*- coding: utf-8 -*-
"""M56 / GN12 探測：18 項 v1 未收之新活項 —— 讀 final_result.md 頭部以判態（唯讀）"""
import os
import subprocess

PR = "/home/wsl/Projects/IDCM-Original/problem_register"
V10 = "/home/wsl/Projects/IDCM-Original/IDCM-v10.0--It-From-Beat/"
PIDS = "O74 O79 O82 O89 O91 O172 O261 O263 O264 O265 O267 P16 P17 P18 P19 P20 O121/recurrence O144/P4".split()


def main():
    for p in PIDS:
        r = subprocess.run(["/usr/bin/python3", "register.py", "query", "--pid", p,
                            "--desc", "--limit", "1", "--fields", "ts,kind,ref"],
                           cwd=PR, capture_output=True, text=True)
        line = r.stdout.strip().splitlines()[-1]
        ref = line.split("|")[-1].strip()
        if ref.startswith("/"):
            path = ref
        elif ref.startswith("../"):
            path = os.path.normpath(V10 + ref[3:])
        else:
            path = os.path.normpath(V10 + ref)
        d = os.path.dirname(path)
        for _ in range(4):
            if os.path.exists(os.path.join(d, "01_problem_record.md")):
                break
            d = os.path.dirname(d)
        fr = os.path.join(d, "final_result.md")
        print("=" * 74)
        print(p, "|", os.path.basename(d), "| fr:", os.path.exists(fr))
        if os.path.exists(fr):
            for l in open(fr, encoding="utf-8", errors="replace").read().splitlines()[:22]:
                if l.strip():
                    print("  ", l[:150])


if __name__ == "__main__":
    main()
