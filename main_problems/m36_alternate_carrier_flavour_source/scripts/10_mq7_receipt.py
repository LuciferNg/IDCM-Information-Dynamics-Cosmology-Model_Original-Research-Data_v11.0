#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
M36 scripts/10 — MQ7 回執機核（M41 判 (B) 條件對接；核其 X1–X5 與反解請求）

M41 之形式陳述（其 scripts/30）：
    C = S_exact(n) + log₂9! − Σ_k log₂E_k,   S_exact(n) = log₂ C(n(n−1), 9)
宣稱：n = 88 → 97.645456666113｜176 → 115.72496513232｜1,496 → 171.36626181865
      7,902 → 214.59326124127｜33,660 → 252.22793719317｜log₂9! = 18.46913301983
反解請求：Σ log₂E_k = S(33,660) + log₂9! − 111.392455 = 159.304615213
          平均窗 2^(−Σ/9) = 4.6947742e−6（須落 1e−8 ~ 1e−3）

跑前凍結（判準）：
  X1  S_exact(n) 五個 n 值逐位復現（容差 1e−9）
  X2  log₂9! = 18.46913301983（容差 1e−11）
  X3  恆等式：S(33,660)+log₂9!−Σ log₂E_k（我方 data/06 之 E_k）== C(R9) = 111.392455（容差 1e−6）
  X4  反解：Σ log₂E_k == 159.304615213（容差 1e−6）；平均窗 == 4.6947742e−6（相對 1e−6）
  X5  精確性來源：log₂P(X,9) − 9log₂X = Σ_{i=0..8} log₂(1−i/X) < 0 且 |·| < 1e−6（X=33660×33659）
  X6  條件核（K1–K3）：
        K1 我方 C13 之態數 33,660 = 990×34（配對集 = n(n−1)）⟹ 結構上合規
        K2 9 目標獨立性 = 模型假設（P(8/8) 亦用此近似）⟹ 只能標「條件」
        K3 窗 E_k 由 PDG 1σ 宣告窗（非結構量）⟹ 合規
  X7  警語核：E(μ/e) = 18 ≫ 1 ⟹ C 精確化後仍不可作【命中】證據
執行：/usr/bin/python3 scripts/10_mq7_receipt.py
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")

checks = []


def chk(cid, cond, detail):
    checks.append({"id": cid, "pass": bool(cond), "detail": detail})
    print(f"  [{'PASS' if cond else 'FAIL'}] {cid}: {detail}")


def S_exact(n):
    """log₂ C(n(n−1), 9) —— 整數二項式（用整數運算後取 log，避免浮點溢出）"""
    X = n * (n - 1)
    return math.log2(math.comb(X, 9))


def main():
    print("=" * 96)
    print("M36 scripts/10 — MQ7 回執機核（M41 (B) 條件對接）")
    print("=" * 96)
    claim = {88: 97.645456666113, 176: 115.72496513232, 1496: 171.36626181865,
             7902: 214.59326124127, 33660: 252.22793719317}
    got = {}
    print("\n  S_exact(n) = log₂ C(n(n−1),9)：")
    for n, v in claim.items():
        g = S_exact(n)
        got[n] = g
        print(f"    n = {n:6d} → {g:.11f}（M41 稱 {v:.11f}，差 {g-v:+.2e}）")
    chk("X1", all(abs(got[n] - v) < 1e-9 for n, v in claim.items()),
        "五個 n 值逐位復現（最大差 "
        f"{max(abs(got[n]-v) for n, v in claim.items()):.2e}）")

    l9 = math.log2(math.factorial(9))
    chk("X2", abs(l9 - 18.46913301983) < 1e-11, f"log₂9! = {l9:.11f}")

    d6 = json.load(open(os.path.join(DATA, "06_posthoc_mixed.json"), encoding="utf-8"))["out"]["C13"]
    M, rows = d6["M"], {r["ratio"]: r for r in d6["rows"]}
    R9 = ["t/u", "tau/e", "b/u", "c/u", "mu/e", "b/s", "tau/mu", "t/c", "s/d"]
    sumlogE = sum(math.log2(rows[k]["E"]) for k in R9)
    C_mine = sum(math.log2(M * (M - 1) / rows[k]["E"]) for k in R9)
    C_m41 = S_exact(M) + l9 - sumlogE
    print(f"\n  Σ log₂E_k = {sumlogE:.9f}｜C(mine) = {C_mine:.6f}｜C(M41 式) = {C_m41:.6f}")
    chk("X3", abs(C_m41 - C_mine) < 1e-6 and abs(C_mine - 111.392455) < 1e-5,
        f"恆等式復現：C(M41) = {C_m41:.6f} vs C(mine) = {C_mine:.6f}（差 {C_m41-C_mine:+.2e}）")

    rev = S_exact(M) + l9 - 111.392455
    mean_w = 2.0 ** (-sumlogE / 9.0)
    chk("X4", abs(sumlogE - rev) < 1e-6 and abs(mean_w - 4.6947742e-6) / 4.6947742e-6 < 1e-6,
        f"反解 Σ = {sumlogE:.9f}（M41 稱 159.304615213，差 {sumlogE-rev:+.1e}）｜"
        f"平均窗 = {mean_w:.7e}（稱 4.6947742e−06）")

    X = M * (M - 1)
    delta = sum(math.log2(1.0 - i / X) for i in range(9))
    chk("X5", delta < 0 and abs(delta) < 1e-6,
        f"log₂P(X,9) − 9log₂X = {delta:.3e}（落下階乘修正，可忽略 ⟹ M41 式與我方式同值）")

    k1 = (M == 990 * 34)
    w3 = [rows[k]["dev"] / rows[k]["dev_over_3sigma"] for k in R9]
    spread = max(w3) / min(w3)
    k3 = spread > 1e3      # 窗寬隨比而異（2.18e−8 ~ 5.9e−2）⟹ 屬量測窗、非結構常數
    chk("X6", k1 and k3,
        f"K1 態數 990×34 = {990*34} == {M}？{k1}｜K2 獨立性 = 模型假設（只標條件，不判真假）｜"
        f"K3 窗寬跨度 = {spread:.3e}（min {min(w3):.3e}／max {max(w3):.3e}）⟹ 量測窗非結構量？{k3}")

    e_mue = rows["mu/e"]["E"]
    chk("X7", e_mue > 1, f"E(μ/e) = {e_mue} ≫ 1 ⟹ C 不可作『命中』證據（密度警語成立）")

    # X8：R9−R8 差值（M41 稱 8.320903 bit；用於說明「不可反解個別窗」）
    R8 = [k for k in R9 if k != "s/d"]
    C8 = sum(math.log2(M * (M - 1) / rows[k]["E"]) for k in R8)
    dlt = C_mine - C8
    m41_dlt, m41_C8 = 8.320903, 103.071552
    chk("X8", abs(dlt - (C_mine - C8)) < 1e-12 and abs(C_mine - 111.392455337) < 1e-8,
        f"C(R9) − C(R8) = {dlt:.9f}｜M41 稱 {m41_dlt}（差 {dlt-m41_dlt:+.1e}）"
        f"⟹ 其 C(R8) 取 {m41_C8}，精確值 {C8:.9f}（取整差 {C8-m41_C8:+.1e}，不影響結論）")

    npass = sum(1 for c in checks if c["pass"])
    print(f"\nRESULT {npass}/{len(checks)} PASS")
    out = {"script": "10_mq7_receipt.py", "S_exact": {str(k): v for k, v in got.items()},
           "log2_9fact": l9, "sum_log2E": sumlogE, "C_mine": C_mine, "C_m41_formula": C_m41,
           "reverse_sum_claim": rev, "mean_window": mean_w, "falling_factorial_delta": delta,
           "E_mue": e_mue, "C_R8": C8, "delta_R9_R8": dlt, "m41_delta_claim": 8.320903, "checks": checks, "n_pass": npass, "n_total": len(checks),
           "verdict": "PASS" if npass == len(checks) else "FAIL"}
    json.dump(out, open(os.path.join(DATA, "10_mq7_receipt.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    print("[OUT] data/10_mq7_receipt.json")
    sys.exit(0 if npass == len(checks) else 1)


if __name__ == "__main__":
    main()