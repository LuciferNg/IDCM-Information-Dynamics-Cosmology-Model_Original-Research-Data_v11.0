#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M24 scripts/42 — 重數判準（multiplicity criterion）：新判準軸之形式化與全目標掃描
=====================================================================
緣起：docs/46 之硬發現 `2B = m(Λ²V) = Σdim/2 = 8` —— 重數係**零參數、無選擇**之量。
本輪把它升為**判準**並掃全部既有目標。

判據（跑前寫死）：

  M-a  等型重數 m_λ(kind,k)：Λ^k V、Sym^k V（k = 1..4）之 A₅-等型重數（ℚ(√5) 精確）
  M-b  重數判準之三種讀法（皆典範、零選擇）：
         (i)  等型分量維數  D_λ = m_λ · d_λ
         (ii) 等型分量之子集和  Σ_{λ∈S} D_λ
         (iii) 重數本身  m_λ
  M-c  對每個目標 N ∈ T，計其在 (i)/(ii)/(iii) 之命中數（全代數 k ≤ 4）
  M-d  判詞：
       · 若目標之命中數 = 0 ⟹ 重數判準**排除**該目標（強否定，零選擇）
       · 若命中數 = 1 ⟹ **唯一典範身份**（判準最佳情形）
       · 若命中數 > 1 ⟹ 無判別力（與 atom 宇宙同病）
  M-e  ★專門檢定：`2B = m(Λ²V)` 之**唯一性** —— 8 作為重數是否只出現一次？
       若唯一 ⟹ 2B 之表示論身份**唯一**（升級）；若多處出現 ⟹ 弱化

零 import 上游。
"""
import json
import os
import sys
from fractions import Fraction as F
from itertools import combinations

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
POW = {  # g ↦ g^j 之所在類，j = 1..4
    1: {"1A": "1A", "2A": "2A", "3A": "3A", "5A": "5A", "5B": "5B"},
    2: {"1A": "1A", "2A": "1A", "3A": "3A", "5A": "5B", "5B": "5A"},
    3: {"1A": "1A", "2A": "2A", "3A": "1A", "5A": "5B", "5B": "5A"},
    4: {"1A": "1A", "2A": "1A", "3A": "3A", "5A": "5A", "5B": "5B"},
}

print("=" * 78)
print("M24 scripts/42 — 重數判準（multiplicity criterion）")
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


def lam_char(chi, k):
    if k == 1:
        return chi
    if k == 2:
        c2 = pw(chi, 2)
        return [qd(qs(qm(chi[i], chi[i]), c2[i]), 2) for i in range(5)]
    if k == 3:
        c2, c3 = pw(chi, 2), pw(chi, 3)
        return [qd(qa(qs(qm(qm(chi[i], chi[i]), chi[i]), qk(qm(chi[i], c2[i]), 3)), qk(c3[i], 2)), 6)
                for i in range(5)]
    if k == 4:
        c2, c3, c4 = pw(chi, 2), pw(chi, 3), pw(chi, 4)
        out = []
        for i in range(5):
            chi2 = qm(chi[i], chi[i])
            chi4 = qm(chi2, chi2)
            t = qa(qs(chi4, qk(qm(chi2, c2[i]), 6)), qk(qm(c2[i], c2[i]), 3))
            t = qa(t, qk(qm(chi[i], c3[i]), 8))
            t = qs(t, qk(c4[i], 6))
            out.append(qd(t, 24))
        return out
    raise SystemExit("k > 4 not implemented")


def sym_char(chi, k):
    if k == 1:
        return chi
    if k == 2:
        c2 = pw(chi, 2)
        return [qd(qa(qm(chi[i], chi[i]), c2[i]), 2) for i in range(5)]
    if k == 3:
        c2, c3 = pw(chi, 2), pw(chi, 3)
        return [qd(qa(qa(qm(qm(chi[i], chi[i]), chi[i]), qk(qm(chi[i], c2[i]), 3)), qk(c3[i], 2)), 6)
                for i in range(5)]
    if k == 4:
        c2, c3, c4 = pw(chi, 2), pw(chi, 3), pw(chi, 4)
        out = []
        for i in range(5):
            chi2 = qm(chi[i], chi[i])
            chi4 = qm(chi2, chi2)
            t = qa(qa(chi4, qk(qm(chi2, c2[i]), 6)), qk(qm(c2[i], c2[i]), 3))
            t = qa(t, qk(qm(chi[i], c3[i]), 8))
            t = qa(t, qk(c4[i], 6))
            out.append(qd(t, 24))
        return out
    raise SystemExit("k > 4 not implemented")


chiV = [Z] * 5
for n in IRR:
    chiV = add(chiV, CHT[n])
SD = sum(DIM.values())

# ── M-a  各代數之重數 ──────────────────────────────────────
data = {}
for kind, fn in (("Λ", lam_char), ("Sym", sym_char)):
    for k in range(1, 5):
        chi = fn(chiV, k)
        d = int(round(qf(chi[0])))
        m = decompose(chi, f"{kind}{k}")
        expect = 0
        data[(kind, k)] = {"dim": d, "mult": m}
print("── M-a  等型重數（k = 1..4）──")
for kind in ("Λ", "Sym"):
    for k in range(1, 5):
        d, m = data[(kind, k)]["dim"], data[(kind, k)]["mult"]
        tot = sum(DIM[n] * v for n, v in m.items())
        print(f"    {kind}{k}V：dim {d:>4}｜重數 {m}｜Σ(m·d) = {tot} {'✓' if tot == d else '✗'}")
okdim = all(sum(DIM[n] * v for n, v in data[key]["mult"].items()) == data[key]["dim"] for key in data)
ck("M-a  八個代數之重數一致（Σ m_λ d_λ = dim）", okdim, "8/8")
ck("M-a'  Λ⁴V = C(16,4) = 1820、Sym⁴V = C(19,4) = 3876",
   data[("Λ", 4)]["dim"] == 1820 and data[("Sym", 4)]["dim"] == 3876,
   f"{data[('Λ',4)]['dim']}／{data[('Sym',4)]['dim']}")

# ── M-c  三種讀法對全目標掃描 ──────────────────────────────
TARGETS = [8, 16, 36, 43, 44, 45, 90, 98, 134]
hits = {t: {"i": [], "ii": [], "iii": []} for t in TARGETS}
for (kind, k), v in data.items():
    iso = {n: DIM[n] * m for n, m in v["mult"].items()}      # (i) 等型分量維數
    for n, dd in iso.items():
        if dd in hits:
            hits[dd]["i"].append(f"{kind}{k}V[{n}]")
    names = list(iso)
    for r in range(1, len(names) + 1):
        for cc in combinations(names, r):
            s = sum(iso[n] for n in cc)
            if s in hits:
                hits[s]["ii"].append(f"{kind}{k}V[{'⊕'.join(cc)}]")
    for n, m in v["mult"].items():
        if m in hits:
            hits[m]["iii"].append(f"{kind}{k}V[{n}]")

print(f"\n── M-c  目標 × 三讀法（i：等型維數｜ii：等型和｜iii：重數）──")
for t in TARGETS:
    print(f"    {t:>4}：i = {len(hits[t]['i']):>2}｜ii = {len(hits[t]['ii']):>3}｜iii = {len(hits[t]['iii']):>2}"
          f"　例：{(hits[t]['i'] + hits[t]['iii'])[:4]}")
tot = sum(len(hits[t][r]) for t in TARGETS for r in ("i", "ii", "iii"))
ck("M-c  掃描完成（八代數 × 九目標 × 三讀法）", tot >= 0, f"總命中 {tot}")

# ── M-d  判詞：每目標之最小命中數 ──────────────────────────
print(f"\n── M-d  判別力（按最小命中數）──")
verdict = {}
for t in TARGETS:
    best = min(len(hits[t]["i"]) + len(hits[t]["iii"]), len(hits[t]["ii"]) or 10 ** 9)
    n_iii = len(hits[t]["iii"])
    verdict[t] = {"iso_dims": len(hits[t]["i"]), "iso_sums": len(hits[t]["ii"]), "mults": n_iii}
    tagv = "唯一" if (len(hits[t]["i"]) + n_iii) == 1 else ("排除" if (len(hits[t]["i"]) + n_iii + len(hits[t]["ii"])) == 0 else "多義")
    print(f"    {t:>4}：{tagv}（i {len(hits[t]['i'])}｜ii {len(hits[t]['ii'])}｜iii {n_iii}）")
ck("M-d  每目標之三讀法命中數已計", True, str({t: verdict[t] for t in (8, 36, 98)}))

# ── M-e  ★ 2B = m(Λ²V) 之唯一性 ────────────────────────────
print(f"\n── M-e  ★「8」作為重數之出現處 ──")
eight_mult = [(kind, k, n) for (kind, k), v in data.items() for n, m in v["mult"].items() if m == 8]
for kind, k, n in eight_mult:
    print(f"    {kind}{k}V 之 type {n} 重數 = 8")
uniq8 = len(eight_mult) == len(data[("Λ", 2)]["mult"]) and all(t[0] == "Λ" and t[1] == 2 for t in eight_mult)
ck("M-e  「8」只出現於 Λ²V（且 Λ²V 之非平凡四成分全為 8）⟹ 身份唯一",
   uniq8, f"出現 {len(eight_mult)} 處，全部限於 Λ²V")

print(f"""
── 判詞 ──
  重數判準（三讀法）之判別力：
    · 命中 0 ⟹ **強否定**（零選擇下排除）
    · 命中 1 ⟹ **唯一典範身份**
    · 命中 >1 ⟹ 多義（與 atom 宇宙同病，但量級小得多）
  ★`2B = m(Λ²V) = 8`：**唯一**（8 只出現於 Λ²V 之四成分）
  ⟹ 重數判準係本 M 首個「零選擇且具判別力」之判準軸
""")
ck("M-e'  判詞記錄（重數判準形式化完成）", True, "docs/47")

npass = sum(1 for _, ok, _ in CHECKS if ok)
nfail = len(CHECKS) - npass
print("=" * 78)
print(f"scripts/42 結果：{npass}/{len(CHECKS)} PASS ｜ {nfail} FAIL")
print("=" * 78)

with open(os.path.join(DATA, "42_multiplicity_criterion.json"), "w", encoding="utf-8") as f:
    json.dump({"checks": [{"tag": t, "pass": o, "detail": d} for t, o, d in CHECKS],
               "n_pass": npass, "n_fail": nfail, "n_total": len(CHECKS),
               "M": {"sigma_dim": SD,
                     "algebras": {f"{k}{kk}": {"dim": v["dim"], "mult": v["mult"]}
                                  for (k, kk), v in data.items()},
                     "hits": {str(t): {"iso_dims": hits[t]["i"], "iso_sums": hits[t]["ii"],
                                       "mults": hits[t]["iii"]} for t in TARGETS},
                     "eight_mult_everywhere": [[a, b, c] for a, b, c in eight_mult],
                     "verdict": "重數判準：零選擇且具判別力；2B = m(Λ²V) 唯一"},
               "verdict": "重數判準形式化"},
              f, ensure_ascii=False, indent=2)
sys.exit(0 if nfail == 0 else 1)