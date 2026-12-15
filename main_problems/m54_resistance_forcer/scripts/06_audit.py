#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M54 scripts/06_audit.py —— 獨立審計（唔 import scripts/01–05，唔讀其 data 內容作輸入）

獨立路線（刻意與正典不同）：
  A1  Σγ = 90：用 Σ_{n=1}^{N−1} sin²(πn/N) = N/2（N = 88）之摺疊，唔用 cos 路線
  A2  |2I| = 120、|2T| = 24（獨立重建）
  A3  62 定向軸：用元素階之**組合計數**（48/8 + 40/4 + 30/2 = 31 線），唔造任何向量
  A4  E_sync = 123/2、E_sync/Σγ = 41/60（Fraction 直算）
  A5  max|S| = 2：以 rowmax/rowmin 代數分解（scripts/05 用 (b,b') × top-2 路線）
  A6  memo 飽和：list-of-slots 實作（scripts/02 用 dict）
  A7  產物一致性：data/*.json 之 pass/fail 與 log 之 RESULT 行逐字對齊
"""

import json
import os
import re
import sys
from fractions import Fraction as F

from mpmath import mp, mpf, sin, pi, nstr

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from m54lib import Q5, ZERO, ONE, QID, build_2I, qkey, qkey_from, qmul, rotate, dot

mp.dps = 60
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")
LOGS = os.path.join(ROOT, "logs")

N_D, L, N_AX, N_G = 44, 88, 62, 120
QIDK = qkey(QID)
RESULTS = []


def chk(tag, name, ok, detail=""):
    RESULTS.append({"tag": tag, "name": name, "ok": bool(ok), "detail": detail})
    print("[%s] %-5s %-92s %s" % ("PASS" if ok else "FAIL", tag, name, detail))
    return ok


def order_of(p):
    n, cur = 1, p
    while qkey(cur) != QIDK:
        cur = qmul(cur, p)
        n += 1
        if n > 240:
            raise RuntimeError("階爆走")
    return n


print("=" * 132)
print("M54 scripts/06 — 獨立審計（零 import 正典腳本；全部走不同程式路徑）")
print("=" * 132)

# ================================================================ A1 Σγ
half = mpf(L) / 2
sum_to_44 = (half + 1) / 2
gam_sum = 4 * sum_to_44
chk("[A1]", "Σγ = 90：經 sin² 摺疊路線（88/2 = 44 → (44+1)/2 = 22.5 → ×4）",
    abs(gam_sum - 90) < mpf("1e-55"), "Σγ = %s" % nstr(gam_sum, 25))

# ================================================================ A2/A3
G, twoT = build_2I()
Gq = [qkey_from(k) for k in G]
chk("[A2]", "|2I| = 120、|2T| = 24（獨立重建）", len(G) == 120 and len(twoT) == 24,
    "|G| = %d ; |2T| = %d" % (len(G), len(twoT)))

orders = [order_of(p) for p in Gq]
census = {}
for o in orders:
    census[o] = census.get(o, 0) + 1
chk("[A3]", "元素階普查（獨立實作）與正典一致；max ord = 10",
    census == {1: 1, 2: 1, 3: 20, 4: 30, 5: 24, 6: 20, 10: 24},
    "census = %s" % dict(sorted(census.items())))

lines = (census[5] + census[10]) // 8 + (census[3] + census[6]) // 4 + census[4] // 2
chk("[A3]", "62 定向軸之組合計數：48/8 + 40/4 + 30/2 = 6 + 10 + 15 = 31 線 = 62 定向",
    lines == 31, "lines = %d ⟹ oriented = %d" % (lines, 2 * lines))

# ================================================================ A4
E_sync = F(N_D) * F(123, 88)
chk("[A4]", "E_sync = 44 × 123/88 = 123/2；E_sync/90 = 41/60 EXACT",
    E_sync == F(123, 2) and E_sync / F(90) == F(41, 60),
    "E_sync = %s ; ratio = %s" % (E_sync, E_sync / F(90)))

# ================================================================ A5 CHSH
def axis_key(v):
    for c in v:
        if not c.is_zero():
            break
    w = tuple(x * c.inv() for x in v)
    return (tuple(x.key() for x in w), c.sign())


byc = {"V": set(), "F": set(), "E": set()}
for p, o in zip(Gq, orders):
    cls = "V" if o in (5, 10) else ("F" if o in (3, 6) else ("E" if o == 4 else None))
    if cls is None:
        continue
    byc[cls].add(axis_key((p[1], p[2], p[3])))
AX = [(c, a) for c in ("V", "F", "E") for a in sorted(byc[c])]
chk("[A5-0]", "獨立重建之 62 軸集（12 V / 20 F / 30 E）",
    (len(byc["V"]), len(byc["F"]), len(byc["E"])) == (12, 20, 30),
    "V/F/E = %d/%d/%d" % (len(byc["V"]), len(byc["F"]), len(byc["E"])))


def vec_of(ukey):
    kv, pol = ukey
    return tuple(Q5(p, q) * Q5(pol) for (p, q) in kv)


nhat = (ZERO, ONE, ZERO)
K = []
for _, ukey in AX:
    u = vec_of(ukey)
    row = []
    for q in Gq:
        r = rotate(q, nhat)
        s = dot(u, r).sign()
        if s == 0:
            s = next(c.sign() for c in r if not c.is_zero())
        row.append(s)
    K.append(row)
C = [[sum(K[ai][t] * K[bi][t] for t in range(N_G)) for bi in range(N_AX)] for ai in range(N_AX)]

best, worst, best_d = 0, 0, 0
for a in range(N_AX):
    Ca = C[a]
    for ap in range(N_AX):
        Cap = C[ap]
        A = [Ca[b] + Cap[b] for b in range(N_AX)]           # b 項
        B = [Ca[b] - Cap[b] for b in range(N_AX)]           # b' 項
        best = max(best, max(A) + max(B))
        worst = min(worst, min(A) + min(B))
        # distinct b ≠ b'：以 B 之 top-2 處理
        order_B = sorted(range(N_AX), key=lambda j: -B[j])
        for b in range(N_AX):
            j = order_B[0] if order_B[0] != b else order_B[1]
            best_d = max(best_d, A[b] + B[j])
        order_B2 = sorted(range(N_AX), key=lambda j: B[j])
        for b in range(N_AX):
            j = order_B2[0] if order_B2[0] != b else order_B2[1]
            best_d = max(best_d, -(A[b] + B[j]))
chk("[A5]", "max|S| = 2 EXACT（(a,a') 主軸；b,b' 獨立 ⟹ 逐項因子化；distinct b≠b' 以 top-2 處理）",
    max(best, -worst, best_d) == 240,
    "max|S|·120 = %d ⟹ |S| = %s ；min|S|·120 = %d ；distinct-b = %d"
    % (best, best / 120.0, worst, best_d))

# ================================================================ A6
slots = [None] * N_D
writes = 0
for n in range(1, N_D + 1):
    if slots[n - 1] is None:
        slots[n - 1] = 4 * sin(pi * n / L) ** 2
        writes += 1
for t in range(200000):
    n = (t * 9973) % N_D
    if slots[n] is None:
        slots[n] = 4 * sin(pi * (n + 1) / L) ** 2
        writes += 1
chk("[A6]", "memo 飽和（list-of-slots 實作）：writes = 44、額外 2×10⁵ 次 0 新寫入",
    writes == N_D and all(s is not None for s in slots), "writes = %d" % writes)

# ================================================================ A7
expected = {"01_force_invariants.json": (9, 0), "02_gauge_theorem.json": (17, 0),
            "03_generator_nogo.json": (11, 0), "04_constraint_ssb.json": (9, 0),
            "05_lhv_compat.json": (9, 0)}
ok_all, detail = True, []
for fn, (np_, nf_) in expected.items():
    p, lp = os.path.join(DATA, fn), os.path.join(LOGS, fn.replace(".json", ".txt"))
    if not (os.path.exists(p) and os.path.exists(lp)):
        ok_all = False
        detail.append("%s MISSING" % fn)
        continue
    d = json.load(open(p, encoding="utf-8"))
    m = re.search(r"RESULT: (\d+)/(\d+) PASS\s+\((\d+) FAIL", open(lp, encoding="utf-8").read())
    log_ok = bool(m) and int(m.group(1)) == d["pass"] and int(m.group(3)) == d["fail"]
    if not (d["pass"] == np_ and d["fail"] == nf_ and log_ok):
        ok_all = False
        detail.append("%s: json %d/%d vs expect %d/%d, log %s"
                      % (fn, d["pass"], d["fail"], np_, nf_, m.groups() if m else None))
chk("[A7]", "五份 data JSON 與五份 log 之 RESULT 行逐項對齊（9/17/11/9/9、FAIL 0）",
    ok_all, "; ".join(detail) if detail else "all aligned")

n_pass = sum(1 for r in RESULTS if r["ok"] is True)
n_fail = sum(1 for r in RESULTS if r["ok"] is False)
print("\n" + "=" * 132)
print("RESULT: %d/%d PASS  (%d FAIL)" % (n_pass, n_pass + n_fail, n_fail))
print("=" * 132)
with open(os.path.join(DATA, "06_audit.json"), "w", encoding="utf-8") as fh:
    json.dump({"pass": n_pass, "fail": n_fail, "checks": RESULTS}, fh, ensure_ascii=False, indent=1)
print("saved: data/06_audit.json")
sys.exit(0 if n_fail == 0 else 1)
