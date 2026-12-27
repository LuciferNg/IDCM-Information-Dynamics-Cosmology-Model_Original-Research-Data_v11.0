#!/usr/bin/env python3
"""
M50 全量重跑審計器（②③ 之機具；不匹配 scripts/[0-9][0-9]_*.py glob ⟹ 不污染正典計數）
用法：/usr/bin/python3 scripts/audit_m50.py [--compare-dir <備份根>]
  · 逐支 canon 腳本（scripts/NN_*.py）以 /usr/bin/python3 重跑（cwd = 記錄根）
  · 記錄 exit code、[PASS] 數、[FAIL] 數、stdout 行數
  · 與備份之 logs/NN_*.txt 比對 gate 數；與備份之 data/NN_*.json 比對內容
  · 輸出 audit/audit_report.json ＋ audit/audit_report.txt
"""
import argparse
import json
import os
import re
import subprocess
import sys

REC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(REC)
PY = "/usr/bin/python3"
env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")

ap = argparse.ArgumentParser()
ap.add_argument("--compare-dir", default=None)
args = ap.parse_args()

scripts = sorted(f for f in os.listdir("scripts") if re.fullmatch(r"\d{2,3}_.*\.py", f))
print(f"canon scripts = {len(scripts)}")

rows = []
for s in scripts:
    base = s[:-3]
    p = subprocess.run([PY, os.path.join("scripts", s)], capture_output=True, text=True, env=env)
    out = p.stdout + p.stderr
    npass = len(re.findall(r"^\[PASS\]", out, re.M))
    nfail = len(re.findall(r"^\[FAIL\]", out, re.M))
    ntot = len(re.findall(r"^\[PASS\]|^\[FAIL\]", out, re.M))
    # 資料檔：以 json 內之名為準（腳本自寫）
    jsons = re.findall(r"(?:data/)?([A-Za-z0-9_]+\.json) written", out)
    jpath = os.path.join("data", jsons[0]) if jsons else None
    row = {"script": s, "exit": p.returncode, "pass": npass, "fail": nfail,
           "checks": ntot, "json": jpath, "stdout_lines": out.count("\n")}
    # 與備份比對（★ EXTERNAL：內容取自他版本活樹／他 O 之檔，跨輪必變 ⟹ 不納入決定性比對）
    EXTERNAL = {"50_r49_v10_operator_identity_triage.py"}
    if args.compare_dir and s in EXTERNAL:
        row["external"] = True
        row["gate_match"] = None
        row["stdout_match"] = None
        row["json_match"] = None
    elif args.compare_dir:
        blog = os.path.join(args.compare_dir, "logs", base + ".txt")
        if os.path.exists(blog):
            btxt = open(blog, encoding="utf-8").read()
            row["base_pass"] = len(re.findall(r"^\[PASS\]", btxt, re.M))
            row["base_checks"] = len(re.findall(r"^\[PASS\]|^\[FAIL\]", btxt, re.M))
            row["gate_match"] = (row["base_pass"] == npass and row["base_checks"] == ntot)
            row["stdout_match"] = (btxt == out)
        else:
            row["base_pass"] = None
            row["gate_match"] = None
            row["stdout_match"] = None
        if jpath:
            bj = os.path.join(args.compare_dir, jpath)
            if os.path.exists(bj):
                a = open(jpath, encoding="utf-8").read()
                b = open(bj, encoding="utf-8").read()
                row["json_match"] = (a == b)
            else:
                row["json_match"] = None
        else:
            row["json_match"] = None
    rows.append(row)
    print(f"  {s:34s} exit={p.returncode} PASS={npass:3d} FAIL={nfail} "
          f"gate_match={row.get('gate_match')} json_match={row.get('json_match')} "
          f"stdout_match={row.get('stdout_match')}" + ("  [external]" if row.get("external") else ""))

os.makedirs("audit", exist_ok=True)
tot_pass = sum(r["pass"] for r in rows)
tot_fail = sum(r["fail"] for r in rows)
tot_checks = sum(r["checks"] for r in rows)
bad = [r for r in rows if r["exit"] != 0 or r["fail"] > 0]
mismatch = [r for r in rows if r.get("gate_match") is False or r.get("json_match") is False]

summary = {"scripts": len(scripts), "total_pass": tot_pass, "total_fail": tot_fail,
           "total_checks": tot_checks, "nonzero_or_fail": [r["script"] for r in bad],
           "mismatch_vs_backup": [r["script"] for r in mismatch],
           "compare_dir": args.compare_dir, "rows": rows}
with open("audit/audit_report.json", "w") as fh:
    json.dump(summary, fh, indent=1, ensure_ascii=False)
with open("audit/audit_report.txt", "w") as fh:
    fh.write(f"scripts={len(scripts)} pass={tot_pass} fail={tot_fail} checks={tot_checks}\n")
    fh.write(f"nonzero_or_fail={summary['nonzero_or_fail']}\n")
    fh.write(f"mismatch_vs_backup={summary['mismatch_vs_backup']}\n")
    for r in rows:
        fh.write(f"{r['script']} exit={r['exit']} P={r['pass']} F={r['fail']} "
                 f"gate={r.get('gate_match')} json={r.get('json_match')} out={r.get('stdout_match')}\n")
print()
print(f"TOTAL: pass={tot_pass} fail={tot_fail} checks={tot_checks}")
print(f"scripts exit!=0 or FAIL>0: {summary['nonzero_or_fail']}")
print(f"mismatch vs backup: {summary['mismatch_vs_backup']}")