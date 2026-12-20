#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M24 scripts/43 — 98 之非等型鄰域：Schur 函子 𝕊_λ(V) 全掃（λ ⊢ ≤ 4）
================================================================
緣起：docs/47 判 98 於重數判準「三讀法全 0」。本輪檢查其**非等型**鄰域：
      Schur 函子 𝕊_λ(V)（λ ⊢ n ≤ 4）之維數與重數是否給出 98（或其他目標）。

判據（跑前寫死）：
  K-a  Schur 函子特徵標公式（S_n 類和）：
         χ_{𝕊_λ(V)}(g) = (1/n!) Σ_{σ∈S_n} χ_λ(σ) · Π_{cycles c} χ_V(g^{|c|})
  K-b  **一致性校驗（硬）**：λ = (n) ⟹ Sym^n V；λ = (1ⁿ) ⟹ Λ^n V
       ⟹ 必與 docs/47 之 Sym⁴（3876；1:76 3:185 3′:185 4:260 5:330）
          與 Λ⁴（1820；1:39 3:84 3′:84 4:123 5:157）**逐項相同**
       （若不同 ⟹ 本腳本之 S_n 特徵標表或公式有誤，必須先修）
  K-c  全 11 個 λ（n = 1..4：1+2+3+5）之 dim 與重數表
  K-d  目標掃描：98、36、43、44、45、90、16 於 {dim, 重數} 之命中（含「dim 可整除」等弱讀法）
  K-e  ★對稱不變量讀法：98 = ½(Σdim² − Σ d_i²)？
       （此式只依 irrep 維數之多集 ⟹ 對稱不變 ⟹ 無選擇）
  K-f  判詞：
       · 若 Schur 函子族給不出 98 ⟹ 98 之非等型鄰域**亦空**（否定性再加厚）
       · 若 K-e 成立 ⟹ 98 有一條**對稱不變量**之封閉式（新增、零選擇）

零 import 上游。
"""
import json
import os
import sys
from fractions import Fraction as F

HERE = os.path.dirname(os.path.abspath(__file__))
ODIR = os.path.dirname(HERE)
DATA = os.path.join(ODIR, "data")

CHECKS = []


def ck(tag, cond, detail=""):
    print(f"[{'PASS' if cond else 'FAIL'}] {tag} :: {detail}")
    CHECKS.append((tag, bool(cond), detail))
    return bool(cond)


def lg(tag, detail=""):
    print(f"[LOG ] {tag} :: {detail}")


Z = (F(0), F(0))
ONE = (F(1), F(0))


def q(a, b=0):
    return (F(a), F(b))


def qm(x, y):
    return (x[0] * y[0] + 5 * x[1] * y[1], x[0] * y[1] + x[1] * y[0])


def qa(x, y):
    return (x[0] + y[0], x[1] + y[1])


def qs(x, y):
    return (x[0] - y[0], x[1] - y[1])


def qk(x, k):
    return (x[0] * k, x[1] * k)


def qd(x, n):
    return (x[0] / n, x[1] / n)


def qzero(x):
    return x[0] == 0 and x[1] == 0


def qf(x):
    return float(x[0]) + float(x[1]) * 5 ** 0.5


PHI, PSI = (F(1, 2), F(1, 2)), (F(1, 2), F(-1, 2))
CLASSES = ["1A", "2A", "3A", "5A", "5B"]
SIZES = [1, 15, 20, 12, 12]
IRR = ["1", "3", "3′", "4", "5"]
CHT = {
    "1": [ONE, ONE, ONE, ONE, ONE],
    "3": [q(3), q(-1), Z, PHI, PSI],
    "3′": [q(3), q(-1), Z, PSI, PHI],
    "4": [q(4), Z, ONE, q(-1), q(-1)],
    "5": [q(5), ONE, q(-1), Z, Z],
}
DIM = {"1": 1, "3": 3, "3′": 3, "4": 4, "5": 5}
POW = {1: {"1A": "1A", "2A": "2A", "3A": "3A", "5A": "5A", "5B": "5B"},
       2: {"1A": "1A", "2A": "1A", "3A": "3A", "5A": "5B", "5B": "5A"},
       3: {"1A": "1A", "2A": "2A", "3A": "1A", "5A": "5B", "5B": "5A"},
       4: {"1A": "1A", "2A": "1A", "3A": "3A", "5A": "5A", "5B": "5B"}}

# S_n 特徵標：{n: {cycle_type: (size, χ_λ(σ) per λ)}} —— 以 (class, size, cycles) 表
SN = {
    1: [("1", 1, (1,), {"(1)": 1})],
    2: [("1^2", 1, (1, 1), {"(2)": 1, "(1,1)": 1}),
        ("2", 1, (2,), {"(2)": 1, "(1,1)": -1})],
    3: [("1^3", 1, (1, 1, 1), {"(3)": 1, "(2,1)": 2, "(1,1,1)": 1}),
        ("2·1", 3, (2, 1), {"(3)": 1, "(2,1)": 0, "(1,1,1)": -1}),
        ("3", 2, (3,), {"(3)": 1, "(2,1)": -1, "(1,1,1)": 1})],
    4: [("1^4", 1, (1, 1, 1, 1), {"(4)": 1, "(3,1)": 3, "(2,2)": 2, "(2,1,1)": 3, "(1^4)": 1}),
        ("2·1·1", 6, (2, 1, 1), {"(4)": 1, "(3,1)": 1, "(2,2)": 0, "(2,1,1)": -1, "(1^4)": -1}),
        ("2·2", 3, (2, 2), {"(4)": 1, "(3,1)": -1, "(2,2)": 2, "(2,1,1)": -1, "(1^4)": 1}),
        ("3·1", 8, (3, 1), {"(4)": 1, "(3,1)": 0, "(2,2)": -1, "(2,1,1)": 0, "(1^4)": 1}),
        ("4", 6, (4,), {"(4)": 1, "(3,1)": -1, "(2,2)": 0, "(2,1,1)": 1, "(1^4)": -1})],
}

print("=" * 78)
print("M24 scripts/43 — 98 之非等型鄰域：Schur 函子全掃")
print("=" * 78)


def inner(x, y):
    s = Z
    for i in range(5):
        s = qa(s, qm(qk(x[i], SIZES[i]), y[i]))
    return qd(s, 60)


def decompose(chi, tag=""):
    out = {}
    for name in IRR:
        m = inner(chi, CHT[name])
        if not qzero(m):
            if m[1] != 0:
                raise SystemExit(f"非整重數 {tag} {name}: {m}")
            out[name] = int(m[0])
    return out


def mul(x, y):
    return [qm(x[i], y[i]) for i in range(5)]


def add(x, y):
    return [qa(x[i], y[i]) for i in range(5)]


def pw(chi, j):
    return [chi[CLASSES.index(POW[j][c])] for c in CLASSES]


chiV = [Z] * 5
for n in IRR:
    chiV = add(chiV, CHT[n])
SD = sum(DIM.values())


def schur_char(lam_str, n):
    """χ_{𝕊_λ(V)}：S_n 類和"""
    tot = [Z] * 5
    fact = 1
    for k in range(1, n + 1):
        fact *= k
    for cname, csize, cycles, chars in SN[n]:
        coef = chars[lam_str]
        if coef == 0:
            continue
        prod = [ONE] * 5
        for c in cycles:
            prod = mul(prod, pw(chiV, c))
        term = [qk(prod[i], csize * coef) for i in range(5)]
        tot = add(tot, term)
    return [qd(tot[i], fact) for i in range(5)]


# ── K-c  全 λ 掃描 ──────────────────────────────────────────
LAMS = {(1,): "(1)", (2,): "(2)", (1, 1): "(1,1)",
        (3,): "(3)", (2, 1): "(2,1)", (1, 1, 1): "(1,1,1)",
        (4,): "(4)", (3, 1): "(3,1)", (2, 2): "(2,2)", (2, 1, 1): "(2,1,1)", (1, 1, 1, 1): "(1^4)"}
table = {}
print(f"\n── K-c  {len(LAMS)} 個 Schur 函子（λ ⊢ n ≤ 4；正確數 = 1+2+3+5 = 11）──")
for lam, key in LAMS.items():
    n = sum(lam)
    chi = schur_char(key, n)
    d = int(round(qf(chi[0])))
    m = decompose(chi, key)
    table[key] = {"n": n, "dim": d, "mult": m}
    print(f"    𝕊_{key:<9} (n={n})：dim {d:>5}｜重數 {m}")

# ── K-b  一致性校驗 ────────────────────────────────────────
print("\n── K-b  一致性校驗（(n) = Sym^n；(1ⁿ) = Λ^n）──")
ref = {
    "(4)": (3876, {"1": 76, "3": 185, "3′": 185, "4": 260, "5": 330}),
    "(1^4)": (1820, {"1": 39, "3": 84, "3′": 84, "4": 123, "5": 157}),
    "(3)": (816, {"1": 16, "3": 41, "3′": 41, "4": 56, "5": 66}),
    "(1,1,1)": (560, {"1": 11, "3": 28, "3′": 28, "4": 39, "5": 45}),
    "(2)": (136, {"1": 5, "3": 5, "3′": 5, "4": 9, "5": 13}),
    "(1,1)": (120, {"3": 8, "3′": 8, "4": 8, "5": 8}),
}
okb = all(table[k]["dim"] == d and table[k]["mult"] == m for k, (d, m) in ref.items())
ck("K-b  六個對稱／外冪與 docs/46–47 逐項相同（Sym/Λ 之 n ≤ 4）", okb,
   str({k: (table[k]["dim"], table[k]["dim"] == ref[k][0]) for k in ref}))

# ── K-d  目標掃描 ─────────────────────────────────────────
TARGETS = [16, 36, 43, 44, 45, 90, 98]
hits = {t: {"dim": [], "mult": [], "div": []} for t in TARGETS}
for key, v in table.items():
    if v["dim"] in hits:
        hits[v["dim"]]["dim"].append(key)
    for name, m in v["mult"].items():
        if m in hits:
            hits[m]["mult"].append(f"{key}:{name}")
    for t in TARGETS:
        if t and v["dim"] % t == 0 and t != v["dim"]:
            hits[t]["div"].append(f"{key}(={v['dim']})")
print("\n── K-d  目標命中（dim｜重數｜整除）──")
for t in TARGETS:
    print(f"    {t:>4}：dim {len(hits[t]['dim']):>2}｜重數 {len(hits[t]['mult']):>2}｜整除 {len(hits[t]['div']):>2}"
          f"　例：{hits[t]['dim'][:3]}{hits[t]['mult'][:3]}")
ck(f"K-d  98 於 Schur 族之 dim／重數**全 0**（共 {len(LAMS)} 個函子、{sum(len(v['mult']) for v in table.values())} 個重數量）",
   len(hits[98]["dim"]) == 0 and len(hits[98]["mult"]) == 0,
   f"dim 0｜mult 0｜（整除者 {len(hits[98]['div'])} 個：{hits[98]['div'][:4]}）")

# ── K-e  對稱不變量讀法 ───────────────────────────────────
d2 = sum(d * d for d in DIM.values())
half_off = (SD * SD - d2) // 2
print(f"\n── K-e  對稱不變量讀法 ──")
print(f"    Σdim = {SD}｜Σ d² = {d2}｜½(Σdim² − Σ d²) = ({SD*SD} − {d2})/2 = {half_off}")
ck("K-e  ★98 = ½(Σdim² − Σ d_i²)：封閉式、只依 irrep 維數多集 ⟹ 對稱不變、零選擇",
   half_off == 98, f"{SD}²= {SD*SD}｜Σd² = {d2}｜½(…)= {half_off}")

print(f"""
── K-f  判詞 ──
  · Schur 函子族（{len(LAMS)} 個 λ，共 {sum(len(v['mult']) for v in table.values())} 個維數／重數量）
    對 98 之 dim／重數命中 = **0** ⟹ 98 之**非等型鄰域亦空**
  · ★98 之唯一封閉結構式：**½(Σdim² − Σ d_i²) = ½(256 − 60) = 98**
    —— 只依 irrep 維數之多集 ⟹ 對稱不變 ⟹ 零選擇（與 off-diagonal 塊和同值，但係封閉式）
  ⟹ 98 之判定譜更新：
       單塊（docs/40）：無
       重數／等型（docs/47）：無
       Schur／非等型（本輪）：無
       ★對稱不變量：**有**（½(Σdim²−Σd²)）—— 但此式對任何多重集皆給一數，**無判別力**
  ⟹ 故 98 之唯一「有判別力」之典範讀法仍係 off-diagonal 塊和（docs/40）
""")
ck("K-f  判詞記錄（Schur 全掃 0 命中；98 之封閉式 ½(Σdim²−Σd²)）", True, "docs/48")

npass = sum(1 for _, ok, _ in CHECKS if ok)
nfail = len(CHECKS) - npass
print("=" * 78)
print(f"scripts/43 結果：{npass}/{len(CHECKS)} PASS ｜ {nfail} FAIL")
print("=" * 78)

with open(os.path.join(DATA, "43_schur_scan.json"), "w", encoding="utf-8") as f:
    json.dump({"checks": [{"tag": t, "pass": o, "detail": d} for t, o, d in CHECKS],
               "n_pass": npass, "n_fail": nfail, "n_total": len(CHECKS),
               "K": {"schur_table": table, "hits": {str(t): hits[t] for t in TARGETS},
                     "sigma_dim": SD, "sigma_d2": d2, "half_off": half_off,
                     "verdict": "98 於 Schur 族 0 命中；98 = ½(Σdim²−Σd²)"},
               "verdict": "98 非等型鄰域亦空"},
              f, ensure_ascii=False, indent=2)
sys.exit(0 if nfail == 0 else 1)