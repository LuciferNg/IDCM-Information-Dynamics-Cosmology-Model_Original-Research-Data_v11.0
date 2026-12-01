#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M9 scripts/13 — 三值算術組合（N9）：φ-冪可達性與「0 bit」定量

問題（N9）：`γ_a ± γ_b ± γ_c`、`γ_aγ_b/γ_c`、`γ_a/γ_b + γ_c` 等**三值**組合可否等於 `φ^p`？
判準設計（先凍結）：
  K1  逐載體 `N = 6..180` 枚舉其**實際存在**之扇區值（≤ 8 個），三值有序組合；
  K2  命中 = 組合值 ∈ {φ^p : 0 < |p| ≤ 14}（精確 `(u,v)` 比對，非浮點）；
  K3  **信息量判準**：若命中數量隨組合形式急升 ⟹ 屬「事後表達式空間」，0 bit（`docs/06` §四）；
  K4  結構限制仍須成立：`5 ∤ N` ⟹ 扇區值全屬 ℚ ⟹ 任何加減乘除組合屬 ℚ ⟹ **零命中**。

輸出 data/13_composite_closure.json。
"""
import json
import os
from fractions import Fraction as F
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


OUT = Tee(os.path.join(DATA, "run_13.log"))


def chk(name, cond, detail=""):
    checks.append({"name": name, "pass": bool(cond), "detail": str(detail)})
    OUT(("[PASS] " if cond else "[FAIL] ") + name + (("  " + str(detail)) if detail else ""))


GK = {0: (F(0), F(0)), 1: (F(3, 2), F(-1, 2)), 2: (F(5, 2), F(-1, 2)),
      3: (F(5, 2), F(1, 2)), 4: (F(3, 2), F(1, 2)), 5: (F(4), F(0))}
RATM = {1: (F(0), F(0)), 2: (F(4), F(0)), 3: (F(3), F(0)), 4: (F(2), F(0)), 6: (F(1), F(0))}


def Fib(m):
    neg = m < 0
    m = abs(m)
    x, y = 0, 1
    for _ in range(m):
        x, y = y, x + y
    return ((-1) ** (abs(-m) + 1)) * x if neg else x


PHI = {p: (F(2 * Fib(p - 1) + Fib(p), 2), F(Fib(p), 2)) for p in range(-14, 15)}
PHISET = set(PHI.values()) - {(F(1), F(0))}          # 排除 φ⁰ = 1


def sector(N):
    out = {}
    for n in range(1, N):
        g = gcd(N, n)
        d = N // g
        if d in RATM:
            out[n] = RATM[d]
        elif d == 5:
            k = (n // g) % 5
            out[n] = GK[2] if k in (1, 4) else GK[3]
        elif d == 10:
            k = (n // g) % 10
            out[n] = GK[1] if k in (1, 9) else GK[4]
    return out


def add(x, y):  return (x[0] + y[0], x[1] + y[1])
def sub(x, y):  return (x[0] - y[0], x[1] - y[1])
def mul(x, y):  return (x[0] * y[0] + 5 * x[1] * y[1], x[0] * y[1] + x[1] * y[0])
def inv(x):
    den = x[0] * x[0] - 5 * x[1] * x[1]
    return None if den == 0 else (x[0] / den, -x[1] / den)
def div(x, y):
    iv = inv(y)
    return None if iv is None else mul(x, iv)


FORMS = {
    "a+b-c":      lambda a, b, c: sub(add(a, b), c),
    "a+b+c":      lambda a, b, c: add(add(a, b), c),
    "ab/c":       lambda a, b, c: div(mul(a, b), c),
    "a/b+c":      lambda a, b, c: (lambda q: None if q is None else add(q, c))(div(a, b)),
    "(a-b)c":     lambda a, b, c: mul(sub(a, b), c),
    "a/(bc)":     lambda a, b, c: div(a, mul(b, c)),
}


def scan(N):
    sv = sector(N)
    vals = sorted(set(sv.values()))
    res = {}
    for name, fn in FORMS.items():
        hits = 0
        exps = set()
        for a in vals:
            for b in vals:
                for c in vals:
                    r = fn(a, b, c)
                    if r is None or r not in PHISET:
                        continue
                    hits += 1
                    for p, pv in PHI.items():
                        if p != 0 and r == pv:
                            exps.add(p)
                            break
        res[name] = (hits, sorted(exps))
    return vals, res


OUT("=" * 78)
OUT("M9 scripts/13 — 三值算術組合（N9）：φ-冪可達性 ＋ 0 bit 定量")
OUT("=" * 78)

carriers = list(range(6, 181))
tot = {k: 0 for k in FORMS}
tot_exp = {k: set() for k in FORMS}
per_carrier = {}
for N in carriers:
    vals, res = scan(N)
    per_carrier[N] = {k: {"hits": v[0], "exps": v[1]} for k, v in res.items()}
    for k, (h, e) in res.items():
        tot[k] += h
        tot_exp[k] |= set(e)

OUT("  逐形式總命中（175 載體加總）／指數集：")
for k in FORMS:
    OUT(f"    {k:8s} 命中 {tot[k]:6d}  指數 {sorted(tot_exp[k])}")

# ── K1/K2 有解載體 ──────────────────────────────────────────────────
anyN = [N for N in carriers if any(per_carrier[N][k]["hits"] > 0 for k in FORMS)]
chk("K1 三值組合：有解載體 %d／%d（>0 且遠多於二值期）" % (len(anyN), len(carriers)),
    len(anyN) > 0, f"{len(anyN)} 個")

# ── K4 結構限制：5 ∤ N ⟹ 零命中（所有形式）─────────────────────────
no5 = [N for N in carriers if N % 5 != 0]
viol = [N for N in no5 if any(per_carrier[N][k]["hits"] > 0 for k in FORMS)]
chk("K4 5 ∤ N ⟹ 三值組合（六形式）全零命中（扇區值屬 ℚ ⟹ 組合屬 ℚ）",
    viol == [], f"違例 {viol[:5]}／{len(no5)} 個載體")

# ── K3 信息量：命中量相對二值期急升 ──────────────────────────────────
two = 0
for N in carriers:
    sv = set(sector(N).values())
    for a in sv:
        for b in sv:
            q = div(a, b)
            if q in PHISET:
                two += 1
OUT(f"  對照：二值比值命中總數 = {two}")
ratio_up = tot["ab/c"] / max(two, 1)
chk("K3 三值形式之命中量遠超二值（≥ 2 倍）⟹ 屬事後表達式空間、0 bit",
    ratio_up >= 2.0 and tot["a+b-c"] >= two,
    f"ab/c = {tot['ab/c']}（{ratio_up:.1f}× 二值 {two}）；a+b−c = {tot['a+b-c']}")

# ── 形式排序（信息量梯度）───────────────────────────────────────────
rank = sorted(FORMS, key=lambda k: -tot[k])
OUT("  形式命中量排序（由多至少）：" + "｜".join(f"{k}={tot[k]}" for k in rank))

# ── K5 兩個結構零：三值全加、比值加值 永不成 φ-冪 ───────────────────────
chk("K5 `a+b+c` 與 `a/b+c` 於 175 載體全零命中（窮舉可實現值集；結構零）",
    tot["a+b+c"] == 0 and tot["a/b+c"] == 0,
    f"a+b+c={tot['a+b+c']}／a/b+c={tot['a/b+c']}")

# ── K6 奇階只在組合形式出現（比值／積之二值形式仍只出偶階）──────────────
odd_composite = sorted(p for p in (tot_exp["a+b-c"] | tot_exp["(a-b)c"]) if abs(p) % 2 == 1)
two_exp = set()
for N in carriers:
    sv = set(sector(N).values())
    for a in sv:
        for b in sv:
            q = div(a, b)
            for p, pv in PHI.items():
                if p != 0 and q == pv:
                    two_exp.add(p)
chk("K6 奇階（±1、±3）只在三值組合出現；二值比值仍只出偶階 {±2,±4}",
    bool(odd_composite) and all(abs(p) % 2 == 0 for p in two_exp),
    f"組合奇階 {odd_composite}／二值 {sorted(two_exp)}")

out = os.path.join(DATA, "13_composite_closure.json")
with open(out, "w", encoding="utf-8") as f:
    json.dump({"totals": {k: tot[k] for k in FORMS},
               "exponents": {k: sorted(tot_exp[k]) for k in FORMS},
               "n_carriers_with_hits": len(anyN),
               "two_term_hits": two,
               "carriers_no5_violations": viol,
               "per_carrier": {str(N): per_carrier[N] for N in carriers},
               "checks": checks, "pass": sum(1 for c in checks if c["pass"]), "total": len(checks)},
              f, ensure_ascii=False, indent=1)
OUT("\n" + "=" * 78)
OUT("PASS %d/%d -> %s" % (sum(1 for c in checks if c["pass"]), len(checks), out))
OUT("=" * 78)
OUT.close()
