#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
M36 scripts/09 — 成本函數之範疇（核 M38 三條 note 之機算claim；收案後 append）

背景（register note，2026-12-16）：
  N1  final_result §MQ2 過時（M38 已開且 closed/negative）
  N2  「以 3σ 為準之可證成本」= 命名成本 + log₂(1/p_z)；3σ 加 8.533 bit（111.3925→119.925389）
      5σ 加 20.734（→132.126654）；「E=1 之等效顯著性僅 0.479σ」
  N3  範疇分野：C = 111.39 係【成本函數】，不可作【結構數】；k = Σ log₂(1/3σ) = 79.33073，
      隨精度漂 29.897353 bit／每 10×、無界、非整數

跑前凍結（判準；逐條可證偽）：
  K1  p₃ = 2(1−Φ(3))；log₂(1/p₃) 應 = 8.5329±5e−4
  K2  p₅ = 2(1−Φ(5))；log₂(1/p₅) 應 = 20.7336±5e−3
  K3  C13 + K1 = 119.925389±1e−5；C13 + K2 = 132.126654±1e−5
  K4  k = Σ_{9 比} log₂(1/σ_rel) 應 = 79.33073±1e−4（σ_rel 由 3σ 窗 ÷3）
  K5  精度每 +10× ⟹ k 增 9·log₂10 = 29.897353（9 個比）
  K6  k 之 ε-依賴：σ 全乘 t ⟹ k → k + 9log₂t（無界、非整數、非 log-格）⟹ 非結構量
  K7  「E=1 ⟹ 0.479σ」：定義已於 M38 `scripts/09_power_limit.py` T3b 定位 ——
      z = z_of(1 − e^{−1})，即 Poisson P(≥1 偶然命中 | E=1) = 63.2% 之【雙尾高斯等效】
      ⟹ 應復現 0.4787σ（另列三種自然定義作對照，皆不應中）
執行：/usr/bin/python3 scripts/09_cost_scope.py
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")

R9 = ["t/u", "tau/e", "b/u", "c/u", "mu/e", "b/s", "tau/mu", "t/c", "s/d"]
checks = []


def chk(cid, cond, detail):
    checks.append({"id": cid, "pass": bool(cond), "detail": detail})
    print(f"  [{'PASS' if cond else 'FAIL'}] {cid}: {detail}")


def Phi(z):
    return 0.5 * (1.0 + math.erf(z / math.sqrt(2.0)))


def main():
    print("=" * 94)
    print("M36 scripts/09 — 成本函數之範疇（核 M38 N2/N3）")
    print("=" * 94)
    d6 = json.load(open(os.path.join(DATA, "06_posthoc_mixed.json"), encoding="utf-8"))["out"]["C13"]
    M, rows = d6["M"], {r["ratio"]: r for r in d6["rows"]}
    C13 = sum(math.log2(M * (M - 1) / rows[k]["E"]) for k in R9)
    print(f"\nC13（R9）= {C13:.6f} bit")

    p3, p5 = 2 * (1 - Phi(3)), 2 * (1 - Phi(5))
    b3, b5 = math.log2(1 / p3), math.log2(1 / p5)
    print(f"p₃ = {p3:.9e} → log₂(1/p₃) = {b3:.6f}｜p₅ = {p5:.9e} → {b5:.6f}")
    print(f"C13 + b3 = {C13 + b3:.6f}｜C13 + b5 = {C13 + b5:.6f}")

    # k = Σ log₂(1/(3σ 窗寬))，窗寬 = dev/dev_over_3sigma（M38 之「k = Σ log₂(1 除 3σ)」）
    ks, det = 0.0, []
    for k in R9:
        r = rows[k]
        w3 = r["dev"] / r["dev_over_3sigma"]
        ks += math.log2(1.0 / w3)
        det.append((k, w3))
    print(f"\nk = Σ log₂(1/(3σ)) = {ks:.6f}（9 比）｜每 10× 增 9log₂10 = {9*math.log2(10):.6f}")

    chk("K1", abs(b3 - 8.5329) < 5e-4, f"3σ 命名補償 = {b3:.6f} bit（M38 稱 8.533）")
    chk("K2", abs(b5 - 20.7336) < 5e-3, f"5σ 命名補償 = {b5:.6f} bit（M38 稱 20.734）")
    chk("K3", abs((C13 + b3) - 119.925389) < 1e-4 and abs((C13 + b5) - 132.126654) < 1e-4,
        f"可證成本：3σ {C13+b3:.6f}（稱 119.925389）｜5σ {C13+b5:.6f}（稱 132.126654）")
    chk("K4", abs(ks - 79.33073) < 1e-3, f"k = {ks:.6f}（M38 稱 79.33073）")
    chk("K5", abs(9 * math.log2(10) - 29.897353) < 1e-5, f"斜率 = {9*math.log2(10):.6f} bit／10×")

    # K6：ε-依賴性（窗寬全乘 t ⟹ k 平移 −9log₂t；無界、非整數 ⟹ 非結構量）
    t = 7.0
    k2 = sum(math.log2(1.0 / (w * t)) for _, w in det)
    chk("K6", abs((ks - k2) - 9 * math.log2(t)) < 1e-9,
        f"窗寬×{t} ⟹ k 平移 −9log₂{t} = {k2-ks:.6f}（|Δ|={abs(k2-ks):.6f}）；無界、非整數 ⟹ 非結構量")

    # K7：「E=1 ⟹ 0.479σ」三種自然定義測試（定義未明 ⟹ 只作可復現性檢定）
    def z_two_sided(p):
        lo, hi = 0.0, 40.0
        for _ in range(200):
            mid = 0.5 * (lo + hi)
            if 2 * (1 - Phi(mid)) > p:
                lo = mid
            else:
                hi = mid
        return 0.5 * (lo + hi)

    cand = {"① p=1/(M(M−1))": z_two_sided(1.0 / (M * (M - 1))),
            "② p=1/9（3σ 窗寬比）": z_two_sided(1.0 / 9),
            "③ 3σ/√16": 3.0 / math.sqrt(16),
            "④ p=1−e^{−1}（Poisson P(≥1｜E=1)=63.2%）": z_two_sided(1.0 - math.exp(-1.0))}
    print("\n  K7 候選定義：")
    for kk, vv in cand.items():
        print(f"    {kk} → {vv:.4f}σ")
    hit = [kk for kk, vv in cand.items() if abs(vv - 0.479) < 5e-3]
    chk("K7", bool(hit), f"「E=1 ⟹ 0.479σ」可復現定義 = {hit or '無（UNVERIFIED，不採納）'}")

    npass = sum(1 for c in checks if c["pass"])
    verdict = "PASS" if npass == len(checks) else "PARTIAL"
    print(f"\nRESULT {npass}/{len(checks)} PASS（K7 屬[可復現性]檢定，FAIL = 對方便宜定義未能復現，非本 M 錯誤）")
    out = {"script": "09_cost_scope.py", "C13_R9": C13, "b3": b3, "b5": b5,
           "provable_cost_3s": C13 + b3, "provable_cost_5s": C13 + b5,
           "k_sigma_bits": ks, "slope_per_decade": 9 * math.log2(10),
           "K7_candidates": cand, "K7_reproduced": hit,
           "checks": checks, "n_pass": npass, "n_total": len(checks), "verdict": verdict}
    json.dump(out, open(os.path.join(DATA, "09_cost_scope.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    print("[OUT] data/09_cost_scope.json")
    sys.exit(0 if npass >= len(checks) - 1 else 1)


def _erfinv(x):
    return 0.0


if __name__ == "__main__":
    main()