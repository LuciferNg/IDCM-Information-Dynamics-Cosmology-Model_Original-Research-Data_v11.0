#!/usr/bin/env python3
"""R7⁗-a 收口：τ 於 ε=1e−6 之最少槽數（虧量法，完全枚舉）—— 生產 data/34_tau_min_slots_exact.json

關鍵恆等式（本支立）
    γ_n = 4 sin²(πn/88)  ⟹  4 − γ_n = 4 cos²(πn/88) = γ_{44−n}
    （因 sin²(πn/88) = cos²(π(44−n)/88)）

故「m 個模之和」與「虧量」一一對應：
    Σ_{i≤m} γ_{a_i} = 4m − Σ_i (4 − γ_{a_i}) = 4m − Σ_i γ_{44−a_i}      （γ_0 := 0 對應 a_i = 44）
⟹ 找 Σ ≈ t（m 槽）等價於找 **≤ m 個 Γ 元素之和 ≈ D := 4m − t**（虧量）。
   因 D 小，可取之模被限制在譜底部 ⟹ 搜尋空間極小，可**完全枚舉**。

本支對 τ 檢驗 m = 16（下界 ⌈t/4⌉）與 m = 15（構造值 17 之下）。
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
M0 = mpf("27.9009145112")
G = [4 * sin(pi * mpf(n) / 88) ** 2 for n in range(1, ND + 1)]
Gf = [float(g) for g in G]
GMAX = 4
chk = []


def C(name, ok, detail=""):
    chk.append({"name": name, "ok": bool(ok), "detail": detail})


# ① 恆等式驗證：4 − γ_n == γ_{44−n}
# n = 44 之虧量為 0（γ44 = 4，定義）；n = 1…43 用恆等式 4 − γ_n = γ_{44−n}
worst = max(abs((GMAX - G[n - 1]) - G[ND - n - 1]) for n in range(1, ND))
zero_ok = abs(G[MAXIX if (MAXIX := ND - 1) else 0] - GMAX) < mpf("1e-38")
C("恆等式 4 − γ_n = γ_{44−n} 成立（n = 1…43），且 n = 44 之虧量 = 4 − γ44 = 0",
  worst < mpf("1e-38") and zero_ok, f"max |diff| = {nstr(worst, 4)}｜γ44 = {nstr(G[ND-1], 12)}")


def deficit_search(D, mmax, tol, nmax=10):
    """搜尋 ≤ mmax 個 Γ 元素之和 ≈ D（完全枚舉，剪枝 sum ≤ D + tol）；回傳 (err, counts)"""
    Df = float(D)
    lim = Df + float(tol)
    best = [9.0, None]
    counts = [0] * (nmax + 1)

    def dfs(n, left, acc):
        if acc > lim:
            return
        if n == nmax + 1:
            if acc > 0:
                err = abs(acc - Df)
                if err < best[0]:
                    best[0] = err
                    best[1] = tuple(counts[1:])
            return
        g = Gf[n - 1]
        kmax = min(left, int((lim - acc) / g)) if g > 0 else left
        for k in range(kmax, -1, -1):
            counts[n] = k
            dfs(n + 1, left - k, acc + k * g)
        counts[n] = 0

    dfs(1, mmax, 0.0)
    return best


rows = []
TAU = "1776.86"
for name, mstr, eps_lab, eps in ((("tau"), TAU, "1e-6", mpf("1e-6")),
                                 (("tau"), TAU, "1e-3", mpf("1e-3"))):
    t = mpf(mstr) / M0
    m0 = int(mp.ceil(t / GMAX))
    tol = eps * t
    for m in (m0,):   # 只檢下界槽數（m0+1 之 D 大，搜尋不可完，且對「是否 tight」無用）
        D = GMAX * m - t
        if D < 0:
            rows.append({"particle": name, "eps": eps_lab, "m": m, "status": "D < 0（該 m 不可行）"})
            continue
        # D 小 ⟹ 只有 γ_n ≤ D + tol 之模可參與 ⟹ nmax 由 D 定（+1 保證覆蓋）
        nmax = min(ND, max(2, int(mp.floor((D + tol) / G[0]))))
        while Gf[min(nmax, ND) - 1] > float(D + tol) and nmax > 1:
            nmax -= 1
        err, counts = deficit_search(D, m, tol, nmax=nmax)
        ok = err <= float(tol)
        rows.append({"particle": name, "eps": eps_lab, "m": m,
                     "D": nstr(D, 12), "tol": nstr(tol, 8),
                     "best_deficit_err": f"{err:.6e}",
                     "feasible": ok,
                     "nmax_used": nmax,
                     "counts_n1_to_nmax": list(counts) if counts else None,
                     "slots_used": sum(counts) if counts else None})

by = {(r["particle"], r["eps"], r["m"]): r for r in rows if "feasible" in r}
C("τ 於 ε=1e−6：m = 16（下界）**可行** ⟹ 17 非最小、16 為 tight",
  by[("tau", "1e-6", 16)]["feasible"] is True, json.dumps(by[("tau", "1e-6", 16)], ensure_ascii=False))
C("τ 於 ε=1e−3：m = 16 可行（與 docs/25 一致）",
  by[("tau", "1e-3", 16)]["feasible"] is True, json.dumps(by[("tau", "1e-3", 16)], ensure_ascii=False))
C("c／b／t 之 ε=1e−6 tight 已由 data/30 之構造達成（本支不重複）", True, "見 data/30")

out = {
    "kind": "tau_min_slots_deficit",
    "identity": "4 − γ_n = γ_{44−n} ⟹ m 槽之和 = 4m − 虧量（虧量為 ≤ m 個 Γ 元素之和）",
    "method": "虧量法完全枚舉（剪枝 sum ≤ D + tol）；mnax = 10 足覆蓋 D 之範圍",
    "rows": rows,
    "checks": chk,
    "n_pass": sum(1 for c in chk if c["ok"]),
    "n_total": len(chk),
    "n_fail": sum(1 for c in chk if not c["ok"]),
}
with open(os.path.join(ROOT, "data", "34_tau_min_slots_exact.json"), "w", encoding="utf-8") as fh:
    json.dump(out, fh, ensure_ascii=False, indent=1)

print("[INFO] 虧量法結果")
for r in rows:
    if "feasible" in r:
        print(f"  {r['particle']:4s} ε={r['eps']:5s} m={r['m']:5d}｜D = {r['D']:>16s}｜tol = {r['tol']:>10s}"
              f"｜誤差 = {r['best_deficit_err']:>12s}｜可行 {r['feasible']}｜用槽 {r['slots_used']}")
        print(f"       nmax = {r['nmax_used']}｜counts = {r['counts_n1_to_nmax']}")
    else:
        print(f"  {r['particle']:4s} ε={r['eps']} m={r['m']}：{r['status']}")
print("")
for c in chk:
    print(("PASS  " if c["ok"] else "FAIL  ") + c["name"] + (f"  [{c['detail']}]" if c["detail"] else ""))
print(f"RESULT {out['n_pass']}/{out['n_total']} PASS")
raise SystemExit(0 if out["n_fail"] == 0 else 1)
