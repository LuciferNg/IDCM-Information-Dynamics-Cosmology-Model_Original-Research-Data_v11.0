#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M55 scripts/11 — 本輪（全鏈審計輪）狀態回送：ZZ7 → M56

內容：
  ① M55 全鏈審計完成（scripts/10，106/106 PASS；計算 199＋register 自檢 8）
  ② 殘留狀態更新（TZ1 自裁結案；TZ2 已拆兩扇區；TZ3 已結；TZ4 已掛 ZZ6）
  ③ **新開放問題（v11 無主）**：M₀ defect-anchor 之「新算子類載體」—— M30 判 (b) 須新算子類
     （gap 17.746 dex ≫ 容量 2.895 dex），v11 未有記錄認領 ⟹ 請 ledger 掛牌待立項
可重跑：已見 ZZ7 即略。
"""
import os
import subprocess
import sys

REG = "/home/wsl/Projects/IDCM-Original/problem_register"
REF_BASE = "../IDCM-v11.0--Reality-Architecture/main_problems/m55_tick_cost_conservation"
PID = "M55"


def run(*args):
    r = subprocess.run([sys.executable, "register.py"] + list(args),
                       cwd=REG, capture_output=True, text=True)
    out = ((r.stdout or "") + (r.stderr or "")).strip()
    print("$ register.py " + " ".join(args[:3]) + " …")
    print(out or "(no output)")
    print("-" * 70)
    return r.returncode


def status(pid):
    r = subprocess.run([sys.executable, "register.py", "status", "--pid", pid],
                       cwd=REG, capture_output=True, text=True)
    return (r.stdout or "") + (r.stderr or "")


NOTE = ("ZZ7（M55 全鏈審計回送）：scripts/10 = 106/106 PASS；計算 199（01–04,06,08）＋"
        "register 自檢 8（07:3／09:5）；確定性 byte-identical 6/6；數字漂移 24/24 全中；"
        "斷鏈 0；四件套 registry 塊 = register 一致。殘留：TZ1 結（自裁：模型 A 撤回）、"
        "TZ2 拆（真空 A2／質量 S@M8）、TZ3 結、TZ4 已掛 ZZ6。★ 新開放問題（v11 無主）："
        "M₀ defect-anchor 之新算子類載體 —— M30 (b) 判須新算子類（17.746 dex ≫ 容量 2.895 dex），"
        "v11 無記錄認領 ⟹ 請掛牌待立項。")

print("=" * 78)
print("M55 scripts/11 — 本輪狀態回送（ZZ7 → M56）")
print("=" * 78)

if "ZZ7" in status("M56"):
    print("[skip] ZZ7 已存在")
else:
    rc = run("handoff", "--pid", PID, "--target-pid", "M56",
             "--ref", REF_BASE + "/docs/07_full_chain_audit.md", "--note", NOTE)
    if rc != 0:
        print("!! ZZ7 失敗 rc=%d" % rc)

st = status("M56")
hit = [ln.strip() for ln in st.splitlines() if ("from " + PID) in ln and "ZZ7" in ln]
print("\n讀回 M56 incoming：%s" % ("OK" if hit else "未見 ⟹ 檢查"))
if hit:
    print("   " + hit[-1][:170])
print("\nRESULT: %d/1 PASS" % (1 if hit else 0))
if not hit:
    raise SystemExit(1)
