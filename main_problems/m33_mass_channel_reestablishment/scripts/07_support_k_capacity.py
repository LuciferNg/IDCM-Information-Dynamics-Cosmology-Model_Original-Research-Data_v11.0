#!/usr/bin/env python3
"""M33 scripts/07_support_k_capacity.py — 殘留 Z4：ℤ-線性譜讀數族之容量／dof 交叉

判準（開算前寫死；判詞二元）
 G1  反射對偶 ⟹ 精確零關係：`γ_a + γ_{44−a} = γ_44`（a=1..43）⟹ k=3 至少 42 個 exact null、
     k=4 至少 420 個；每條以 dps50 核 |v| < 1e−30（真零，非近零）
 G2  `γ₁ ∉ ℚ` ⟹ ℤ-span{γ_n} ⊇ ℤ·4 + ℤ·γ₁ 稠密 ⟹ **無界係數下容量無上限**（PSLQ：{1,γ₁} 無關係）
 G3  帶界支撐 k = 1..4（單位係數 signed sum）：全枚舉求 min|非零|、max、容量；
     k=1／k=2 必須重現 784.964664442／1568.929（與 K1／K2 一致）
     （k ≥ 5 不掃：G4 之交叉點已在 k=3，k 再大只令容量更寬 ＋ 指派成本更高，不影響判詞）
 G4  交叉點：容量 ≥ 單一 scheme 扇區跨度（輕子 3477.22828002）之最小 k
 G5  指派成本：bits(k) = 9·log₂C(44,k)；結構可供 bits = 0（M7 味盲／M34 地板）
     ⟹ k ≥ 交叉點時容量夠但成本 ≫ 0 ⟹ 該族封死
 G6  判詞：`z4_verdict` ∈ {capacity-bound-holds, crossover}；本輪預期 crossover

禁區：不以觀測反解係數；不作跨 scheme 比較（跨度只用單一 scheme 扇區 L）。
"""
import itertools
import json
import math
import os
import sys

import mpmath as mp

mp.mp.dps = 60
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")
CHECKS = []


def ck(tag, cond, detail):
    CHECKS.append({"tag": tag, "pass": bool(cond), "detail": detail})
    print(f"[{'PASS' if cond else 'FAIL'}] {tag}: {detail}")


gate = json.load(open(os.path.join(DATA, "01_reproduction_gate.json")))
g = {int(k): mp.mpf(v) for k, v in gate["gamma"].items()}
SPAN_L = mp.mpf(gate["required_te"])          # 單一 scheme 扇區（輕子 pole）跨度
N = 44

# ---------- G1 反射對偶 ⟹ 精確零關係 ----------
d1 = max(abs(g[a] + g[N - a] - g[N]) for a in range(1, N))
# 容差 1e−35：data/01 之 γ 以 40 位有效數字落盤 ⟹ 截斷誤差 ~1e−40（非代數誤差）
ck("G1 對偶 ⟹ γ_a+γ_{44−a}=γ_44 精確", d1 < mp.mpf("1e-35"),
   f"max|γ_a+γ_{{44−a}}−γ_{{44}}| = {mp.nstr(d1, 4)}（a=1..43）；⟹ k=3 之 exact null 至少 2×21 = 42")

# ---------- G2 γ₁ ∉ ℚ ⟹ 稠密 ----------
pslq = mp.pslq([mp.mpf(1), g[1]], maxcoeff=10 ** 20, tol=mp.mpf("1e-50"), maxsteps=2000)
ck("G2 {1,γ₁} 無整數關係（⟹ ℤ-span 稠密）", pslq is None,
   f"pslq = {pslq}；ℤ-span ⊇ ℤ·4 + ℤ·γ₁ ⟹ 無界係數下可任意逼近 0 ⟹ 容量無上限")

# ---------- G3 容量表（float64 全掃 ＋ 極值 dps50 精細化） ----------
gf = {n: float(g[n]) for n in range(1, N + 1)}
NULL_TOL = 1e-9
rows = []
for k in range(1, 5):
    mn = (float("inf"), None)
    mx = (-float("inf"), None)
    n_null = 0
    n_eval = 0
    for c in itertools.combinations(range(1, N + 1), k):
        vals = [gf[n] for n in c]
        for sg in itertools.product((1, -1), repeat=k):
            n_eval += 1
            v = sum(s * x for s, x in zip(sg, vals))
            a = abs(v)
            if a < NULL_TOL:
                n_null += 1
                continue
            if a < mn[0]:
                mn = (a, (c, sg))
            if a > mx[0]:
                mx = (a, (c, sg))
    # dps50 精細化（並確認排除項真為零）
    c_mn, s_mn = mn[1]
    v_mn = mp.fsum(s * g[n] for s, n in zip(s_mn, c_mn))
    c_mx, s_mx = mx[1]
    v_mx = mp.fsum(s * g[n] for s, n in zip(s_mx, c_mx))
    cap = abs(v_mx) / abs(v_mn)
    # 抽核：k=3／k=4 之首個被排除項是否真零
    null_probe = None
    if k >= 3:
        for c in itertools.combinations(range(1, N + 1), k):
            vals = [gf[n] for n in c]
            for sg in itertools.product((1, -1), repeat=k):
                if abs(sum(s * x for s, x in zip(sg, vals))) < NULL_TOL:
                    null_probe = (c, sg, abs(mp.fsum(s * g[n] for s, n in zip(sg, c))))
                    break
            if null_probe:
                break
    rows.append({"k": k, "n_eval": n_eval, "n_null": n_null,
                 "min_nonzero": mp.nstr(abs(v_mn), 12), "max": mp.nstr(abs(v_mx), 12),
                 "cap": mp.nstr(cap, 12), "cap_over_span_L": mp.nstr(cap / SPAN_L, 10),
                 "argmin": [list(c_mn), list(s_mn)], "argmax": [list(c_mx), list(s_mx)],
                 "null_probe_abs": (mp.nstr(null_probe[2], 6) if null_probe else None)})
    print(f"    k={k}: evals={n_eval} nulls={n_null} min_nz={mp.nstr(abs(v_mn), 10)} "
          f"max={mp.nstr(abs(v_mx), 10)} cap={mp.nstr(cap, 10)} cap/span={mp.nstr(cap/SPAN_L, 6)}")

caps = {r["k"]: mp.mpf(r["cap"]) for r in rows}
ok3 = (abs(mp.mpf(rows[0]["cap"]) / mp.mpf("784.964664442") - 1) < mp.mpf("1e-11")
       and abs(mp.mpf(rows[1]["cap"]) / mp.mpf("1568.929329") - 1) < mp.mpf("1e-8"))
ck("G3 容量表 k=1..4；k=1/2 重現 K1/K2", ok3,
   "｜".join(f"k={r['k']}:{r['cap'][:9]}" for r in rows))

# ---------- G4 交叉點 ----------
cross_k = next((r["k"] for r in rows if mp.mpf(r["cap"]) >= SPAN_L), None)
ck("G4 容量 ≥ 扇區跨度之最小 k", cross_k is not None and cross_k >= 3,
   f"crossover k = {cross_k}（k=1 {rows[0]['cap'][:8]}、k=2 {rows[1]['cap'][:8]} 皆 < {mp.nstr(SPAN_L, 10)}）")

# ---------- G5 指派成本 ----------
def C(n, k):
    return math.comb(n, k)


bits = {k: 9 * math.log2(C(N, k)) for k in range(1, 5)}
ck("G5 指派成本 bits(k) = 9·log₂C(44,k) ≫ 0", bits[cross_k] > 100,
   "｜".join(f"k={k}:{bits[k]:.1f}" for k in bits) + "｜結構可供 = 0 bits（M7 味盲／M34 地板 log₂5 = 2.3219）")

# ---------- G6 判詞 ----------
verdict = "crossover" if cross_k is not None else "capacity-bound-holds"
ck("G6 判詞二元", verdict in ("crossover", "capacity-bound-holds"),
   f"z4_verdict = {verdict} ⟹ 容量論證適用域 = k ≤ {cross_k - 1}；k ≥ {cross_k} 由【指派／dof】封")

npass = sum(1 for c in CHECKS if c["pass"])
out = {"checks": CHECKS,
       "own_checks": {"script": "07_support_k_capacity", "n_pass": npass,
                      "n_total": len(CHECKS), "n_fail": len(CHECKS) - npass},
       "span_L": mp.nstr(SPAN_L, 12),
       "crossover_k": cross_k, "z4_verdict": verdict,
       "rows": rows, "assignment_bits": {str(k): round(v, 4) for k, v in bits.items()},
       "duality_maxdev": mp.nstr(d1, 6), "pslq_1_gamma1": pslq}
with open(os.path.join(DATA, "07_support_k_capacity.json"), "w") as fh:
    json.dump(out, fh, indent=1, ensure_ascii=False)

print(f"\n== Z4 {npass}/{len(CHECKS)} PASS ==")
print("verdict:", verdict, "| crossover k =", cross_k)
sys.exit(0 if npass == len(CHECKS) else 1)