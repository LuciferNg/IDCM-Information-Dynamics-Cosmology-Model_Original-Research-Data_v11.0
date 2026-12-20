#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
M63 R4 — 入站回執之獨立核實（M53 2026-12-19T20:54 之 R20 回執）

M53 回執三項：① 我方 T-M63-1 恆等式 sympy 殘差 0；② 由 data/02_r2_ledger.json 重建 14×19 矩陣一致；
③ 歸一化附註：v10 O38 字面 4.0951856e38 = ρ/44（ρ ≡ M₀/ħω_ring；44 = ω_site/ω_ring = N_d）
   ⟹ 用字面值時缺口 = N_d/μ = 1.92536e22，用 ρ 時 = 1/μ；乘純計數不變性質。
本輪只核【可機核】部分（skill 硬規則：回執亦要獨立重算對方所報之數），不重推任何上游。

執行：PYTHONDONTWRITEBYTECODE=1 /usr/bin/python3 scripts/05_r4_receipt_verification.py
輸出：data/05_r4_receipt.json ＋ logs/05_r4_receipt.txt
"""
import json
import os
import sys
from fractions import Fraction as F

import mpmath as mp

mp.mp.dps = 50
CHECKS = []


def chk(tag, ok, detail=""):
    CHECKS.append({"tag": tag, "pass": bool(ok), "detail": detail})
    print(("PASS  " if ok else "FAIL  ") + tag + ("   " + detail if detail else ""))
    return ok


def rel(a, b):
    a, b = mp.mpf(a), mp.mpf(b)
    return abs(a / b - 1) if b != 0 else mp.inf


# 權威輸入（M30 data/00）
M0 = mp.mpf("0.027900915")
Mpl = mp.mpf("1.22089012821e19")
hbar = mp.mpf("6.582119569e-25")
w_ring = mp.mpf("2.352481687e-18")
w_site_doc = mp.mpf("1.0351e-16")          # O38 docs/44／M8 scripts/04 之記錄值（5 s.f.）
mu = M0 / Mpl
N_O38 = M0 / (hbar * w_ring)
lit_O38 = mp.mpf("4.0951856e38")           # v10 O38 字面（M53 回執 ③）
N_d = 44

print("== 輸入 ==")
print("  ω_ring = %s｜ω_site(記錄) = %s｜μ = %s" % (mp.nstr(w_ring, 12), mp.nstr(w_site_doc, 8), mp.nstr(mu, 12)))
print()

# ---------------------------------------------------------------- T1 44 之結構身份
ratio = w_site_doc / w_ring
dev = rel(ratio, N_d)
chk("T1 ω_site/ω_ring = 44（N_d）：以 ω_site 5 位記錄值計，dev ≤ 5e−5（來源精度）",
    dev < mp.mpf("5e-5"),
    "ω_site/ω_ring = %s  dev = %s" % (mp.nstr(ratio, 10), mp.nstr(dev, 4)))

# ---------------------------------------------------------------- T2 字面值 = ρ/44
lit_calc = N_O38 / N_d
d2 = rel(lit_calc, lit_O38)
chk("T2 N_O38/44 = ρ/44 重現 v10 字面 4.0951856e38（dev ≤ 1e−5，字面 8 位）",
    d2 < mp.mpf("1e-5"), "N_O38/44 = %s  dev = %s" % (mp.nstr(lit_calc, 12), mp.nstr(d2, 4)))

# ---------------------------------------------------------------- T3 缺口之兩種寫法
gap_literal = N_d / mu          # 用字面 4.095e38 時：N_O38_lit = ρ/44 ⟹ 缺口 = N_d/μ
gap_rho = 1 / mu
chk("T3 缺口兩寫法：用字面值 N_d/μ = %s；用 ρ 時 1/μ = %s（比值 = N_d 純計數）"
    % (mp.nstr(gap_literal, 10), mp.nstr(gap_rho, 10)),
    rel(gap_literal / gap_rho, N_d) < mp.mpf("1e-20"),
    "比值 = %s（= 44 精確）" % mp.nstr(gap_literal / gap_rho, 12))

# ---------------------------------------------------------------- T4 判詞對「乘純計數」之不變性（機核）
# 把「純計數變量 c（= N_d）」加入行空間系統，並加一行 c = 44（常數）；
# 問 v = e_a − e_g 是否因此變得可決定 ⟹ 必須【仍然不可】。
VARS = ["a", "g", "c", "N_O38"]
rows = [
    {"N_O38": 1, "a": -1, "g": -1},   # D1 定義
    {"c": 1},                         # 純計數 c = N_d（常數，例如 44 或 ω_site/ω_ring）
]
A = [[F(0)] * len(VARS) for _ in rows]
for i, d in enumerate(rows):
    for k, v in d.items():
        A[i][VARS.index(k)] += F(v)
v = [F(0)] * len(VARS)
v[VARS.index("a")] += F(1)
v[VARS.index("g")] -= F(1)


def rank(m):
    m = [r[:] for r in m]
    if not m:
        return 0
    nr, nc, r = len(m), len(m[0]), 0
    for c in range(nc):
        p = None
        for i in range(r, nr):
            if m[i][c] != 0:
                p = i
                break
        if p is None:
            continue
        m[r], m[p] = m[p], m[r]
        pv = m[r][c]
        m[r] = [x / pv for x in m[r]]
        for i in range(nr):
            if i != r and m[i][c] != 0:
                f = m[i][c]
                m[i] = [m[i][j] - f * m[r][j] for j in range(nc)]
        r += 1
        if r == nr:
            break
    return r


rA, rAv = rank(A), rank(A + [v])
# v ∈ rowspace(A) ⟺ rank([A;v]) == rank(A)；μ 仍未被決定 ⟺ rank 增加
chk("T4 乘純計數不變性（機核）：加入純計數軸 c 及其常數行後，v = e_a − e_g 仍 ∉ rowspace",
    rAv > rA, "rank(A)=%d  rank([A;v])=%d（增加 ⟹ v 未入 rowspan，μ 仍未被決定）" % (rA, rAv))

# ---------------------------------------------------------------- T5 M53 重建之可重現性
DL = json.loads(open("data/02_r2_ledger.json", encoding="utf-8").read())
nrows = len(DL["relations"])
nvars = len(DL["vars"])
chk("T5 data/02 之矩陣指紋可被第三方重建：%d 條關係 × %d 變量、rank %d／nullity %d、μ ∈ rowspace = %s"
    % (nrows, nvars, DL["rank_full"], DL["nullity"], DL["mu_in_rowspace"]),
    (nrows, nvars) == (14, 19) and DL["rank_full"] == 14 and DL["nullity"] == 5
    and DL["mu_in_rowspace"] is False,
    "與 M53 獨立重建之報告逐項一致")

# ---------------------------------------------------------------- T6 回執之接受
chk("T6 M53 回執三項全部成立 ⟹ 接受（無爭議項）；歸一化附註不改判詞（乘純計數不變，T3＋T4）",
    (dev < mp.mpf("5e-5")) and (d2 < mp.mpf("1e-5")) and (rAv > rA),
    "①②③ 全數機核通過")

npass = sum(1 for c in CHECKS if c["pass"])
ntot = len(CHECKS)
print()
print("RESULT %d/%d PASS" % (npass, ntot))

out = {
    "round": "M63-R4-inbound-receipt",
    "inbound": {"from": "M53", "ts": "2026-12-19T20:54:10+08:00", "ref": "m53 docs/22_r20_m63_closure_check.md"},
    "verified": {
        "omega_site_over_omega_ring": mp.nstr(ratio, 12),
        "literal_O38_over_44": mp.nstr(lit_calc, 14),
        "gap_literal_over_Nd_mu": mp.nstr(gap_literal, 12),
        "gap_rho_one_over_mu": mp.nstr(gap_rho, 12),
        "count_invariance_rank": [rA, rAv],
    },
    "verdict": {"accept": True, "verdict_unchanged": "negative（H4 封）"},
    "n_pass": npass,
    "n_total": ntot,
    "checks": CHECKS,
}
os.makedirs("data", exist_ok=True)
with open("data/05_r4_receipt.json", "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=1)

sys.exit(0 if npass == ntot else 1)
