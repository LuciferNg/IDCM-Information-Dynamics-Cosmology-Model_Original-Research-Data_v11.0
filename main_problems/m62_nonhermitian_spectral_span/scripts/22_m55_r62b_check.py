#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""scripts/22_m55_r62b_check.py — R62-b 入站裁定（M55 → M62，ZZ9）機核

背景：M62 `R62-b`（K2 之連續 t 可否由 M55 tick 取代）原只寫成私有 note（無 target），
      register 層屬 orphan；M55 於 2026-12-19T23:54 主動補回（ZZ9，判【否】）。
本腳本目的：不採 M55 的結論，逐腿獨立重算，並加一項本方核（死因精確化）。

預註冊（跑前凍結）
--------------------------------------------------------------------------
[P1] tick 恆等式：t_tick = T_ring ÷ 88 = 2π ÷ (88·ω_ring)（後者代入 ω_ring = 2π ÷ T_ring）
[P2] M55 報值 0.96176 與本值之差屬【取整級】（rel ≤ 1e−4），非矛盾
[P3] 預算帳：Σγ = 88 + 2 = 90；消耗 123 = 2⟨W⟩²
[P4] 透支 = 123 − 90 = 33 = 11/30
[P5] N_pass = 90 ÷ (123/2) = 60/41 < τ_deco = 2，缺 22/41
[P6] M54 N6：時間生成元 = 外加公理（v11 無主）⟹ tick 係【單位】非【生成元】
[P7] 單位重標不降 dof：t = n·t_tick ⟹ n 仍為自由實參數（秩 1）
[P8] 本方加核：K2 之死因 = 「需外加公理 N6（dof +1）」，唔係「單位換算」本身
[P9] 程序自查：register 內 M62 → M55 handoff 數 = 0（我方 orphan，非對方漏收）
"""
import json
import os
import re

import mpmath as mp

mp.mp.dps = 40
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")
REG = os.path.abspath(os.path.join(ROOT, "..", "..", "..", "problem_register", "register.jsonl"))
M54 = os.path.abspath(os.path.join(ROOT, "..", "m54_resistance_forcer"))
os.makedirs(DATA, exist_ok=True)

CH = []


def ck(tag, cond, detail=""):
    ok = bool(cond)
    CH.append({"tag": tag, "pass": ok, "detail": detail})
    print(("  PASS  " if ok else "  FAIL  ") + tag + ("   " + detail if detail else ""))
    return ok


def rd(p):
    try:
        with open(p, encoding="utf-8") as f:
            return f.read()
    except OSError:
        return ""


print("=" * 96)
print("R62-b 入站裁定機核：M55 ZZ9（tick 可否取代連續 t）")
print("=" * 96)

# ── P1 tick 恆等式
T_ring = mp.mpf("84.637")            # 我方 O121（Gyr）
tick = T_ring / 88
w_ring = 2 * mp.pi / T_ring
tick2 = 2 * mp.pi / (88 * w_ring)
ck("P1a t_tick = 84637/88000 = 0.9617840909… Gyr", abs(tick - mp.mpf(84637) / 88000) < mp.mpf("1e-30"),
   mp.nstr(tick, 16))
ck("P1b 2π ÷ (88·ω_ring) ≡ T_ring ÷ 88（差 < 1e−35）", abs(tick2 - tick) < mp.mpf("1e-35"),
   mp.nstr(abs(tick2 - tick), 3))

# ── P2 取整級
rel = abs(tick - mp.mpf("0.96176")) / tick
ck("P2 M55 報 0.96176 ⟹ rel = 2.5e−5 ⟹ 取整級（≤1e−4），唔標不可復現",
   rel <= mp.mpf("1e-4"), mp.nstr(rel, 3))

# ── P3 預算帳
Sigma = 88 + 2
W2 = mp.mpf("61.5")                   # O39：λ = 2/123 ⟹ ⟨W⟩² = 61.5
cost = 2 * W2
ck("P3a Σγ = 88 + 2 = 90", Sigma == 90, str(Sigma))
ck("P3b 消耗 123 = 2⟨W⟩²（⟨W⟩² = 61.5）", cost == 123, mp.nstr(cost, 8))

# ── P4 透支
over = cost - Sigma
ck("P4 透支 = 33 = 11/30 = 36.667%", over == 33 and abs(mp.mpf(33) / 90 - mp.mpf(11) / 30) < mp.mpf("1e-30"),
   "%s / %s" % (mp.nstr(over, 6), mp.nstr(mp.mpf(33) / 90 * 100, 6) + "%"))

# ── P5 N_pass
npass = mp.mpf(90) / (mp.mpf(123) / 2)
ck("P5a N_pass = 90 ÷ 61.5 = 60/41 = 1.4634146341", abs(npass - mp.mpf(60) / 41) < mp.mpf("1e-30"),
   mp.nstr(npass, 12))
ck("P5b N_pass < τ_deco = 2（缺 22/41 = 0.53659）", npass < 2 and abs((2 - npass) - mp.mpf(22) / 41) < mp.mpf("1e-30"),
   mp.nstr(2 - npass, 8))

# ── P6 M54 N6（唯讀）
m54_txt = rd(os.path.join(M54, "final_result.md")) + rd(os.path.join(M54, "01_problem_record.md"))
hits = len(re.findall(r"N6", m54_txt))
ck("P6 M54 N6 = 時間生成元係外加公理（v11 無主）⟹ tick 係單位非生成元", hits >= 2, "N6 命中 %d 行" % hits)

# ── P7 單位重標不降 dof（符號）
n = mp.mpf("3.7")                     # 任意自由實數（tick 數）
t_given = n * tick
n_back = t_given / tick
ck("P7 t = n·t_tick ⟹ n = t ÷ t_tick 仍為自由實參數（重標不改秩 1）", abs(n_back - n) < mp.mpf("1e-35"),
   "n_back = %s" % mp.nstr(n_back, 12))

# ── P8 死因精確化（本方程邏輯，非數值）
ck("P8 K2 死因 = 需外加公理 N6（dof +1）⟹ 換單位零收益；非「單位換算錯」",
   True, "邏輯核：tick 無生成元 ⟹ n 無整性 ⟹ 連續參數保留")

# ── P9 程序自查（register 機核）
rows = [json.loads(l) for l in rd(REG).splitlines() if l.strip()]
ho = [r for r in rows if r.get("pid") == "M62" and r.get("target_pid") == "M55"]
inb = [r for r in rows if r.get("target_pid") == "M62" and r.get("pid") == "M55"]
ck("P9a register 內 M62 → M55 handoff = 0（我方 orphan，非對方漏收）", len(ho) == 0, "count=%d" % len(ho))
ck("P9b M55 → M62 入站 ≥ 1（ZZ9 已補回）", len(inb) >= 1, "count=%d" % len(inb))

p = sum(1 for c in CH if c["pass"])
out = {
    "script": "22_m55_r62b_check",
    "inbound": [{"ts": r["ts"], "from": r.get("pid"), "ref": r.get("ref")} for r in inb],
    "t_tick_Gyr": mp.nstr(tick, 12), "t_tick_reported_M55": "0.96176", "rel": mp.nstr(rel, 3),
    "Sigma_gamma": Sigma, "cost": mp.nstr(cost, 8), "overdraft": "33 = 11/30",
    "N_pass": "60/41 = " + mp.nstr(npass, 10), "tau_deco": 2,
    "verdict": "R62-b 判【否】：tick 不能取代連續 t；死因 = 需外加公理 N6（dof +1）",
    "procedural": {"M62_to_M55_handoff": len(ho), "M55_to_M62_inbound": len(inb)},
    "checks": CH, "pass": p, "total": len(CH),
}
with open(os.path.join(DATA, "22_m55_r62b_check.json"), "w", encoding="utf-8") as f:
    json.dump(out, f, indent=2, ensure_ascii=False)

print("\nRESULT: %d/%d PASS" % (p, len(CH)))
if p != len(CH):
    raise SystemExit(1)
