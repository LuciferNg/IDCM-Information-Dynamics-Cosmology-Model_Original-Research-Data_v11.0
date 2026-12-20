#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M11 scripts/17 — Q5-a：C9 判詞之「假設格」（6 格）＋ 假設無關核心

背景
  scripts/16 證：C9 之 5/8 不可行中，K⁺−K⁰、Ξ⁻−Ξ⁰ 在**自由逐對權重**下仍不可行；其餘 3 條降級。
  Q5-a 問：能否由存貨顯式構造權重復活 3 條？
  本輪答法：不構造，而係把「判詞依賴哪一條假設」逐格釘死 —— 判詞格。

關鍵結構事實（本輪之鑰）
  兩軸之來由：H2 之 `S` 係**一體項**之重疊因子。
    假設 H_S：「一體項無獨立重疊自由度」⟹ `S ≡ 1`（自項精確）；
    反面：一體項亦帶結構重疊 ⟹ `S ∈ (0,1]`（自項自由，多一自由度）。
  兩者皆屬可寫明之**假設**（本檔不裁物理，只釘判詞依賴）⟹ 必須獨立成一軸。

六格（兩軸）
  軸一 自項：free（S ∈ [0,1]）／exact（S ≡ 1）
  軸二 兩體權重粒度：global（單一 P）／hadron（每強子一 W_h）／pair（逐對項自由）
  C(free,global)   C(free,hadron)   C(free,pair)
  C(exact,global)  C(exact,hadron)  C(exact,pair)

判準（計算前寫死；定義性）
  每格可行集 = 線性像區間 [L,U]；可行 ⟺ t = E_ch/k₀ ∈ [L,U]；否 ⟹ no-go（可算最小可行 k）
  「假設無關核心」⟺ 六格皆 no-go
輸出：data/17_q5a_assumption_lattice.json ＋ stdout
紀律：Fraction 精確；不改上游檔；零擬合係數。
"""

import itertools
import json
import os
from fractions import Fraction as F

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                   "data", "17_q5a_assumption_lattice.json")
R = {"script": "17_q5a_assumption_lattice", "checks": []}


def chk(tag, ok, detail):
    R["checks"].append(dict(tag=tag, ok=bool(ok), detail=detail))
    print(f"[{'PASS' if ok else 'FAIL'}] {tag}  |  {detail}")


HC = F("197.3269804")
ALPHA = F("7.2973525693") / 1000
A0 = F("0.384184")
K0 = ALPHA * HC / A0

E_CH = {"n-p": "-1.2667", "K+-K0": "-1.3740", "pi+-pi0": "2.0336", "S--S0": "2.2470",
        "S0-S+": "0.7120", "S--S+": "2.9590", "Xi--Xi0": "4.2900", "D+-D0": "2.2600"}
H = {"p": [2, 2, -1], "n": [-1, -1, 2], "K+": [2, 1], "K0": [-1, 1],
     "pi+": [2, 1], "S-": [-1, -1, -1], "S0": [2, -1, -1], "S+": [2, 2, -1],
     "Xi-": [-1, -1, -1], "Xi0": [2, -1, -1], "D+": [2, 1], "D0": [2, -2]}
CH = [("n-p", "n", "p"), ("K+-K0", "K+", "K0"), ("S--S0", "S-", "S0"),
      ("S0-S+", "S0", "S+"), ("S--S+", "S-", "S+"), ("Xi--Xi0", "Xi-", "Xi0"),
      ("D+-D0", "D+", "D0")]
ORDER = ["n-p", "K+-K0", "pi+-pi0", "S--S0", "S0-S+", "S--S+", "Xi--Xi0", "D+-D0"]
PI0 = ([-2, 2], [1, -1])


def q(lst):
    return [F(x, 3) for x in lst]


def pieces(lst):
    """回傳 (self_coeffs, pair_coeffs)"""
    qs = q(lst)
    selfs = [x * x for x in qs]
    pairs = [qs[a] * qs[b] for a, b in itertools.combinations(range(len(qs)), 2)]
    return selfs, pairs


def cells_interval(hadrons_pos, hadrons_neg, self_mode, gran):
    """每個 hadron 係 dict: {'selfs':[...], 'pairs':[...]}；pos 帶 +、neg 帶 −"""
    groups = []          # 每組之係數列表（組內共用權 ∈[0,1]）
    fixed = F(0)         # 自項精確時之固定貢獻
    for sign, hd in [(+1, h) for h in hadrons_pos] + [(-1, h) for h in hadrons_neg]:
        s = [sign * c for c in hd["selfs"]]
        p = [sign * c for c in hd["pairs"]]
        if self_mode == "exact":
            fixed += sum(s)
        elif gran == "pair":
            groups += [[c] for c in s]
        elif gran == "hadron":
            groups.append(s)
        else:                                     # global
            groups.append(s)
        if gran == "pair":
            groups += [[c] for c in p]
        elif gran == "hadron":
            groups.append(p)
        else:
            groups.append(p)
    L = fixed + sum(min(F(0), sum(g)) for g in groups)
    U = fixed + sum(max(F(0), sum(g)) for g in groups)
    return L, U


def global_interval(hadrons_pos, hadrons_neg, self_mode):
    """全域單一：自項一組、對項一組（各自單一重疊）"""
    A = F(0)
    B = F(0)
    fixed = F(0)
    for sign, hd in [(+1, h) for h in hadrons_pos] + [(-1, h) for h in hadrons_neg]:
        a = sign * sum(hd["selfs"])
        b = sign * sum(hd["pairs"])
        if self_mode == "exact":
            fixed += a
        else:
            A += a
        B += b
    if self_mode == "exact":
        return fixed + min(F(0), B), fixed + max(F(0), B)
    cs = [A * F(s) + B * F(p) for s in (0, 1) for p in (0, 1)]
    return min(cs), max(cs)


def interval(spec, self_mode, gran):
    """spec = (list of hadron-charge-lists on + side, list on − side)"""
    pos = [dict(zip(("selfs", "pairs"), pieces(x))) for x in spec[0]]
    neg = [dict(zip(("selfs", "pairs"), pieces(x))) for x in spec[1]]
    if gran == "global":
        return global_interval(pos, neg, self_mode)
    return cells_interval(pos, neg, self_mode, gran)


def k_needed(E, L, U):
    bps = sorted({E / x for x in (L, U) if x != 0 and E / x > 0})
    edges = [F(0)] + bps + [None]
    for a, b in zip(edges, edges[1:]):
        mid = a * 2 if b is None else (a + b) / 2
        if mid and L <= E / mid <= U:
            return a
    return None


def spec_of(name):
    if name == "pi+-pi0":
        return ([H["pi+"]], [PI0[0], PI0[1]])       # π⁰ = 兩分量各半（下方另以 1/2 處理）
    hf, hi = [c for c in CH if c[0] == name][0][1:]
    return ([H[hf]], [H[hi]])


# π⁰ 之 1/2 權：以「縮放係數」實現 —— 特別處理
def interval_pi(self_mode, gran):
    pos = dict(zip(("selfs", "pairs"), pieces(H["pi+"])))
    negA = dict(zip(("selfs", "pairs"), pieces(PI0[0])))
    negB = dict(zip(("selfs", "pairs"), pieces(PI0[1])))
    neg = dict(selfs=[(a + b) / 2 for a, b in zip(negA["selfs"], negB["selfs"])],
               pairs=[(a + b) / 2 for a, b in zip(negA["pairs"], negB["pairs"])])
    if gran == "global":
        return global_interval([pos], [neg], self_mode)
    return cells_interval([pos], [neg], self_mode, gran)


CELLS = [("free", "global", "C1 自項自由・全域單一（原 C9／M4 docs/26 H2）"),
         ("free", "hadron", "C2 自項自由・每強子一重疊"),
         ("free", "pair", "C3 自項自由・逐對項自由（scripts/16）"),
         ("exact", "global", "C4 自項精確・全域單一"),
         ("exact", "hadron", "C5 自項精確・每強子一重疊"),
         ("exact", "pair", "C6 自項精確・逐對項自由")]

print("M11 scripts/17 — Q5-a：C9 判詞之 6 格假設格")
print("=" * 90)
print(f"    k₀ = {float(K0):.16f} MeV（a₀ = {A0} fm）")
print("    兩軸：自項 S 是否自由（H_S：S ≡ 1 ⟺ 一體項無獨立重疊）｜兩體權重粒度")

table = {}
for self_mode, gran, desc in CELLS:
    key = f"{self_mode}/{gran}"
    print(f"\n    ── {key}：{desc}")
    print(f"    {'channel':10s}{'[L,U]':>26s}{'t':>12s}{'判':>7s}  需 k")
    table[key] = {}
    for name in ORDER:
        E = F(E_CH[name])
        L, U = interval_pi(self_mode, gran) if name == "pi+-pi0" else interval(spec_of(name), self_mode, gran)
        t = E / K0
        ok = L <= t <= U
        kn = None if ok else k_needed(E, L, U)
        table[key][name] = dict(L=str(L), U=str(U), t=float(t), feasible=ok,
                                need_k=float(kn) if kn else None,
                                need_ratio=float(kn / K0) if kn else None)
        note = "—" if ok else (f"{float(kn / K0):.6f}×k₀" if kn else "無正 k")
        print(f"    {name:10s}{('[' + format(float(L), '+.4f') + ',' + format(float(U), '+.4f') + ']'):>26s}"
              f"{float(t):>+12.6f}{('可行' if ok else 'no-go'):>7s}  {note}")

ngo = {f"{m}/{g}": [n for n in ORDER if not table[f"{m}/{g}"][n]["feasible"]] for m, g, _ in CELLS}
chk("P1 C1（自項自由・全域）重現 5/8（= data/01 C9）", len(ngo["free/global"]) == 5,
    f"no-go = {ngo['free/global']}")
chk("P2 C3（自項自由・逐對）重現 2/8（= scripts/16）", len(ngo["free/pair"]) == 2,
    f"no-go = {ngo['free/pair']}")

print("\n[2] 沿粒度軸之單調性（同自項模式下：global ⊇ hadron ⊇ pair）")
ok_mono = True
for m in ("free", "exact"):
    a, b, c = set(ngo[f"{m}/global"]), set(ngo[f"{m}/hadron"]), set(ngo[f"{m}/pair"])
    good = c <= b <= a
    ok_mono &= good
    print(f"    {m}: |global|={len(a)} |hadron|={len(b)} |pair|={len(c)}  嵌套 {good}")
chk("P3 同自項模式下 no-go 隨粒度變細而收縮", ok_mono, "free 與 exact 兩列皆嵌套")

print("\n[3] 假設無關核心（六格皆 no-go）")
core = sorted(set.intersection(*[set(v) for v in ngo.values()]))
for n in ORDER:
    tag = "🔴 核心 no-go" if n in core else (
        "🟢 六格皆可行" if all(table[k][n]["feasible"] for k in table) else "🟡 假設依賴")
    print(f"    {n:10s} {tag}")
chk("P4 核心 = 六格交集", core == ["K+-K0", "Xi--Xi0"], f"核心 = {core}")

print("\n[4] 六格 no-go 數與核心距門檻")
for m, g, _ in CELLS:
    k = f"{m}/{g}"
    print(f"    {k:13s} {len(ngo[k])}/8  {ngo[k]}")
print("\n    核心通道之距門檻（各格）")
for n in core:
    row = [f"{k}:{table[k][n]['need_ratio']:.6f}×" if table[k][n]["need_ratio"] else f"{k}:無正 k"
           for k in table]
    print(f"    {n:10s} " + "｜".join(row))

print("\n[5] 結論")
for m, g, _ in CELLS:
    k = f"{m}/{g}"
    print(f"    {k:13s} no-go {len(ngo[k])}/8 = {ngo[k]}")
chk("P5 C5（自項精確・每強子）之 no-go 已算出並附門檻",
    len(ngo["exact/hadron"]) > 0 and all(table["exact/hadron"][n]["need_ratio"] or
                                         not table["exact/hadron"][n]["feasible"] for n in ngo["exact/hadron"]),
    f"C5 no-go = {ngo['exact/hadron']}")

R.update(k0_MeV=float(K0), cells={c[2]: f"{c[0]}/{c[1]}" for c in CELLS},
         table=table, nogo=ngo, core=core,
         summary=dict(checks=len(R["checks"]), fail=sum(1 for c in R["checks"] if not c["ok"])))
print(f"\n檢查項 = {R['summary']['checks']}，FAIL = {R['summary']['fail']}")
os.makedirs(os.path.dirname(OUT), exist_ok=True)
with open(OUT, "w", encoding="utf-8") as fh:
    json.dump(R, fh, ensure_ascii=False, indent=1)
print(f"寫出 {os.path.basename(OUT)}")
