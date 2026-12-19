#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M21 scripts/20 — 第十一輪：P9.1 判別力自審（E11.1–E11.2）＋ 36 之門檻族唯一性（E11.3–E11.4）
=============================================================================================
判準：docs/20_preregistration_round11.md（跑前凍結）
做法：塊之**維數**全部由 irrep 度數以組合公式精確計（不需特徵標）；
      塊之**內容**只計 cross 塊（⊕_{i<j} V_i⊗V_j，即普通張量積之和）—— 該塊係 98 之候選，
      iso／middle／triple 塊之內容與判詞無關（其維數已確定 ≠ 98），故不計算（避免對稱/反對稱
      特徵標公式引入未經核之實作）。
產物: data/20_p91_discrimination.json
"""
import json
import os
import sys
from fractions import Fraction
from itertools import combinations

HERE = os.path.dirname(os.path.abspath(__file__))
ODIR = os.path.dirname(HERE)
DATA = os.path.join(ODIR, "data")
CHECKS = []
LOGS = []


def ck(tag, cond, detail=""):
    print(f"{'[PASS]' if cond else '[FAIL]'} {tag} :: {detail}")
    CHECKS.append((tag, bool(cond), detail))
    return bool(cond)


def lg(tag, detail=""):
    """敘述行（非閘）：列印 [LOG]，唔計入 PASS/FAIL —— 防「恆真 ck」虛增水位。"""
    print(f"[LOG] {tag} :: {detail}")
    LOGS.append((tag, detail))


print("=" * 78)
print("M21 scripts/20 — P9.1 判別力 ＋ 36 門檻族唯一性")
print("=" * 78)

# ── A₅ 特徵標（ℚ(√5)，用於 cross 塊之內容）──
Z = (Fraction(0), Fraction(0))
ONE = (Fraction(1), Fraction(0))
H5, H5m = (Fraction(1, 2), Fraction(1, 2)), (Fraction(1, 2), Fraction(-1, 2))
CLASSES = [("1A", 1), ("2A", 15), ("3A", 20), ("5A", 12), ("5B", 12)]
IRREPS = {
    "1": [ONE, ONE, ONE, ONE, ONE],
    "3": [(Fraction(3), Fraction(0)), (Fraction(-1), Fraction(0)), Z, H5, H5m],
    "3p": [(Fraction(3), Fraction(0)), (Fraction(-1), Fraction(0)), Z, H5m, H5],
    "4": [(Fraction(4), Fraction(0)), Z, ONE, (Fraction(-1), Fraction(0)), (Fraction(-1), Fraction(0))],
    "5": [(Fraction(5), Fraction(0)), ONE, (Fraction(-1), Fraction(0)), Z, Z],
}
DEG = {"1": 1, "3": 3, "3p": 3, "4": 4, "5": 5}
KEYS = list(DEG)
D = list(DEG.values())          # (1,3,3,4,5)


def mul(x, y):
    return (x[0] * y[0] + 5 * x[1] * y[1], x[0] * y[1] + x[1] * y[0])


def add(x, y):
    return (x[0] + y[0], x[1] + y[1])


def conj(x):
    return (x[0], -x[1])


def scale(x, k):
    return (x[0] * k, x[1] * k)


def decomp(terms):
    """若干 (irrep, power) 之張量積 → 分解多重度。"""
    chi = [ONE] * len(CLASSES)
    for name, pw in terms:
        for i, v in enumerate(IRREPS[name]):
            acc = ONE
            for _ in range(pw):
                acc = mul(acc, v)
            chi[i] = mul(chi[i], acc)
    out = {}
    for name, cu in IRREPS.items():
        tot = Z
        for (cn, size), a, u in zip(CLASSES, chi, cu):
            tot = add(tot, scale(mul(a, conj(u)), Fraction(size, 60)))
        out[name] = int(tot[0])
    return out


cross = {k: 0 for k in KEYS}
for a, b in combinations(KEYS, 2):
    m = decomp([(a, 1), (b, 1)])
    for k in KEYS:
        cross[k] += m[k]
dim_cross = sum(DEG[k] * cross[k] for k in KEYS)
print(f"\n  cross 塊 ⊕_(i<j) V_i⊗V_j：dim = {dim_cross}｜內容 = {({k: v for k, v in cross.items() if v})}")

# ── 塊之維數（組合公式，精確）──
blocks = {}
blocks["Λ²V: iso"] = sum(d * (d - 1) // 2 for d in D)
blocks["Λ²V: cross"] = dim_cross
blocks["Sym²V: iso"] = sum(d * (d + 1) // 2 for d in D)
blocks["Sym²V: cross"] = dim_cross
blocks["Λ³V: iso"] = sum(d * (d - 1) * (d - 2) // 6 for d in D)
blocks["Λ³V: middle"] = sum((D[i] * (D[i] - 1) // 2) * D[j] for i in range(5) for j in range(5) if i != j)
blocks["Λ³V: triple"] = sum(D[i] * D[j] * D[k] for i, j, k in combinations(range(5), 3))
blocks["Sym³V: iso"] = sum(d * (d + 1) * (d + 2) // 6 for d in D)
blocks["Sym³V: middle"] = sum(((D[i] * (D[i] + 1) // 2)) * D[j] for i in range(5) for j in range(5) if i != j)
blocks["Sym³V: triple"] = blocks["Λ³V: triple"]
for n, v in blocks.items():
    print(f"  {n:20s} dim {v:4d}")

ck("E11.1a  Λ²V：iso + cross = C(16,2) = 120",
   blocks["Λ²V: iso"] + blocks["Λ²V: cross"] == 120,
   f"{blocks['Λ²V: iso']}+{blocks['Λ²V: cross']}")
ck("E11.1b  Sym²V：iso + cross = C(17,2) = 136",
   blocks["Sym²V: iso"] + blocks["Sym²V: cross"] == 136,
   f"{blocks['Sym²V: iso']}+{blocks['Sym²V: cross']}")
ck("E11.1c  Λ³V：iso + middle + triple = C(16,3) = 560",
   blocks["Λ³V: iso"] + blocks["Λ³V: middle"] + blocks["Λ³V: triple"] == 560,
   f"{blocks['Λ³V: iso']}+{blocks['Λ³V: middle']}+{blocks['Λ³V: triple']}")
ck("E11.1d  Sym³V：iso + middle + triple = C(18,3) = 816",
   blocks["Sym³V: iso"] + blocks["Sym³V: middle"] + blocks["Sym³V: triple"] == 816,
   f"{blocks['Sym³V: iso']}+{blocks['Sym³V: middle']}+{blocks['Sym³V: triple']}")
ck("E11.1e  cross 塊之內容（ℚ(√5) 精確）= (0,5,5,7,8)",
   cross == {"1": 0, "3": 5, "3p": 5, "4": 7, "5": 8}, str({k: v for k, v in cross.items() if v}))

# ── E11.2 判別力 ──
print("\n── E11.2  dim = 98 之塊 ──")
b98 = [n for n, v in blocks.items() if v == 98]
print(f"  出現位置 = {b98}（Λ² cross 與 Sym² cross 係**同一項集合**，即同一物件）")
ck("E11.2a  dim = 98 之出現位置 = 2，且相異物件 = 1（同一項集合）",
   set(b98) == {"Λ²V: cross", "Sym²V: cross"}, f"{b98}")
ck("E11.2b  Λ³／Sym³ 各塊皆 ≠ 98 ⟹ 98 之 canonical 居所唯一",
   all(blocks[n] != 98 for n in blocks if n.startswith(("Λ³", "Sym³"))),
   str({n: blocks[n] for n in blocks if n.startswith(("Λ³", "Sym³"))}))

# ── E11.3 dim = 36 之塊 ──
b36 = [n for n, v in blocks.items() if v == 36]
print(f"\n── E11.3  ℙ 內 dim = 36 之塊 = {b36 if b36 else '（無；36 需由子模選取，見 E11.4）'}")
ck("E11.3  池內無 36 維基本塊 ⟹ 36 必須來自「子模選取 ＋ op」（交 E11.4 測）",
   b36 == [], f"{b36}")

# ── E11.4 門檻族 ──
print("\n── E11.4  門檻族 𝒯：dim op(W_t) = 36 ──")


def dim_op(names, op):
    s = sum(DEG[k] for k in names)
    if op == "Λ²":
        return s * (s - 1) // 2
    if op == "Sym²":
        return s * (s + 1) // 2
    if op == "Λ³":
        return s * (s - 1) * (s - 2) // 6
    if op == "Sym³":
        return s * (s + 1) * (s + 2) // 6
    if op == "⊗2":
        return s * s
    raise ValueError(op)


rows = []
for t in (1, 2, 3, 4, 5):
    for fam, names in ((">=", [k for k in KEYS if DEG[k] >= t]), ("=", [k for k in KEYS if DEG[k] == t])):
        if not names:
            continue
        for op in ("Λ²", "Sym²", "Λ³", "Sym³", "⊗2"):
            s = sum(DEG[k] for k in names)
            if op in ("Λ³", "Sym³") and s < 3:
                continue
            v = dim_op(names, op)
            rows.append({"family": fam, "t": t, "op": op, "subdim": s, "dim": v})
            if v == 36:
                print(f"  命中：{fam} t={t} {op}｜子模維數 {s}（{names}）→ 36")
hits = [r for r in rows if r["dim"] == 36]
print(f"  n₃₆^thr = {len(hits)}｜t 集合 = {sorted({r['t'] for r in hits})}")
ck("E11.4a  門檻族掃描（生 data）", len(rows) > 0, f"{len(rows)} 個 (fam,t,op)")
ck("E11.4b  n₃₆^thr = 1 且 t = 4 = B ⟹ 雙向唯一",
   len(hits) == 1 and hits[0]["t"] == 4,
   f"n = {len(hits)}，t = {sorted({r['t'] for r in hits})}"
   + (f"，唯一者 = {hits[0]['family']} t={hits[0]['t']} {hits[0]['op']}" if hits else ""))

if len(hits) == 1 and hits[0]["t"] == 4:
    print("  ⟹ 「h11 = 36 ⟺ 子模門檻 t = B = 4（d ≥ B）」於同一族內雙向唯一")
    print("     S1（Λ² 係模範疇函子）✓｜S3（族內 n = 1）✓｜S4（t 由普查量 B 給出）✓ ⟹ **F 候選**（待 M24 覆核）")

print("\n" + "=" * 78)
npass = sum(1 for _, ok, _ in CHECKS if ok)
nfail = len(CHECKS) - npass
print(f"scripts/20 結果：{npass}/{len(CHECKS)} PASS ｜ {nfail} FAIL")
print("=" * 78)
os.makedirs(DATA, exist_ok=True)
with open(os.path.join(DATA, "20_p91_discrimination.json"), "w", encoding="utf-8") as f:
    json.dump({"checks": [{"tag": t, "pass": o, "detail": d} for t, o, d in CHECKS],
               "n_pass": npass, "n_fail": nfail, "n_total": len(CHECKS),
               "blocks": blocks,
               "cross_content": cross,
               "p91": {"blocks98": b98, "distinct98": 1},
               "threshold": {"rows": rows, "n36": len(hits),
                             "t_of_hits": sorted({r["t"] for r in hits}),
                             "hit": hits[0] if len(hits) == 1 else None},
               "verdict": {"P91": "98 之 canonical 居所唯一（Λ²/Sym² cross 同一物件）⟹ 內容比對有指向性但非證明",
                            "AB1": ("F 候選：h11 = 36 ⟺ t = B（族內雙向唯一）"
                                    if len(hits) == 1 and hits[0]["t"] == 4 else "維持 M")}},
              f, ensure_ascii=False, indent=2)
sys.exit(0 if nfail == 0 else 1)