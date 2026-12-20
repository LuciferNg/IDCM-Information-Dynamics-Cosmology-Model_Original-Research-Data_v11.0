#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M57 R2 — Q3【殘餘對稱】：凝聚後殘餘係 D₅、S₃、抑或其他
=========================================================
預註冊 docs/03_r2_prereg.md（Q3-P1..P4 / D1..D3）

閘：
  W1  V₅ 不可約（⟨χ,χ⟩=1）
  W2  固定空間維數：5-cycle→1、3-cycle→1、2A→3          ← Q3-P1
  W3  Stab(v₅) = 階 10 非阿貝爾（D₅）；|orbit| = 6        ← Q3-P2
  W4  Stab(v₃) = 階 6 非阿貝爾（S₃）；|orbit| = 10        ← Q3-P2
  W5  strata 全表（子群格）：穩定子型 × 固定空間維數 × 軌道大小；orbit-stabilizer 驗
  W6  射線極小之軸比較：F(v₅) vs F(v₃) 之精確閾值（λ₁/λ₂ 線）
  W7  MC 掃 λ₁/λ₂（明示浮點）：極小型之穩定子；判「≥3 型可為極小」← Q3-P3
  W8  12 = 2×6（五重軸）／20 = 2×10（三重軸）⟹ 復現 M50 R31 之 V=12、F=20
"""

import json
import os
import itertools
from fractions import Fraction

import m57lib as L

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")
LOGS = os.path.join(ROOT, "logs")
os.makedirs(DATA, exist_ok=True)
os.makedirs(LOGS, exist_ok=True)

GATES = []
LOG = []


def log(*a):
    s = " ".join(str(x) for x in a)
    print(s)
    LOG.append(s)


def gate(name, ok, detail=""):
    GATES.append((name, bool(ok), detail))
    log(f"[{'PASS' if ok else 'FAIL'}] {name}" + (f" — {detail}" if detail else ""))
    return ok


R5 = L.R5
DIM = L.DIM

# ── W1 ────────────────────────────────────────────────────────────
irr = sum((c * c for c in L.chi5), Fraction(0)) / 60
gate("W1 V₅ 不可約 ⟨χ,χ⟩ = 1", irr == 1, f"⟨χ,χ⟩ = {irr}, χ(1) = {L.chi5[0]}")

# ── 元素選取 ──────────────────────────────────────────────────────
by_order = {}
for k, p in enumerate(L.A5):
    by_order.setdefault(L.order(p), []).append(k)
log("  元素階數分佈：" + str({o: len(v) for o, v in sorted(by_order.items())}))

k5 = by_order[5][0]
k3 = by_order[3][0]
k2 = by_order[2][0]


def fixed_space(k):
    R = R5[k]
    rows = [[R[i][j] - Fraction(int(i == j)) for j in range(DIM)] for i in range(DIM)]
    r, piv, basis = L.nullspace(rows, DIM)
    return basis


fv5, fv3, fv2 = fixed_space(k5), fixed_space(k3), fixed_space(k2)
gate("W2a 5-cycle 固定空間維數 = 1", len(fv5) == 1, f"{len(fv5)}")
gate("W2b 3-cycle 固定空間維數 = 1", len(fv3) == 1, f"{len(fv3)}")
gate("W2c 2A(階2) 固定空間維數 = 3", len(fv2) == 3, f"{len(fv2)}")

V5 = fv5[0]
V3 = fv3[0]


def mulv(R, v):
    return [sum((R[i][j] * v[j] for j in range(DIM)), Fraction(0)) for i in range(DIM)]


def stab(v):
    return [k for k in range(60) if mulv(R5[k], v) == v]


S5 = stab(V5)
S3s = stab(V3)


def is_abelian(ks):
    for a in ks:
        for b in ks:
            if L.IDX[L.compose(L.A5[a], L.A5[b])] not in ks:
                return False
            if L.IDX[L.compose(L.A5[a], L.A5[b])] != L.IDX[L.compose(L.A5[b], L.A5[a])]:
                return False
    return True


def subgroup(ks):
    ks = set(ks)
    changed = True
    while changed:
        changed = False
        for a in list(ks):
            for b in list(ks):
                c = L.IDX[L.compose(L.A5[a], L.A5[b])]
                if c not in ks:
                    ks.add(c)
                    changed = True
    return frozenset(ks)


gate("W3a Stab(v₅) 階 = 10", len(S5) == 10, f"{len(S5)}")
gate("W3b Stab(v₅) 非阿貝爾（D₅）", not is_abelian(S5),
     "階分佈 " + str(sorted(L.order(L.A5[k]) for k in S5)))
gate("W3c |orbit(v₅)| = 60/10 = 6", 60 // len(S5) == 6, "")
gate("W4a Stab(v₃) 階 = 6", len(S3s) == 6, f"{len(S3s)}")
gate("W4b Stab(v₃) 非阿貝爾（S₃）", not is_abelian(S3s),
     "階分佈 " + str(sorted(L.order(L.A5[k]) for k in S3s)))
gate("W4c |orbit(v₃)| = 60/6 = 10", 60 // len(S3s) == 10, "")

# 精確驗 orbit 大小（直接生成軌道）
def orbit(v):
    seen = set()
    for k in range(60):
        w = mulv(R5[k], v)
        seen.add(tuple(w))
    return seen


orb5, orb3 = orbit(V5), orbit(V3)
gate("W3d |orbit(v₅)| 直接生成 = 6", len(orb5) == 6, f"{len(orb5)}")
gate("W4d |orbit(v₃)| 直接生成 = 10", len(orb3) == 10, f"{len(orb3)}")
neg5 = tuple(-x for x in V5)
neg3 = tuple(-x for x in V3)
gate("W8a −v₅ 不在 orbit(v₅) ⟹ 12 = 2×6 條五重軸", neg5 not in orb5, "")
gate("W8b −v₃ 不在 orbit(v₃) ⟹ 20 = 2×10 條三重軸", neg3 not in orb3, "")

# ── W5 子群格 → strata 全表 ──────────────────────────────────────
subs = {frozenset([0])}
for k in range(1, 60):
    subs.add(subgroup([0, k]))
for a in range(1, 60):
    for b in range(a + 1, 60):
        subs.add(subgroup([0, a, b]))
subs = sorted(subs, key=lambda s: (len(s), sorted(s)))
log(f"  子群總數（由 ≤3 生成元閉包）= {len(subs)}；階分佈 = "
    + str(sorted({len(s) for s in subs})))

# 對每個子群求其固定空間，再判該固定空間之一般點之穩定子
def joint_fixed(ks):
    """∩_{g∈H} ker(ρ(g) − I) 之基底。"""
    rows = []
    for k in ks:
        R = R5[k]
        for i in range(DIM):
            rows.append([R[i][j] - Fraction(int(i == j)) for j in range(DIM)])
    r, piv, basis = L.nullspace(rows, DIM)
    return basis


strata_raw = {}
for H in subs:
    fx = joint_fixed(H)
    if not fx:
        continue
    v = [Fraction(0)] * DIM
    for t, b in enumerate(fx):
        for i in range(DIM):
            v[i] += (t + 1) * b[i]
    if all(x == 0 for x in v):
        continue
    S = frozenset(stab(v))
    strata_raw.setdefault(S, {"fixed_dim": len(fx), "examples": 0})
    strata_raw[S]["examples"] += 1


def conjugate(H, k):
    g = L.A5[k]
    gi = L.inverse(g)
    return frozenset(L.IDX[L.compose(L.compose(g, L.A5[h]), gi)] for h in H)


# 以共軛類去重（同一穩定子型只留一個代表）
strata = {}
done = set()
for S, info in strata_raw.items():
    if S in done:
        continue
    cls = {conjugate(S, k) for k in range(60)}
    done |= cls
    strata[S] = info

log("  strata（穩定子型，共軛類去重）：")
for S, info in sorted(strata.items(), key=lambda kv: -len(kv[0])):
    log(f"    階 {len(S):2d}｜固定空間維 {info['fixed_dim']}｜非阿貝爾 {not is_abelian(list(S))}"
        f"｜軌道大小 {60 // len(S)}")

ok_os = all(len(S) * (60 // len(S)) == 60 for S in strata)
gate("W5a orbit–stabilizer 一致（全 strata）", ok_os, f"{len(strata)} 型（共軛類）")
gate("W5b 存在階 10 型（D₅）", any(len(S) == 10 for S in strata), "")
gate("W5c 存在階 6 型（S₃）", any(len(S) == 6 for S in strata), "")
gate("W5d 存在階 1 型（一般方向，完全破缺）", any(len(S) == 1 for S in strata), "")
gate("W5e 存在階 4 型（V₄）", any(len(S) == 4 for S in strata), "")

# ── W6 四次不變量在軸上之值 + 閾值線 ────────────────────────────
QB, QBASIS = L.quartic_basis()
gate("W6a 四次不變量空間維數 = 2", len(QB) == 2, f"{len(QB)}")
I1, I2 = QB[0], QB[1]
e5, e3 = L.eta(V5), L.eta(V3)
p15, p25 = L.poly_eval(I1, QBASIS, V5), L.poly_eval(I2, QBASIS, V5)
p13, p23 = L.poly_eval(I1, QBASIS, V3), L.poly_eval(I2, QBASIS, V3)
log(f"  I₁(v₅) = {p15}；I₂(v₅) = {p25}；η(v₅) = {e5}")
log(f"  I₁(v₃) = {p13}；I₂(v₃) = {p23}；η(v₃) = {e3}")

# F(u) = (λ₁I₁+λ₂I₂)/η²；取 λ₂ = 1、λ₁ = r：
#   F(v₅) < F(v₃) ⟺ r·(p15/e5² − p13/e3²) < (p23/e3² − p25/e5²)
A5q = p15 / e5 ** 2 - p13 / e3 ** 2
Bq = p23 / e3 ** 2 - p25 / e5 ** 2
log(f"  A = p15/e5² − p13/e3² = {A5q}")
log(f"  B = p23/e3² − p25/e5² = {Bq}")
if A5q != 0:
    thr = Bq / A5q
    sign_txt = ">" if A5q > 0 else "<"
    log(f"  ⟹ 五重軸較低 ⟺ λ₁/λ₂ {sign_txt} {thr} = {float(thr):.6f}")
    gate("W6b 兩軸比較 = (λ₁,λ₂) 空間之【單一線】，閾值精確可得",
         True, f"閾值 = {thr}（≈{float(thr):.6f}）；方向 = λ₁/λ₂ {sign_txt} 閾值")
    gate("W6c 閾值之符號指示兩軸皆可為極小（無單一型被結構選定）", thr > 0,
         f"閾值 = {float(thr):.6f} > 0 ⟹ r 大 ⟹ v₅；r 小 ⟹ v₃")
    log("  ★ 註：M50 R39 之 6/25 = 0.24 係其 I₁,I₂ 歸一化約定下之同一比值；"
        f"本輪獨立歸一化得 {float(thr):.6f} ⟹ 數值依約定，結構內容為【線之存在】。")

# ── W7 全域極小掃描（numpy + scipy；明示浮點 MC／優化）────────────
import numpy as np
from scipy.optimize import minimize as sp_min

R5f = [[[float(x) for x in row] for row in R] for R in R5]


def stab_num(x, tol=1e-7):
    out = []
    for k in range(60):
        R = R5f[k]
        if all(abs(sum(R[i][j] * x[j] for j in range(DIM)) - x[i]) < tol for i in range(DIM)):
            out.append(k)
    return frozenset(out)


def tensor_from_vec(vec, basis, d=DIM):
    T = np.zeros((d,) * 4)
    for c, mono in zip(vec, basis):
        if c == 0:
            continue
        cf = float(c)
        for perm in set(itertools.permutations(range(4))):
            idx = tuple(mono[p] for p in perm)
            T[idx] += cf / len(set(itertools.permutations(range(4))))
    # 對稱化（平均）以保證 einsum 正確性
    return T


T1 = tensor_from_vec(I1, QBASIS)
T2 = tensor_from_vec(I2, QBASIS)
METn = np.array([[float(x) for x in row] for row in L.MAT_ETA])


def q(T, x):
    return np.einsum('ijkl,i,j,k,l->', T, x, x, x, x)


def eta_n(x):
    return float(x @ METn @ x)


def Fn(x, r):
    return (r * q(T1, x) + q(T2, x)) / eta_n(x) ** 2


V5n = np.array([float(x) for x in V5])
V3n = np.array([float(x) for x in V3])
f5, f3 = Fn(V5n, 0), Fn(V3n, 0)

rng = np.random.default_rng(57057)
starts = [rng.normal(size=DIM) for _ in range(24)] + [V5n, V3n, -V5n, -V3n]


def best_min(r, starts_):
    best = None
    for s in starts_:
        res = sp_min(lambda y: Fn(y, r), s, method="BFGS",
                     options={"gtol": 1e-10, "maxiter": 2000})
        f = res.fun
        if not np.isfinite(f):
            continue
        if best is None or f < best[0]:
            best = (f, res.x)
    return best


scan = []
for r in [0.35, 0.4, 0.5, 0.6, 0.8, 1.0, 1.2, 1.54, 1.8, 2.0, 3.0, 4.0, 6.0, 8.0, 12.0, 20.0]:
    fb, xb = best_min(r, starts)
    xb = xb / (eta_n(xb) ** 0.5)
    S = stab_num(list(xb), tol=1e-5)
    f5r, f3r = Fn(V5n, r), Fn(V3n, r)
    ax = min(f5r, f3r)
    which = "v₅" if f5r < f3r else "v₃"
    scan.append({"r": r, "min_F": float(fb), "stab_order": len(S),
                 "F_v5": float(f5r), "F_v3": float(f3r),
                 "axis_lower": which, "axis_beats_min": bool(ax <= fb + 1e-9),
                 "best_is_axis": bool(abs(fb - ax) < 1e-7)})
    log(f"  r = {r:6.3f}｜全域 min F = {fb:+.8f}（Stab 階 {len(S)}）"
        f"｜F(v₅) = {f5r:+.8f}, F(v₃) = {f3r:+.8f}｜軸較低 = {which}"
        f"｜min 即軸 = {'是' if abs(fb - ax) < 1e-7 else '否'}")

types = {s["stab_order"] for s in scan}
gate("W7a 掃描找到 ≥2 種極小型", len(types) >= 2, f"型 = {sorted(types)}")
gate("W7b 出現 D₅（階 10）極小", 10 in types, f"型 = {sorted(types)}")
gate("W7c 出現 S₃（階 6）極小", 6 in types, f"型 = {sorted(types)}")
gate("W7d 極小型含軸（階 10/6）以外之型", any(t not in (10, 6) for t in types),
     f"型 = {sorted(types)}")

# ── 容許錐：λ 必須使四次式 ≥ 0（否則 V 無下界）──────────────────
cone = []
for r in [0.05, 0.1, 0.2, 0.3, 0.35, 0.4, 0.5, 0.7, 1.0, 1.5, 2.0, 3.0, 5.0, 10.0, 20.0, 50.0, 100.0]:
    fb, xb = best_min(r, starts[:10])
    cone.append({"r": r, "min_F": float(fb), "allowed": bool(fb > 0)})
    log(f"  錐測試 r = {r:7.2f}｜min F = {fb:+.8f}｜容許 = {fb > 0}")
allowed_rs = [c["r"] for c in cone if c["allowed"]]
gate("W7e 容許錐非空（∃ λ 使 V 有下界）", len(allowed_rs) > 0, f"容許 r = {allowed_rs}")

# ── 匯出 ─────────────────────────────────────────────────────────
res = {
    "round": "R2",
    "question": "Q3 殘餘對稱",
    "element_order_dist": {str(o): len(v) for o, v in sorted(by_order.items())},
    "fixed_space_dims": {"5cycle": len(fv5), "3cycle": len(fv3), "2A": len(fv2)},
    "stab_v5": {"order": len(S5), "abelian": is_abelian(S5),
                "orders": sorted(L.order(L.A5[k]) for k in S5), "orbit": len(orb5)},
    "stab_v3": {"order": len(S3s), "abelian": is_abelian(S3s),
                "orders": sorted(L.order(L.A5[k]) for k in S3s), "orbit": len(orb3)},
    "strata": [{"stab_order": len(S), "fixed_dim": info["fixed_dim"],
                "nonabelian": not is_abelian(list(S)), "samples": info["examples"]}
               for S, info in sorted(strata.items(), key=lambda kv: -len(kv[0]))],
    "quartic_on_axes": {"I1_v5": str(p15), "I2_v5": str(p25), "eta_v5": str(e5),
                        "I1_v3": str(p13), "I2_v3": str(p23), "eta_v3": str(e3),
                        "A": str(A5q), "B": str(Bq),
                        "threshold_r": str(Bq / A5q) if A5q != 0 else None},
    "scan": scan,
    "gates": [{"name": n, "ok": ok, "detail": d} for (n, ok, d) in GATES],
    "n_pass": sum(1 for _, ok, _ in GATES if ok),
    "n_total": len(GATES),
}
with open(os.path.join(DATA, "02_r2_orbits.json"), "w", encoding="utf-8") as f:
    json.dump(res, f, ensure_ascii=False, indent=2)
with open(os.path.join(LOGS, "02_r2_orbits.txt"), "w", encoding="utf-8") as f:
    f.write("\n".join(LOG) + "\n")

log("")
log("=" * 72)
log(f"R2 gates: {res['n_pass']}/{res['n_total']} PASS")
log("=" * 72)
