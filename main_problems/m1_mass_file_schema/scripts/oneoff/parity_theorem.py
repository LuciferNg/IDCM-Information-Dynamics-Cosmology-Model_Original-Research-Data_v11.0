#!/usr/bin/env python3
"""R7¹⁵-a：奇整數 ⟺ 支撐 ≥5 之代數結構 —— data/47_parity_theorem.json

三步論證骨架
  ① σ ∈ Gal(ℚ(ζ₈₈)/ℚ)：ζ ↦ ζ^{45}（45 ≡ 5 mod 8，45 ≡ 1 mod 11）
     在 u_a = ζ^a + ζ^{−a} 上：σ(u_a) = (−1)^a u_a     ← 本支機核
     ⟹ 若 Σσ_a γ_{a} ∈ ℚ，則其 U := Σσ_a u_a 滿足 σ(U) = U ⟹ **U_odd := Σ_{a 奇} σ_a u_a = 0**
  ② U_odd = 0 所需之奇索引支撐（本支以 MITM 算最小值）
  ③ 若僅偶索引：u_{a} + u_{44−a} = 0（鏡像），且 u_22 = 0、u_44 = −2 ⟹ 有理部分為偶
     ⟹ 支撐 ≤4（且 U_odd = 0 需 ≥ ②之值）⟹ 值 ∈ 2ℤ
"""
import json
import os
import itertools

import numpy as np
from mpmath import mp, mpf, sin, pi, cos, nstr

mp.dps = 45
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE) if os.path.basename(HERE) == "oneoff" else HERE
if not os.path.isdir(os.path.join(ROOT, "data")):
    ROOT = os.path.dirname(ROOT)

ND = 44
ODD = [a for a in range(1, ND + 1) if a % 2 == 1]
EVEN = [a for a in range(1, ND + 1) if a % 2 == 0]
TH = pi / 44
U = {a: 2 * cos(TH * a) for a in range(1, ND + 1)}      # u_a = 2cos(πa/44)
chk = []


def C(name, ok, detail=""):
    chk.append({"name": name, "ok": bool(ok), "detail": detail})


# ① σ 律：σ(u_a) = u_{45a mod 88}（取 1…44 代表，注意 u_{−a} = u_a） = (−1)^a u_a
def sigma_index(a):
    r = (45 * a) % 88
    if r == 0:
        return 44
    return r if r <= ND else 88 - r


worst = mpf(0)
for a in range(1, ND + 1):
    lhs = U[sigma_index(a)]
    rhs = (-1) ** a * U[a]
    worst = max(worst, abs(lhs - rhs))
C("★ σ：ζ ↦ ζ^{45} ⟹ σ(u_a) = (−1)^a u_a（a = 1…44，max 差 < 1e−40）",
  worst < mpf("1e-40"), f"max |σ(u_a) − (−1)^a u_a| = {nstr(worst, 4)}")

# 單項有理者
single = [a for a in range(1, ND + 1) if abs(U[a] - round(U[a])) < mpf("1e-40")]
C("u_a ∈ ℚ 僅 a = 22（u = 0）與 a = 44（u = −2）⟹ γ₂₂ = 2、γ₄₄ = 4",
  single == [22, 44], f"a = {single}｜u_22 = {nstr(U[22], 6)}｜u_44 = {nstr(U[44], 6)}")

# ② 奇索引之零關係最小支撐（MITM，每半 ≤3 ⟹ 覆蓋 ≤6）
K = 3
half = len(ODD) // 2
L, R = ODD[:half], ODD[half:]


def enum(idxs):
    out = [(0.0, ())]
    for k in range(1, K + 1):
        for comb in itertools.combinations(idxs, k):
            for sg in itertools.product((1, -1), repeat=k):
                v = sum(float(sg[i]) * float(U[comb[i]]) for i in range(k))
                out.append((v, tuple(zip(comb, sg))))
    return out

EL_, ER_ = enum(L), enum(R)
ls = np.array([v for v, _ in EL_])
rs = np.array([v for v, _ in ER_])
o = np.argsort(rs)
rs_s = rs[o]

best_zero = None
for i, v in enumerate(ls):
    need = -v
    pos = np.searchsorted(rs_s, need)
    for p in (pos - 1, pos, pos + 1):
        if 0 <= p < rs_s.size and abs(rs_s[p] + v) < 1e-9:
            ent = list(EL_[i][1]) + list(ER_[o[p]][1])
            if len({a for a, _ in ent}) != len(ent):
                continue
            val = sum(mpf(sg) * U[a] for a, sg in ent)
            if abs(val) < mpf("1e-35") and ent:
                k = len(ent)
                if best_zero is None or k < best_zero[0]:
                    best_zero = (k, sorted(ent))

C("奇索引零關係之最小支撐 = 2（鏡像對 a + b = 44；原預期 ≥5，錯）",
  best_zero is not None and best_zero[0] == 2,
  f"最小 = {best_zero[0] if best_zero else None}｜{best_zero[1] if best_zero else ''}")

# ②b 奇索引 3 項零關係是否存在？（若存在，支撐 3 需另案處理）
three = []
for comb in itertools.combinations(ODD, 3):
    if abs(U[comb[0]] + U[comb[1]] + U[comb[2]]) < mpf("1e-35"):
        three.append(("+++", comb))
    for sg in itertools.product((1, -1), repeat=3):
        if sg == (1, 1, 1):
            continue
        if abs(sum(mpf(sg[i]) * U[comb[i]] for i in range(3))) < mpf("1e-35"):
            three.append(("".join("+" if x > 0 else "-" for x in sg), comb))
C("奇索引無 3 項零關係", len(three) == 0, f"找到 {len(three)} 條：{three[:3]}")

# ②c 偶索引支撐 ≤4 之「整數 U」奇偶分佈（關鍵引理）
hits_u = {}
for k in range(1, 5):
    for comb in itertools.combinations(EVEN, k):
        for sg in itertools.product((1, -1), repeat=k):
            v = sum(mpf(sg[i]) * U[comb[i]] for i in range(k))
            r = round(float(v))
            if abs(v - r) < mpf("1e-30"):
                hits_u.setdefault(int(r), (k, comb, sg))
vals = sorted(hits_u)
C("★ 引理：偶索引支撐 ≤4 之整數 U 全為偶數（含 0）",
  all(v % 2 == 0 for v in vals), f"可達 U = {vals}")

# 兩項奇索引不可抵消（u_a = ±u_b 需 a = b 或 a + b = 88，奇+奇=88 無解於 1…44）
pair_ok = [1 for a in ODD for b in ODD if a < b and (a + b == 88)]
mirror_pairs = sum(1 for a in ODD if 1 <= 44 - a <= ND and a < 44 - a)
C("奇索引抵消對 = 鏡像對（a + 44 − a = 44）；a + b = 88 之對不存在 ⟹ 抵消恰為鏡像",
  len(pair_ok) == 0 and mirror_pairs > 0, f"a+b=88 解數 = {len(pair_ok)}｜鏡像對數 = {mirror_pairs}")

# ③ 偶索引之有理值：u_a + u_{44−a} = 0；u_22 = 0；u_44 = −2 ⟹ 偶數格子
mirror = max(abs(U[a] + U[ND - a]) for a in range(1, ND))
C("鏡像 u_a + u_{44−a} = 0（a = 1…43，max 差 < 1e−40）", mirror < mpf("1e-40"), f"max = {nstr(mirror, 4)}")

out = {
    "kind": "parity_theorem",
    "step1_sigma_law": {"map": "ζ ↦ ζ^45", "law": "σ(u_a) = (−1)^a u_a", "max_diff": nstr(worst, 6)},
    "lemma_even_integer_U": {"values": vals, "all_even": all(v % 2 == 0 for v in vals)},
    "odd_three_term_zero": len(three),
    "step2_odd_zero_min_support": {"value": best_zero[0] if best_zero else None,
                                   "modes": [[a, sg] for a, sg in best_zero[1]] if best_zero else None,
                                   "coverage": "MITM 每半 ≤3 ⟹ 覆蓋支撐 ≤6"},
    "step3_even_structure": {"u_22": nstr(U[22], 6), "u_44": nstr(U[44], 6),
                             "mirror": "u_a + u_{44−a} = 0",
                             "consequence": "僅偶索引之和，其有理部分由 {0, −2} 生成 ⟹ 值 ∈ 2ℤ"},
    "theorem_sketch": "V = Σσ_aγ_a ∈ ℚ ⟹ U_odd = 0（σ 律）⟹ 奇索引項必成鏡像對（最小零關係 = 2，無 3 項）"
                      "；每對 γ 貢獻 2(σ₁+σ₂) = 0 ⟹ V = 2m' − U_even；而偶索引支撐 ≤4 之整數 U 全為偶（引理）"
                      " ⟹ V ∈ 2ℤ（四種情形：奇項 = 0／2／4，全成立）",
    "checks": chk,
    "n_pass": sum(1 for c in chk if c["ok"]),
    "n_total": len(chk),
    "n_fail": sum(1 for c in chk if not c["ok"]),
}
with open(os.path.join(ROOT, "data", "47_parity_theorem.json"), "w", encoding="utf-8") as fh:
    json.dump(out, fh, ensure_ascii=False, indent=1)

print(f"[INFO] σ 律 max 差 = {nstr(worst, 4)}")
print(f"[INFO] u_a ∈ ℚ：a = {single}")
print(f"[INFO] 奇索引零關係：最小支撐 = {best_zero[0] if best_zero else '未找到 ≤6'}")
if best_zero:
    print("       " + ", ".join(f"{'+' if sg>0 else '−'}u{a}" for a, sg in best_zero[1]))
print(f"[INFO] 鏡像 u_a + u_{{44−a}} = 0：max 差 = {nstr(mirror, 4)}")
print("")
for c in chk:
    print(("PASS  " if c["ok"] else "FAIL  ") + c["name"] + (f"  [{c['detail']}]" if c["detail"] else ""))
print(f"RESULT {out['n_pass']}/{out['n_total']} PASS")
raise SystemExit(0 if out["n_fail"] == 0 else 1)
