#!/usr/bin/env /usr/bin/python3
# -*- coding: utf-8 -*-
"""M56 — 補做 pre-patch 備份（README.md 之改前版本）

本輪改 README.md 之前未即時備份 ⟹ 由 git HEAD 取回改前版本，落 ~/backups，
並記錄 sha256 以便日後舉證。同時備份 register.jsonl（本輪會 append 三條事件）。
"""
import hashlib
import os
import shutil
import subprocess
import sys
import time

REPO = "/home/wsl/Projects/IDCM-Original/IDCM-v11.0--Reality-Architecture"
README = os.path.join(REPO, "README.md")
REG = "/home/wsl/Projects/IDCM-Original/problem_register/register.jsonl"
BK = os.path.expanduser("~/backups")
STAMP = time.strftime("%Y%m%d_%H%M%S")


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as fh:
        for b in iter(lambda: fh.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()[:16]


def main():
    os.makedirs(BK, exist_ok=True)
    # README 之 git HEAD 版本（＝本輪改動前）
    out = os.path.join(BK, "M56_README_pre_%s.md" % STAMP)
    r = subprocess.run(["git", "show", "HEAD:README.md"], cwd=REPO,
                       capture_output=True, text=True)
    if r.returncode != 0:
        print("❌ git show 失敗：", r.stderr.strip())
        return 1
    with open(out, "w", encoding="utf-8") as fh:
        fh.write(r.stdout)
    print("README 改前版 → %s（sha %s，%d bytes）" % (out, sha(out), os.path.getsize(out)))
    # 現行版（改後）亦留一份，方便 diff
    cur = os.path.join(BK, "M56_README_post_%s.md" % STAMP)
    shutil.copy2(README, cur)
    d = subprocess.run(["git", "diff", "--stat", "--", "README.md"], cwd=REPO,
                       capture_output=True, text=True).stdout.strip()
    print("README 現版 → %s（sha %s）" % (cur, sha(cur)))
    print("git diff --stat：", d or "(none)")
    # register.jsonl 備份（append 前）
    rbk = os.path.join(BK, "M56_register_pre_%s.jsonl" % STAMP)
    shutil.copy2(REG, rbk)
    print("register.jsonl 前版 → %s（sha %s，%d bytes）"
          % (rbk, sha(rbk), os.path.getsize(rbk)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
