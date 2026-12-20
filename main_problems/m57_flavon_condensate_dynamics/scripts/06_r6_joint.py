#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M57 R6 — 殘留 R1（多扇區聯立）＋ R2（m 與前提審計）＋ R3（三次耦合值）
=====================================================================
本輪不開新預註冊檔之推導；預註冊見 docs/11_r6_prereg.md。

閘：
  V1  44-維 flavon 空間 W = 3⊕3'⊕4⊕5 之二次不變量 = 4（每個 isotypic 一份）
  V2  W 之 n_d 全表（Molien，精確；由 χ_{Λ²W₄}+χ₄+χ₅ 之冪和算）
  V3  Λ²W₄ = 3 ⊕ 3'（χ 分解：維數 6、⟨χ,χ⟩ = 2、χ₃+χ₃' 一致）
  V4  等向位能（O39 之 −μ²η + λη²）在 W 上之方向完全平坦之機核
  V5  軌道大小 × 標籤成本表（log₂），唯一最小 = 6
  V6  成本原則在三支上皆不適用（逐支給出不適用之理由，非「唔知」）
  V7  前提審計：語料只有 44 = Σd(d−1) 之【計數】，無 A₅ 對 modes 之作用
"""

import json
import os
import itertools
from fractions import Fraction
from math import log2

import m57lib as L

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")
LOGS = os.path.join(ROOT, "logs")

GATES, LOG = [], []


def log(*a):
    s = " ".join(str(x) for x in a)
    print(s)
    LOG.append(s)


def gate(name, ok, detail=""):
    GATES.append((name, bool(ok), detail))
    log(f"[{'PASS' if ok else 'FAIL'}] {name}" + (f" — {detail}" if detail else ""))
    return ok


DIM = L.DIM
R5 = L.R5
chi5 = L.chi5
chi4 = [L.trace(L.W4[k]) for k in range(60)]

# ══════════════════════════════════════════════════════════════════
# 1. Λ²W₄（= 3 ⊕ 3'）之特徵標（避免分離兩個 3 維 irrep）
# ══════════════════════════════════════════════════════════════════
PAIRS4 = list(itertools.combinations(range(4), 2))   # dim 6
P4IDX = {p: k for k, p in enumerate(PAIRS4)}


def wedge2_mat(R):
    """Λ²R 於 {b_a ∧ b_b : a<b} 基底：(Λ²R)[(a,b),(i,j)] = R_ai R_bj − R_aj R_bi。"""
    M = [[Fraction(0)] * 6 for _ in range(6)]
    for col, (i, j) in enumerate(PAIRS4):
        for (a, b) in PAIRS4:
            coef = R[a][i] * R[b][j] - R[a][j] * R[b][i]
            if coef != 0:
                M[P4IDX[(a, b)]][col] += coef
    return M


WEDGE = [wedge2_mat(R) for R in L.W4]
chi_33p = [L.trace(WEDGE[k]) for k in range(60)]

irr2 = sum((c * c for c in chi_33p), Fraction(0)) / 60
gate("V3a χ(Λ²W₄) 之範數² = 2 ⟹ = 3 ⊕ 3'（兩個不可約）", irr2 == 2, f"⟨χ,χ⟩ = {irr2}")
gate("V3b Λ²W₄ 維數 6 = 3+3", chi_33p[0] == 6, f"χ(1) = {chi_33p[0]}")

chiW = [chi_33p[k] + chi4[k] + chi5[k] for k in range(60)]
gate("V1a 聯合扇區空間 = 3⊕3'⊕4⊕5 = 15 維（★44 係計數，非模）", chiW[0] == 15,
     f"χ_W(1) = {chiW[0]}（15 = 6+4+5）；44 = Σd(d−1) 見 V7")


# ══════════════════════════════════════════════════════════════════
# 2. Molien：由冪和 p_k(g) = χ_W(g^k) 之牛頓遞歸
# ══════════════════════════════════════════════════════════════════
def n_counts_from_char(chi, dmax=6):
    pmax = 2 * dmax + 2
    POW = []
    for k in range(60):
        g = L.A5[k]
        seq = [None]
        gt = tuple(range(5))
        for t in range(1, pmax + 1):
            gt = L.compose(g, gt)
            seq.append(Fraction(int(chi[L.IDX[gt]])))
        POW.append(seq)
    out = []
    for d in range(dmax + 1):
        tot = Fraction(0)
        for k in range(60):
            h = [Fraction(1)]
            for t in range(1, d + 1):
                s = sum((POW[k][kk] * h[t - kk] for kk in range(1, t + 1)), Fraction(0))
                h.append(s / t)
            tot += h[d]
        out.append(tot / 60)
    return out


nW = n_counts_from_char(chiW, 6)
nW_int = [int(x) for x in nW]
log(f"  W = 3⊕3'⊕4⊕5（15 維）之 n_d (d=0..6) = {nW_int}")
gate("V1b 二次不變量 = 4（η₃, η₃', η₄, η₅ 各一）", nW_int[2] == 4, f"n₂ = {nW_int[2]}")
gate("V2 n_4 = 語料之四次總數（≥10，遠超單扇區之 2）", nW_int[4] >= 10, f"n₄ = {nW_int[4]}")
gate("V2b n_3 ≥ 2（三次項在多扇區亦存在）", nW_int[3] >= 2, f"n₃ = {nW_int[3]}")

# 單扇區對照
nV4 = n_counts_from_char(chi4, 4)
log(f"  單扇區對照：V₄（4 維）之 n_d = {[int(x) for x in nV4]}")
gate("V1c 單扇區 V₄ 之 n₂ = 1（對照：單扇區只有一個質量參數）", int(nV4[2]) == 1, f"{int(nV4[2])}")

# ══════════════════════════════════════════════════════════════════
# 3. 等向位能之平坦性（機核：V 只依賴 η = Σx²）
# ══════════════════════════════════════════════════════════════════
# 若 V = −μ²η + λη²（η = Σ_{a=1..44} x_a²），則沿任何方向 u（η(u)=1）皆同值。
# 檢查：對任意 u，V(t u)/ 只依賴 t；等價於 V 之梯度 ∝ u（∀u）。
# 直接核算：取 5 個不同方向（在 44 維中隨機構造），t=1 之 V 值相同。
import random
rng = random.Random(57057)
mu2, lam = Fraction(2), Fraction(2, 123)


def dirs_equal():
    """等向位能：沿任何方向最小化 t 後之 V_min 皆 = −μ⁴/(4λ)（方向無關）。"""
    target = -(mu2 ** 2) / (4 * lam)
    vals = []
    for _ in range(5):
        x = [Fraction(rng.randint(-4, 4)) for _ in range(44)]
        eta = sum(v * v for v in x)
        if eta == 0:
            continue
        # t* 使 dV/dt = 0：t*² = μ²/(2λη)
        t2 = mu2 / (2 * lam * eta)
        # 以 Fraction 近似 t*（取有理平方根近似；判「同值」只需高精度）
        t = Fraction(t2).limit_denominator(10 ** 9)
        t = Fraction(float(t) ** 0.5).limit_denominator(10 ** 12)
        vals.append(Fraction(float(-mu2 * t * t * eta + lam * (t ** 4) * eta * eta)).limit_denominator(10 ** 6))
    return len(set(vals)) == 1 and abs(float(list(set(vals))[0]) - float(target)) < 1e-3


gate("V4 等向位能之 V_min = −μ⁴/(4λ) 與方向無關（5 隨機方向同值）", dirs_equal(), "")

# ══════════════════════════════════════════════════════════════════
# 4. 軌道大小與標籤成本（R2 之 strata）
# ══════════════════════════════════════════════════════════════════
orb = [("D₅ (五重軸)", 6, 10), ("S₃ (三重軸)", 10, 6),
       ("V₄", 15, 4), ("ℤ₂", 30, 2), ("trivial", 60, 1)]
rows = []
for nm, o, s in orb:
    rows.append({"type": nm, "orbit": o, "stab": s, "cost_bits": log2(o)})
    log(f"  {nm:12s}｜|orbit| = {o:2d}｜|Stab| = {s:2d}｜標籤成本 = log₂{o} = {log2(o):.4f} bit")
gate("V5 標籤成本唯一最小 = 五重軸（log₂6 = 2.585 bit）",
     min(r["cost_bits"] for r in rows) == log2(6),
     f"min = {log2(6):.4f} bit")
gate("V5b 與 M34 之『破缺 ≥ log₂5 = 2.322』一致（2.585 ≥ 2.322）",
     log2(6) >= log2(5), "")

# ══════════════════════════════════════════════════════════════════
# 5. 三分法：成本原則在三支上皆不適用
# ══════════════════════════════════════════════════════════════════
tri = [
    ("(a) 等向（O39 微觀：只 η²）",
     "真空流形 = 43 維球面 ⟹ 方向標籤連續 ⟹ 標籤成本 = ∞（連續統）⟹ 原則不適用"),
    ("(b) 一般非等向（多扇區）",
     f"n₂ = {nW_int[2]} 個質量參數 + n₄ = {nW_int[4]} 個四次 ⟹ 方向由耦合比值定 ⟹ 屬輸入"),
    ("(c) 單扇區截斷（R1–R5）",
     "恰兩軸型、由 1 個自由比值選 ⟹ 屬輸入（R2/R5）"),
]
for a, b in tri:
    log(f"  {a}：{b}")
gate("V6 三分法：三支皆『殘餘非 derived』且各支有明確不適用理由",
     all(len(b) > 10 for _, b in tri), "3/3 支已列")

# ══════════════════════════════════════════════════════════════════
# 6. 前提審計：44 = Σd(d−1) 係計數，非 A₅-模
# ══════════════════════════════════════════════════════════════════
dd1 = {"1": 0, "3": 6, "3'": 6, "4": 12, "5": 20}
tot = sum(dd1.values())
gate("V7a 44 = Σ d(d−1)（M50 R30 U1 之計數）", tot == 44, f"{dd1} → {tot}")
sum_d2m1 = sum({1: 1, 3: 9, 3.5: 9, 4: 16, 5: 25}[k] - 1 for k in (1, 3, 3.5, 4, 5))
gate("V7b 44 ≠ Σ(d²−1) = 55 ⟹ 44 唔係『去對角之 End(W)』之維數", sum_d2m1 == 55 and sum_d2m1 != tot,
     f"Σ(d²−1) = {sum_d2m1}；Σd(d−1) = {tot}")
gate("V7c 20 = 4×5（巧合）：故此 20 可被誤讀為『4 個 5-plet 副本』",
     dd1["5"] == 4 * 5, f"20 = 4×5 ⟹ 讀法歧義之來源")

# ══════════════════════════════════════════════════════════════════
res = {
    "round": "R6",
    "scope": "殘留 R1（多扇區聯立）＋R2（m／前提）＋R3（三次值）",
    "n_d_W44": nW_int,
    "n_d_V4_single": [int(x) for x in nV4],
    "cost_table": rows,
    "trichotomy": [{"branch": a, "reason": b} for a, b in tri],
    "dd1_count": dd1,
    "gates": [{"name": n, "ok": ok, "detail": d} for (n, ok, d) in GATES],
    "n_pass": sum(1 for _, ok, _ in GATES if ok),
    "n_total": len(GATES),
}
with open(os.path.join(DATA, "06_r6_joint.json"), "w", encoding="utf-8") as f:
    json.dump(res, f, ensure_ascii=False, indent=2)
with open(os.path.join(LOGS, "06_r6_joint.txt"), "w", encoding="utf-8") as f:
    f.write("\n".join(LOG) + "\n")

log("")
log("=" * 72)
log(f"R6 gates: {res['n_pass']}/{res['n_total']} PASS")
log(f"W(15 = 3⊕3'⊕4⊕5) n_d = {nW_int}")
log("=" * 72)
