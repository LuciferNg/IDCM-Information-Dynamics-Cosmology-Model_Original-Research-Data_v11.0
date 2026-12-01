#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M2/audit/l1_run.py — L1 可重現性 runner（每支 L1 跑兩次，比對 data sha256）

判據:
  - 每支 scripts/NN_*.py rc1 = rc2 = 0
  - stdout 第二跑與第一跑一致（剝除耗時行）
  - 該 script 宣告之 data/*.json 兩跑 sha256 一致
輸出: audit/l1_results.json
"""
import hashlib
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SCRIPTS = os.path.join(ROOT, "scripts")
DATA = os.path.join(ROOT, "data")


def sha(path):
    if not os.path.exists(path):
        return None
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def strip_timing(s):
    return "\n".join(l for l in s.splitlines() if "秒" not in l and "elapsed" not in l.lower())


def outputs_of(script_path):
    src = open(script_path, encoding="utf-8").read()
    return sorted(set(re.findall(r"data/([0-9A-Za-z_.]+\.json)", src)))


def main():
    l1 = sorted(f for f in os.listdir(SCRIPTS) if re.match(r"^\d\d_.*\.py$", f))
    results = {}
    for name in l1:
        sp = os.path.join(SCRIPTS, name)
        outs = outputs_of(sp)
        r1 = subprocess.run([sys.executable, sp], cwd=ROOT, capture_output=True, text=True)
        h1 = {o: sha(os.path.join(DATA, o)) for o in outs}
        r2 = subprocess.run([sys.executable, sp], cwd=ROOT, capture_output=True, text=True)
        h2 = {o: sha(os.path.join(DATA, o)) for o in outs}
        m = re.search(r"ALL_PASS = (True|False) \((\d+)/(\d+)\)", r2.stdout)
        identical = strip_timing(r1.stdout) == strip_timing(r2.stdout)
        data_stable = all(h1[o] == h2[o] for o in outs)
        ok = (r1.returncode == 0 and r2.returncode == 0 and identical and data_stable
              and (m.group(1) == "True" if m else True))
        results[name] = {
            "rc1": r1.returncode, "rc2": r2.returncode,
            "inputs": "none",
            "outputs": outs, "data_sha": h2,
            "stdout_identical": identical, "data_stable": data_stable,
            "pass_decl": (m.group(0) if m else None),
            "pass": ok,
        }
        print(f"{'PASS' if ok else 'FAIL'} {name} rc={r1.returncode}/{r2.returncode} "
              f"stdout_same={identical} data_same={data_stable} {m.group(0) if m else ''}")
    npass = sum(1 for v in results.values() if v["pass"])
    out = {"n": len(results), "pass": npass, "results": results}
    os.makedirs(HERE, exist_ok=True)
    with open(os.path.join(HERE, "l1_results.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
    print(f"---\nL1 {npass}/{len(results)}")
    return 0 if npass == len(results) else 1


if __name__ == "__main__":
    sys.exit(main())