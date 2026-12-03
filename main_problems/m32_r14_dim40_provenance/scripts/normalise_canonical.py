#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""normalise_canonical.py — 剝除 canonical logs / data 內之耗時欄（L198／L199）

用途：令重跑結果 byte-identical。時序資訊寫入 logs/_timing_meta.txt（append-only）。
規則：
  json ："seconds": <num> → 0.0 ；"sec": <num> → 0.0（鍵保留，結構不變）
  log  ：[<num>s] → 刪；｜<num>s → ｜—；行尾空白 + <num>s → 刪
用法：/usr/bin/python3 scripts/normalise_canonical.py [--check]
      --check：只報將被改動之檔案，不寫入（供審計用）
"""
import glob
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOGS = os.path.join(HERE, "logs")
DATA = os.path.join(HERE, "data")
META = os.path.join(LOGS, "_timing_meta.txt")

RE_JSON_NUM = re.compile(r'("(?:seconds|sec)"\s*:\s*)([-+0-9.eE]+)')
RE_BRACKET = re.compile(r"\s*\[[0-9]+(?:\.[0-9]+)?s\]")
RE_BAR = re.compile(r"｜\s*[0-9]+(?:\.[0-9]+)?s\b")
RE_TAIL = re.compile(r"[ \t]{2,}[0-9]+(?:\.[0-9]+)?s[ \t]*$")


def norm_text(txt):
    return RE_TAIL.sub("", RE_BAR.sub("｜—", RE_BRACKET.sub("", txt)))


def norm_json(txt):
    return RE_JSON_NUM.sub(lambda m: m.group(1) + "0.0", txt)


def main():
    check = "--check" in sys.argv
    changed = []
    meta_lines = []
    for path in sorted(glob.glob(os.path.join(LOGS, "*.log"))):
        with open(path, encoding="utf-8") as fh:
            old = fh.read()
        new = norm_text(old)
        if new != old:
            changed.append(os.path.basename(path))
            for a, b in zip(old.splitlines(), new.splitlines()):
                if a != b:
                    meta_lines.append(f"{os.path.basename(path)}\t{a.strip()[-120:]}")
            if not check:
                with open(path, "w", encoding="utf-8") as fh:
                    fh.write(new)
    for path in sorted(glob.glob(os.path.join(DATA, "*.json"))):
        with open(path, encoding="utf-8") as fh:
            old = fh.read()
        new = norm_json(old)
        if new != old:
            try:
                json.loads(new)
            except Exception as exc:                       # noqa: BLE001
                print(f"  [SKIP] {os.path.basename(path)}：正則化後非合法 JSON（{exc}）")
                continue
            changed.append(os.path.basename(path))
            if not check:
                with open(path, "w", encoding="utf-8") as fh:
                    fh.write(new)
    if meta_lines and not check:
        with open(META, "a", encoding="utf-8") as fh:
            fh.write("=== run ===\n")
            fh.write("\n".join(meta_lines) + "\n")
    print(f"  normalise_canonical：需改動 {len(changed)} 檔"
          + ("（check 模式，未寫入）" if check else ""))
    for c in changed:
        print(f"    - {c}")
    return 0


if __name__ == "__main__":
    sys.exit(main())