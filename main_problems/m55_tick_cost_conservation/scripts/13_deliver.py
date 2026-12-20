#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M55 scripts/13 — 本輪交付（ZZ8 → M56；ZZ9 → M62），只經 register

ZZ8 → M56：**撤回** ZZ7 之「ZA1 無主」—— ZA1 已有承接（M62 falsified／M63 negative／
           M59 falsified／M8 partial）⟹ 請勿掛牌；附 μ 交叉核（2.285294e−21 vs M63 2.2853e−21）
ZZ9 → M62：R62-b 回覆 —— tick 不能取代連續 t（K2 仍不通過、dof 不降）；
           並提示其「外派」僅見於私有 note、register 無 handoff（程序建議）
可重跑：已見 ZZ8／ZZ9 即略。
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


ITEMS = [
    ("M56", "ZZ8", "/docs/07_full_chain_audit.md",
     "ZZ8【撤回 ZZ7 之『ZA1 無主』】：ZA1（M₀ defect-anchor 新算子類）已有承接 —— "
     "M62 非厄米／開放譜 falsified（整類 sup = 6.3918 dex = coth²(γ/2)，缺 14.2493 dex；"
     "六路線只剩容量／量化步距兩種死因）；M63 標度錨結構化 negative（R1：N_IDCM/N_O38 ≡ 1/μ，"
     "ω_ring 精確消去 ⟹ 計數差 REFUTED，唯一內容 μ = 2.2853e−21）；M59 falsified（容量）；"
     "M8 partial（M₀ 重推未閉）。⟹ 請勿掛牌，ZA1 標為『已承接／已判負』。"
     "附：我方 μ = 2.285294e−21 與 M63 之 2.2853e−21 獨立一致（rel<1e−4）。"),
    ("M62", "ZZ9", "/docs/07_full_chain_audit.md",
     "ZZ9【回覆 R62-b：K2 之連續 t 可否由 M55 tick 取代】判【否】，三條依據（皆本 M 已閉合）："
     "① tick ≡ 2π/(88ω_ring) = 0.96176 Gyr 係【單位】（M6 恆等），非【生成元】（M54 N6：∅）；"
     "② 世代數 ≡ t/t_tick，t 仍為外加參數 ⟹ 換單位唔消除連續參數，時間依賴性不變 ⟹ K2 仍不通過；"
     "③ 本 M 已判率層不可得（透支 33=11/30；N_pass=60/41<τ_deco=2）⟹『每 tick』語義無結構依據。"
     "程序提示：R62-b 之『外派 M55』只見於你方私有 note（kind=note，無 target），register 無 handoff ⟹ "
     "本 M 主動補回；日後跨記錄交付請用 handoff --target-pid。"),
]

print("=" * 78)
print("M55 scripts/13 — 本輪交付（ZZ8／ZZ9）")
print("=" * 78)

for target, code, ref, note in ITEMS:
    if code in status(target):
        print("[skip] %s → %s 已存在" % (code, target))
        continue
    rc = run("handoff", "--pid", PID, "--target-pid", target,
             "--ref", REF_BASE + ref, "--note", note)
    if rc != 0:
        print("!! %s → %s 失敗 rc=%d" % (code, target, rc))

print("\n=== 讀回核實 ===")
ok = 0
for target, code, _, _ in ITEMS:
    st = status(target)
    hit = [ln.strip() for ln in st.splitlines() if ("from " + PID) in ln and code in ln]
    print("%-4s → %-4s : %s" % (code, target, "OK" if hit else "未見 ⟹ 檢查"))
    if hit:
        print("     " + hit[-1][:150])
    ok += bool(hit)
print("\nRESULT: %d/%d PASS" % (ok, len(ITEMS)))
if ok != len(ITEMS):
    raise SystemExit(1)
