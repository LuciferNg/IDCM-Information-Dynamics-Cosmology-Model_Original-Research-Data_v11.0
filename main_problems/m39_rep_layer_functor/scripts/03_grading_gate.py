#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M39 scripts/03 — G7 分次閘 ＋ G8 標籤自由度（canonical 宇宙掃描）
==================================================================
判據（跑前寫死，見 docs/01_prereg_round2.md §一 G7／G8）：

  G7-a  Schur 函子機核自檢：χ^λ(1^n) = f^λ = n!/∏hook（Murnaghan–Nakayama vs hook 公式）
  G7-b  對每個 λ ⊢ n（n ≤ 6）分解 S_λ(V) 之 A₅-等型重數，核 Σ m·d = dim
  G7-c  候選維數池（canonical，免選擇）：①整空間 ②單一等型分量 ③等型分量聯集
        ④Λ^n／Sym^n 之 coproduct 塊（composition k₁..k₅）⑤族全和（按 shape 分組）
  G7-d  問：n = 2 有無 36？n = 3 有無 98？報每 (n, 目標) 之命中清單
  G8    標籤自由度：c₃₆(n=2) 與 c₉₈（全次數）之候選數 ⟹ 自由 bit = log₂(c₃₆·c₉₈)

kill：n=3 無 canonical 98 ⟹ H1 死；c₃₆·c₉₈ > 1 ⟹ 指派非強迫（P1/P3）

禁：不以「塊和宇宙」作判準（C6）—— 候選只限上述五類；0 命中須附池大小。
零 import 上游；ℚ(√5) 精確（Fraction）。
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
POW = {
    1: {"1A": "1A", "2A": "2A", "3A": "3A", "5A": "5A", "5B": "5B"},
    2: {"1A": "1A", "2A": "1A", "3A": "3A", "5A": "5B", "5B": "5A"},
    3: {"1A": "1A", "2A": "2A", "3A": "1A", "5A": "5B", "5B": "5A"},
    4: {"1A": "1A", "2A": "1A", "3A": "3A", "5A": "5A", "5B": "5B"},
}
# 類之階 ＋ 幂映射（POWX[j][c] = g^j 之所在類；j 須先按類階約化）
ORDER = {"1A": 1, "2A": 2, "3A": 3, "5A": 5, "5B": 5}
POWX = {
    1: {"1A": "1A", "2A": "2A", "3A": "3A", "5A": "5A", "5B": "5B"},
    2: POW[2],
    3: POW[3],
    4: POW[4],
    5: {"1A": "1A", "2A": "1A", "3A": "1A", "5A": "1A", "5B": "1A"},   # g⁵ = e（階 5 類）
}

print("=" * 78)
print("M39 scripts/03 — G7 分次閘 ＋ G8 標籤自由度")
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


def qpow(x, k):
    r = ONE
    for _ in range(k):
        r = qm(r, x)
    return r


def pw(chi, j):
    return [chi[CLASSES.index(POW[j][c])] for c in CLASSES]


# ── 分割與 Murnaghan–Nakayama ─────────────────────────────
def partitions(n, maxpart=None):
    if maxpart is None:
        maxpart = n
    if n == 0:
        yield ()
        return
    for k in range(min(n, maxpart), 0, -1):
        for rest in partitions(n - k, k):
            yield (k,) + rest


def mn(lam, mu):
    """χ^λ(μ)：β-number 法移 border strip。"""
    if sum(lam) == 0:
        return 1
    if not mu:
        return 0
    r = mu[0]
    L = len(lam)
    beta = [lam[i] + (L - 1 - i) for i in range(L)]
    total = 0
    for i in range(L):
        nv = beta[i] - r
        if nv < 0 or nv in beta:
            continue
        h = sum(1 for j in range(L) if nv < beta[j] < beta[i])
        nb = sorted([b for j, b in enumerate(beta) if j != i] + [nv], reverse=True)
        newlam = tuple(nb[k] - (L - 1 - k) for k in range(L))
        if any(x < 0 for x in newlam):
            continue
        if any(newlam[k] < newlam[k + 1] for k in range(L - 1)):
            continue
        total += (-1) ** h * mn(newlam, mu[1:])
    return total


def hooks(lam):
    conj = [sum(1 for r in lam if r > j) for j in range(lam[0])] if lam else []
    tot = 1
    cells = []
    for i, r in enumerate(lam):
        for j in range(r):
            h = (r - j - 1) + (conj[j] - i - 1) + 1
            tot *= h
            cells.append((i, j, h))
    return tot, cells


def dimS(lam, N=16):
    num = 1
    _, cells = hooks(lam)
    for (i, j, h) in cells:
        num *= (N + j - i)
        num //= 1  # keep integer accumulation exact
    den = hooks(lam)[0]
    assert num % den == 0, (lam, num, den)
    return num // den


def zmu(mu):
    m = {}
    for p in mu:
        m[p] = m.get(p, 0) + 1
    z = 1
    for p, c in m.items():
        z *= (p ** c) * math.factorial(c)
    return z


chiV = [Z] * 5
for n_ in IRR:
    chiV = add(chiV, CHT[n_])
SD = sum(DIM.values())

# ── G7-a  MN vs hook 公式 ─────────────────────────────────
print("\n── G7-a  χ^λ(1^n) = f^λ 自檢 ──")
ok_mn = True
nparts = 0
for n in range(1, 7):
    for lam in partitions(n):
        f1 = mn(lam, tuple([1] * n))
        f2 = math.factorial(n) // hooks(lam)[0]
        nparts += 1
        if f1 != f2:
            ok_mn = False
            lg("MISMATCH", f"{lam}: MN {f1} vs hook {f2}")
ck("G7-a  Murnaghan–Nakayama 與 hook 公式一致（n ≤ 6）", ok_mn, f"{nparts} 個分割")

# ── G7-b  各 Schur 函子之等型分解 ─────────────────────────
print("\n── G7-b  S_λ(V) 之 A₅-等型分解（n ≤ 6）──")
pool = []      # (n, kind, label, dim)
schur = {}
oksum = True
for n in range(1, 7):
    for lam in partitions(n):
        # p_k(x_g) = χ_V(g^k) = Σ_ρ χ_ρ(g^k)；★ 指數按**類之階**約化（mod 4 係錯：
        # 1A 階 1、2A 階 2、3A 階 3、5A/5B 階 5；錯用 mod 4 會令 n≥5 之 p₅／p₆ 錯，
        # 實測 Σ m·d 少 4–9（n ≤ 4 不受影响，故當時全 PASS）—— 修後 29/29）
        p = []
        for k in range(1, n + 1):
            pk = [Z] * 5
            for rho in IRR:
                pv = []
                for ci, c in enumerate(CLASSES):
                    m_ord = ORDER[c]
                    j = k % m_ord
                    if j == 0:
                        j = m_ord
                    pv.append(CHT[rho][CLASSES.index(POWX[j][c])])
                pk = add(pk, pv)
            p.append(pk)
        chi = [Z] * 5
        for mu in partitions(n):
            c = mn(lam, mu)
            if c == 0:
                continue
            pm = [ONE] * 5
            for part in mu:
                pm = [qm(pm[i], p[part - 1][i]) for i in range(5)]
            w = F(c) / zmu(mu)
            chi = [qa(chi[i], qk(pm[i], w)) for i in range(5)]
        d = dimS(lam)
        dchk = int(round(qf(chi[0])))
        m = decompose(chi, f"S_{lam}")
        tot = sum(DIM[k] * v for k, v in m.items())
        if tot != d:
            oksum = False
            lg("Σ mismatch", f"{lam}: {tot} vs {d}（char at 1 = {dchk}）")
        schur[lam] = {"n": n, "dim": d, "mult": m}
        print(f"    λ = {str(lam):<12} n={n} dim {d:>5}｜重數 {m}｜Σ m·d = {tot} {'✓' if tot == d else '✗'}")
        pool.append((n, "whole", f"S_{lam}", d))
        for rho, v in m.items():
            if v:
                pool.append((n, "iso", f"S_{lam}[{rho}]", DIM[rho] * v))
        names = [r for r in IRR if m.get(r, 0)]
        for r in range(2, len(names) + 1):
            for cc in combinations(names, r):
                s = sum(DIM[x] * m[x] for x in cc)
                pool.append((n, "iso-union", f"S_{lam}[{'⊕'.join(cc)}]", s))
ck("G7-b  Σ m_ρ·d_ρ = dim（全部 λ ⊢ n ≤ 6）", oksum, f"{len(schur)} 個 Schur 函子")

# ── G7-c  ⅳ Λ^n／Sym^n coproduct 塊 ＋ shape 族全和 ────────
print("\n── G7-c  ⅳ coproduct 塊（Λ^n／Sym^n）與 shape 族全和 ──")


def compositions(n, parts=5):
    if parts == 1:
        yield (n,)
        return
    for k in range(n, -1, -1):
        for rest in compositions(n - k, parts - 1):
            yield (k,) + rest


ds = [DIM[r] for r in IRR]
for kind in ("Λ", "Sym"):
    for n in range(2, 7):
        blocks = []
        for comp in compositions(n):
            d = 1
            for di, ki in zip(ds, comp):
                if ki == 0:
                    continue
                if kind == "Λ":
                    if ki > di:
                        d = 0
                        break
                    d *= math.comb(di, ki)
                else:
                    d *= math.comb(di + ki - 1, ki)
            if d == 0:
                continue
            shape = tuple(sorted([c for c in comp if c], reverse=True))
            blocks.append((comp, shape, d))
            pool.append((n, f"{kind}-block", f"{kind}^{n}[{comp}]", d))
        fam = {}
        for comp, shape, d in blocks:
            fam[shape] = fam.get(shape, 0) + d
        for shape, d in fam.items():
            pool.append((n, f"{kind}-family", f"{kind}^{n}⟨{shape}⟩", d))
        print(f"    {kind}^{n}：{len(blocks)} 塊｜shape 族 {dict(sorted(fam.items()))}")

# ── G7-d  36／98 之命中 ──────────────────────────────────
print("\n── G7-d  36／98 於 canonical 池 ──")
for target in (36, 98):
    hits = [p for p in pool if p[3] == target]
    print(f"    目標 {target}：命中 {len(hits)}")
    for n, kind, label, d in hits:
        print(f"        n={n}｜{kind:<10}｜{label}")
    if not hits:
        print("        （無）")

h36_n2 = [p for p in pool if p[3] == 36 and p[0] == 2]
h98_n3 = [p for p in pool if p[3] == 98 and p[0] == 3]
h36_all = [p for p in pool if p[3] == 36]
h98_all = [p for p in pool if p[3] == 98]

ck("G7-d  n=2 存在 canonical 36", len(h36_n2) > 0, f"{len(h36_n2)} 個：" + "／".join(p[2] for p in h36_n2))
ck("G7-d′ n=3 存在 canonical 98", len(h98_n3) > 0,
   (f"{len(h98_n3)} 個：" + "／".join(p[2] for p in h98_n3)) if h98_n3 else "0 個 ⟹ H1 之 deg-3 側無供給")

# 池覆蓋率（n = 3）：候選相異維數數 / 該次數最大空間維數
n3_dims = sorted({p[3] for p in pool if p[0] == 3})
n3_max = max(p[3] for p in pool if p[0] == 3)
cov3 = F(len(n3_dims), n3_max)
lg("n=3 池", f"相異候選維數 {len(n3_dims)}，最大對象 {n3_max}，粗覆蓋率 {float(cov3):.4f}")
lg("n=3 候選維數表", str(n3_dims))

# ── G8 標籤自由度 ───────────────────────────────────────
print("\n── G8  標籤自由度 ──")
c36 = len(h36_all)
c98 = len(h98_all)
bits = math.log2(c36 * c98) if c36 and c98 else float("inf")
print(f"    36 之 canonical 候選數（全次數）c₃₆ = {c36}")
print(f"    98 之 canonical 候選數（全次數）c₉₈ = {c98}")
print(f"    36(n=2) 候選 = {len(h36_n2)}；98(n=3) 候選 = {len(h98_n3)}")
print(f"    指派『36↦(1,1)、98↦(2,1)』之自由 bit ≥ log₂(c₃₆·c₉₈) = {bits:.3f}")
ck("G8   c₃₆·c₉₈ > 1 ⟹ 指派非強迫（P1／P3）", (c36 * c98) > 1,
   f"c₃₆ = {c36}、c₉₈ = {c98}、≈ {bits:.2f} bit")

npass = sum(1 for _, ok, _ in CHECKS if ok)
nfail = len(CHECKS) - npass
print("=" * 78)
print(f"scripts/03 結果：{npass}/{len(CHECKS)} PASS ｜ {nfail} FAIL")
print("=" * 78)

os.makedirs(DATA, exist_ok=True)
with open(os.path.join(DATA, "03_grading_gate.json"), "w", encoding="utf-8") as f:
    json.dump({
        "checks": [{"tag": t, "pass": o, "detail": d} for t, o, d in CHECKS],
        "n_pass": npass, "n_fail": nfail, "n_total": len(CHECKS),
        "M": {
            "schur": {str(k): {"n": v["n"], "dim": v["dim"], "mult": v["mult"]} for k, v in schur.items()},
            "pool_size": len(pool),
            "hits36": [[n, k, l, d] for n, k, l, d in h36_all],
            "hits98": [[n, k, l, d] for n, k, l, d in h98_all],
            "n3_candidate_dims": n3_dims,
            "coverage3": float(cov3),
            "bits_label": bits,
        },
        "verdict": ("n=2 有 canonical 36；n=3 有 canonical 98" if h98_n3 else
                    "n=2 有 canonical 36；n=3 無 canonical 98 ⟹ H1 之 deg-3 側無供給"),
    }, f, ensure_ascii=False, indent=2)

sys.exit(0 if nfail == 0 else 1)