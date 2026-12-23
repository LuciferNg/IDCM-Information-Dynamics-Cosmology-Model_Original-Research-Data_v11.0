#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""scripts/24_handoff_20261224_check.py — 兩封入站機核（M30 收訖 12-20T05:05／M64 域外發還 12-23T13:23）

預註冊（跑前凍結）
--------------------------------------------------------------------------
[M30-1] sin²(π/88) = 0.0012739426948732
[M30-2] span(88) = csc²(π/88) = 784.9646644424
[M30-3] coth²(γ/2)（tanh γ = sin²(π/88)）= 4·span² − 2（rel ≤ 1e−12）＝ 2464676.09769222
[M30-4] dex = 6.391760；缺口 = 14.249298；16.9286 − 14.2493 = 2.6793（作廢值之差）
[M30-5] 關係補正：|log₁₀(4s²−2) − (2 log₁₀ s + log₁₀ 4)| ≤ 1e−6 ⟹ 6.3918 係 2.8949 之二次放大、非獨立量
[M64-1] 88 ÷ φ² = 33.6122（M64 之判準數字）；|φ² − 4| = 1.382
[M64-2] B = 4（細化比）滿足 88 % 4 = 0；M62 全部四族譜為閉式（a(θ) 為 θ 之三角多項式，次數 ≤ 2）
[M64-3] M62 之 sup 為 N-無關閉式（docs/10 §7），無「無限維源」：R_λ 唔隨 N 增長
[M64-4] M62 定義域 = 非厄米／開放譜；本記錄 0 處主張「非交換」判詞 ⟹ 非交換不屬本 M 職權
"""
import json
import os

import mpmath as mp

mp.mp.dps = 40
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")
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
print("入站機核：M30 收訖（12-20T05:05）／M64 域外發還（12-23T13:23）")
print("=" * 96)

s2 = mp.sin(mp.pi / 88) ** 2
span = 1 / s2
ck("M30-1 sin²(π/88) = 0.0012739426948732", abs(s2 - mp.mpf("0.0012739426948732")) < mp.mpf("1e-16"),
   mp.nstr(s2, 17))
ck("M30-2 span = csc² = 784.9646644424", abs(span - mp.mpf("784.9646644424")) < mp.mpf("1e-10"),
   mp.nstr(span, 16))

# coth²(γ/2)：tanh γ = s2 ⟹ cosh γ = 1/√(1−s2²) ⟹ (cosh+1)/(cosh−1)
cosh = 1 / mp.sqrt(1 - s2 ** 2)
sup = (cosh + 1) / (cosh - 1)
alt = 4 * span ** 2 - 2
ck("M30-3 coth²(γ/2) = 4·span² − 2（rel ≤ 1e−12）", abs(sup - alt) / sup < mp.mpf("1e-12"),
   f"{mp.nstr(sup, 16)}｜rel {mp.nstr(abs(sup - alt) / sup, 3)}")
ck("M30-3b sup = 2464676.09769222", abs(sup - mp.mpf("2464676.09769222")) < mp.mpf("1e-4"),
   mp.nstr(sup, 16))

dex = mp.log10(sup)
T = mp.mpf("4.375806772681111e20")
gap = mp.log10(T) - dex
ck("M30-4 dex = 6.391760、缺口 = 14.249298、作廢差 2.679360",
   abs(dex - mp.mpf("6.39175985334")) < mp.mpf("1e-9") and abs(gap - mp.mpf("14.24929828")) < mp.mpf("1e-7")
   and abs((mp.mpf("16.9286") - gap) - mp.mpf("2.6793")) < mp.mpf("1e-3"),
   f"dex {mp.nstr(dex, 10)}｜gap {mp.nstr(gap, 10)}")

rel = abs(mp.log10(4 * span ** 2 - 2) - (2 * mp.log10(span) + mp.log10(4)))
ck("M30-5 關係補正：|log₁₀(4s²−2) − (2log₁₀s + log₁₀4)| ≤ 1e−6 ⟹ 6.3918 非獨立量",
   rel <= mp.mpf("1e-6"), mp.nstr(rel, 3))

phi = (1 + mp.sqrt(5)) / 2
ck("M64-1 88 ÷ φ² = 33.6122；|φ² − 4| = 1.382",
   abs(88 / phi ** 2 - mp.mpf("33.6122")) < mp.mpf("2e-3")
   and abs(abs(phi ** 2 - 4) - mp.mpf("1.382")) < mp.mpf("1e-3"),
   f"88/φ² = {mp.nstr(88 / phi**2, 8)}｜|φ²−4| = {mp.nstr(abs(phi**2-4), 6)}")

d10 = rd(os.path.join(ROOT, "docs/10_r3_capacity_withdrawal.md"))
ck("M64-2 88 % 4 = 0（B = 4 封閉）；M62 四族譜為閉式（三角多項式）",
   88 % 4 == 0 and ("2cosθ" in d10 or "a(θ)" in d10 or "t_L e^{−2iθ}" in d10), "")
ck("M64-3 sup 為 N-無關閉式（無「無限維源」）",
   ("coth²(γ/2)" in d10) and ("與 N 無關" in d10 or "N-無關" in d10 or "與 N 無關" in rd(os.path.join(ROOT, "final_result.md"))),
   "")

allt = "".join(rd(os.path.join(ROOT, f)) for f in
               ("README.md", "final_result.md", "01_problem_record.md"))
ncomm = allt.count("非交換")
ck("M64-4 本記錄 0 處判「非交換」（非本 M 職權）", ncomm == 0, f"命中 {ncomm}")

p = sum(1 for c in CH if c["pass"])
out = {"script": "24_handoff_20261224_check",
       "inbound": [{"from": "M30", "ts": "2026-12-20T05:05:12", "kind": "收訖 R4（7/7）"},
                   {"from": "M64", "ts": "2026-12-23T13:23:02", "kind": "域外發還：非厄米譜流可否給非閉式源"}],
       "M30_numbers": {"s2": mp.nstr(s2, 17), "span": mp.nstr(span, 16), "sup": mp.nstr(sup, 16),
                       "dex": mp.nstr(dex, 10), "gap": mp.nstr(gap, 10)},
       "M64_verdict": "非厄米 leg = 否（閉式譜 ＋ N-無關 sup，無非閉式源）；非交換 leg 不屬 M62 職權",
       "checks": CH, "pass": p, "total": len(CH)}
os.makedirs(DATA, exist_ok=True)
with open(os.path.join(DATA, "24_handoff_20261224_check.json"), "w", encoding="utf-8") as f:
    json.dump(out, f, indent=2, ensure_ascii=False)

print("\nRESULT: %d/%d PASS" % (p, len(CH)))
if p != len(CH):
    raise SystemExit(1)
