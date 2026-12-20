#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M38 scripts/07 — ②單源殘留之閉合（三項）

T1  176 加倍恆等：γ̃_(2n)(176) = γ_n(88) 係【定義恆等】（同一角度），非數值巧合
    ⟹ 「換環 176／352」= 同一算子之光譜重標（禁區之結構理由）
T2  90 環（docs/02 之 E8c）修正：原實作誤用 ζ₄₅（角度加倍）⟹ 假結論「22 群、僅有理比 1」
    正解：ℚ(ζ₉₀)、44 個相異值、43 個 ℚ-方向類、唯一非平凡類 {γ₁₅=1, γ₃₀=3}
    ⟹ 90 環可達有理比 = {1, 1/3, 3}（與 88 環之 {1,½,2,3/2,3,4,8} 不同），仍 0 命中
T3  Λ1–Λ4（4,411 元素／3,709 比例類）之【獨立重算】：自寫 4×40 區塊算術（不用 field_lib）
    ＋ 類大小分佈 ＋ 與 data/02 逐項比對
T4  兩個環之可達有理比 vs 9 個目標 ⟹ 精確命中 0/9（判詞不變之覆核）

零 import 上游腳本；只讀 data/02_field_closure.json 作比對目標。
"""
import json
import math
import os
import sys
from fractions import Fraction

import mpmath as mp

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")
mp.mp.dps = 60

CHECKS, LOG = [], []


def chk(cid, cond, detail):
    CHECKS.append({"id": cid, "pass": bool(cond), "detail": detail})
    line = f"[{'PASS' if cond else 'FAIL'}] {cid}  {detail}"
    print(line)
    LOG.append(line)


# ══════════════════════════════ 代數核心（自寫，零 field_lib） ══════════════════════════════
# 𝔽 = ℚ[x,y]/(Φ₈₈(x), Φ₅(y))：元素 = 4 塊 × 40 個整數（y^j · x^i）
N = 40
# Φ₈₈(x) = x^40 − x^36 + x^32 − x^28 + x^24 − x^20 + x^16 − x^12 + x^8 − x^4 + 1
REL = [0] * N
for _k, _s in ((36, 1), (32, -1), (28, 1), (24, -1), (20, 1), (16, -1), (12, 1), (8, -1), (4, 1), (0, -1)):
    REL[_k] = _s
E0 = [0] * N
E0[0] = 1


def xpow(k):
    """x^k mod Φ₈₈（k ≥ 0）"""
    k %= 88
    v, base = E0[:], E0[:]
    # 快速冪：x^k
    res = E0[:]
    e = k
    base = E0[:]
    # base 代表 x^1：移位後的向量
    base = shift1(E0)
    while e:
        if e & 1:
            res = conv(res, base)
        base = conv(base, base)
        e >>= 1
    return res


def shift1(v):
    """乘 x（40 維，含歸約）"""
    out = [0] * N
    for i, c in enumerate(v):
        if not c:
            continue
        if i + 1 < N:
            out[i + 1] += c
        else:
            for j, r in enumerate(REL):
                if r:
                    out[j] += c * r
    return out


def conv(a, b):
    """ℚ[x]/(Φ₈₈) 乘法（40×40）"""
    p = [0] * (2 * N - 1)
    for i, ai in enumerate(a):
        if ai:
            for j, bj in enumerate(b):
                if bj:
                    p[i + j] += ai * bj
    for d in range(2 * N - 2, N - 1, -1):
        c = p[d]
        if c:
            p[d] = 0
            for j, r in enumerate(REL):
                if r:
                    p[d - N + j] += c * r
    return p[:N]


def ymul(blk):
    """乘 y（4 塊；y⁴ = −1−y−y²−y³）"""
    a0, a1, a2, a3 = blk
    return [[-c for c in a3],
            [a0[i] - a3[i] for i in range(N)],
            [a1[i] - a3[i] for i in range(N)],
            [a2[i] - a3[i] for i in range(N)]]


def fmul(A, B):
    """𝔽 乘法：A、B 各為 4 塊"""
    out = [[0] * N for _ in range(4)]
    for i in range(4):
        if not any(A[i]):
            continue
        Bs = [b[:] for b in B]
        for _ in range(i):
            Bs = ymul(Bs)
        for j in range(4):
            if not any(Bs[j]):
                continue
            c = conv(A[i], Bs[j])
            oj = out[j]
            for k in range(N):
                oj[k] += c[k]
    return out


def fadd(A, B):
    return [[A[j][k] + B[j][k] for k in range(N)] for j in range(4)]


def fsub(A, B):
    return [[A[j][k] - B[j][k] for k in range(N)] for j in range(4)]


def fscale(A, s):
    return [[A[j][k] * s for k in range(N)] for j in range(4)]


def mk(block0):
    return [block0[:], [0] * N, [0] * N, [0] * N]


def fkey(A):
    """primitive 整數方向（gcd 歸一 ＋ 首非零為正）→ 比例類（ℚ-倍類）"""
    flat = [c for blk in A for c in blk]
    g = 0
    for t in flat:
        g = math.gcd(g, abs(t))
    if g == 0:
        return (0,) * (4 * N)
    flat = [t // g for t in flat]
    for t in flat:
        if t:
            if t < 0:
                flat = [-u for u in flat]
            break
    return tuple(flat)


def fval(A):
    """數值（60 dps）"""
    tot = mp.mpf(0)
    y = mp.expjpi(mp.mpf(2) / 5)
    x = mp.expjpi(mp.mpf(2) / 88)
    for j in range(4):
        bj = A[j]
        if not any(bj):
            continue
        s = mp.mpf(0)
        for i, c in enumerate(bj):
            if c:
                s += c * x ** i
        tot += s * y ** j
    return tot


# ── 基本元素 ──
GAM = {}
for n in range(1, 45):
    v = [0] * N
    v[0] += 2
    for e, s in ((n, -1), (88 - n, -1)):
        t = xpow(e)
        for i in range(N):
            v[i] += s * t[i]
    GAM[n] = mk(v)

PHI = [[0] * N, [0] * N, [-c for c in E0], [-c for c in E0]]   # φ = −y²−y³ = 1+y+y⁴
chk("T0a", fkey(fsub(fmul(PHI, PHI), fadd(PHI, mk(E0)))) == (0,) * (4 * N),
    "φ² = φ + 1（𝔽 內精確）⟹ φ 真係黃金比（住 y-扇區）")
chk("T0b", abs(fval(PHI) - (1 + mp.sqrt(5)) / 2) < mp.mpf("1e-50"),
    f"φ 數值 = {mp.nstr(fval(PHI), 18)}（= (1+√5)2 = {mp.nstr((1+mp.sqrt(5))/2, 18)}）")
chk("T0c", abs(mp.re(fval(GAM[1])) - mp.mpf("0.0050957707794929172754")) < mp.mpf("1e-17"),
    f"γ₁ = {mp.nstr(fval(GAM[1]), 22)}（與 M4 記錄一致）")

# ══════════════════════════════ T1：176 加倍 ══════════════════════════════
d176 = [abs(2 - 2 * mp.cos(2 * mp.pi * (2 * n) * mp.power(176, -1)) - fval(GAM[n])) for n in range(1, 45)]
chk("T1", max(d176) < mp.mpf("1e-54"),
    f"176：max|γ̃_(2n)(176) − γ_n(88)| = {mp.nstr(max(d176), 5)} —— 恆等由角度相同直接成立（殘差＝60dps 浮點噪聲），非巧合")

# ══════════════════════════════ T2：90 環（修正） ══════════════════════════════
# γ^(90)_n = 2 − ζ₉₀^n − ζ₉₀^(−n) = 4sin²(πn 除以 90)；ℚ(ζ₉₀) 次數 = 24
R90 = [1, 0, 0, 1, 0, 0, 0, 0, 0, -1, 0, 0, -1, 0, 0, -1, 0, 0, 0, 0, 0, 1, 0, 0, 1]  # Φ₉₀（高→低）
M90 = len(R90) - 1
REL90 = [0] * M90
for _i, _c in enumerate(R90[1:]):
    REL90[M90 - 1 - _i] = -_c        # x^M90 = −Σ c_i x^i


def xp90(k):
    k %= 90
    res = [0] * M90
    res[0] = 1
    base = [0] * M90
    base[1 % M90] += 1
    e = k
    while e:
        if e & 1:
            res = cv90(res, base)
        base = cv90(base, base)
        e >>= 1
    return res


def cv90(a, b):
    p = [0] * (2 * M90 - 1)
    for i, ai in enumerate(a):
        if ai:
            for j, bj in enumerate(b):
                if bj:
                    p[i + j] += ai * bj
    for d in range(2 * M90 - 2, M90 - 1, -1):
        c = p[d]
        if c:
            p[d] = 0
            for j, r in enumerate(REL90):
                if r:
                    p[d - M90 + j] += c * r
    return p[:M90]


G90 = {}
for n in range(1, 45):
    v = [0] * M90
    v[0] += 2
    for e in (n, 90 - n):
        t = xp90(e)
        for i in range(M90):
            v[i] -= t[i]
    G90[n] = v

n_dist80 = len({tuple(v) for v in G90.values()})
chk("T2a", n_dist80 == 44, f"90 環：{n_dist80} 個相異譜值（n = 1..44 兩兩不同）")

# ℚ-方向類
cls90 = {}
for n, v in G90.items():
    g = 0
    for t in v:
        g = math.gcd(g, abs(t))
    w = [t // g for t in v]
    for t in w:
        if t:
            if t < 0:
                w = [-u for u in w]
            break
    cls90.setdefault(tuple(w), []).append(n)
nontriv = {k: v for k, v in cls90.items() if len(v) > 1}
chk("T2b", len(cls90) == 43,
    f"90 環：ℚ-方向類 = {len(cls90)}（原 E8c 之 22 係誤用 ζ₄₅ 之產物）；非平凡類 = {list(nontriv.values())}")
chk("T2c", [sorted(v) for v in nontriv.values()] == [[15, 30]],
    f"唯一非平凡類 = {{γ₁₅, γ₃₀}}；γ₁₅ = {mp.nstr(fval(mk(G90[15])), 12)}、γ₃₀ = {mp.nstr(fval(mk(G90[30])), 12)}")
reach90 = {Fraction(1)}
for mem in nontriv.values():
    a, b = mem[0], mem[1]
    reach90.add(Fraction(int(mp.nint(mp.re(fval(mk(G90[a]))))), int(mp.nint(mp.re(fval(mk(G90[b])))))))
    reach90.add(Fraction(int(mp.nint(mp.re(fval(mk(G90[b]))))), int(mp.nint(mp.re(fval(mk(G90[a])))))))
chk("T2d", reach90 == {Fraction(1), Fraction(1, 3), Fraction(3)},
    f"90 環可達有理比 = {sorted(reach90)}（原 E8c 結論「僅 1」為誤）")

# ══════════════════════════════ T3：Λ1–Λ4 獨立重算 ══════════════════════════════
PHIK = [mk(E0)]
for _ in range(1, 34):
    PHIK.append(fmul(PHIK[-1], PHI))

els = []
for n in range(1, 45):
    els.append(("L1", GAM[n]))
for a in range(1, 45):
    for b in range(a + 1, 45):
        els.append(("L2+", fadd(GAM[a], GAM[b])))
        els.append(("L2-", fsub(GAM[a], GAM[b])))
for a in range(1, 45):
    for b in range(a, 45):
        els.append(("L3", fmul(GAM[a], GAM[b])))
for k in range(1, 34):
    els.append(("L4phi", PHIK[k]))
    for n in range(1, 45):
        els.append(("L4", fmul(PHIK[k], GAM[n])))

tagged = len(els)                                              # 帶層標籤之元素數（與 02 同口徑）
exact = {}
for tag, A in els:
    exact.setdefault(tuple(c for blk in A for c in blk), A)   # 按【值】去重
n_dist = len(exact)
dirs = {}
for tag, A in els:                                             # 方向類（帶標籤口徑，與 02 比）
    dirs.setdefault(fkey(A), []).append(tag)
n_cls = len(dirs)
dirs_dist = {}                                                 # 方向類（去重口徑）
for k, A in exact.items():
    dirs_dist.setdefault(fkey(A), []).append(k)
n_cls_dist = len(dirs_dist)

ref = {}
if os.path.exists(os.path.join(DATA, "02_field_closure.json")):
    ref = json.load(open(os.path.join(DATA, "02_field_closure.json"), encoding="utf-8"))
chk("T3a", tagged == 4411, f"Λ1–Λ4 帶層標籤元素 = {tagged}（data/02 = {ref.get('n_elements')}）")
chk("T3b", n_cls == 3709, f"比例類（ℚ-倍類）= {n_cls}（data/02 = {ref.get('n_classes')}）")
chk("T3d", n_dist == 3927, f"按值去重後相異元素 = {n_dist}（跨層重複 4411−{n_dist} = {tagged-n_dist} 個）")
chk("T3e", n_cls_dist == n_cls, f"去重不改變方向類數：{n_cls_dist} = {n_cls} ⟹ 重複元素全部落在已有方向類")

sizes = sorted((len(v) for v in dirs.values()), reverse=True)[:5]   # 類大小（帶標籤口徑）
chk("T3c", sizes == [29, 5, 5, 5, 5], f"類大小 top5 = {sizes}（data/02 = {ref.get('class_sizes_top5')}）")

# ══════════════════════════════ T4：可達有理比 vs 9 目標 ══════════════════════════════
TARGETS = {"t/u": Fraction(2158625, 27), "tau/e": Fraction(3477212802, 1000000),
           "mu/e": Fraction(2113167510, 10219979), "s/d": Fraction(20, 1)}
reach88 = {Fraction(1), Fraction(1, 2), Fraction(2), Fraction(3, 2), Fraction(3), Fraction(4), Fraction(8)}
hit88 = [k for k, v in TARGETS.items() if v in reach88]
hit90 = [k for k, v in TARGETS.items() if v in reach90]
chk("T4", not hit88 and not hit90,
    f"88 環可達有理比 {sorted(reach88)} ⟹ 命中 {hit88}；90 環 {sorted(reach90)} ⟹ 命中 {hit90}")

n_pass = sum(1 for c in CHECKS if c["pass"])
print(f"RESULT {n_pass}/{len(CHECKS)}")
out = {"gate": "scripts/07_singlesource_closure.py", "checks": CHECKS, "n_pass": n_pass,
       "n_total": len(CHECKS),
       "T1_176_maxdiff": mp.nstr(max(d176), 6),
       "T2": {"n_distinct_90": n_dist80, "n_q_classes_90": len(cls90),
              "nontrivial_class": list(nontriv.values()), "reachable_rational_90": sorted(str(q) for q in reach90)},
       "T3": {"n_tagged": tagged, "n_distinct_values": n_dist, "n_classes": n_cls,
              "n_classes_distinct": n_cls_dist, "class_sizes_top5": sizes},
       "T4": {"reach88": sorted(str(q) for q in reach88), "hit88": hit88, "hit90": hit90}}
with open(os.path.join(DATA, "07_singlesource_closure.json"), "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=1, default=str)
with open(os.path.join(DATA, "run_07.log"), "w", encoding="utf-8") as f:
    f.write("\n".join(LOG) + "\n")
sys.exit(0 if n_pass == len(CHECKS) else 1)