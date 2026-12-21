#!/usr/bin/env python3
"""R7⁵-b：輕區（u、d）純 γ 多槽最佳精度 —— 生產 data/33_light_multislot_exact.json

模型
    m 個槽、每槽取 Γ = {γ_n} 之一值（可重複），Σ = m 槽之和；每槽 ≥ γ₁ ⟹ m ≤ ⌊t/γ₁⌋ = m_max。
    求 min |Σ − t| / t（DFS 完全枚舉，剪枝：總和 > t(1+5%) 即止；槽數 > m_max 即止）。

結構觀察（本支要驗）
    γ_n = 4 sin²(πn/88) ≈ γ₁ n²（近底二次）⟹ 小 t 之可達和 ≈ γ₁ · Σ n_i²；
    故精度由「平方和 Σ n_i² 之可達性」決定，而非由連續密度決定。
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
GMIN = G[0]
Gf = [float(g) for g in G]

chk = []


def C(name, ok, detail=""):
    chk.append({"name": name, "ok": bool(ok), "detail": detail})


# ① 二次近似查核
ratio = [float(G[n - 1] / GMIN) for n in range(1, 9)]
rel_to_n2 = [abs(ratio[n - 1] - n * n) / (n * n) for n in range(1, 9)]
C("近底譜 γ_n/γ₁ 對 n² 之相對偏差 < 6 %（n = 1…8）", max(rel_to_n2) < 0.06,
  "γ_n/γ₁ = " + ", ".join(f"{r:.4f}" for r in ratio) + "｜max dev = " + f"{max(rel_to_n2):.4f}")


def best_multislot(t, m_max, limit_rel=mpf("0.05"), nmax=12):
    """DFS 完全枚舉（多重集，n ≤ nmax），回傳 (best_rel, counts)"""
    tf = float(t)
    lim = tf * (1 + float(limit_rel))
    best = [9.0, None]
    counts = [0] * (nmax + 1)

    def dfs(n, remaining_slots, acc):
        if acc > lim:
            return
        if n == nmax + 1:
            if acc > 0:
                err = abs(acc - tf) / tf
                if err < best[0]:
                    best[0] = err
                    best[1] = tuple(counts[1:])
            return
        # 用 n 最多 k 個
        g = Gf[n - 1]
        kmax = min(remaining_slots, int((lim - acc) / g) if g > 0 else remaining_slots)
        for k in range(kmax, -1, -1):
            counts[n] = k
            dfs(n + 1, remaining_slots - k, acc + k * g)
        counts[n] = 0

    dfs(1, m_max, 0.0)
    return best


rows = []
for name, m in (("u", "2.16"), ("d", "4.67")):
    t = mpf(m) / M0
    m_max = int(t / GMIN)
    best, counts = best_multislot(t, m_max)
    rows.append({"particle": name, "t": nstr(t, 12), "t_over_gamma1": nstr(t / GMIN, 10),
                 "m_max": m_max, "best_rel_err": f"{best:.6e}",
                 "best_sum_over_gamma1": None,
                 "counts_n1_to_n12": list(counts) if counts else None,
                 "slots_used": (sum(counts) if counts else None)})

# 以 best 之 counts 重算精確和（mpf）
for r in rows:
    c = r["counts_n1_to_n12"]
    if c:
        s = sum(mpf(ci) * G[i] for i, ci in enumerate(c))
        r["best_sum_over_gamma1"] = nstr(s / GMIN, 12)
        r["rel_err_mp"] = nstr(abs(s - mpf(r["t"])) / mpf(r["t"]), 8)

by = {r["particle"]: r for r in rows}
C("u 之最佳純 γ 多槽精度 ≈ 1.27 %（m ≤ 15）",
  abs(float(by["u"]["best_rel_err"]) - 0.012662) < 2e-5, json.dumps(by["u"], ensure_ascii=False))
C("d 之最佳純 γ 多槽精度 < u 之值（多槽放寬）",
  float(by["d"]["best_rel_err"]) < float(by["u"]["best_rel_err"]), json.dumps(by["d"], ensure_ascii=False))
C("u 之最佳解用盡槽數上限（15 槽）", by["u"]["slots_used"] == 15, str(by["u"]["slots_used"]))
C("d 之最佳解槽數 ≤ 32", by["d"]["slots_used"] <= 32, str(by["d"]["slots_used"]))



# ② 最少槽（per-m 曲線）：d 之 4 槽是否為最少
per_m = {}
for name, mstr in (("u", "2.16"), ("d", "4.67")):
    t = mpf(mstr) / M0
    m_max = int(t / GMIN)
    curve = {}
    for m in range(1, min(m_max, 8) + 1):
        b, c = best_multislot(t, m, limit_rel=mpf("0.20"))
        if c is not None:
            curve[str(m)] = {"best_rel_err": f"{b:.6e}", "counts": list(c)}
    per_m[name] = curve

def min_m_for(particle, eps):
    cur = per_m[particle]
    for m in sorted(int(k) for k in cur):
        if float(cur[str(m)]["best_rel_err"]) <= eps:
            return m
    return None

C("d 於 ε=1e−3 之最少槽數 = 4（m = 3 只到 1.518418e−03）",
  min_m_for("d", 1e-3) == 4 and abs(float(per_m["d"]["3"]["best_rel_err"]) - 1.518418e-03) < 5e-9,
  f"min_m(1e−3) = {min_m_for('d', 1e-3)}｜m=3 → {per_m['d']['3']['best_rel_err']}")
C("u 於 ε=1e−3 於 m ≤ 8 內無解（最少槽 > m_max）",
  min_m_for("u", 1e-3) is None, json.dumps({k: v["best_rel_err"] for k, v in per_m["u"].items()}, ensure_ascii=False))

out = {
    "kind": "light_multislot_exact",
    "per_m_curve": per_m,
    "min_m": {"d_1e-3": min_m_for("d", 1e-3), "u_1e-3": min_m_for("u", 1e-3)},
    "model": "m 槽、每槽 ∈ Γ（可重複）；m ≤ ⌊t/γ₁⌋；DFS 完全枚舉（n ≤ 12，剪枝 5%）",
    "quadratic_note": "γ_n/γ₁ ≈ n²（近底二次）⟹ 可達和 ≈ γ₁·Σn_i²，精度受平方和可達性限制",
    "rows": rows,
    "checks": chk,
    "n_pass": sum(1 for c in chk if c["ok"]),
    "n_total": len(chk),
    "n_fail": sum(1 for c in chk if not c["ok"]),
}
with open(os.path.join(ROOT, "data", "33_light_multislot_exact.json"), "w", encoding="utf-8") as fh:
    json.dump(out, fh, ensure_ascii=False, indent=1)

print("[INFO] 近底譜之二次近似")
for n in range(1, 9):
    print(f"  n={n}: γ_n/γ₁ = {ratio[n-1]:9.4f}｜n² = {n*n:3d}｜偏差 {rel_to_n2[n-1]*100:5.2f}%")
print("\n[INFO] 輕區多槽最佳")
for r in rows:
    print(f"  {r['particle']}: t/γ₁ = {r['t_over_gamma1']}｜m_max = {r['m_max']}｜"
          f"最佳 = {r['best_rel_err']}（{r['slots_used']} 槽）｜Σ/γ₁ = {r['best_sum_over_gamma1']}")
    print(f"       counts (n=1…12) = {r['counts_n1_to_n12']}")
print("")
for c in chk:
    print(("PASS  " if c["ok"] else "FAIL  ") + c["name"] + (f"  [{c['detail']}]" if c["detail"] else ""))
print(f"RESULT {out['n_pass']}/{out['n_total']} PASS")
raise SystemExit(0 if out["n_fail"] == 0 else 1)
