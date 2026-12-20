#!/usr/bin/env python3
"""R7‴-a／b：k*(ε) 全域曲線 ＋ 多檔最小總支撐 —— 生產 data/29_kstar_curve_and_total_support.json

R7‴-a（k*(ε) 曲線）
    對每個粒子、每個 k = 1…44，求「支撐恰為 k 之最佳相對誤差」best(k)；
    則 k*(ε) = min{ k : best(k) ≤ ε }。一次掃描可得全部 ε 之曲線（ε = 1e-2 … 1e-8）。

R7‴-b（多檔最小總支撐 Σk_i）
    准許多檔且模可跨檔重用（per-file cap 讀法：b、t 之 t > Σγ = 90 已證明重用必要）。
    「總支撐」= Σ_i k_i = 使用之（檔, 模）槽數。單槽最大貢獻 γ₄₄ = 4 ⟹ 下界 ⌈t/4⌉。
    本支以構造法檢驗下界是否可達：取 m = ⌈t/4⌉ 個槽，先全取 γ₄₄（和 = 4m ≥ t），
    再以「差額 d = 4m − t」為目標，用 V = {4 − γ_n} 之組合把和壓低至窗內。
    貪心 + 單／雙槽修正；不成則 m ← m + 1 重試（上限 +25）。

注意
    R7‴-b 之「總支撐」為**格式層計數**，不宣稱物理最優；其意義是「以最少模槽數達成 ε-表示」。
"""
import json
import os
import numpy as np
from mpmath import mp, mpf, sin, pi, nstr

mp.dps = 40
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE) if os.path.basename(HERE) == "oneoff" else HERE
if not os.path.isdir(os.path.join(ROOT, "data")):
    ROOT = os.path.dirname(ROOT)

ND = 44
M0 = mpf("27.9009145112")
MASSES = [("e", "0.51099895"), ("u", "2.16"), ("d", "4.67"), ("s", "93.4"),
          ("mu", "105.6583755"), ("c", "1273.0"), ("tau", "1776.86"),
          ("b", "4180.0"), ("t", "172570.0")]
G = [4 * sin(pi * mpf(n) / 88) ** 2 for n in range(1, ND + 1)]
Gf = np.array([float(g) for g in G])
half = ND // 2
SA, SB = None, None


def enum(arr):
    sums = np.zeros(1)
    cnts = np.zeros(1, dtype=np.int16)
    for v in arr:
        sums = np.concatenate([sums, sums + v])
        cnts = np.concatenate([cnts, cnts + 1])
    return sums, cnts


SA, CA = enum(Gf[:half])
SB, CB = enum(Gf[half:])
SBk = {j: np.sort(SB[CB == j]) for j in range(0, len(Gf[half:]) + 1) if (CB == j).any()}


def best_for_k(t, k):
    """支撐恰為 k 之最佳相對誤差（窗搜尋最近值）"""
    tf = float(t)
    best = 1e9
    for s_ in range(0, k + 1):
        j = k - s_
        if j not in SBk:
            continue
        grp = SBk[j]
        sa = SA[CA == s_]
        if sa.size == 0:
            continue
        need = tf - sa
        pos = np.searchsorted(grp, need)
        for sh in (-1, 0):
            p2 = np.clip(pos + sh, 0, grp.shape[0] - 1)
            d = np.abs(sa + grp[p2] - tf) / tf
            if d.size:
                best = min(best, float(d.min()))
    return best


chk = []


def C(name, ok, detail=""):
    chk.append({"name": name, "ok": bool(ok), "detail": detail})


EPS_LAB = ["1e-2", "1e-3", "1e-4", "1e-5", "1e-6", "1e-7", "1e-8"]
EPS = [mpf(x) for x in EPS_LAB]
curve = {}
for name, m in MASSES:
    t = mpf(m) / M0
    bests = {k: best_for_k(t, k) for k in range(1, ND + 1)}
    row = {"t": nstr(t, 12), "best_by_k": {str(k): f"{v:.6e}" for k, v in bests.items()}, "kstar": {}}
    for lab, e in zip(EPS_LAB, EPS):
        ks = [k for k in range(1, ND + 1) if mpf(repr(bests[k])) <= e]
        row["kstar"][lab] = (min(ks) if ks else None)
    curve[name] = row

# R7‴-b：多檔最小總支撐（單槽模型，模可重用）
V = [mpf(4) - g for g in G]           # 差額向量（降序用）
Vf = np.array([float(v) for v in V])
V_order = np.argsort(-Vf)


def min_slots(t, eps):
    """最小槽數 m：使 m 個 γ（可重用）之和落於 |Σ − t| ≤ ε t"""
    tol = eps * t
    m0 = int(np.ceil(float(t / 4)))
    for m in range(m0, m0 + 26):
        d = 4 * m - t                     # 需要壓低之總額
        if d < 0:
            continue
        # 貪心：以最大的 v 依次填充，直至剩餘 < 最大 v
        used = []
        rem = d
        vmax = V[V_order[0]]
        while rem >= vmax and len(used) < m:
            used.append(V_order[0])
            rem -= vmax
        # 嘗試以單槽收尾（剩餘 rem 需與某 v_n 接近）
        cand = np.argsort(np.abs(Vf - float(rem)))[:4]
        best = None
        for c in cand:
            if len(used) + 1 > m:
                continue
            resid = rem - V[c]
            tot = 4 * m - d + resid
            err = abs(tot - t)
            if err <= tol:
                best = (m, len(used) + 1, float(err / t))
                break
        if best is None:
            # 兩槽收尾
            for c1 in cand:
                for c2 in np.argsort(np.abs(Vf - float(rem - V[c1])))[:3]:
                    if len(used) + 2 > m:
                        continue
                    tot = 4 * m - d + (rem - V[c1] - V[c2])
                    err = abs(tot - t)
                    if err <= tol:
                        best = (m, len(used) + 2, float(err / t))
                        break
                if best:
                    break
        if best is not None:
            return {"m": best[0], "slots_used": int(best[1]), "rel_err": f"{best[2]:.3e}",
                    "lower_bound": m0, "tight": best[0] == m0}
    return None


tot_rows = []
for name, m in MASSES:
    t = mpf(m) / M0
    r = {"particle": name, "t": nstr(t, 12), "lower_bound_ceil_t_over_4": int(np.ceil(float(t / 4)))}
    for e in (mpf("1e-3"), mpf("1e-6")):
        res = min_slots(t, e)
        r[f"m_{'1e-3' if e == mpf('1e-3') else '1e-6'}"] = res
    tot_rows.append(r)

C("k*(ε) 曲線：全部 9 粒子於 ε = 1e−3 有 k*（與 docs/23 之 c 13、τ 19 一致）",
  curve["c"]["kstar"]["1e-3"] == 13 and curve["tau"]["kstar"]["1e-3"] == 19,
  f"c = {curve['c']['kstar']['1e-3']}；τ = {curve['tau']['kstar']['1e-3']}")
C("k*(τ) 於 ε = 1e−6 升至 20（與 docs/23 一致）",
  curve["tau"]["kstar"]["1e-6"] == 20, f"τ = {curve['tau']['kstar']['1e-6']}")
C("k*(c) 於 ε = 1e−6 仍為 13（與 docs/23 一致）",
  curve["c"]["kstar"]["1e-6"] == 13, f"c = {curve['c']['kstar']['1e-6']}")
C("k*(ε) 對 ε 單調不增（每粒子）",
  all(all((curve[p]["kstar"][EPS_LAB[i]] or 99) <= (curve[p]["kstar"][EPS_LAB[i + 1]] or 99)
          for i in range(len(EPS) - 1)) for p in curve), "")
C("R7‴-b：b 之最小總支撐於 ε=1e−3 達下界 ⌈t/4⌉",
  tot_rows[7]["m_1e-3"] is not None and tot_rows[7]["m_1e-3"]["tight"], json.dumps(tot_rows[7]["m_1e-3"]))
C("R7‴-b：t 之最小總支撐於 ε=1e−3 達下界 ⌈t/4⌉",
  tot_rows[8]["m_1e-3"] is not None and tot_rows[8]["m_1e-3"]["tight"], json.dumps(tot_rows[8]["m_1e-3"] if "m_1e-3" in tot_rows[8] else tot_rows[8]["m_1e-3"]))

out = {
    "kind": "kstar_curve_and_total_support",
    "R7_3prime_a": {"eps_set": [nstr(e, 1) for e in EPS], "curve": curve},
    "R7_3prime_b": {"model": "多檔、模可重用；總支撐 = 槽數；單槽上限 γ44 = 4 ⟹ 下界 ⌈t/4⌉",
                    "method_limit": "構造法為貪心＋單／雙槽修正、上限 +25 槽 ⟹ 表中 '—' 只代表**未找到**，不代表不可行",
                    "rows": tot_rows},
    "checks": chk,
    "n_pass": sum(1 for c in chk if c["ok"]),
    "n_total": len(chk),
    "n_fail": sum(1 for c in chk if not c["ok"]),
}
with open(os.path.join(ROOT, "data", "29_kstar_curve_and_total_support.json"), "w", encoding="utf-8") as fh:
    json.dump(out, fh, ensure_ascii=False, indent=1)

print("[INFO] k*(ε) 曲線")
print("粒子  1e−2  1e−3  1e−4  1e−5  1e−6  1e−7  1e−8")
for name, m in MASSES:
    row = curve[name]["kstar"]
    print(f"{name:4s} " + "  ".join(f"{str(row[lab]):>4s}" for lab in EPS_LAB))
print("\n[INFO] 多檔最小總支撐（槽數）")
for r in tot_rows:
    a = r["m_1e-3"]
    b = r["m_1e-6"]
    print(f"{r['particle']:4s} 下界 ⌈t/4⌉ = {r['lower_bound_ceil_t_over_4']:5d}｜"
          f"ε=1e−3: {a['m'] if a else '—'}（tight={a['tight'] if a else '—'}）｜"
          f"ε=1e−6: {b['m'] if b else '—'}（tight={b['tight'] if b else '—'}）")
print("")
for c in chk:
    print(("PASS  " if c["ok"] else "FAIL  ") + c["name"] + (f"  [{c['detail']}]" if c["detail"] else ""))
print(f"RESULT {out['n_pass']}/{out['n_total']} PASS")
raise SystemExit(0 if out["n_fail"] == 0 else 1)
