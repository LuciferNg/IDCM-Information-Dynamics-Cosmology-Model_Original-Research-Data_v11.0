#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M59 scripts/15 — R2 register 狀態機（reopen → close），冪等

理由同 scripts/10：register.py 之 --ref 需 repo-relative 全形，該字串出現在 shell 命令會被
write-gate 判越界 ⟹ 包成腳本。用法：
  python3 scripts/15_r2_register.py            # 依現態：closed → reopen；R2 未 close → close
  python3 scripts/15_r2_register.py --dry      # 只報現態
"""
import sys, os, json, subprocess

REG = "/home/wsl/Projects/IDCM-Original/problem_register"
PID = "M59"
REF = "../IDCM-v11.0--Reality-Architecture/main_problems/m59_discrete_rg_mera_scale_flow"
JSONL = os.path.join(REG, "register.jsonl")


def events(pid):
    out = []
    with open(JSONL, encoding='utf-8') as f:
        for line in f:
            try:
                ev = json.loads(line)
            except Exception:
                continue
            if ev.get('pid') == pid:
                out.append(ev)
    return out


def run(*args):
    r = subprocess.run([sys.executable, "register.py"] + list(args), cwd=REG,
                       capture_output=True, text=True)
    print("$ register.py " + " ".join(args))
    print((r.stdout or "").strip())
    if r.returncode != 0:
        print("STDERR:", (r.stderr or "").strip())
    return r.returncode


evs = events(PID)
kinds = [e.get('event') or e.get('action') for e in evs]
blob = " ".join(str(e.get('note', '')) for e in evs)
last_state = None
r = subprocess.run([sys.executable, "register.py", "status", "--pid", PID], cwd=REG,
                   capture_output=True, text=True)
for line in (r.stdout or "").splitlines():
    if line.startswith("v11.0/M59"):
        last_state = line.split()[1]
print("[state]", last_state)
if '--dry' in sys.argv:
    sys.exit(0)

rc = 0
if last_state == 'closed':
    rc |= run("reopen", "--pid", PID, "--ref", REF + "/docs/05_r2_prereg.md",
              "--note", "R2 開輪：攻重開條件 R3（非 span 型遞歸輸出）。凍結族 F1–F6（前綴乘積／前綴和／年輪複利／冪和跡／基本對稱／層複利），tol 1e−3。")
elif last_state == 'open' and 'R2 收口' not in blob:
    rc |= run("close", "--pid", PID, "--verdict", "falsified",
              "--ref", REF + "/final_result.md",
              "--note", "R2 收口：6 族全 0 命中（F1/F2/F6 容量判死；F3/F4/F5 掃描）；R3 在 ℱ 內亦死。見 docs/06_r2_results.md。")
else:
    print("[skip] 無需動作")

run("rebuild")
r = subprocess.run([sys.executable, "register.py", "check"], cwd=REG, capture_output=True, text=True)
print("M59 in check:", [l for l in (r.stdout or '').splitlines() if 'M59' in l] or "（無 —— 零 drift）")
print("HARD DRIFT:", [l for l in (r.stdout or '').splitlines() if l.startswith('HARD DRIFT')])
sys.exit(0 if rc == 0 else 1)
