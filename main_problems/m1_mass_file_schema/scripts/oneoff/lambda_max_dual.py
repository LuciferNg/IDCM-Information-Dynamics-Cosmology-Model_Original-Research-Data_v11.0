#!/usr/bin/env python3
"""對偶形：λ_max(k) = γ₄₄ + Σ_{j<k} γ_{44−j} —— 生產 data/40_lambda_max_dual.json

恆等式
    λ_max(k) := 4k − Σ_{j=1}^{k−1} γ_j（支撐 k 之二值最大化）
    由鏡像 γ_{44−j} = 4 − γ_j（docs/28）：
        4k − Σ_{j<k}γ_j = 4 + Σ_{j<k}(4 − γ_j) = **γ₄₄ + Σ_{j<k} γ_{44−j}**
    推論：λ_max(44) = 4·44 − (Σγ − γ₄₄) = 176 − 86 = 90 = Σγ（自洽）
"""
import json
import os

from mpmath import mp, mpf, sin, pi, nstr

mp.dps = 40
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE) if os.path.basename(HERE) == "oneoff" else HERE
if not os.path.isdir(os.path.join(ROOT, "data")):
    ROOT = os.path.dirname(ROOT)

ND = 44
G = [4 * sin(pi * mpf(n) / 88) ** 2 for n in range(1, ND + 1)]
GMAX = G[ND - 1]
chk = []


def C(name, ok, detail=""):
    chk.append({"name": name, "ok": bool(ok), "detail": detail})


rows = []
worst = mpf(0)
for k in range(1, ND + 1):
    lam = 4 * k - sum(G[j - 1] for j in range(1, k))
    dual = GMAX + sum(G[ND - j - 1] for j in range(1, k))       # γ₄₄ + Σ_{j<k} γ_{44−j}
    d = abs(lam - dual)
    worst = max(worst, d)
    rows.append({"k": k, "lambda_max": nstr(lam, 16), "dual": nstr(dual, 16), "diff": nstr(d, 3)})

C("★ 對偶形對 k = 1…44 全部成立（max 差 < 1e−35）", worst < mpf("1e-35"), f"max |diff| = {nstr(worst, 4)}")
C("λ_max(44) = 90 = Σγ（自洽校驗）",
  abs(4 * ND - sum(G[j - 1] for j in range(1, ND)) - sum(G)) < mpf("1e-30"),
  f"λ_max(44) = {nstr(4*ND - sum(G[j-1] for j in range(1,ND)), 14)}｜Σγ = {nstr(sum(G), 14)}")
C("λ_max 單調遞增", all(mpf(rows[i]["lambda_max"]) < mpf(rows[i + 1]["lambda_max"]) for i in range(ND - 1)), "")

out = {
    "kind": "lambda_max_dual_identity",
    "identity": "λ_max(k) = 4k − Σ_{j<k}γ_j = γ₄₄ + Σ_{j<k} γ_{44−j}（鏡像 γ_{44−j} = 4 − γ_j）",
    "corollary": "λ_max(44) = 90 = Σγ",
    "rows": rows,
    "max_diff": nstr(worst, 4),
    "checks": chk,
    "n_pass": sum(1 for c in chk if c["ok"]),
    "n_total": len(chk),
    "n_fail": sum(1 for c in chk if not c["ok"]),
}
with open(os.path.join(ROOT, "data", "40_lambda_max_dual.json"), "w", encoding="utf-8") as fh:
    json.dump(out, fh, ensure_ascii=False, indent=1)

print("[INFO] λ_max(k) 之對偶形（抽樣）")
for r in rows:
    if r["k"] in (1, 2, 4, 8, 13, 19, 20, 38, 44):
        print(f"  k={r['k']:2d}｜λ_max = {r['lambda_max']:>20s}｜對偶 = {r['dual']:>20s}｜差 {r['diff']}")
print("")
for c in chk:
    print(("PASS  " if c["ok"] else "FAIL  ") + c["name"] + (f"  [{c['detail']}]" if c["detail"] else ""))
print(f"RESULT {out['n_pass']}/{out['n_total']} PASS")
raise SystemExit(0 if out["n_fail"] == 0 else 1)
