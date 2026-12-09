#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
M36 scripts/08 — 成本會計對應（回 M40；收案後 append，唔改任何已凍結結論）

跑前凍結（判準）：
  K1  C(R8) = Σ_{k∈R8} log₂[M(M−1)/E_k]；C(R9) 同（加 s/d）；任一 E=0 ⟹ C = ∞
  K2  無資訊上限 = |R|·log₂[M(M−1)]
  K3  指派成本：log₂C(M,9)（無序子集）／log₂P(M,9)（有序位置）
  K4  一致性不等式：C(R9) ≤ log₂P(M,9)（判別 ≤ 命名全部態）
  K5  M40 三數（按其定義獨立重算）：log₂504、log₂ ⁴⁴P₉、9·log₂81
  K6  稀疏區：C0（M=1496）有 E=0 ⟹ C=∞（與 M40 之載體同區，故不可比）
  K7  巧合檢查：sum(三數) 與 C 之差 —— 只可報為巧合，不得升格
自審：
  S1  C(R8)+Σ_{R8}log₂E_k == 8·log₂[M(M−1)]（會計恆等，殘差 ≤1e−9）
  S2  log₂P(M,9) − log₂C(M,9) == log₂9!（18.4691）
執行：/usr/bin/python3 scripts/08_cost_accounting.py
輸出：data/08_cost_accounting.json、logs/08.txt
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")

R8 = ["t/u", "tau/e", "b/u", "c/u", "mu/e", "b/s", "tau/mu", "t/c"]
R9 = R8 + ["s/d"]

checks = []


def chk(cid, cond, detail):
    checks.append({"id": cid, "pass": bool(cond), "detail": detail})
    print(f"  [{'PASS' if cond else 'FAIL'}] {cid}: {detail}")


def main():
    print("=" * 92)
    print("M36 scripts/08 — 成本會計對應（111.3925 bit vs M40 三條下界）")
    print("=" * 92)
    d6 = json.load(open(os.path.join(DATA, "06_posthoc_mixed.json"), encoding="utf-8"))["out"]["C13"]
    d2 = json.load(open(os.path.join(DATA, "02_achievability.json"), encoding="utf-8"))["out"]["C0"]
    M = d6["M"]
    rows = {r["ratio"]: r for r in d6["rows"]}

    def C(keys):
        tot = 0.0
        for k in keys:
            E = rows[k]["E"]
            if E <= 0:
                return float("inf")
            tot += math.log2(M * (M - 1) / E)
        return tot

    c8, c9 = C(R8), C(R9)
    cap = 8 * math.log2(M * (M - 1))
    lc = math.log2(math.comb(M, 9))
    lp = sum(math.log2(M - i) for i in range(9))
    print(f"\n[M {M}]  C(R8) = {c8:.4f}｜C(R9) = {c9:.4f}｜上限 = {cap:.4f}")
    print(f"        log₂C(M,9) = {lc:.4f}｜log₂P(M,9) = {lp:.4f}")

    b1 = math.log2(504)
    bP = sum(math.log2(44 - i) for i in range(9))
    bphi = 9 * math.log2(81)
    print(f"[M40] B1 = log₂504 = {b1:.4f}｜⁴⁴P₉ = {bP:.4f}｜9log₂81 = {bphi:.4f}")
    s3 = b1 + bP + bphi
    print(f"      sum(三數) = {s3:.4f}｜C/sum = {c9/s3:.4f}")

    chk("K1", abs(c9 - 111.3925) < 5e-4 and abs(c8 - 103.0716) < 5e-4,
        f"C(R8)={c8:.4f}（記錄 103.0716）｜C(R9)={c9:.4f}（記錄 111.3925）")
    chk("K4", c9 <= lp, f"C={c9:.4f} ≤ log₂P(M,9)={lp:.4f}")
    chk("K5", abs(b1 - 8.9773) < 5e-4 and abs(bP - 47.8702) < 5e-4 and abs(bphi - 57.0587) < 5e-4,
        f"{b1:.4f}／{bP:.4f}／{bphi:.4f}（M40 docs/08 記載 8.9773／47.8702／57.0587）")
    e0 = [r["ratio"] for r in d2["rows"] if r["E"] == 0]
    chk("K6", len(e0) > 0, f"C0（M=1496）E=0 之比 = {e0} ⟹ C=∞")
    chk("K7", abs(c9 / s3 - 1) < 0.05,
        f"sum={s3:.4f} 與 C={c9:.4f} 差 {abs(c9/s3-1)*100:.2f}%（巧合，非恆等）")

    resid = c8 + sum(math.log2(rows[k]["E"]) for k in R8) - cap
    chk("S1", abs(resid) < 1e-9, f"會計恆等殘差 = {resid:.2e}")
    chk("S2", abs((lp - lc) - math.log2(math.factorial(9))) < 1e-9,
        f"log₂P−log₂C = {lp-lc:.4f} = log₂9! = {math.log2(math.factorial(9)):.4f}")

    npass = sum(1 for c in checks if c["pass"])
    print(f"\nRESULT {npass}/{len(checks)} PASS")
    out = {"script": "08_cost_accounting.py", "M": M,
           "C_R8": c8, "C_R9": c9, "cap_8log2": cap, "log2C": lc, "log2P": lp,
           "M40": {"B1_log2_504": b1, "P44_9": bP, "phi_family": bphi, "sum": s3,
                   "C_over_sum": c9 / s3},
           "sparse_C0_E0": e0, "resid_identity": resid,
           "checks": checks, "n_pass": npass, "n_total": len(checks),
           "verdict": "PASS" if npass == len(checks) else "FAIL"}
    json.dump(out, open(os.path.join(DATA, "08_cost_accounting.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    print("[OUT] data/08_cost_accounting.json")
    sys.exit(0 if npass == len(checks) else 1)


if __name__ == "__main__":
    main()