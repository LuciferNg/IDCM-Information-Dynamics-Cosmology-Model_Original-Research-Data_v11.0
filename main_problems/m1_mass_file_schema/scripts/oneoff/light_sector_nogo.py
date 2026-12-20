#!/usr/bin/env python3
"""R7⁵-a 收口 ＋ 輕區結構 no-go —— 生產 data/32_light_sector_nogo.json

A. R7⁵-a（s 之觸底是否在 k > 10 再降）
   由 data/29 之 best_by_k（k = 1…44 全掃）直接取 argmin；並單獨檢查 k > 10 段。

B. 輕區結構 no-go（e）
   純 γ 多槽表示：m 個槽、每槽取 Γ 之一值（可重複），和 = Σ。
   因每槽 ≥ γ₁ ⟹ m ≤ ⌊t/γ₁⌋。
   對 e：m_max = 3 ⟹ 只有 1、2、3 槽 ⟹ 可**完全枚舉**（44 + 990 + 15180 = 16214 個組合），
   故其最佳精度為**精確之結構下限**（非取樣估計）。

C. u、d 之 m_max（供日後 DP 收口）
"""
import json
import os
import itertools

from mpmath import mp, mpf, sin, pi, nstr

mp.dps = 40
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE) if os.path.basename(HERE) == "oneoff" else HERE
if not os.path.isdir(os.path.join(ROOT, "data")):
    ROOT = os.path.dirname(ROOT)

ND = 44
M0 = mpf("27.9009145112")
G = [4 * sin(pi * mpf(n) / 88) ** 2 for n in range(1, ND + 1)]
GMIN = min(G)
GMAX = max(G)

chk = []


def C(name, ok, detail=""):
    chk.append({"name": name, "ok": bool(ok), "detail": detail})


# ---------- A. R7⁵-a ----------
d29 = json.load(open(os.path.join(ROOT, "data", "29_kstar_curve_and_total_support.json"), encoding="utf-8"))
cur = d29["R7_3prime_a"]["curve"]
r75 = {}
for p in ("s", "mu", "c", "tau"):
    bb = cur[p]["best_by_k"]
    kmin = min(bb, key=lambda k: float(bb[k]))
    tail = {k: v for k, v in bb.items() if int(k) > 10}
    kt = min(tail, key=lambda k: float(tail[k]))
    r75[p] = {"k_min": int(kmin), "best": bb[kmin],
              "k_gt10_best": tail[kt], "k_gt10_argmin": int(kt),
              "k_gt10_lower": float(tail[kt]) < float(bb[kmin])}
C("s 之全域最小仍為 6.423704e−07（k = 6），且 k > 10 段不更低",
  r75["s"]["k_min"] == 6 and abs(float(r75["s"]["best"]) - 6.423704e-07) < 5e-13
  and not r75["s"]["k_gt10_lower"], json.dumps(r75["s"], ensure_ascii=False))
C("c、τ 之全域最小亦不被 k > 10 段超越",
  (not r75["c"]["k_gt10_lower"]) and (not r75["tau"]["k_gt10_lower"]), "")

# ---------- B. e 之結構下限（完全枚舉） ----------
e_t = mpf("0.51099895") / M0
m_max_e = int(e_t / GMIN)
best_e = (mpf(9), None)
total_comb = 0
for j in (1, 2, 3):
    for comb in itertools.combinations_with_replacement(range(ND), j):
        s = sum(G[i] for i in comb)
        total_comb += 1
        r = abs(s - e_t) / e_t
        if r < best_e[0]:
            best_e = (r, comb)
C("e 之純 γ 最大槽數 m_max = ⌊t/γ₁⌋ = 3", m_max_e == 3, f"m_max = {m_max_e}")
C("e 之枚舉完全（16214 個組合）", total_comb == 44 + 990 + 15180, str(total_comb))
C("e 之最佳相對誤差 = 0.11151336（單槽 γ₂），與 data/27 一致",
  abs(float(best_e[0]) - 0.11151336) < 1e-8,
  f"best = {nstr(best_e[0], 10)}｜組合長度 {len(best_e[1])}｜γ 索引 {[i + 1 for i in best_e[1]]}")

# ---------- C. u、d 之 m_max ----------
misc = {}
for name, m in (("u", "2.16"), ("d", "4.67"), ("s", "93.4"), ("mu", "105.6583755")):
    t = mpf(m) / M0
    misc[name] = {"t": nstr(t, 12), "m_max_pure": int(t / GMIN)}

out = {
    "kind": "light_sector_nogo_and_r75",
    "A_R7_5prime_a": {"source": "data/29 best_by_k（k = 1…44）", "rows": r75,
                      "verdict": "s 之觸底 6.423704e−07 在 k = 6；k > 10 段最小 4.582307e−04，不更低 ⟹ R7⁵-a 閉"},
    "B_e_nogo": {"t": nstr(e_t, 12), "gamma1": nstr(GMIN, 12), "gamma44": nstr(GMAX, 12),
                 "m_max": m_max_e, "enumerated_combos": total_comb,
                 "best_rel_err": nstr(best_e[0], 10),
                 "best_modes": [i + 1 for i in best_e[1]],
                 "verdict": "e 之純 γ 表示精度下限 = 11.151336 %（完全枚舉，非估計）⟹ e 須走 F1（docs/03 §2）"},
    "C_m_max_pure": misc,
    "checks": chk,
    "n_pass": sum(1 for c in chk if c["ok"]),
    "n_total": len(chk),
    "n_fail": sum(1 for c in chk if not c["ok"]),
}
with open(os.path.join(ROOT, "data", "32_light_sector_nogo.json"), "w", encoding="utf-8") as fh:
    json.dump(out, fh, ensure_ascii=False, indent=1)

print("[INFO] A. R7⁵-a")
for p, r in r75.items():
    print(f"  {p:4s} k_min = {r['k_min']:2d}｜best = {r['best']}｜k>10 段最小 = {r['k_gt10_best']}（k = {r['k_gt10_argmin']}）")
print("\n[INFO] B. e 之結構下限")
print(f"  t = {nstr(e_t, 12)}｜γ₁ = {nstr(GMIN, 12)}｜m_max = {m_max_e}｜枚舉 {total_comb} 組合")
print(f"  最佳 = {nstr(best_e[0], 10)}（{len(best_e[1])} 槽，γ 索引 {[i + 1 for i in best_e[1]]}）")
print("\n[INFO] C. m_max（純 γ 多槽上限）")
for k, v in misc.items():
    print(f"  {k:4s} t = {v['t']:>14s}｜m_max = {v['m_max_pure']}")
print("")
for c in chk:
    print(("PASS  " if c["ok"] else "FAIL  ") + c["name"] + (f"  [{c['detail']}]" if c["detail"] else ""))
print(f"RESULT {out['n_pass']}/{out['n_total']} PASS")
raise SystemExit(0 if out["n_fail"] == 0 else 1)
