#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M55 scripts/07 — 發還問題 handoff（ZZ4 → M30；ZZ5 → M56）

只經 register（append-only）；唔改任何他記錄檔案。
可重跑：先讀 `register.py status --pid <target>`，已見同碼者略。
發還依據：docs/05_vacuum_m0_sector_map.md（scripts/06，25/25 PASS）。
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
    return r.returncode, out


def status(pid):
    r = subprocess.run([sys.executable, "register.py", "status", "--pid", pid],
                       cwd=REG, capture_output=True, text=True)
    return (r.stdout or "") + (r.stderr or "")


HO = [
    ("M30", "ZZ4", "/docs/05_vacuum_m0_sector_map.md",
     "ZZ4（M₀ 標度 · 唯一未推無量綱數）：M₀/M_Pl(約化) = 1.145677e−20，等價 "
     "N_O38 = M₀/(ħω_ring) = 1.8018823340071709e40，M₀ = 27.901 MeV。已證【唔係】真空能缺口："
     "N_CC/N_O38 = M_Pl/M₀ = 4.375805e20（代數恆等 R·ω=c）。請裁：(a) M30「有量綱輸入=2」"
     "是否即此一項；(b) M₀ 之 defect-anchor 身份是否需新算子類觸發器（M59 已判離散 RG 容量不足，"
     "sup reach = 2.895 dex）。"),
    ("M56", "ZZ5", "/docs/05_vacuum_m0_sector_map.md",
     "ZZ5（真空扇區唯一待核項入帳）：V_Λ = 283.0821 之結構性（屬 v10 O240；禁跨界推送，只作事件記錄）。"
     "M55 實測：ρ_Λ = M_Pl,unred⁴·e^{−V_Λ} 吻合 0.02%；V_Λ = 2 ln(M_Pl R_world) + 2 ln(8π/√base) "
     "差 0.004%。讀法分歧：成立 ⟹ 全框架缺口只剩 1 條（M₀/M_Pl）；不成立 ⟹ 2 條（N_CC 與 N_O38）。"),
    ("M56", "ZZ6", "/docs/03_identity_measurability.md",
     "ZZ6（條件式觸發器入帳 = M55 殘留 TZ4）：若日後出現「時變 Λ_eff」機制（現行 L_total 之 Λ_eff "
     "為常數 ⟹ 率層不可表示），M55 TC5 之判須重開；屬 M6 觸發器 T1（新算子類）之特例。"
     "另：錨 = G（O212 唯一測量）屬【單位】而非結構缺口，請 ledger 標為 B 類（非 S）。"),
]

print("=" * 78)
print("M55 scripts/07 — 發還問題 handoff")
print("=" * 78)

for target, code, ref, note in HO:
    st = status(target)
    if code in st:
        print("[skip] %s → %s 已存在" % (code, target))
        continue
    rc, _ = run("handoff", "--pid", PID, "--target-pid", target,
                "--ref", REF_BASE + ref, "--note", note)
    if rc != 0:
        print("!! handoff → %s 失敗 (rc=%d)" % (target, rc))

print("\n=== 讀回核實（target incoming） ===")
for target, code, _, _ in HO:
    st = status(target)
    hit = [ln.strip() for ln in st.splitlines() if "from " + PID in ln]
    ok = any(code in h for h in hit)
    print("%s : %s" % (target, "OK 見到 %s" % code if ok else "未見到 %s ⟹ 檢查" % code))
    for h in hit[-2:]:
        print("   " + h[:160])
    if not ok:
        raise SystemExit(1)

print("\n=== M55 自身 log 尾三行 ===")
r = subprocess.run([sys.executable, "register.py", "log", "--pid", PID],
                   cwd=REG, capture_output=True, text=True)
for ln in (r.stdout or "").strip().splitlines()[-3:]:
    print(ln[:190])
print("\nRESULT: %d/%d PASS" % (len(HO), len(HO)))
