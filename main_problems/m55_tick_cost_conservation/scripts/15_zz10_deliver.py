#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M55 scripts/15 — ZZ10 → M56：ZA2 撤回外派、改為本 M 內處置（不逆版本發還）

依調律者指示「ZA2 屬 v10，不逆版本發還」＋2026-12-17 例外「上游屬非 v11 不發還，
歸本 M 內處置」。ZZ5 曾把 ZA2 以「真空扇區唯一待核」名義發往 M56；本條更正為：
M55 已內處置（docs/08，A2 條件式閉環），M56 只需記錄「無需動作、非缺口」。
可重跑：已見 ZZ10 即略。
"""
import os
import subprocess
import sys

REG = "/home/wsl/Projects/IDCM-Original/problem_register"
REF_BASE = "../IDCM-v11.0--Reality-Architecture/main_problems/m55_tick_cost_conservation"
PID = "M55"

NOTE = ("ZZ10【更正 ZZ5：ZA2 不逆版本發還，改本 M 內處置】：依調律者指示（ZA2 屬 v10）＋12-17 例外，"
        "M55 已在記錄內處置 V_Λ 之結構性（docs/08，scripts/14 23/23）：①算術自我一致 "
        "246+18+Δ+19 = 283.0821（Δ = 0.0821；246 = 4⟨W⟩² = E_sync）；②觀測充分 ρ_Λ = M_Pl⁴e^{−V_Λ} "
        "差 1.69e−4；③Δ 非自由（0.017% 吻合釘 Δ 至 ±1.69e−4；e^{Δ} = 8.6% ⟹ 自由即被觀測排除）；"
        "④若 V_Λ 取前提 ⟹ N 預言 −0.62%，零新參數。判 = A2 條件式閉環，唯一條件 = v10 O240 之推導"
        "（本 M 不裁、不向其發任何事件）。⟹ 請 ledger 記『M55 內處置、非 v11 無主缺口』，無需動作。")


def run(*args):
    r = subprocess.run([sys.executable, "register.py"] + list(args),
                       cwd=REG, capture_output=True, text=True)
    print(((r.stdout or "") + (r.stderr or "")).strip() or "(no output)")
    print("-" * 70)
    return r.returncode


def status(pid):
    r = subprocess.run([sys.executable, "register.py", "status", "--pid", pid],
                       cwd=REG, capture_output=True, text=True)
    return (r.stdout or "") + (r.stderr or "")


print("=" * 78)
print("M55 scripts/15 — ZZ10（ZA2 內處置，撤回外派）")
print("=" * 78)

if "ZZ10" in status("M56"):
    print("[skip] ZZ10 已存在")
else:
    rc = run("handoff", "--pid", PID, "--target-pid", "M56",
             "--ref", REF_BASE + "/docs/08_za2_internal.md", "--note", NOTE)
    if rc != 0:
        print("!! ZZ10 失敗 rc=%d" % rc)

st = status("M56")
hit = [ln.strip() for ln in st.splitlines() if ("from " + PID) in ln and "ZZ10" in ln]
print("\n讀回 M56 incoming：%s" % ("OK" if hit else "未見 ⟹ 檢查"))
if hit:
    print("   " + hit[-1][:170])
print("\nRESULT: %d/1 PASS" % (1 if hit else 0))
if not hit:
    raise SystemExit(1)