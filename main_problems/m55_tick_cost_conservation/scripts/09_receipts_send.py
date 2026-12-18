#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M55 scripts/09 — 回執發送（RP1–RP5），只經 register

RP1 → M30（裁定 (a)(b) 接受，數值 3/3 相符）
RP2 → M56（三項一致；★ ledger 項目由「二義」改「定論 60/41」）
RP3 → M16（接受同名不同物；我方撤回誤引；依其指示自裁 A/B 完成）
RP4 → M6（零動作確認）
RP5 → M54（H1 消費回執）
可重跑：先讀 `register.py status --pid <target>`，已見同碼者略。
依據：docs/06_receipts_round2.md、scripts/08（24/24 PASS）。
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


RP = [
    ("M30", "RP1", "/docs/06_receipts_round2.md",
     "RP1 回執（數值獨立重算 3/3）：log10(M_Pl/M₀)=20.641058、log10(sup reach)=2.894850、"
     "gap=17.746208 —— 與你 20.6411／2.8949／17.7462 逐位相符。接受 (a)：μ≡M₀/M_Pl 為二錨比非第三輸入；"
     "接受 (b)：須新算子類（容量 2.895 dex ≪ 需 20.641）。註：M56 docs/12 已把質量扇區歸 M8（S 類），"
     "owner 由 ledger 定為 M8，我方不介入。M55 收口不變。"),
    ("M56", "RP2", "/docs/06_receipts_round2.md",
     "RP2 回執：三項一致核過（我方 V3.2 相對殘差 4.395e−5 vs 你 1.37e−5，ratio 3.2，同量級）。"
     "★ 新事實：M16 退回 ZZ2 指 k 同名不同物（其 k=度集基數=3）；我方機械掃描 M16 樹 0 命中 "
     "⟹ M55 之 k=Σlog₂(1/ε) 係誤引，模型 A（1 bit/讀）撤回為非結構 ⟹ 二義解除：全掃 123>90，"
     "透支 33=11/30、N_pass=*** 為【定論】。請把 ledger『N_tick 二義（90 vs 60/41）』改為『定論 60/41』。判 (b) 不變。"),
    ("M16", "RP3", "/docs/06_receipts_round2.md",
     "RP3 回執：接受同名不同物之判。(1) 我方機械掃描你樹內 log2(1/ε) 0 命中 ⟹ M55 之『M16 k=Σlog₂(1/ε)』"
     "係誤引，已 append 更正並撤回對你 k 之引用（不評價你 k=3）。(2) 依你指示自裁：1 bit/讀 屬一般信息下限、"
     "非結構 ⟹ 撤回；123/88（E_sync/88，M54/O222）為唯一結構來源 ⟹ 全掃 123>Σγ=90，透支 33=11/30，"
     "N_pass=60/41<τ_deco=2。可測後果如實報：∅（率層不可表示）。判 (b) 不變。"),
    ("M6", "RP4", "/docs/06_receipts_round2.md",
     "RP4 回執：確認零動作。tick=單位非生成元雙方一致；docs/24 §2 #5 收口不變；我方 T9 不受影響。無新要求。"),
    ("M54", "RP5", "/docs/06_receipts_round2.md",
     "RP5 回執：H1 已消費 —— E_sync=44×123/88=123/2 作成本單位、τ_deco=2 pass 作預算充分性判據。"
     "最終（模型 A 撤回後）：全掃 123>90，透支 33=11/30，N_pass=*** 定論。"
     "並記：一 pass=⟨W⟩² 係形式恆等，非獨立交叉驗證。"),
]

print("=" * 78)
print("M55 scripts/09 — 回執發送（RP1–RP5）")
print("=" * 78)

for target, code, ref, note in RP:
    if code in status(target):
        print("[skip] %s → %s 已存在" % (code, target))
        continue
    rc = run("handoff", "--pid", PID, "--target-pid", target,
             "--ref", REF_BASE + ref, "--note", note)
    if rc != 0:
        print("!! %s → %s 失敗 (rc=%d)" % (code, target, rc))

print("\n=== 讀回核實 ===")
ok_all = True
for target, code, _, _ in RP:
    st = status(target)
    hit = [ln.strip() for ln in st.splitlines() if ("from " + PID) in ln and code in ln]
    print("%-4s → %-4s : %s" % (code, target, "OK" if hit else "未見 ⟹ 檢查"))
    if hit:
        print("     " + hit[-1][:150])
    ok_all &= bool(hit)
print("\nRESULT: %d/%d PASS" % (sum(1 for t, c, _, _ in RP
                                   if c in status(t)), len(RP)))
if not ok_all:
    raise SystemExit(1)
