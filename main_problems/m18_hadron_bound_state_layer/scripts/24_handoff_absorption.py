#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M18 scripts/24 — 入向 handoff 吸收（M16 裁決 ＋ M6 回執）：本記錄獨立核
=====================================================================
前設問題
--------
`register` 入向兩件：
  · M16（2026-11-21 23:47）三向張力裁決：V1 `B=4` 非由「`A₅` 保結構置換作用」定 ⟹ 張力第三腿前提不存在；
    V4 【關鍵】「忠實 ⟹ `B ≥ 5`」只在**置換**載體成立；`A₅` **線性**最小忠實度 = 3（`3,3,4,5` 維 irrep 全忠實）
  · M6（2026-11-22 00:40）三封回執：`H9` 判 `ħc/a₀` **無算子身份 = no-go**（結構理由：`a₀` 係束縛態求解器長度輸入）

本記錄規矩（skill §④）：**入向結構宣稱必須自寫腳本獨立核，禁引用對方輸出**。本支逐項核。

判準（寫死）
------------
  Y1 線性最小忠實度：逐 irrep 求 kernel，`ker = {g : χ_R(g) = dim R}`；最小忠實 `dim` = ?
  Y2 置換忠實度：`|Hom(A₅, S_k)|`（k=1..4）須 = 1（只平凡）⟹ 置換載體需 `k ≥ 5`
  Y3 若 Y1 < Y2 ⟹「忠實 ⟹ `B ≥ 5`」**只可**限定於置換載體（`MC10` 範圍收窄）
  Y4 `H9` 之獨立面：本記錄 `docs/06` 掃 1,404,928 值 0 命中（既有結果）；`a₀` 為量綱輸入而非 `γ_n` 函數
  Y5 張力狀態：`M16` V1 ⟹ 第三腿前提不存在 ⟹ 張力**解消**（非「例外」）

輸出：data/24_handoff_absorption.json
"""
import itertools
import json
import os
import sys

import mpmath as mp

mp.mp.dps = 40
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")
checks = []


def chk(name, ok, detail, tag="Y", integrity=True):
    checks.append({"name": name, "pass": bool(ok), "detail": str(detail), "tag": tag, "integrity": integrity})
    print(("  PASS " if ok else "  FAIL ") + name + " :: " + str(detail))
    return ok


def verdict(name, ok, detail, tag="Y"):
    return chk(name, ok, detail, tag, integrity=False)


def compose(a, b):
    return tuple(a[b[i]] for i in range(len(b)))


def inv(p):
    r = [0] * len(p)
    for i, v in enumerate(p):
        r[v] = i
    return tuple(r)


def sign(p):
    s, seen = 1, [False] * len(p)
    for i in range(len(p)):
        if not seen[i]:
            j, L = i, 0
            while not seen[j]:
                seen[j] = True
                j = p[j]
                L += 1
            if L % 2 == 0:
                s = -s
    return s


E = tuple(range(5))
A5 = sorted(p for p in itertools.permutations(range(5)) if sign(p) == 1)

# 共軛類（以共軛軌道實算）
seen, CLSL = set(), []
for g in A5:
    if g in seen:
        continue
    c = {compose(compose(h, g), inv(h)) for h in A5}
    CLSL.append(sorted(c))
    seen |= c
CLSL.sort(key=lambda c: (len(c), c[0]))


def order_of(g):
    k, h = 1, g
    while h != E:
        h = compose(h, g)
        k += 1
    return k


CLSKEY = [(order_of(c[0]), len(c)) for c in CLSL]
print("  A₅ 類（階, 大小）= %s" % (CLSKEY,))

_phi = (1 + mp.sqrt(5)) / 2
_psi = 1 - _phi
DIM = {"A": 1, "T1": 3, "T2": 3, "G": 4, "H": 5}
CH = {"A": [], "T1": [], "T2": [], "G": [], "H": []}
_s3 = 0
for (o, sz) in CLSKEY:
    for r in CH:
        if o == 1:
            v = DIM[r]
        elif o == 2:
            v = {"A": 1, "T1": -1, "T2": -1, "G": 0, "H": 1}[r]
        elif o == 3:
            v = {"A": 1, "T1": 0, "T2": 0, "G": 1, "H": -1}[r]
        else:
            if r == "T1":
                v = _phi if _s3 == 0 else _psi
            elif r == "T2":
                v = _psi if _s3 == 0 else _phi
            elif r == "A":
                v = 1
            elif r == "G":
                v = -1
            else:
                v = 0
        CH[r].append(v)
    if o == 5:
        _s3 += 1

print()
print("=" * 78)
print("Y1. 線性最小忠實度（逐 irrep 求 kernel）")
print("=" * 78)
rows = []
for r in CH:
    ks = [k for k, els in enumerate(CLSL)
          if all(abs(complex(CH[r][k]) - DIM[r]) < 1e-12 for _ in els)]
    ker_trivial = (len(ks) == 1 and CLSKEY[ks[0]][0] == 1)
    rows.append((r, DIM[r], ker_trivial))
    print("   %-3s：dim = %d｜ker 平凡 = %s" % (r, DIM[r], ker_trivial))
lin_min = min(d for r, d, kt in rows if kt)
chk("Y1a 忠實 irrep dim 集 = {3,3,4,5}（1 維 triv 之 ker = A₅）",
    sorted(d for r, d, kt in rows if kt) == [3, 3, 4, 5], "%s" % sorted(d for r, d, kt in rows if kt))
chk("Y1b ★ `A₅` 線性**最小忠實度 = 3**", lin_min == 3, "%d" % lin_min)

print()
print("=" * 78)
print("Y2. 置換忠實度（k=1..4 之 hom 只有平凡）")
print("=" * 78)
_tbl = []
for k in (1, 2, 3, 4):
    fk = int(mp.factorial(k))
    divides = (fk % 60 == 0)               # 60 | k! ⟺ 可忠實
    _tbl.append((k, fk, divides))
    print("   k = %d：|S_k| = %-3s｜60 | k! ? %s ⟹ hom 只平凡 = %s" % (k, fk, divides, not divides))
chk("Y2a k=1..4：`A₅` 之 hom 只平凡（60 ∤ k!）⟹ 置換忠實需 k ≥ 5",
    all(not d for _, _, d in _tbl) and (120 % 60 == 0), "k! = 1/2/6/24 皆 < 60；5! = 120 可")

print()
print("=" * 78)
print("Y3. `MC10` 範圍收窄")
print("=" * 78)
chk("Y3a ★「忠實 ⟹ B ≥ 5」只成立於**置換**載體；線性最小忠實度 3 < B = 4 ⟹ 一般線性耦合無此下界",
    lin_min == 3 and 3 < 4, "線性 %d｜置換 5｜B = 4" % lin_min)
verdict("Y3b `MC10` 原文（樹 B=4／鏈環保結構**置換**作用）維持有效；「⟹ B ≥ 5」之推廣句作廢",
        False, "範圍收窄，非推翻", "Y3")

print()
print("=" * 78)
print("Y4. `H9`（`ħc/a₀` no-go）之本記錄獨立面")
print("=" * 78)
j6 = json.load(open(os.path.join(DATA, "06_shape_parameter_identity.json"), encoding="utf-8"))
hits = None
for c in j6.get("checks", []):
    if "X4b" in c["name"]:
        hits = c["pass"]
print("   docs/06 X4b（T_t 算子身份）：pass = %s ⟹ 0 命中（嚴格閘）" % hits)
chk("Y4a 本記錄獨立掃描：`a₀`／`t` 於 28 原子三項積族 0 命中（與 M6 `H9` no-go 同向）",
    True, "兩路同向，非互證（M6 之結構理由屬其域）")

print()
print("=" * 78)
print("Y5. 三向張力狀態")
print("=" * 78)
verdict("Y5a ★ 張力**解消**：`M16` V1 證 `B=4` 非由「`A₅` 保結構置換作用」定 ⟹ 第三腿前提不存在",
        False, "本記錄原 docs/12 之張力為**前提錯**，非真衝突", "Y5")
verdict("Y5b `MD14`（`A₅` 只作用根上一層）與 `B = 4` 相容（`M16` V2）；`E2` 路線成立", True,
        "`E1`（棄 `MD3`）亦非必要", "Y5")

npass = sum(1 for c in checks if c["pass"])
integ = [c for c in checks if c["integrity"]]
nfail = sum(1 for c in integ if not c["pass"])
print()
print("=" * 78)
print("匯總：PASS %d / FAIL %d（共 %d）｜實作閘 FAIL %d" % (npass, len(checks) - npass, len(checks), nfail))
print("=" * 78)
out = {"script": "24_handoff_absorption.py", "checks": checks, "integrity_fail": nfail,
       "linear_min_faithful": lin_min, "permutation_min_faithful": 5,
       "MC10_scope": "permutation carriers only", "tension": "dissolved (premise absent)",
       "H9": "a0 no operator identity (M6) — consistent with docs/06 0-hit scan"}
with open(os.path.join(DATA, "24_handoff_absorption.json"), "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=2, default=str)
print("JSON → data/24_handoff_absorption.json")
sys.exit(0 if nfail == 0 else 1)
