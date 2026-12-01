#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M9 scripts/11 — 載體普查：φ-冪 γ 比值之存在性分類（N = 6..180 全掃）

目的（承接 `docs/10` §十 之範數類不變量）：
  T1  對每個載體 N，扇區值只取自固定 9 值池（有理 {0,1,2,3,4} ∪ 4 無理），與 N 無關
  T2  「全配對掃描」所得命中 與 「範數類候選配對掃描」所得命中 **逐 N 相同**
      ⟹ 必要性條件（N 比 = ±1）在數十個載體上成立，非只 N=90/45
  T3  普查：哪些 N 有 φ-冪 γ 比值？指數集係咩？
  T4  結構預言：30 | N ⟹ 命中存在（並含 ±4）；5 ∤ N ⟹ **零命中**（域論）

零 import 外部資料；整數／有理數精確；輸出 data/11_carrier_census.json。
"""
import json
import os
from fractions import Fraction
from math import gcd

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")

checks = []


class Tee:
    def __init__(self, path):
        self.f = open(path, "w", encoding="utf-8")

    def __call__(self, s=""):
        print(s)
        self.f.write(str(s) + "\n")

    def close(self):
        self.f.close()


OUT = Tee(os.path.join(DATA, "run_11.log"))


def chk(name, cond, detail=""):
    checks.append({"name": name, "pass": bool(cond), "detail": str(detail)})
    OUT(("[PASS] " if cond else "[FAIL] ") + name + (("  " + str(detail)) if detail else ""))


# ── 精確 ℚ(√5) 表達：(u, v) 代表 u + v√5 ──────────────────────────────
INV2 = Fraction(1, 2)
# γ(k) = 2 − 2cos(2πk/10)，k = 0..5（cos 已知值）
GK = {
    0: (Fraction(0), Fraction(0)),                 # γ = 0
    1: (Fraction(3, 2), Fraction(-1, 2)),          # (3−√5)/2 = φ⁻²
    2: (Fraction(5, 2), Fraction(-1, 2)),          # (5−√5)/2 = √5·φ⁻¹
    3: (Fraction(5, 2), Fraction(1, 2)),           # (5+√5)/2 = √5·φ
    4: (Fraction(3, 2), Fraction(1, 2)),           # (3+√5)/2 = φ²
    5: (Fraction(4), Fraction(0)),                 # γ_max = 4
}
RATIONAL = {Fraction(0): (Fraction(0), Fraction(0)),
            Fraction(1): (Fraction(1), Fraction(0)),
            Fraction(2): (Fraction(2), Fraction(0)),
            Fraction(3): (Fraction(3), Fraction(0)),
            Fraction(4): (Fraction(4), Fraction(0))}


def phi_pow(p):
    """φ^p 之 (u,v)：φ^p = ((2F_{p−1}+F_p) + F_p√5)/2。"""
    a, b = (0, 1) if p == 0 else (1, 0)      # F_{-1}=1? 用矩陣快速算
    # 直接以 F_p 定義（含負指標：F_{-m} = (−1)^{m+1}F_m）
    def F(m):
        neg = m < 0
        m = abs(m)
        x, y = 0, 1
        for _ in range(m):
            x, y = y, x + y
        return ((-1) ** (abs(-m) + 1)) * x if neg else x
    Fp = F(p)
    Fp1 = F(p - 1)
    return (Fraction(2 * Fp1 + Fp, 2), Fraction(Fp, 2))


PHI = {p: phi_pow(p) for p in range(-14, 15)}


def norm(uv):
    u, v = uv
    return u * u - 5 * v * v


def ratio_uv(a, b):
    (u1, v1), (u2, v2) = a, b
    den = u2 * u2 - 5 * v2 * v2
    if den == 0:
        return None
    return ((u1 * u2 - 5 * v1 * v2) / den, (v1 * u2 - u1 * v2) / den)


def sector_values(N):
    """回傳 {n: (u,v)}，只收 γ_n = 2 − 2cos(2πn/N) ∈ ℚ(√5) 者。

    判準：d = N/gcd(N,n) ∈ {1,2,3,4,5,6,10}（由 docs/10 §二 之分類）；
    值由 d 與 ζ^n 之階 k 完全決定（與 N 無關）。
    """
    out = {}
    RAT = {1: Fraction(0), 2: Fraction(4), 3: Fraction(3), 4: Fraction(2), 6: Fraction(1)}
    for n in range(1, N):
        g = gcd(N, n)
        d = N // g
        if d in RAT:
            out[n] = RATIONAL[RAT[d]]
        elif d == 5:
            # ζ^n = e^{2πik/5}（k = n/g）⟹ c = 2cos(2πk/5) = ±(√5∓1)/2
            # k ∈ {1,4} ⟹ γ = (5−√5)/2（= √5·φ⁻¹）；k ∈ {2,3} ⟹ γ = (5+√5)/2
            k = (n // g) % 5
            out[n] = GK[2] if k in (1, 4) else GK[3]
        elif d == 10:
            k = (n // g) % 10                      # gcd(k,10)=1
            out[n] = GK[1] if k in (1, 9) else GK[4]
    return out


def scan(N, restrict_to_norm_class=False):
    """回傳 [(n_a, n_b, p)] —— γ_a/γ_b = φ^p 之全部命中。"""
    sv = sector_values(N)
    ns = sorted(sv)
    hits = []
    for i, a in enumerate(ns):
        for b in ns:
            if a == b:
                continue
            va, vb = sv[a], sv[b]
            if restrict_to_norm_class:
                na, nb = norm(va), norm(vb)
                if not (na != 0 and nb != 0 and abs(na) == abs(nb) and na * nb > 0):
                    continue
            r = ratio_uv(va, vb)
            if r is None:
                continue
            for p, pv in PHI.items():
                if p != 0 and r == pv:
                    hits.append((a, b, p))
                    break
    return sv, hits


OUT("=" * 78)
OUT("M9 scripts/11 — 載體普查：φ-冪 γ 比值（N = 6..180）")
OUT("=" * 78)

# ── T1 扇區值池與 N 無關 ──────────────────────────────────────────────
pool_all = set()
for N in range(6, 181):
    sv = sector_values(N)
    pool_all |= set(sv.values())
chk("T1 所有載體之扇區值只取自固定 9 值池（有理 5 ＋ 無理 4）",
    len(pool_all) <= 9, f"{len(pool_all)} 個相異值")

# ── T2 全掃 vs 範數類限定掃：逐 N 相同 ────────────────────────────────
mismatch = []
census = []
for N in range(6, 181):
    sv, h_all = scan(N)
    _, h_res = scan(N, restrict_to_norm_class=True)
    if sorted(h_all) != sorted(h_res):
        mismatch.append((N, len(h_all), len(h_res)))
    exps = sorted({p for _, _, p in h_all})
    census.append({"N": N, "n_sector": len(sv), "n_hits": len(h_all),
                   "exponents": exps, "has_phi_power": bool(h_all)})
chk("T2 全配對掃描 ≡ 範數類限定掃描（175 個載體逐 N）", mismatch == [], str(mismatch[:4]))

# ── T3/T4 結構預言 ───────────────────────────────────────────────────
with_hits = [c for c in census if c["has_phi_power"]]
OUT(f"      載體 6..180：有 φ-冪 γ 比值者 {len(with_hits)} 個")
OUT("      " + "｜".join(f"N={c['N']}:{c['exponents']}" for c in with_hits))
div30 = [c for c in census if c["N"] % 30 == 0]
chk("T3 30 | N ⟹ 必有命中，且指數集 = {−4,−2,+2,+4}",
    all(c["has_phi_power"] and c["exponents"] == [-4, -2, 2, 4] for c in div30),
    f"{len(div30)} 個 N")
no5 = [c for c in census if c["N"] % 5 != 0]
chk("T4 5 ∤ N ⟹ 零命中（域論全禁，無例外）",
    all(not c["has_phi_power"] for c in no5), f"{len(no5)} 個 N")
only5 = [c for c in census if c["N"] % 5 == 0 and c["N"] % 10 != 0]
chk("T5 5 | N 但 10 ∤ N ⟹ 指數集恰 {−2, +2}（只 +5 類可比，√5 相消）",
    all(c["exponents"] == [-2, 2] for c in only5) and bool(only5),
    f"{len(only5)} 個 N")
only10 = [c for c in census if c["N"] % 10 == 0 and c["N"] % 30 != 0]
chk("T6 10 | N 但 30 ∤ N ⟹ 指數集恰 {−4,−2,+2,+4}（+1 類與 +5 類並存）",
    all(c["exponents"] == [-4, -2, 2, 4] for c in only10) and bool(only10),
    f"{len(only10)} 個 N")
present = [c["N"] for c in census if c["has_phi_power"]]
chk("T7 存在性判準：φ-冪 γ 比值 ⟺ 5 | N（175 個載體零反例）",
    set(present) == {c["N"] for c in census if c["N"] % 5 == 0},
    f"有命中 {len(present)} 個，全為 5 之倍數")

# ── 匯出 ────────────────────────────────────────────────────────────
out = os.path.join(DATA, "11_carrier_census.json")
with open(out, "w", encoding="utf-8") as f:
    json.dump({"pool_size": len(pool_all),
               "n_carriers": len(census),
               "with_hits": [{"N": c["N"], "exponents": c["exponents"]} for c in with_hits],
               "census": census,
               "checks": checks,
               "pass": sum(1 for c in checks if c["pass"]),
               "total": len(checks)}, f, ensure_ascii=False, indent=1)
OUT("\n" + "=" * 78)
OUT("PASS %d/%d -> %s" % (sum(1 for c in checks if c["pass"]), len(checks), out))
OUT("=" * 78)
OUT.close()
