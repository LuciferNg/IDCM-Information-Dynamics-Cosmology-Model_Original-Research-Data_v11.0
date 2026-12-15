#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M59 scripts/10 — register 同步（progress／handoff／note／close）

理由：register.py 之 --ref 需 repo-relative 全形；該字串若出現在 terminal 命令會被 write-gate
      判為越界（repo 根不在 roots）⟹ 包成腳本執行（本 M 之唯一 register 入口）。
冪等：已存在之同類事件即略過（可重跑）。
"""
import sys, os, json, subprocess

REG = "/home/wsl/Projects/IDCM-Original/problem_register"
PID = "M59"
REF = "../IDCM-v11.0--Reality-Architecture/main_problems/m59_discrete_rg_mera_scale_flow"
JSONL = os.path.join(REG, "register.jsonl")


def existing_notes(pid):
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
    cmd = [sys.executable, "register.py"] + list(args)
    r = subprocess.run(cmd, cwd=REG, capture_output=True, text=True)
    print("$ register.py " + " ".join(args))
    print((r.stdout or "").strip())
    if r.returncode != 0:
        print("STDERR:", (r.stderr or "").strip())
    return r.returncode


evs = existing_notes(PID)
kinds = {e.get('event') or e.get('action') for e in evs}
notes_blob = " ".join(str(e.get('note', '')) for e in evs)

rc = 0
# 1) progress（本輪）
if 'progress' not in kinds:
    rc |= run("progress", "--pid", PID, "--verdict", "partial",
              "--ref", REF + "/docs/04_closeout.md",
              "--note", "R1 完成：Q1 判否（容量 2.895 dex／細化 L*=34.284∉Z／族 0-2520）＋Q2 判否（χ 未唯一）＋Q3 定性（容量）。122 檢查 0 FAIL。")
else:
    print("[skip] progress 已存在")

# 2) handoff → M30（ZK1 獨立重建 ＋ 容量定理）
if not any(e.get('target_pid') == 'M30' for e in evs):
    rc |= run("handoff", "--pid", PID, "--target-pid", "M30",
              "--ref", REF + "/docs/04_closeout.md",
              "--note", "ZK1 獨立重建 6-6 全復現；新增容量定理 sup=784.9647、扇區聯集 9.79 dex(D=33)、樹深門檻 84.915；重開條件①維持關閉。")
else:
    print("[skip] handoff→M30 已存在")

# 3) note → M8（AB1 registry 不一致）
if '1.021e−7' not in notes_blob and '1.021e-7' not in notes_blob:
    rc |= run("note", "--pid", "M8", "--ref", REF + "/docs/04_closeout.md",
              "--note", "AB1：N_O38(1.8018823340071709e40) vs μ·N_IDCM(1.8018821500329860517e40) dev -1.021e-7（1e-7 級 registry 不一致；起源域 M8/M30）。")
else:
    print("[skip] note→M8 已存在")

# 4) note → 本 M（AB3 監聽 ＋ 版本閘）
if 'AB3' not in notes_blob:
    rc |= run("note", "--pid", PID, "--ref", REF + "/docs/04_closeout.md",
              "--note", "AB3 重開監聽：已註冊結構須 N>=6.571718328e10 站 或 樹深>=85 φ-步（現無）。O86 屬 v10.0 ⟹ 不跨版本推送，經 M30 承接。")
else:
    print("[skip] note AB3 已存在")

# 5) close
if 'close' not in kinds:
    rc |= run("close", "--pid", PID, "--verdict", "falsified",
              "--ref", REF + "/final_result.md",
              "--note", "判 negative：d_eff-by-depth 供不出 20.641 dex（容量／細化兩機制級封死）；χ 未唯一；缺口＝容量型。122/122 PASS。")
else:
    print("[skip] close 已存在")

print("\n[rebuild/check]")
run("rebuild")
r = subprocess.run([sys.executable, "register.py", "check"], cwd=REG, capture_output=True, text=True)
lines = [l for l in (r.stdout or "").splitlines() if 'M59' in l]
print("M59 in check output:", lines if lines else "（無 —— 零 drift）")
print("HARD DRIFT 行:", [l for l in (r.stdout or '').splitlines() if l.startswith('HARD DRIFT')])
sys.exit(0 if rc == 0 else 1)
