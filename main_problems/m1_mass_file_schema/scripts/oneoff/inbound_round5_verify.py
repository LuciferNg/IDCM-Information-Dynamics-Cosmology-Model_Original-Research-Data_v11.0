#!/usr/bin/env python3
"""入向第五批（docs/54）之外部引用值：獨立重算而非照抄 —— data/61_inbound_round5_quotes.json

原則
    對方回執所報之數值，若可由本 M 之正典常數重算，則**重算並斷言吻合到其報位**；
    不可重算者（如 κ 之鏈式構成）標 peer_only 並連 data/51 之既有記錄。
"""
import json
import os

from mpmath import mp, mpf, sin, pi, nstr, power

mp.dps = 40
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE) if os.path.basename(HERE) == "oneoff" else HERE
if not os.path.isdir(os.path.join(ROOT, "data")):
    ROOT = os.path.dirname(ROOT)

ND = 44
G = {n: 4 * sin(pi * mpf(n) / 88) ** 2 for n in range(1, ND + 1)}
SIG = sum(G.values())
M0 = mpf("27.9009145112")          # 正典（PDG2022 鏈）
CAP12 = 4 * 12 - sum(G[n] for n in range(1, 12))
chk = []


def C(name, ok, detail=""):
    chk.append({"name": name, "ok": bool(ok), "detail": detail})


cap = CAP12 * M0
print(f"[INFO] λ_max(12) = {nstr(CAP12, 15)}｜M₀ = {M0}｜k=12 容量 = {nstr(cap, 15)}")

q1 = (mpf(1270) - cap) / mpf(1270)
q2 = (mpf(1273) - cap) / mpf(1273)
q3 = abs(mpf("27.900915") - M0) / M0
q3a = abs(mpf("27.900915") - M0)

C("M5 之 k=12 容量 1269.64926356（本 M 重算 λ_max(12)·M₀）",
  abs(cap - mpf("1269.64926356")) < mpf("1e-8"), f"重算 {nstr(cap, 15)}")
C("M5 之相對缺口 0.00027617043（m_c = 1270）",
  abs(q1 - mpf("0.00027617043")) < mpf("1e-11"), f"重算 {nstr(q1, 14)}")
C("M19 之 2.6322e−3（m_c = 1273）",
  abs(q2 - mpf("2.6322e-3")) < mpf("1e-7"), f"重算 {nstr(q2, 10)}")
C("M19 之 M₀ 七位差 1.7519e−8（及絕對差 4.888e−7）",
  abs(q3 - mpf("1.7519e-8")) < mpf("1e-12") and abs(q3a - mpf("4.888e-7")) < mpf("1e-10"),
  f"重算 rel {nstr(q3, 10)}｜abs {nstr(q3a, 10)}")
C("本 M 正典 k* 輸入（m_c = 1273）⟹ 缺口 > 1e−3 ⟹ k*(c,1e−3) = 13",
  q2 > mpf("1e-3"), f"缺口 {nstr(q2, 8)} > 1e−3")
C("m_c = 1270 ⟹ 缺口 < 1e−3 ⟹ k*(c,1e−3) = 12（與本 M 之 13 並存，差源 m_c）",
  q1 < mpf("1e-3"), f"缺口 {nstr(q1, 8)} < 1e−3")

out = {
    "kind": "inbound_round5_quotes",
    "doc": "docs/54_inbound_round5_n0_consensus.md",
    "purpose": "對方回執所報數值之獨立重算（非照抄）；不可重算者標 peer_only",
    "inputs": {"M0": str(M0), "lambda_max_12": nstr(CAP12, 15), "sum_gamma": nstr(SIG, 6)},
    "recomputed": {
        "cap_k12": nstr(cap, 15),
        "gap_mc1270": nstr(q1, 14),
        "gap_mc1273": nstr(q2, 10),
        "m0_seven_digit_rel_diff": nstr(q3, 10),
        "m0_seven_digit_abs_diff": nstr(q3a, 10),
    },
    "peer_reported": {
        "M5_cap_k12": "1269.64926356",
        "M5_gap_mc1270": "0.00027617043",
        "M19_gap_mc1273": "2.6322e-3",
        "M19_m0_rel_diff": "1.7519e-8",
        "M19_m0_abs_diff": "4.888e-7",
    },
    "peer_only": {
        "M30_kappa": {"value": "0.9286003515201713", "note": "κ ≡ H₀/ω_ring 之鏈式值；本 M 側同值記錄於 data/51.quoted_from_peers"},
        "M8_sigma_residual_dps60": {"value": "2.64e-59", "note": "其 C12 之復核精度；本 M 用 45 dps 得 3.503e-46（docs/41）"},
        "M5_EX1_bounds": {"value": "69/198/389/390", "note": "容量側硬界，屬 M5 側，本 M 不引"},
    },
    "checks": chk,
    "n_pass": sum(1 for c in chk if c["ok"]),
    "n_total": len(chk),
    "n_fail": sum(1 for c in chk if not c["ok"]),
}
with open(os.path.join(ROOT, "data", "61_inbound_round5_quotes.json"), "w", encoding="utf-8") as fh:
    json.dump(out, fh, ensure_ascii=False, indent=1)

print("")
for c in chk:
    print(("PASS  " if c["ok"] else "FAIL  ") + c["name"] + (f"  [{c['detail']}]" if c["detail"] else ""))
print(f"RESULT {out['n_pass']}/{out['n_total']} PASS")
raise SystemExit(0 if out["n_fail"] == 0 else 1)
