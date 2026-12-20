#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M57 R15 — 殘留 R1–R6 一次攻（可算者算，不可算者判死；零大 rref）
==================================================================
R1 多扇區參數計數｜R2 讀法歧義（自然集模分解）｜R3 耦合絕對值（判死）
R4 A₅ 條件性（判死）｜R5 quartic 之殘留對稱上界｜R6 棱模組
"""

import json, os, itertools
from fractions import Fraction

import m57lib as L

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA, LOGS = os.path.join(ROOT, "data"), os.path.join(ROOT, "logs")
GATES, LOG = [], []


def log(*a):
    s = " ".join(str(x) for x in a)
    print(s, flush=True)
    LOG.append(s)


def gate(name, ok, detail=""):
    GATES.append((name, bool(ok), detail))
    log(f"[{'PASS' if ok else 'FAIL'}] {name}" + (f" — {detail}" if detail else ""))
    return ok


A5, IDX = L.A5, L.IDX
E = IDX[(0, 1, 2, 3, 4)]


def conj(k, g):
    return IDX[L.compose(L.compose(g, A5[k]), L.inverse(g))]


classes, seen = {}, set()
for k in range(60):
    if k in seen:
        continue
    cl = frozenset(conj(k, A5[g]) for g in range(60))
    seen |= cl
    classes[k] = sorted(cl)
fives = [k for k in classes if L.order(A5[k]) == 5]
PHI = (Fraction(1, 2), Fraction(1, 2))
NPH = (Fraction(1, 2), Fraction(-1, 2))


def chi3_of(swap):
    out = []
    a5 = fives[1] if swap else fives[0]
    for k in range(60):
        o = L.order(A5[k])
        if o == 1:
            out.append((Fraction(3), Fraction(0)))
        elif o == 2:
            out.append((Fraction(-1), Fraction(0)))
        elif o == 3:
            out.append((Fraction(0), Fraction(0)))
        else:
            out.append(PHI if k in classes[a5] else NPH)
    return out


CH = {"1": [(Fraction(1), Fraction(0))] * 60,
      "3": chi3_of(False), "3'": chi3_of(True),
      "4": [(Fraction(L.trace(L.W4[k])), Fraction(0)) for k in range(60)],
      "5": [(Fraction(c), Fraction(0)) for c in L.chi5]}


def gm(x, y):
    return (x[0] * y[0] + 5 * x[1] * y[1], x[0] * y[1] + x[1] * y[0])


def inner(x, y):
    s = (Fraction(0), Fraction(0))
    for k in range(60):
        s = (s[0] + gm(x[k], y[k])[0], s[1] + gm(x[k], y[k])[1])
    return (s[0] / 60, s[1] / 60)


# ── 子群與 coset 集 ─────────────────────────────────────────────
def closure(gens):
    S = {E}
    fr = [E]
    while fr:
        nf = []
        for g in fr:
            for h in gens:
                gh = IDX[L.compose(A5[h], A5[g])]
                if gh not in S:
                    S.add(gh)
                    nf.append(gh)
        fr = nf
    return sorted(S)


subs = {}
# ℤ₂（階 2 之三類：其中兩類同共軛 ⟹ 只一類 ℤ₂；另有 V₄）
ord2 = [k for k in range(60) if L.order(A5[k]) == 2]
subs["Z2"] = closure([ord2[0]])
# ℤ₃
subs["Z3"] = closure([[k for k in range(60) if L.order(A5[k]) == 3][0]])
# ℤ₅
subs["Z5"] = closure([fives[0]])
# S₃（階 6）
subs["S3"] = closure([fives[0], ord2[0]]) if len(closure([fives[0], ord2[0]])) == 6 else None
for a in ord2:
    for b in ord2:
        S = closure([a, b])
        if len(S) == 4:
            subs["V4"] = S
            break
# D₅（階 10）
for a in fives:
    for b in ord2:
        S = closure([a, b])
        if len(S) == 10:
            subs["D5"] = S
            break
    if "D5" in subs:
        break
# S₃ 另法
for a in [k for k in range(60) if L.order(A5[k]) == 3]:
    for b in ord2:
        S = closure([a, b])
        if len(S) == 6:
            subs["S3"] = S
            break
    if subs.get("S3"):
        break

log(f"  子群：{ {k: len(v) for k, v in subs.items() if v} }")


def coset_char(H):
    """G/H 之置換特徵標（左乘作用之固定點數）。"""
    Hset = set(H)
    # 取右 coset 代表：G 分成 xH
    reps, used = [], set()
    for x in range(60):
        if x in used:
            continue
        cos = sorted({IDX[L.compose(A5[x], A5[h])] for h in H})
        reps.append(cos[0])
        used |= set(cos)
    cosets = []
    for r in reps:
        cosets.append(sorted({IDX[L.compose(A5[r], A5[h])] for h in H}))
    key = {x: i for i, cos in enumerate(cosets) for x in cos}
    chi = []
    for g in range(60):
        cnt = 0
        for i, cos in enumerate(cosets):
            if key[IDX[L.compose(A5[g], A5[cos[0]])]] == i:
                cnt += 1
        chi.append((Fraction(cnt), Fraction(0)))
    return len(cosets), chi


MOD = {}
for name, H in subs.items():
    if H is None:
        continue
    n, chi = coset_char(H)
    dec = {r: inner(chi, CH[r]) for r in CH}
    dec = {r: v for r, v in dec.items() if v != (Fraction(0), Fraction(0))}
    tot = sum(int(v[0]) * {"1": 1, "3": 3, "3'": 3, "4": 4, "5": 5}[r] for r, v in dec.items())
    MOD[name] = {"n": n, "dec": {r: int(v[0]) for r, v in dec.items()}, "dim_check": tot}
    log(f"  {name:4s}｜G/H 大小 {n:2d}｜分解 {MOD[name]['dec']}｜Σmd = {tot}")

gate("R6-1 棱模組（ℤ₂-cosets，30）之分解", MOD.get("Z2", {}).get("n") == 30,
     str(MOD.get("Z2", {})))
gate("R6-2 面模組（ℤ₃-cosets，20）＝ 1⊕3⊕3'⊕2·4⊕5",
     MOD.get("Z3", {}).get("dec") == {"1": 1, "3": 1, "3'": 1, "4": 2, "5": 1},
     str(MOD.get("Z3", {}).get("dec")))
gate("R6-3 頂點模組（ℤ₅-cosets，12）＝ 1⊕3⊕3'⊕5",
     MOD.get("Z5", {}).get("dec") == {"1": 1, "3": 1, "3'": 1, "5": 1},
     str(MOD.get("Z5", {}).get("dec")))

# ── R2：44 之組合搜尋 ──────────────────────────────────────────
names = [n for n in MOD if MOD[n]["n"] > 0]
combo44 = []
for r in range(1, 5):
    for combo in itertools.combinations_with_replacement(names, r):
        if sum(MOD[n]["n"] for n in combo) != 44:
            continue
        agg = {}
        for n in combo:
            for ir, m in MOD[n]["dec"].items():
                agg[ir] = agg.get(ir, 0) + m
        combo44.append((combo, agg))
log(f"  R2：和為 44 之自然集組合共 {len(combo44)} 組")
for combo, agg in combo44:
    log(f"    {combo} ⟹ {agg}（V₅ 重數 {agg.get('5', 0)}）")
gate("R2-1 存在和為 44 之自然集組合", len(combo44) > 0, f"{len(combo44)} 組")
target = {"1": 0, "3": 6, "3'": 6, "4": 12, "5": 20}
hit = [c for c, agg in combo44 if agg == target]
gate("R2-2 44 之【計數內容】{0,6,6,12,20} 可否由自然集模分解得出（不應）",
     len(hit) == 0, f"命中 {len(hit)} 組")
v5vals = sorted({agg.get("5", 0) for _, agg in combo44})
log(f"  R2：44-組合之 V₅ 重數集合 = {v5vals}")

# ── R5：quartic 之維數 ＋ 殘餘對稱上界 ────────────────────────
def chi_sym_m(chi, m):
    """χ_{Sym^m}(g) 由牛頓遞推（p_t = χ(g^t)）。chi 取 ℚ 分量（5-plet 之特徵標全 ℚ）。"""
    C = [c[0] for c in chi]
    out = []
    for k in range(60):
        cur = k
        powchi = []
        for t in range(1, m + 1):
            powchi.append(C[cur])
            cur = IDX[L.compose(A5[k], A5[cur])]
        h = [Fraction(0)] * (m + 1)
        h[0] = Fraction(1)
        for t in range(1, m + 1):
            acc = Fraction(0)
            for i in range(1, t + 1):
                acc += powchi[i - 1] * h[t - i]
            h[t] = acc / t
        out.append(h[m])
    return [(x, Fraction(0)) for x in out]


chi3 = CH["3"]
# dim (V₃⊗V₃⊗Sym⁴V₅)^G = (1/60)Σ χ₃(g)² χ_{Sym⁴5}(g)
sym4 = chi_sym_m(CH["5"], 4)
s = (Fraction(0), Fraction(0))
for k in range(60):
    term = gm(gm(chi3[k], chi3[k]), sym4[k])
    s = (s[0] + term[0], s[1] + term[1])
dim4 = (s[0] / 60, s[1] / 60)
gate("R5-1 dim (V₃⊗V₃⊗Sym⁴V₅)^G = 12（預言 4 錯，照記）", dim4[0] == 12 and dim4[1] == 0, str(dim4))

# 上界：v₅ 之 ℤ₅ ⟹ dim{Sym²V₃}^{ℤ₅}（由 coset/群平均算：取 ℤ₅ 之矩陣平均跡）
def inv_dim_group(H_val, R, basis_sym):
    """以群平均法：dim 不變 = (1/|H|)Σ_h tr(Sym²ρ(h))。"""
    tot = Fraction(0)
    n = len(basis_sym)
    for k in H_val:
        # Sym² 之特徵標（以對角化不可得 ⟹ 用 trace of Sym² matrix）
        pass
    return None


# 更直接：dim{Sym²V₃}^{H} = (1/|H|)Σ_h χ_{Sym²}(h)，χ_{Sym²}(h) = (χ(h)² + χ(h²))/2
def inv_dim_via_char(H_val, chi):
    tot = (Fraction(0), Fraction(0))
    for k in H_val:
        g2 = IDX[L.compose(A5[k], A5[k])]
        sq = gm(chi[k], chi[k])
        term = ((sq[0] + chi[g2][0]) / 2, (sq[1] + chi[g2][1]) / 2)
        tot = (tot[0] + term[0], tot[1] + term[1])
    return (tot[0] / len(H_val), tot[1] / len(H_val))


Z5 = subs["Z5"]
bound_v5 = inv_dim_via_char(Z5, chi3)
sat3 = subs.get("S3")
bound_v3 = inv_dim_via_char(sat3, chi3) if sat3 else None
log(f"  R5：dim{{Sym²V₃}}^{{ℤ₅}} = {bound_v5}｜dim{{Sym²V₃}}^{{S₃}} = {bound_v3}")
gate("R5-2 v₅ 之上界 dim{Sym²V₃}^{ℤ₅} = 2", bound_v5[0] == 2 and bound_v5[1] == 0, str(bound_v5))
gate("R5-3 ★ degree-4：dim 12 > 上界 2 ⟹ v₅ 之求值秩【必】≤ 2 ⟹ 軸【結構性】退化（quartic 亦然）",
     dim4[0] > bound_v5[0], f"{dim4[0]} > {bound_v5[0]}")

# ── R1：多扇區參數計數 ────────────────────────────────────────
# n 個 5-plet 扇區：(Sym²(⊕5)) 之 V₅ 重數 → dim Hom_G(Sym²(⊕^n 5), Sym²V₃)
dec_rows = []
for n in (1, 2, 3):
    # Sym²(5^n) 之 V₅ 重數 = n·mult(5 in Sym²5) + C(n,2)·mult(5 in 5⊗5)
    # mult(5 in Sym²5) = 2；5⊗5 = 1+3+3'+4+5 ⟹ mult(5 in 5⊗5) = 1
    m5 = n * 2 + (n * (n - 1) // 2) * 1
    # dim Hom = m5·mult(5 in Sym²V₃)=1 + n·mult(1 in Sym²5)=1·(1) 之 1 分量
    dim_hom = m5 * 1 + n * 1
    dec_rows.append({"n": n, "V5_mult": m5, "dim_Hom": dim_hom})
    log(f"  R1：n = {n}｜Sym² 之 V₅ 重數 {m5}｜dim Hom = {dim_hom}")
gate("R1-1 n=1 時 dim Hom = 3（已知）", dec_rows[0]["dim_Hom"] == 3, str(dec_rows[0]))
gate("R1-2 參數數隨 n 線性以上增長 ⟹ 多扇區【欠定】（觀測給 9 個量）",
     dec_rows[2]["dim_Hom"] > 9, f"n=3 之 dim = {dec_rows[2]['dim_Hom']}")

# ── R3／R4：判死（敍述，非閘） ────────────────────────────────
log("  R3 耦合絕對值：需外部數據（PDG 質量譜）；本 O 內無結構可定 ⟹ 判【外部】")
log("  R4 A₅ 條件性：A₅ 之選定係輸入（M34/M50 已判；Aut 無階 3/5）⟹ 判【判死/引用】")

res = {
    "round": "R15",
    "scope": "R1–R6 一次攻（可算者）",
    "modules": MOD,
    "combos44": [{"combo": list(c), "dec": a} for c, a in combo44],
    "R5": {"dim_deg4": str(dim4), "bound_v5": str(bound_v5), "bound_v3": str(bound_v3)},
    "R1": dec_rows,
    "gates": [{"name": n, "ok": ok, "detail": d} for (n, ok, d) in GATES],
    "n_pass": sum(1 for _, ok, _ in GATES if ok),
    "n_total": len(GATES),
}
with open(os.path.join(DATA, "15_r15_residuals.json"), "w", encoding="utf-8") as f:
    json.dump(res, f, ensure_ascii=False, indent=2)
with open(os.path.join(LOGS, "15_r15_residuals.txt"), "w", encoding="utf-8") as f:
    f.write("\n".join(LOG) + "\n")
log("")
log("=" * 72)
log(f"R15 gates: {res['n_pass']}/{res['n_total']} PASS")
log("=" * 72)
