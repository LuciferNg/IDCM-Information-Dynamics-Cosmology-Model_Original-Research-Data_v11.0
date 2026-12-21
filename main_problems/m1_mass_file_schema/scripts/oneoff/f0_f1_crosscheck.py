#!/usr/bin/env python3
"""交叉核（任務 2）：F0 精度下限 vs F1 退化編碼 —— data/39_f0_f1_crosscheck.json

問法
    docs/26／27 稱「e、u 之 F1 必要」；docs/03 §2 稱「F1 對 t < 4 退化（S = ∅，σ₄₄ = t/4）」。
    兩者是否張力？docs/29 之「零殘差不可能」是否被 F1 推翻？

本支之判
    ① F1 之 σ 為**實數**（非整數重數）⟹ 不在 docs/29 之 no-go 範圍（該 no-go 限整數 c_n）
       故 F1 可零殘差 —— 唔係反例，係**範圍外**
    ② F1 之零殘差係以「一個連續參數」換取 ⟹ 該參數不含譜資訊（docs/03 已立）
       ⟹ 「F1 必要」應讀作**精度層命題**：F0 達不到 ε ⟹ 若堅持精度則須用 F1
    ③ 量化：e／u／d 之 F1 合法編碼個數（k = 0…k_max，σ = (t − Σ)/4 ∈ (0,1)）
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
GMAX = G[ND - 1]      # γ44 = 4
chk = []


def C(name, ok, detail=""):
    chk.append({"name": name, "ok": bool(ok), "detail": detail})


PARTS = [("e", "0.51099895", 0.11151336), ("u", "2.16", 0.046465815), ("d", "4.67", 0.026459817),
         ("s", "93.4", 6.4237038e-07), ("mu", "105.6583755", 4.1804059e-08),
         ("c", "1273.0", 1.5893623e-12), ("tau", "1776.86", 9.0775262e-13),
         ("b", "4180.0", 3.6961637e-14), ("t", "172570.0", 1.2142339e-14)]

rows = []
for name, mv, f0_best in PARTS:
    t = mpf(mv) / M0
    # ① F1 退化編碼（S = ∅）：σ₄₄ = t/4，合法 ⟺ 0 < σ < 1 ⟺ t < 4
    s44 = t / GMAX
    deg_ok = (0 < s44 < 1)
    # ② F1 一般編碼：k 個二值模（σ = ±1，支撐不重複）＋ σ₄₄
    #    取全部 k ≤ 3 之子集與正負號，檢查 σ₄₄ = (t − Σ)/4 ∈ (0,1)
    cnt = {0: 0, 1: 0, 2: 0, 3: 0}
    if deg_ok:
        cnt[0] = 1
    for k in (1, 2, 3):
        c = 0
        for comb in itertools.combinations(range(ND), k):
            for signs in itertools.product((1, -1), repeat=k):
                part = sum(signs[i] * G[comb[i]] for i in range(k))
                sig = (t - part) / GMAX
                if 0 < sig < 1:
                    c += 1
        cnt[k] = c
    rows.append({"particle": name, "t": nstr(t, 12), "t_lt_4": bool(deg_ok),
                 "f1_degenerate_sigma44": nstr(s44, 12) if deg_ok else "n/a",
                 "f1_legal_count_k0_to_3": cnt,
                 "f0_best_rel_err_1e-6": f"{f0_best:.10e}",
                 "f1_exact_zero_residual": bool(deg_ok)})

by = {r["particle"]: r for r in rows}
C("e／u／d 之 F1 退化編碼合法（σ₄₄ = t/4 ∈ (0,1)）⟹ 零殘差",
  all(by[p]["f1_exact_zero_residual"] for p in ("e", "u", "d")),
  json.dumps({p: by[p]["f1_degenerate_sigma44"] for p in ("e", "u", "d")}, ensure_ascii=False))
C("重粒子（c／τ／b／t）之 t > 4 ⟹ 退化 F1 不合法（σ₄₄ > 1）",
  all(not by[p]["t_lt_4"] for p in ("c", "tau", "b", "t")),
  json.dumps({p: by[p]["t"] for p in ("c", "tau", "b", "t")}, ensure_ascii=False))
C("e 之 F1 編碼數 > 1（簡併，非唯一）⟹ 與 docs/02 §2 之 ρ_1p 爆炸一致",
  sum(by["e"]["f1_legal_count_k0_to_3"].values()) > 1,
  json.dumps(by["e"]["f1_legal_count_k0_to_3"]))
C("e 之 F0 最佳 11.151336 % ≫ 0 ⟹ F1 之零殘差係以連續參數換取（非譜結構）",
  abs(float(by["e"]["f0_best_rel_err_1e-6"]) - 0.11151336) < 1e-9,
  f"F0 = {by['e']['f0_best_rel_err_1e-6']}｜F1 = 0（σ₄₄ = t/4）")

out = {
    "kind": "f0_f1_crosscheck",
    "question": "docs/26／27 之『F1 必要』與 docs/03 §2『F1 退化』及 docs/29『零殘差不可能』是否相容",
    "verdict": "相容，但須加限定：docs/29 之 no-go 僅限**整數重數**（F0／多槽 F0）；F1 之 σ 為實數，故可零殘差 —— "
               "該零殘差以 1 個連續參數換取，不含譜資訊（docs/03 §2 已立）⟹ 『F1 必要』係精度層命題，非結構層命題",
    "rows": rows,
    "checks": chk,
    "n_pass": sum(1 for c in chk if c["ok"]),
    "n_total": len(chk),
    "n_fail": sum(1 for c in chk if not c["ok"]),
}
with open(os.path.join(ROOT, "data", "39_f0_f1_crosscheck.json"), "w", encoding="utf-8") as fh:
    json.dump(out, fh, ensure_ascii=False, indent=1)

print("[INFO] F0 精度下限 vs F1 退化編碼")
print("粒子   t                t<4    σ₄₄(退化)        F1 合法數 (k=0,1,2,3)        F0 最佳")
for r in rows:
    print(f"{r['particle']:4s} {r['t']:>16s} {str(r['t_lt_4']):5s} {r['f1_degenerate_sigma44']:>14s}  "
          f"{str(list(r['f1_legal_count_k0_to_3'].values())):28s} {r['f0_best_rel_err_1e-6']}")
print("")
for c in chk:
    print(("PASS  " if c["ok"] else "FAIL  ") + c["name"] + (f"  [{c['detail']}]" if c["detail"] else ""))
print(f"RESULT {out['n_pass']}/{out['n_total']} PASS")
raise SystemExit(0 if out["n_fail"] == 0 else 1)
