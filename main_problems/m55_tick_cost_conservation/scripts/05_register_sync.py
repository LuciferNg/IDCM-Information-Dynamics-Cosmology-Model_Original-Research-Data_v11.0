#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M55 scripts/05 — register 收口同步（note → handoff ×3 → close）

用途：把本輪判詞寫入 problem_register（append-only），全部經 subprocess 呼叫
`register.py`，cwd = problem_register（受閘 session 內唯一合法載體）。
可重跑：先讀 `register.py log --pid M55`，已做之動作即略。
"""
import os
import subprocess
import sys

REG = "/home/wsl/Projects/IDCM-Original/problem_register"
REF_BASE = "../IDCM-v11.0--Reality-Architecture/main_problems/m55_tick_cost_conservation"
PID = "M55"


def run(*args):
    cmd = [sys.executable, "register.py"] + list(args)
    r = subprocess.run(cmd, cwd=REG, capture_output=True, text=True)
    out = (r.stdout or "") + (r.stderr or "")
    print("$ register.py " + " ".join(args[:3]) + (" …" if len(args) > 3 else ""))
    print((out.strip() or "(no output)"))
    print("-" * 70)
    return r.returncode, out


def log_now():
    r = subprocess.run([sys.executable, "register.py", "log", "--pid", PID],
                       cwd=REG, capture_output=True, text=True)
    return (r.stdout or "") + (r.stderr or "")


log = log_now()
done_close = "negative" in log                      # close event 带 verdict=negative
has_m56 = "ZZ1" in log
has_m16 = "ZZ2" in log
has_m6 = "ZZ3" in log
has_note = "收口：維度橋唯一" in log

NOTE = ("收口：維度橋唯一 mono=M_Plω²/R=9.04e-108 GeV⁴，細 N=M_Pl R_world=1.57e60 倍；"
        "ρ_Λ/M_Pl⁴=3Ω_Λ(1-π/44)²/N² ⟹ 率層缺口≡零錨缺口。守恆式二義(90 vs 60/41)、"
        "tick=單位非生成元、dof=1無衝突。判(b)+(c)，147/147。")

if not has_note:
    run("note", "--pid", PID, "--ref", REF_BASE + "/docs/04_closeout.md", "--note", NOTE)
else:
    print("[skip] note 已存在")

HO = [
    ("M56", "/docs/04_closeout.md",
     "ZZ1：率層缺口 = 零錨缺口（共用 N=M_Pl R_world=1.5728e60；ρ_Λ/M_Pl⁴=3Ω_Λ(1−π/44)²/N²）。"
     "請記入跨版本 ledger；v10 之 O86 R1/R9、O213 只作事件記錄，不推送。", has_m56),
    ("M16", "/docs/02_conservation_law.md",
     "ZZ2：k 之語義（下限 vs 實付）—— M55 模型 A（1 bit/讀：全掃 88≤90）vs "
     "模型 B（123/88：透支 33=11/30）二義性源於此；τ_deco=2 pass 亦受影響。", has_m16),
    ("M6", "/docs/02_conservation_law.md",
     "ZZ3（註記，不要求動作）：tick≡2π/(88ω_ring) 係【單位】非【生成元】(M54 N6 ∅)；"
     "不影響 docs/24 §2 #5 之收口。", has_m6),
]
for target, ref, note, already in HO:
    if already:
        print("[skip] handoff → %s 已存在" % target)
        continue
    rc, out = run("handoff", "--pid", PID, "--target-pid", target,
                  "--ref", REF_BASE + ref, "--note", note)
    if rc != 0:
        print("!! handoff → %s 失敗 (rc=%d)" % (target, rc))

CLOSE_NOTE = ("判 (b) 率層結構上不可得 ＋ (c) 發還：維度橋值缺 N／守恆式二義／tick 非生成元；"
              "dof=1 無衝突（清走假死因）；TC4 與零錨缺口同一。")
if not done_close:
    run("close", "--pid", PID, "--verdict", "negative",
        "--ref", REF_BASE + "/final_result.md", "--note", CLOSE_NOTE)
else:
    print("[skip] close 已存在")

print("=== 最終 log ===")
print(log_now())

# --- append-only 更正：最終計數由 147 升為 150（加入 D5.8 殘差歸因 3 項）---
log2 = log_now()
if "150/150" not in log2:
    run("note", "--pid", PID, "--ref", REF_BASE + "/docs/01_dim_gate.md",
        "--note", "更正（append-only）：總檢查數 147→150（scripts/01 30/30，加入 D5.8 殘差歸因："
        "證 1.2% 殘差非捨入，屬上游 Λ_eff/O62 1.07%＋Ω_Λ/O39 0.20% 族）。判詞不變。")
# --- append-only 追加：扇區對賬（docs/05、scripts/06）---
log3 = log_now()
if "扇區對賬" not in log3:
    run("note", "--pid", PID, "--ref", REF_BASE + "/docs/05_vacuum_m0_sector_map.md",
        "--note", "追加（扇區對賬 25/25）：V_Λ = 2 ln N + 2 ln(8π/√base)（差 0.004%）、"
        "ρ_Λ = M_Pl⁴e^{−V_Λ}（0.02%）⟹ N=M_Pl R_world 非未知，docs/04 §1 腿1 歸組過寬已更正，"
        "判 (b) 改由腿2/腿3 承擔。真空能缺口 ≠ M₀ 標度缺口（差 M_Pl/M₀=4.376e20）；"
        "唯一未推無量綱數 = M₀/M_Pl=1.146e−20。總計 175/175。")
else:
    print("[skip] 扇區對賬 note 已存在")
print(log_now())

# --- ZZ1 之更正（扇區拆分）→ 再交 M56（append-only；唔改 M56 任何檔）---
log4 = log_now()
if "ZZ1 更正" not in log4:
    run("handoff", "--pid", PID, "--target-pid", "M56", "--ref", REF_BASE + "/docs/05_vacuum_m0_sector_map.md",
        "--note", "ZZ1 更正（append-only）：GN-A 之『零錨五處 = 一缺口』須拆兩條 —— "
        "① 真空／引力扇區 N_CC ≡ M_Pl R_world：已辨識，N_CC = (√base/8π)e^{V_Λ/2}（−0.62%），"
        "即缺口 = V_Λ 之地位（O240），非新未知；② 質量扇區 N_O38 = M₀/(ħω) = 1.8019e40（M30）："
        "真缺口。兩者差 M_Pl/M₀ = 4.376e20（代數恆等）⟹ 不可併成一項。")
else:
    print("[skip] ZZ1 更正 handoff 已存在")
print(log_now())
