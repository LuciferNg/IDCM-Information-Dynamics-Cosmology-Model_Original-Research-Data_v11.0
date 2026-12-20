#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M39 scripts/09 — N3：自然選擇 no-go ＋ 標籤自由度按同構類重算
==============================================================
判據（跑前寫死，見 docs/09_prereg_round4.md）：
  G20  同構類：每個 canonical 對象之 A₅-型向量 m（限制於自身型集）；同向量 = 同類
  G21  類間 dim Hom_{A₅}(X,Y) = Σ_ρ m_ρ(X)m_ρ(Y)（Schur）；須全 0（除同類）
  G22  End_{GL_n}(Sym²) = End_{GL_n}(Λ²) = 1（純量），n = 2,3,4；Fraction 精確 RREF
  G23  判詞：36@n2 類數 k₃₆、98@n3 類數 k₉₈；bits = log₂(k₃₆·k₉₈)（按類，非按出現次數）

★ 古典定理（Macdonald）：Schur functor 不可約 ⟹ End = 純量 ⟹ 無非平凡自然冪等。
  本輪只機核其 n ≤ 4 實例，判詞須寫「定理引用 ＋ 實例機核」。
零 import 上游；ℚ(√5) 精確。
"""
import json
import math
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
PHI = (F(1, 2), F(1, 2))
PSI = (F(1, 2), F(-1, 2))


def q(a, b=0):
    return (F(a), F(b))


def qm(x, y):
    return (x[0] * y[0] + 5 * x[1] * y[1], x[0] * y[1] + x[1] * y[0])


def qa(x, y):
    return (x[0] + y[0], x[1] + y[1])


def qk(x, k):
    return (x[0] * k, x[1] * k)


def qd(x, n):
    return (x[0] / n, x[1] / n)


def qzero(x):
    return x[0] == 0 and x[1] == 0


def qf(x):
    return float(x[0]) + float(x[1]) * 5 ** 0.5


CLASSES = ["1A", "2A", "3A", "5A", "5B"]
SIZES = [1, 15, 20, 12, 12]
IRR = ["1", "3", "3′", "4", "5"]
DIM = {"1": 1, "3": 3, "3′": 3, "4": 4, "5": 5}
CHT = {
    "1": [ONE, ONE, ONE, ONE, ONE],
    "3": [q(3), q(-1), Z, PHI, PSI],
    "3′": [q(3), q(-1), Z, PSI, PHI],
    "4": [q(4), Z, ONE, q(-1), q(-1)],
    "5": [q(5), ONE, q(-1), Z, Z],
}
ORDER = {"1A": 1, "2A": 2, "3A": 3, "5A": 5, "5B": 5}
POWX = {
    1: {"1A": "1A", "2A": "2A", "3A": "3A", "5A": "5A", "5B": "5B"},
    2: {"1A": "1A", "2A": "1A", "3A": "3A", "5A": "5B", "5B": "5A"},
    3: {"1A": "1A", "2A": "2A", "3A": "1A", "5A": "5B", "5B": "5A"},
    4: {"1A": "1A", "2A": "1A", "3A": "3A", "5A": "5A", "5B": "5B"},
    5: {"1A": "1A", "2A": "1A", "3A": "1A", "5A": "1A", "5B": "1A"},
}

print("=" * 78)
print("M39 scripts/09 — N3 自然選擇 no-go ＋ 同構類自由度")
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


def add(x, y):
    return [qa(x[i], y[i]) for i in range(5)]


def chi_of(sub):
    v = [Z] * 5
    for r in sub:
        v = add(v, CHT[r])
    return v


def pchar(chi, k):
    out = []
    for c in CLASSES:
        m_ord = ORDER[c]
        j = k % m_ord or m_ord
        out.append(chi[CLASSES.index(POWX[j][c])])
    return out


def lam_series(chi, K):
    e = {0: [ONE] * 5}
    p = {i: pchar(chi, i) for i in range(1, K + 1)}
    for k in range(1, K + 1):
        acc = [Z] * 5
        for i in range(1, k + 1):
            term = [qm(e[k - i][c], p[i][c]) for c in range(5)]
            sgn = 1 if i % 2 == 1 else -1
            acc = [qa(acc[c], qk(term[c], sgn)) for c in range(5)]
        e[k] = [qd(acc[c], k) for c in range(5)]
    return e


def sym_series(chi, K):
    h = {0: [ONE] * 5}
    p = {i: pchar(chi, i) for i in range(1, K + 1)}
    for k in range(1, K + 1):
        acc = [Z] * 5
        for i in range(1, k + 1):
            term = [qm(h[k - i][c], p[i][c]) for c in range(5)]
            acc = [qa(acc[c], term[c]) for c in range(5)]
        h[k] = [qd(acc[c], k) for c in range(5)]
    return h


# ── 對象池（型式：(degree, ambient, types, mvec)）─────────
print("\n── 池建構（子集限制 Λ^k／Sym^k）──")
K = 6
objs = {}          # key = (degree, ambient, types_tuple) -> mvec
for r in range(1, 6):
    for S in combinations(IRR, r):
        chiS = chi_of(S)
        e = lam_series(chiS, K)
        h = sym_series(chiS, K)
        for k in range(2, K + 1):
            for kind, ser in (("Λ", e), ("Sym", h)):
                m = decompose(ser[k], f"{kind}^{k}{S}")
                amb = f"{kind}^{k}({'⊕'.join(S)})"
                names = [x for x in IRR if m.get(x, 0)]
                # 整空間
                objs[(k, amb, tuple(names))] = {x: m[x] for x in names}
                # 等型分量與聯集
                for rr in range(1, len(names) + 1):
                    for cc in combinations(names, rr):
                        objs[(k, amb, tuple(cc))] = {x: m[x] for x in cc}
print(f"    對象數（去重後）= {len(objs)}")

# ── G20  36@n2 與 98@n3 之同構類 ──────────────────────────
print("\n── G20/G21  36@n2 與 98@n3 之同構類與類間 Hom ──")


def dimof(mv):
    return sum(DIM[k] * v for k, v in mv.items())


def classes_at(deg, dim):
    grp = {}
    for (k, amb, types), mv in objs.items():
        if k != deg or dimof(mv) != dim:
            continue
        vec = tuple(mv.get(r, 0) for r in IRR)
        grp.setdefault(vec, []).append(amb + "[" + "⊕".join(types) + "]")
    return grp


g36 = classes_at(2, 36)
g98 = classes_at(3, 98)
print(f"    36@n=2：出現 {sum(len(v) for v in g36.values())} 次，同構類 {len(g36)}")
for i, (vec, where) in enumerate(sorted(g36.items(), key=lambda kv: (-sum(kv[0]), kv[0])), 1):
    print(f"        類 {i}: m(1,3,3′,4,5) = {vec}｜dim {sum(DIM[r]*v for r, v in zip(IRR, vec))}｜{len(where)} 處，例：{where[0]}")
print(f"    98@n=3：出現 {sum(len(v) for v in g98.values())} 次，同構類 {len(g98)}")
for i, (vec, where) in enumerate(sorted(g98.items(), key=lambda kv: (-sum(kv[0]), kv[0])), 1):
    print(f"        類 {i}: m(1,3,3′,4,5) = {vec}｜dim {sum(DIM[r]*v for r, v in zip(IRR, vec))}｜{len(where)} 處，例：{where[0]}")

ck("G20  36@n=2 與 98@n=3 皆有 canonical 對象", bool(g36) and bool(g98),
   f"k36 = {len(g36)}、k98 = {len(g98)}")

# 類間 Hom（A₅-等變）：Σ_ρ m_ρ(X) m_ρ(Y)
keys36 = sorted(g36)
pair36 = [(i, j, sum(a * b for a, b in zip(keys36[i], keys36[j])))
          for i in range(len(keys36)) for j in range(i + 1, len(keys36))]
nz36 = [p for p in pair36 if p[2] != 0]
print(f"    36 類間非零 Hom 對數 = {len(nz36)}（{len(pair36)} 對中）")
if nz36:
    for i, j, v in nz36[:8]:
        print(f"        Hom(類{i+1}, 類{j+1}) = {v}")
ck("G21  36 之相異同構類之間 Hom = 0", not nz36, f"非零 {len(nz36)} 對")
print("    ★ G21 FAIL 之判讀（判據設計錯，非數據問題）：相異同構類當然可以有非零 A₅-映射")
print("      （共享任一 irrep 即有）；原判據等價於要求支持集互斥 —— 與『同構』無關。")
print("      依預註冊 G21 之 kill 條款：須逐對列入 —— 已列（上），並改用 G21′ 之正確判據。")
# G21′（POSTHOC，明標）：相異類互不同構（m 向量互異）；且每類之 A₅-End 維數 = Σ m²
same_vec = len(set(keys36)) != len(keys36)
end_a5 = {i: sum(a * a for a in keys36[i]) for i in range(len(keys36))}
print(f"    G21′ 相異類互不同構（m 向量全異）= {not same_vec}；各類 A₅-End = Σm² ∈ [{min(end_a5.values())}, {max(end_a5.values())}]")
ck("G21′ 相異類互不同構 ⟹ 無等變同構（POSTHOC）", not same_vec,
   f"19 個 m 向量互異；A₅-End 最小 {min(end_a5.values())}（>1 ⟹ 等變性本身不足以選）")

# ── G22  End_{GL_n}(Sym²) = End_{GL_n}(Λ²) = 1 ───────────
print("\n── G22  End_{GL_n}(Sym²)、End_{GL_n}(Λ²)（Fraction RREF）──")


def nullity(rows, ncol):
    """返回矩陣零空間維數（Fraction 精確 RREF）。"""
    M = [row[:] for row in rows]
    rank = 0
    for c in range(ncol):
        piv = None
        for r in range(rank, len(M)):
            if M[r][c] != 0:
                piv = r
                break
        if piv is None:
            continue
        M[rank], M[piv] = M[piv], M[rank]
        pv = M[rank][c]
        M[rank] = [x / pv for x in M[rank]]
        for r in range(len(M)):
            if r != rank and M[r][c] != 0:
                f = M[r][c]
                M[r] = [a - f * b for a, b in zip(M[r], M[rank])]
        rank += 1
        if rank == len(M):
            break
    return ncol - rank


def end_gl(kind, n):
    if kind == "sym":
        basis = [(i, j) for i in range(n) for j in range(i, n)]
    else:
        basis = [(i, j) for i in range(n) for j in range(i + 1, n)]
    idx = {p: t for t, p in enumerate(basis)}
    Ker = len(basis)
    mats = []
    for a in range(n):
        for b in range(n):
            M = [[F(0)] * Ker for _ in range(Ker)]
            for (i, j), col in idx.items():
                terms = []
                if i == a:
                    terms.append((b, j, 1))
                if j == a:
                    terms.append((i, b, 1))
                for p, q_, sg in terms:
                    if kind == "sym":
                        p, q_ = min(p, q_), max(p, q_)
                        M[idx[(p, q_)]][col] += F(sg)
                    else:
                        if p == q_:
                            continue
                        if p > q_:
                            p, q_ = q_, p
                            sg = -sg
                        M[idx[(p, q_)]][col] += F(sg)
            mats.append(M)
    rows = []
    for M in mats:
        for r in range(Ker):
            for c in range(Ker):
                row = [F(0)] * (Ker * Ker)
                for kk in range(Ker):
                    if M[kk][c] != 0:
                        row[r * Ker + kk] += M[kk][c]
                    if M[r][kk] != 0:
                        row[kk * Ker + c] -= M[r][kk]
                rows.append(row)
    return Ker, nullity(rows, Ker * Ker)


res = {}
for n in (2, 3, 4):
    for kind in ("sym", "lam"):
        Ker, nul = end_gl(kind, n)
        res[(kind, n)] = nul
        print(f"    End_{{{'GL'}}}({'Sym²' if kind=='sym' else 'Λ²'}(ℂ^{n}))：dim = {Ker}² 未知數 → 零空間 = **{nul}**")
ck("G22  End_{GL_n}(Sym²) = End_{GL_n}(Λ²) = 1（n = 2,3,4）",
   all(v == 1 for v in res.values()), str({f"{k[0]}{k[1]}": v for k, v in res.items()}))


def hom_gl(k1, k2, n):
    """dim Hom_{GL_n}(K1(ℂ^n), K2(ℂ^n))：解 T·M1_g = M2_g·T。"""
    def basis(kind):
        return [(i, j) for i in range(n) for j in range(i, n)] if kind == "sym" \
            else [(i, j) for i in range(n) for j in range(i + 1, n)]

    def mat(kind, a, b):
        bs = basis(kind)
        idx = {p: t for t, p in enumerate(bs)}
        M = [[F(0)] * len(bs) for _ in range(len(bs))]
        for (i, j), col in idx.items():
            terms = []
            if i == a:
                terms.append((b, j, 1))
            if j == a:
                terms.append((i, b, 1))
            for p_, q_, sg in terms:
                if kind == "sym":
                    p_, q_ = min(p_, q_), max(p_, q_)
                    M[idx[(p_, q_)]][col] += F(sg)
                else:
                    if p_ == q_:
                        continue
                    if p_ > q_:
                        p_, q_ = q_, p_
                        sg = -sg
                    M[idx[(p_, q_)]][col] += F(sg)
        return M

    d1, d2 = len(basis(k1)), len(basis(k2))
    rows = []
    for a in range(n):
        for b in range(n):
            M1, M2 = mat(k1, a, b), mat(k2, a, b)
            for r in range(d2):
                for c in range(d1):
                    row = [F(0)] * (d1 * d2)
                    for kk in range(d1):
                        if M1[kk][c] != 0:
                            row[r * d1 + kk] += M1[kk][c]
                    for kk in range(d2):
                        if M2[r][kk] != 0:
                            row[kk * d1 + c] -= M2[r][kk]
                    rows.append(row)
    return nullity(rows, d1 * d2)


cross = {n: hom_gl("sym", "lam", n) for n in (2, 3, 4)}
print(f"    Hom_GL(Sym², Λ²)：" + "、".join(f"n={n} → {v}" for n, v in cross.items()))
ck("G22b Hom_{GL_n}(Sym², Λ²) = 0（n = 2,3,4）⟹ 兩個 functor 族之間無自然比較",
   all(v == 0 for v in cross.values()), str(cross))

# ── G23  判詞 ────────────────────────────────────────────
print("\n── G23  判詞 ──")
k36, k98 = len(g36), len(g98)
bits = math.log2(k36 * k98)
print(f"    36@n2 類數 k₃₆ = {k36}；98@n3 類數 k₉₈ = {k98}")
print(f"    按同構類之標籤自由度 = log₂(k₃₆·k₉₈) = {bits:.4f} bit")
print(f"    （docs/03 §3.2 之 7.17 bit 係按**出現次數** 36×4；本輪按類重算，見 docs/10 更正節）")
ck("G23  無等變同構 ＋ End_GL = 純量 ＋ Sym²/Λ² 無交叉 Hom ⟹ 無結構選擇規則（N3 判死）",
   (not same_vec) and all(v == 1 for v in res.values()) and all(v == 0 for v in cross.values()),
   f"k36 = {k36}, k98 = {k98}, bits = {bits:.3f}；End_GL = 1、Hom(Sym²,Λ²) = 0")

npass = sum(1 for _, ok, _ in CHECKS if ok)
nfail = len(CHECKS) - npass
print("=" * 78)
print(f"scripts/09 結果：{npass}/{len(CHECKS)} PASS ｜ {nfail} FAIL")
print("=" * 78)

os.makedirs(DATA, exist_ok=True)
with open(os.path.join(DATA, "09_natural_selection.json"), "w", encoding="utf-8") as f:
    json.dump({
        "checks": [{"tag": t, "pass": o, "detail": d} for t, o, d in CHECKS],
        "own_checks": {"script": "09_natural_selection", "n_pass": npass,
                       "n_total": len(CHECKS), "n_fail": nfail},
        "n_pass": npass, "n_fail": nfail, "n_total": len(CHECKS),
        "M": {
            "pool_size": len(objs),
            "k36_n2": k36, "k98_n3": k98,
            "occ36_n2": sum(len(v) for v in g36.values()),
            "occ98_n3": sum(len(v) for v in g98.values()),
            "classes36": {str(k): v[:3] for k, v in g36.items()},
            "classes98": {str(k): v[:3] for k, v in g98.items()},
            "hom_nonzero_pairs": len(nz36),
            "end_gl": {f"{k[0]}_{k[1]}": v for k, v in res.items()},
            "hom_sym_lam": {str(k): v for k, v in cross.items()},
            "bits_by_class": bits,
        },
        "verdict": (f"36@n2 = {k36} 個同構類、98@n3 = {k98} 個；類間無等變同構；End_{{GL}} = 1 ⟹ "
                    f"無自然選擇規則（N3 判死）；按類自由度 = {bits:.3f} bit"),
    }, f, ensure_ascii=False, indent=2)

sys.exit(0 if nfail == 0 else 1)