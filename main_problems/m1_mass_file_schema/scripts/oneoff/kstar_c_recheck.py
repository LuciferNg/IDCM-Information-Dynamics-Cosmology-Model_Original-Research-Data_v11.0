#!/usr/bin/env python3
"""M19 回執核：c 之 k*(ε) 曲線重算（虧量法，完全枚舉）—— data/51_kstar_c_recheck.json

M19 之指證
    c 於 k = 12 有解：modes {33,…,44}，Σγ = λ_max(12) = 45.5056504706
    t_c = 45.5182204598 ⟹ 相對距 2.7615e−4 < 1e−3 ⟹ k*(c, 1e−3) 應為 12

虧量法
    Σ = 4k − D，D = Σ_{a∈S} d_a，d_a := γ_{44−a}（a = 1…43）、d_44 := 0（因 γ₄₄ = 4）
    ⟹ 最小化 |Σ − t| ⟺ D 取近 4k − t；D 之 k-子和為有限組合 ⟹ 排序界剪枝完全枚舉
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
G = {n: 4 * sin(pi * mpf(n) / 88) ** 2 for n in range(1, ND + 1)}      # 1-based n
D = {n: (G[ND - n] if n < ND else mpf(0)) for n in G}                  # d_a（a = 44 ⟹ 0）
ORDER = sorted(G, key=lambda n: D[n])                                  # 按 d 升冪
PRE = [mpf(0)]
for n in ORDER:
    PRE.append(PRE[-1] + D[n])
M0 = mpf("27.9009145112")
MASS = {"c": mpf("1270.0"), "tau": mpf("1776.86"), "s": mpf("93.4")}
chk = []


def C(name, ok, detail=""):
    chk.append({"name": name, "ok": bool(ok), "detail": detail})


def best_k(t, k):
    """min |Σ − t| 於 |S| = k；回傳 (rel, modes)"""
    Dstar = 4 * k - t
    init = sum(D[n] for n in ORDER[:k])
    best = [max(abs(init - Dstar), mpf("1e-30")) * 2, None]
    chosen = []

    def dfs(start, left, acc):
        if left == 0:
            gap = abs(acc - Dstar)
            if gap < best[0]:
                best[0] = gap
                best[1] = sorted(chosen)
            return
        if start + left > ND:
            return
        dmin = acc + (PRE[start + left] - PRE[start])
        if dmin - Dstar >= best[0]:
            return
        if acc - Dstar >= best[0]:
            return
        for i in range(start, ND - left + 1):
            chosen.append(ORDER[i])
            dfs(i + 1, left - 1, acc + D[ORDER[i]])
            chosen.pop()

    dfs(0, k, mpf(0))
    return best[0] / t, sorted(best[1])


t_c = MASS["c"] / M0
rows = {}
print(f"[INFO] t_c = {nstr(t_c, 16)}")
for k in range(10, 17):
    rel, modes = best_k(t_c, k)
    sig = 4 * k - sum(D[m] for m in modes)
    rows[k] = {"rel": rel, "modes": modes, "sum": sig}
    ms = str(modes) if len(modes) <= 8 else f"{modes[:4]}…{modes[-2:]}"
    print(f"  k = {k:2d}｜rel = {nstr(rel, 10)}｜Σ = {nstr(sig, 14)}｜modes = {ms}")

k_star = {}
for eps in ("1e-2", "1e-3", "1e-4", "1e-5", "1e-6", "1e-7", "1e-8"):
    e = mpf(eps)
    ks = [k for k in sorted(rows) if rows[k]["rel"] <= e]
    k_star[eps] = ks[0] if ks else None
print(f"[INFO] k*(c, ε) = {k_star}")

C("★ k*(c, 1e−3) = 12（M19 指證成立）", k_star["1e-3"] == 12, f"k*(1e−3) = {k_star['1e-3']}")
C("k = 12 之最佳模集 = {33,…,44}（上段連續十二模），Σ = λ_max(12)",
  rows[12]["modes"] == list(range(33, 45)),
  f"modes = {rows[12]['modes']}｜Σ = {nstr(rows[12]['sum'], 14)}")
C("k = 12 之 rel 落 (1e−4, 1e−3) ⟹ 13 只在 ε ≤ 2.76e−4 起",
  mpf("1e-4") < rows[12]["rel"] < mpf("1e-3"), nstr(rows[12]["rel"], 10))
C("k*(c, 1e−4) = 13", k_star["1e-4"] == 13, str(k_star["1e-4"]))

xs = {}
for name, kk in (("tau", 19), ("s", 6)):
    t = MASS[name] / M0
    rel, modes = best_k(t, kk)
    xs[name] = {"t": nstr(t, 14), "k": kk, "abs": nstr(rel * t, 10), "rel": nstr(rel, 10),
                "modes": modes}
    print(f"[INFO] {name}: t = {nstr(t, 14)}｜k = {kk}｜abs = {nstr(rel * t, 10)}｜rel = {nstr(rel, 10)}")

out = {
    "kind": "kstar_c_recheck",
    "issue": "M19 指 c 於 k = 12 於 ε = 1e−3 有解 ⟹ 本 M docs/24 之 c 曲線須下修",
    "method": "虧量法（Σ = 4k − D，d_a = γ_{44−a}）＋ 排序界剪枝完全枚舉",
    "inputs": {"M0": nstr(M0, 14), "m_c": str(MASS["c"]), "m_tau": str(MASS["tau"]), "m_s": str(MASS["s"])},
    "t_c": nstr(t_c, 16),
    "rows": {str(k): {"rel": nstr(v["rel"], 12), "sigma": nstr(v["sum"], 16), "modes": v["modes"]}
             for k, v in rows.items()},
    "k_star_c": k_star,
    "crosscheck_tau_s": xs,
    "verdict": "M19 成立：k*(c, 1e−3) = 12（Σ = λ_max(12)，rel 2.7615e−4）；13 只在 ε ≤ 2.76e−4 起 "
               "⟹ docs/24 之 c 曲線須 append 更正。",
    "checks": chk,
    "n_pass": sum(1 for c in chk if c["ok"]),
    "n_total": len(chk),
    "n_fail": sum(1 for c in chk if not c["ok"]),
}
with open(os.path.join(ROOT, "data", "51_kstar_c_recheck.json"), "w", encoding="utf-8") as fh:
    json.dump(out, fh, ensure_ascii=False, indent=1)

print("")
for c in chk:
    print(("PASS  " if c["ok"] else "FAIL  ") + c["name"] + (f"  [{c['detail']}]" if c["detail"] else ""))
print(f"RESULT {out['n_pass']}/{out['n_total']} PASS")
raise SystemExit(0 if out["n_fail"] == 0 else 1)
