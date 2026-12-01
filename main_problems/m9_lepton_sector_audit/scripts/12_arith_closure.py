#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M9 scripts/12 — 算術封閉性：四種運算 × φ-冪（`γ` 譜值之 ratio/product/sum/difference）

承接 `docs/10` §十（範數類）與 `docs/11`（載體普查）。問題：
  「φ^p 可否由譜值之 比值／積／和／差 得出？」—— 逐運算給出**存在性判準**與**指數集**。

結論（本支機器核）：
  ratio       ⟺ 5 | N ；指數 {±2}（10∤N）／{±2,±4}（10|N）        [docs/11]
  product     ⟺ 10 | N ；指數 {±2, ±4}
  difference  24 個載體；指數 ⊆ {±1, ±2}
  sum         **永不**（8 值池有限 ⟹ 對所有載體完備）

輸出 data/12_arith_closure.json。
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


OUT = Tee(os.path.join(DATA, "run_12.log"))


def chk(name, cond, detail=""):
    checks.append({"name": name, "pass": bool(cond), "detail": str(detail)})
    OUT(("[PASS] " if cond else "[FAIL] ") + name + (("  " + str(detail)) if detail else ""))


# ── 譜值池（載體無關）────────────────────────────────────────────────
GK = {0: (F(0), F(0)), 1: (F(3, 2), F(-1, 2)), 2: (F(5, 2), F(-1, 2)),
      3: (F(5, 2), F(1, 2)), 4: (F(3, 2), F(1, 2)), 5: (F(4), F(0))}
RATM = {1: (F(0), F(0)), 2: (F(4), F(0)), 3: (F(3), F(0)), 4: (F(2), F(0)), 6: (F(1), F(0))}
POOL = {1: GK[1], 2: GK[2], 4: GK[4], 3: GK[3],
        RATM[6]: (F(1), F(0)), RATM[4]: (F(2), F(0)), RATM[3]: (F(3), F(0)), RATM[2]: (F(4), F(0))}


def Fib(m):
    neg = m < 0
    m = abs(m)
    x, y = 0, 1
    for _ in range(m):
        x, y = y, x + y
    return ((-1) ** (abs(-m) + 1)) * x if neg else x


PHI = {p: (F(2 * Fib(p - 1) + Fib(p), 2), F(Fib(p), 2)) for p in range(-14, 15)}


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


def op_hits(N, op):
    sv = sector(N)
    ks = sorted(sv)
    res = []
    for a in ks:
        for b in ks:
            (u1, v1), (u2, v2) = sv[a], sv[b]
            if op == "ratio":
                den = u2 * u2 - 5 * v2 * v2
                if den == 0:
                    continue
                r = ((u1 * u2 - 5 * v1 * v2) / den, (v1 * u2 - u1 * v2) / den)
            elif op == "product":
                r = (u1 * u2 + 5 * v1 * v2, u1 * v2 + v1 * u2)
            elif op == "sum":
                if sv[a] == (F(0), F(0)) or sv[b] == (F(0), F(0)):
                    continue                      # 加 0 屬平凡
                r = (u1 + u2, v1 + v2)
            else:                                  # difference
                if sv[a] == (F(0), F(0)) or sv[b] == (F(0), F(0)):
                    continue
                r = (u1 - u2, v1 - v2)
            for p, pv in PHI.items():
                if p != 0 and r == pv:
                    res.append((a, b, p))
                    break
    return res


OUT("=" * 78)
OUT("M9 scripts/12 — 算術封閉性：ratio／product／sum／difference × φ-冪")
OUT("=" * 78)

carriers = list(range(6, 181))
res = {}
for op in ("ratio", "product", "sum", "difference"):
    hitN = [N for N in carriers if op_hits(N, op)]
    exps = sorted({p for N in hitN for _, _, p in op_hits(N, op)})
    res[op] = {"carriers": hitN, "exponents": exps,
               "n_carriers": len(hitN), "n_pairs": sum(len(op_hits(N, op)) for N in hitN)}
    OUT(f"  [{op:10s}] 有解載體 {len(hitN):3d}／{len(carriers)}；指數 {exps}；配對數 {res[op]['n_pairs']}")

# ── A1 sum 永不 ──────────────────────────────────────────────────────
chk("A1 sum：175 個載體皆無非平凡 φ-冪和（8 值池有限 ⟹ 完備）",
    res["sum"]["n_carriers"] == 0, f"{res['sum']['n_carriers']} 個")

# ── A2 product ⟺ 10 | N，指數 {±2,±4} ───────────────────────────────
ok_prod = set(res["product"]["carriers"]) == {N for N in carriers if N % 10 == 0}
chk("A2 product：有解 ⟺ 10 | N，且指數 = {−4,−2,+2,+4}",
    ok_prod and res["product"]["exponents"] == [-4, -2, 2, 4],
    f"{res['product']['n_carriers']} 個載體")

# ── A3 difference：指數 ⊆ {±1,±2}；載體分類 ─────────────────────────
diffN = set(res["difference"]["carriers"])
chk("A3 difference：指數 ⊆ {−2,−1,+1,+2}",
    set(res["difference"]["exponents"]) <= {-2, -1, 1, 2}, str(res["difference"]["exponents"]))
pred_diff = {N for N in carriers if N % 5 == 0}
chk("A3b difference 有解載體 ⊆ {5 | N}（無 5|N 之載體零例外）",
    diffN <= pred_diff, f"{len(diffN)} ⊆ {len(pred_diff)}")
OUT(f"      difference 有解之 N（{len(diffN)} 個）：{sorted(diffN)}")

# ── A4 ratio ⟺ 5 | N（與 docs/11 一致，於本支複核）──────────────────
ratioN = set(res["ratio"]["carriers"])
chk("A4 ratio：有解 ⟺ 5 | N（175 載體零反例）",
    ratioN == {N for N in carriers if N % 5 == 0}, f"{len(ratioN)} 個")

# ── A5 封閉性總表（四運算互斥分類）───────────────────────────────────
chk("A5 四運算皆非『萬能』：sum 空集、product ⊂ ratio 之載體集、difference 另立",
    res["sum"]["n_carriers"] == 0 and set(res["product"]["carriers"]) <= set(res["ratio"]["carriers"])
    and set(res["difference"]["carriers"]) <= set(res["ratio"]["carriers"]),
    "product/difference 載體集皆 ⊆ ratio 載體集")

out = os.path.join(DATA, "12_arith_closure.json")
with open(out, "w", encoding="utf-8") as f:
    json.dump({"ops": {k: {"n_carriers": v["n_carriers"], "exponents": v["exponents"],
                           "carriers": v["carriers"]} for k, v in res.items()},
               "checks": checks, "pass": sum(1 for c in checks if c["pass"]), "total": len(checks)},
              f, ensure_ascii=False, indent=1)
OUT("\n" + "=" * 78)
OUT("PASS %d/%d -> %s" % (sum(1 for c in checks if c["pass"]), len(checks), out))
OUT("=" * 78)
OUT.close()
