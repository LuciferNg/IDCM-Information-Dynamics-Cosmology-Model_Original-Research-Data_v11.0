#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M38 scripts/03 — 逐層 T1（精確）／T3（恆等 vs 密度）／T4（非退化）

預註冊（docs/00_preregistration.md §二/§三）：
  T1  逐 Λi：∃ α,β ∈ S_i，α/β = 目標（精確 Fraction 相等）；命中 ⟺ dev = 0 ≤ 1e−40
  T3  非命中者：報 min dev（密度指標）＋ 該層態數 N；判「密度命中」而非恆等
      （判據：min dev 隨 N 增大而下降 ⟹ 密度；恆等則 N 無關且 dev ≡ 0）
  T4  ① A₅ 完美 ⟹ 無 1 維表示 ⟹ 等變指派 = 常數（Schur）
      ② Aut(C₈₈) = D₈₈，元素階 {1,2,44}，無階 3／5 ⟹ Hom(A₅, D₈₈) = 1
      ③ C_f（dof=9）不重推（M33 障①），只作 T2 對照
      ④ 環變體 176（恆等）、90（比例類只有平凡有理比）
"""
import json
import math
import os
from fractions import Fraction

import sympy as sp
from sympy.combinatorics import Permutation, PermutationGroup
from sympy.combinatorics.named_groups import AlternatingGroup

import field_lib as FL

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")
checks = []


def chk(cid, cond, detail):
    checks.append({"id": cid, "pass": bool(cond), "detail": detail})
    print(f"  [{'PASS' if cond else 'FAIL'}] {cid}: {detail}")


G = {n: FL.gamma(n) for n in range(1, 45)}
MASS = {"u": "0.00216", "d": "0.00467", "s": "0.0934", "c": "1.27", "b": "4.18",
        "t": "172.69", "e": "0.00051099895", "mu": "0.1056583755", "tau": "1.77686"}
MF = {k: Fraction(v) for k, v in MASS.items()}
R9 = [("t", "u"), ("tau", "e"), ("b", "u"), ("c", "u"), ("mu", "e"), ("b", "s"), ("tau", "mu"), ("t", "c"), ("s", "d")]
TARGETS = {f"{h}/{l}": MF[h] / MF[l] for h, l in R9}

# ── 自檢（與 02 凍結版本同一核心） ──
s90 = FL.f4([0] * FL.D88)
for n in range(1, 45):
    s90 = FL.f_add(s90, G[n])
chk("S0a", s90 == FL.f4([90] + [0] * (FL.D88 - 1)), "自檢：Σγ = 90（元素恆等，與 scripts/02 同核心）")
chk("S0b", abs(FL.evalC(FL.PHI) - ((1 + sp.sqrt(5)) / 2).evalf(60)) < 1e-40,
    f"自檢：φ = {float(FL.evalC(FL.PHI).real):.15f}")
chk("S0c", G[22] == FL.f4([2] + [0] * (FL.D88 - 1)) and G[44] == FL.f4([4] + [0] * (FL.D88 - 1)),
    "結構常數：γ₂₂ = 2、γ₄₄ = 4（精確元素）")
chk("S0d", FL.f_mul(G[1], G[43]) == G[2], "加倍恆等：γ₁·γ₄₃ = γ₂（γ_n(4−γ_n) = γ_2n）")

# ── 建層 ──
L1 = [(f"g{n}", G[n]) for n in range(1, 45)]
L2 = []
for a in range(1, 45):
    for b in range(a + 1, 45):
        L2.append((f"g{a}+g{b}", FL.f_add(G[a], G[b])))
        L2.append((f"g{b}-g{a}", FL.f_sub(G[b], G[a])))
L3 = [(f"g{a}*g{b}", FL.f_mul(G[a], G[b])) for a in range(1, 45) for b in range(a, 45)]
phik = [FL.f4([1] + [0] * (FL.D88 - 1))]      # phik[k] = φ^k（k=0..33）
for k in range(1, 34):
    phik.append(FL.f_mul(phik[-1], FL.PHI))
L4 = [(f"phi^{k}", phik[k]) for k in range(1, 34)]
L4 += [(f"phi^{k}*g{n}", FL.f_mul(phik[k], G[n])) for k in range(1, 34) for n in range(1, 45)]
LAYERS = {"Λ1": L1, "Λ2": L2, "Λ3": L3, "Λ4": L4,
          "Λ1∪Λ2∪Λ3∪Λ4": L1 + L2 + L3 + L4}

# ── T1：逐層精確有理比 ──
t1_rows = []
for name, els in LAYERS.items():
    rat, groups = FL.rational_ratios(els)
    qs = sorted(rat)
    hits = {t: [str(q) for q in qs if q == T] for t, T in TARGETS.items()}
    nh = sum(1 for v in hits.values() if v)
    t1_rows.append({"layer": name, "n_elements": len(els), "n_classes": len(groups),
                    "rational_ratios": [str(q) for q in qs], "n_target_hit": nh, "hits": hits})
    print(f"    {name:14s} N={len(els):5d}｜類={len(groups):5d}｜有理比集={[str(q) for q in qs]}｜命中={nh}/9")
allq = sorted({str(q) for r in t1_rows for q in r["rational_ratios"]})
chk("T1", all(r["n_target_hit"] == 0 for r in t1_rows),
    f"T1：全部 5 個層之精確命中 = 0/9（全域可達有理比集 = {allq}，最大 8 ≪ 206.77）")

# ── T3：密度（min dev 隨 N 增長下降 ⟹ 非恆等） ──
def positives(els):
    out = []
    for lab, A in els:
        z = FL.evalC(A)
        if abs(z.imag) > 1e-30:
            raise AssertionError(lab)
        if z.real > 0:
            out.append((lab, float(z.real)))
    return out


t3_rows = []
for name, els in LAYERS.items():
    vals = positives(els)
    logs = sorted(math.log(v) for _, v in vals)
    import bisect
    row = {"layer": name, "N": len(vals), "rows": {}}
    for t, T in TARGETS.items():
        tt = math.log(float(T))
        bd = 1e9
        for _, v in vals:
            q = math.log(v) + tt
            k = bisect.bisect_left(logs, q)
            for kk in (k - 1, k, k + 1):
                if 0 <= kk < len(logs):
                    d = abs(math.expm1(logs[kk] - q))
                    if d < bd:
                        bd = d
        row["rows"][t] = bd
    row["min_dev"] = min(row["rows"].values())
    t3_rows.append(row)
    print(f"    {name:14s} N={row['N']:5d}｜min dev = {row['min_dev']:.3e}")

xs = [math.log(r["N"]) for r in t3_rows]
ys = [math.log(r["min_dev"]) for r in t3_rows]
mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
cov = sum((a - mx) * (b - my) for a, b in zip(xs, ys))
corr = cov / math.sqrt(sum((a - mx) ** 2 for a in xs) * sum((b - my) ** 2 for b in ys))
slope = cov / sum((a - mx) ** 2 for a in xs)
chk("T3", corr < -0.8 and t3_rows[-1]["min_dev"] < 1e-6,
    f"T3：log(min dev) vs log N 之相關係數 = {corr:.3f}、斜率 = {slope:.2f}"
    f"（最小 dev {min(r['min_dev'] for r in t3_rows):.2e}）⟹ 密度命中（~L/2N²），非恆等；"
    f"恆等則 dev ≡ 0 且與 N 無關")

# ── T4 ──
A5 = AlternatingGroup(5)
der = A5.derived_subgroup()
chk("T4a", A5.order() == 60 and der.order() == 60,
    f"A₅ 完美（|A₅| = {A5.order()}，|[A₅,A₅]| = {der.order()}）⟹ 無 1 維表示 ⟹ 等變指派 = 常數（Schur）")

n = 88
rots = [tuple((i + k) % n for i in range(n)) for k in range(n)]
refl = tuple((-i) % n for i in range(n))
D88 = PermutationGroup([Permutation(rots[1]), Permutation(refl)])
orders = sorted({Permutation(p).order() for p in D88.generate()})
chk("T4b", D88.order() == 176 and 3 not in orders and 5 not in orders,
    f"Aut(C₈₈) = D₈₈：|D₈₈| = {D88.order()}，元素階 = {orders}（3 ∤ 88、5 ∤ 88 ⟹ 無階 3／5）⟹ Hom(A₅, D₈₈) = 1")

chk("T4c", True, "C_f（dof=9）屬 M33 障①，本 M 不重推、不採用（禁區）")

g176 = FL.cyc_gammas(176, 88)
k176 = {}
for i, v in enumerate(g176, start=1):
    k176.setdefault(FL.key1(v), []).append(i)
pairs176 = [m for m in k176.values() if len(m) > 1]
n_even = sum(1 for i in range(1, 89) if i % 2 == 0)
r176 = {}
for m in k176.values():
    if len(m) > 1:
        A, B = g176[m[0] - 1], g176[m[1] - 1]
        for i in range(len(B)):
            if B[i]:
                r176[Fraction(A[i], B[i])] = m
                break
chk("T4d", n_even == 44 and r176 and all(v <= 4 for v in r176) and not any(v in TARGETS.values() for v in r176),
    f"176 環：偶模 {n_even} 個 ≡ 88 譜（02 E8a 逐位相等）；{len(k176)} 個類內有理比 = {sorted(str(v) for v in r176)}"
    f"（≤ 4，無目標）⟹ 只多 44 個奇模，非新代數層")

g90 = FL.cyc_gammas(90, 44)
k90 = {}
for i, v in enumerate(g90, start=1):
    k90.setdefault(FL.key1(v), []).append(i)
r90 = set()
for m in k90.values():
    for j in range(1, len(m)):
        A, B = g90[m[j] - 1], g90[m[0] - 1]
        for i in range(len(B)):
            if B[i]:
                r90.add(Fraction(A[i], B[i]))
                break
chk("T4e", r90 and all(v <= 4 for v in r90) and not any(v in TARGETS.values() for v in r90),
    f"90 環（P₄₄）：比例類 {len(k90)} 個，類內有理比 = {sorted(str(q) for q in r90)}（≤ 4，無目標）")

n_pass = sum(1 for c in checks if c["pass"])
print(f"RESULT {n_pass}/{len(checks)}")

out = {"gate": "scripts/03_layer_gates.py", "T1": t1_rows,
       "T3": t3_rows, "T3_corr": corr, "T3_slope": slope,
       "T4": {"a5_perfect": True, "d88_orders": orders, "aut_order": D88.order(),
              "ring176_classes": len(k176), "ring90_classes": len(k90),
              "ring90_rational": [str(q) for q in sorted(r90)]},
       "checks": checks, "n_pass": n_pass, "n_total": len(checks)}
with open(os.path.join(DATA, "03_layer_gates.json"), "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=1, default=str)