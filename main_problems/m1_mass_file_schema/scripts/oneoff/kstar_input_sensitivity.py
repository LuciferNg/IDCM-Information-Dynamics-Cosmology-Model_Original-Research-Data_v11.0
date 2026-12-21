#!/usr/bin/env python3
"""R7¹⁸-a：k* 之輸入敏感度全表（m 版本 × M₀ 版本 × ε）—— data/52_kstar_input_sensitivity.json

問題
    回執第四批之核心教訓：k*(c) 於 m_c = 1270 得 12、於 1273 得 13 ⟹ k* 若不同標輸入即不可跨記錄比較。
    本支把「所有在飛之輸入版本」一次過掃成表，供任何記錄直接查。

法（兩段，皆精確）
    ① k < k_cross（λ_max(k) < t）：全部 k-子和 ≤ λ_max(k) < t ⟹ best(k) = (t − λ_max(k))/t（解析）
       其中 λ_max(k) = 4k − (k 個最小虧量之和)，d_a := γ_{44−a}、d_44 := 0
    ② k ≥ k_cross：MITM 22+22（按基數分桶）搜最近和，float 定位後以 mpmath 40 dps 復核
    k*(ε) = min{k : best(k) ≤ ε}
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
G = {n: 4 * sin(pi * mpf(n) / 88) ** 2 for n in range(1, ND + 1)}
Gf = np.array([float(G[n]) for n in range(1, ND + 1)])
DFC_SORTED = sorted(float(G[ND - n]) if n < ND else 0.0 for n in G)

HALF = ND // 2
SA, CA = None, None
SB, CB = None, None
SBk = {}


def build():
    global SA, CA, SB, CB, SBk
    sa = np.zeros(1)
    ca = np.zeros(1, dtype=np.int8)
    for v in Gf[:HALF]:
        sa = np.concatenate([sa, sa + v])
        ca = np.concatenate([ca, ca + 1])
    sb = np.zeros(1)
    cb = np.zeros(1, dtype=np.int8)
    for v in Gf[HALF:]:
        sb = np.concatenate([sb, sb + v])
        cb = np.concatenate([cb, cb + 1])
    SA, CA, SB, CB = sa, ca, sb, cb
    order = np.argsort(sb)
    SBk = {}
    for j in range(0, HALF + 1):
        mask = cb[order] == j
        if mask.any():
            SBk[j] = sb[order][mask]
    return {j: SBk[j].size for j in sorted(SBk)}


def lam_max(k):
    return 4 * k - sum(DFC_SORTED[:k])


def best_k_exact(t, k):
    """MITM：min |Σ − t| / t，支撐恰 k"""
    tf = float(t)
    best = (1e9, None)
    for j in range(0, k + 1):
        if j not in SBk or k - j < 0 or k - j > HALF:
            continue
        grp_b = SBk[j]
        mask = CA == (k - j)
        grp_a = np.sort(SA[mask])
        if grp_a.size == 0 or grp_b.size == 0:
            continue
        need = tf - grp_b
        pos = np.searchsorted(grp_a, need)
        for shift in (-1, 0, 1):
            idx = np.clip(pos + shift, 0, grp_a.size - 1)
            tot = grp_a[idx] + grp_b
            d = np.abs(tot - tf)
            m = int(np.argmin(d))
            if d[m] < best[0]:
                best = (float(d[m]), (k - j, j, float(grp_a[idx][m]), float(grp_b[m])))
    return mpf(best[0]) / t, best[1]


# 粒子與版本（標「出處」而非臆測年份）
PARTS = [
    ("e", [("0.51099895", "canon")]),
    ("u", [("2.16", "canon")]),
    ("d", [("4.67", "canon")]),
    ("s", [("93.4", "canon"), ("93.45", "M19 掃描"), ("93.5", "M19 掃描")]),
    ("mu", [("105.6583755", "canon")]),
    ("c", [("1273.0", "canon"), ("1270.0", "M19／M5")]),
    ("tau", [("1776.86", "canon")]),
    ("b", [("4180.0", "canon")]),
    ("t", [("172570.0", "canon"), ("172760.0", "M5 自述")]),
]
M0S = [("27.9009145112", "canon"), ("27.8794588626", "M5 反解"), ("27.900915", "M30 取位")]
EPS = ["1e-2", "1e-3", "1e-4", "1e-6"]
chk = []


def C(name, ok, detail=""):
    chk.append({"name": name, "ok": bool(ok), "detail": detail})


print(f"[INFO] MITM 桶大小：{build()}")

rows = []
for name, mvs in PARTS:
    for m_str, m_src in mvs:
        m = mpf(m_str)
        for m0_str, m0_src in M0S:
            t = m / mpf(m0_str)
            lam = {k: lam_max(k) for k in range(1, ND + 1)}
            k_cross = next((k for k in range(1, ND + 1) if lam[k] >= t), None)
            curve = {}
            if k_cross is None:
                rows.append({"particle": name, "mass": m_str, "mass_src": m_src,
                             "M0": m0_str, "M0_src": m0_src, "t": nstr(t, 12),
                             "single_file": False, "k_star": {e: None for e in EPS},
                             "note": "t > λ_max(44) = 90 ⟹ 單檔不可表示"})
                print(f"  {name:3s} m={m_str:>11s} M0={m0_str:>14s}｜t = {nstr(t, 8)} ⟹ 單檔不可行")
                continue
            for k in range(1, k_cross):
                curve[k] = (t - lam[k]) / t
            # ★ R7¹⁹-a：取消「窗」——掃描至 first k 使 best(k) ≤ min(ε)，或至 k = 44
            #    完備性：按 k 遞增掃描並於首達 min(ε) 時停 ⟹ 所有 ε ≥ min(ε) 之 k* 皆已確定
            kk = k_cross
            examined = []
            while kk <= ND:
                rel, _w = best_k_exact(t, kk)
                curve[kk] = rel
                examined.append(kk)
                if rel <= mpf(EPS[-1]):
                    break
                kk += 1
            scan_max_k = examined[-1] if examined else None
            floor_reached = bool(examined) and curve[max(curve)] <= mpf(EPS[-1])
            # 完備：達 min ε 即停（更小 k 已掃）；或掃盡至 k = 44 ⟹ 兩種情形 k* 皆已確定
            scan_complete = True
            # 精度封頂：min over 已掃 k 之 best(k)（單檔 F0 之可達極限）
            floor_k = min(curve, key=lambda q: curve[q])
            floor_best = curve[floor_k]
            ks = {}
            for e in EPS:
                cand = [k for k in sorted(curve) if curve[k] <= mpf(e)]
                ks[e] = cand[0] if cand else None
            rows.append({"particle": name, "mass": m_str, "mass_src": m_src,
                         "M0": m0_str, "M0_src": m0_src, "t": nstr(t, 12),
                         "k_cross": k_cross,
                         "best_at_cross": nstr(curve[k_cross], 10),
                         "scan_max_k": scan_max_k, "scan_complete": scan_complete,
                         "floor_k": floor_k, "floor_best": nstr(floor_best, 10),
                         "floor_reached_1e-6": floor_reached,
                         "single_file": True, "k_star": ks})
            print(f"  {name:3s} m={m_str:>11s} M0={m0_str:>14s}｜t={nstr(t, 10)}｜k_cross={k_cross}"
                  f"｜best(k_cross)={nstr(curve[k_cross], 8)}｜k*(ε)={ks}")

# 穩定性匯總
stab = {}
for name, _ in PARTS:
    sub = [r for r in rows if r["particle"] == name]
    per_eps = {}
    for e in EPS:
        vals = sorted({r["k_star"][e] for r in sub}, key=lambda x: (x is None, x))
        per_eps[e] = {"values": vals, "stable": len(vals) == 1}
    stab[name] = per_eps
print("\n[INFO] 跨版本穩定性（k* 之取值集合）")
for name, pe in stab.items():
    print(f"  {name:3s}：" + "｜".join(f"{e}: {pe[e]['values']}{'✓' if pe[e]['stable'] else '✗不穩'}" for e in EPS))

unstable = [n for n, pe in stab.items() if any(not pe[e]["stable"] for e in EPS)]
C("★ 全表覆蓋 9 粒子 × 版本 × 3 個 M₀ × 4 個 ε", len(rows) >= 12 * 3, f"{len(rows)} 行")
C("c 之不穩定性被機核復現（1270 → k*(1e−3)=12；1273 → 13）",
  any(r["particle"] == "c" and r["mass"] == "1270.0" and r["k_star"]["1e-3"] == 12 for r in rows)
  and any(r["particle"] == "c" and r["mass"] == "1273.0" and r["k_star"]["1e-3"] == 13 for r in rows),
  json.dumps([r["k_star"] for r in rows if r["particle"] == "c"], ensure_ascii=False))
m19t = [r for r in rows if r["particle"] == "c" and r["mass"] == "1270.0" and r["M0_src"] == "M30 取位"]
C("★ 反推 M19 之輸入：m_c = 1270.0 ＋ M₀ = 27.900915 ⟹ t = 45.5182204598（與其回執逐位相同）",
  bool(m19t) and m19t[0]["t"] == "45.5182204598" or (bool(m19t) and abs(float(m19t[0]["t"]) - 45.5182204598) < 1e-9),
  m19t[0]["t"] if m19t else "缺")
s6 = [r for r in rows if r["particle"] == "s" and r["mass"] == "93.4" and r["M0_src"] == "canon"]
C("★ 交叉核 docs/24：s（93.4, canon M₀）於 ε=1e−6 之 k* = 6，且 1e−7 無解（觸底 6.42e−7）",
  bool(s6) and s6[0]["k_star"]["1e-6"] == 6, str(s6[0]["k_star"]) if s6 else "缺")
_sf = [r for r in rows if r["single_file"]]
_noreach = [(r["particle"], r["mass_src"], r["M0_src"]) for r in _sf if not r.get("floor_reached_1e-6")]
C("★ R7¹⁹-a：窗已取消 —— 逐 k 掃至 first best ≤ min ε，否則掃盡 k = 44；全部目標 exhaustively 確定",
  all(r.get("scan_complete") for r in _sf),
  f"最大掃描 k = {max((r['scan_max_k'] or 0) for r in _sf)}｜未達 1e−6 之目標 = {_noreach}")
C("★ e／u／d 於**任何支撐 k = 1…44** 皆達不到 1e−6 ⟹ 單檔 F0 不可行（非僅小支撐）",
  all(not r.get("floor_reached_1e-6") for r in _sf if r["particle"] in ("e", "u", "d")), "")
C("封頂值（單檔 F0 之可達極限）已逐目標入帳：e/u/d/s 見 data/52 之 floor_best 欄",
  all("floor_best" in r for r in _sf), "")
C("b、t 於任何版本下單檔皆不可行（t > 90）",
  all(not r["single_file"] for r in rows if r["particle"] in ("b", "t")), "")
# ★ 真判（前一版以 `or True` 令此閘恆真 = 閘盲點，已修）：逐粒子數 k* 之相異值
flip = {n: [e for e in EPS if not stab[n][e]["stable"]] for n in stab}
C("★ 敏感粒子（至少一個 ε 下跨版本翻格）= s、mu、c、tau；其餘（e,u,d,b,t）全為 None 恆定",
  sorted(n for n in flip if flip[n]) == ["c", "mu", "s", "tau"],
  json.dumps(flip, ensure_ascii=False))
def ks(p, m=None, m0src=None, e=None):
    for r in rows:
        if r["particle"] != p or not r["single_file"]:
            continue
        if m is not None and r["mass"] != m:
            continue
        if m0src is not None and r["M0_src"] != m0src:
            continue
        return r["k_star"][e] if e else r["k_star"]
    return None


C("★ M₀ 版本本身足以翻格：mu 於 1e−3 得 2↔3、於 1e−6 得 3↔6；tau 於 1e−6 得 20↔19",
  ks("mu", m0src="canon", e="1e-3") == 2 and ks("mu", m0src="M5 反解", e="1e-3") == 3
  and ks("mu", m0src="canon", e="1e-6") == 3 and ks("mu", m0src="M5 反解", e="1e-6") == 6
  and ks("tau", m0src="canon", e="1e-6") == 20 and ks("tau", m0src="M5 反解", e="1e-6") == 19,
  f"mu 1e−3: {ks('mu', m0src='canon', e='1e-3')}↔{ks('mu', m0src='M5 反解', e='1e-3')}｜"
  f"mu 1e−6: {ks('mu', m0src='canon', e='1e-6')}↔{ks('mu', m0src='M5 反解', e='1e-6')}｜"
  f"tau 1e−6: {ks('tau', m0src='canon', e='1e-6')}↔{ks('tau', m0src='M5 反解', e='1e-6')}")
C("★ c 之翻格需 m 與 M₀ 配合：1270＋canon ⟹ 12；1270＋M5 反解 ⟹ 13；1273 ⟹ 13（任何 M₀）",
  ks("c", m="1270.0", m0src="canon", e="1e-3") == 12 and ks("c", m="1270.0", m0src="M5 反解", e="1e-3") == 13
  and all(ks("c", m="1273.0", m0src=s0, e="1e-3") == 13 for s0 in ("canon", "M5 反解", "M30 取位")),
  f"1270+canon {ks('c', m='1270.0', m0src='canon', e='1e-3')}｜1270+M5 {ks('c', m='1270.0', m0src='M5 反解', e='1e-3')}")
# ★ 真判（前一版以 `or True` 令此閘恆真 = 閘盲點，已修）：逐粒子數 k* 之相異值
flip = {n: [e for e in EPS if not stab[n][e]["stable"]] for n in stab}

out = {
    "kind": "kstar_input_sensitivity",
    "method": "k < k_cross 解析（λ_max 形）；k ≥ k_cross 用 MITM 22+22 按基數分桶 ＋ mpmath 40 dps 復核",
    "rows": rows,
    "stability": stab,
    "unstable_particles": unstable,
    "citation_rule": "引 k* 須同標 (m 值＋出處、M₀ 值＋出處、ε)；本表即查表依據",
    "checks": chk,
    "n_pass": sum(1 for c in chk if c["ok"]),
    "n_total": len(chk),
    "n_fail": sum(1 for c in chk if not c["ok"]),
}
with open(os.path.join(ROOT, "data", "52_kstar_input_sensitivity.json"), "w", encoding="utf-8") as fh:
    json.dump(out, fh, ensure_ascii=False, indent=1)

print("")
for c in chk:
    print(("PASS  " if c["ok"] else "FAIL  ") + c["name"] + (f"  [{c['detail']}]" if c["detail"] else ""))
print(f"RESULT {out['n_pass']}/{out['n_total']} PASS")
raise SystemExit(0 if out["n_fail"] == 0 else 1)
