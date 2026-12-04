#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M35 scripts/01 — 階2有向價對：結構層審計（零上游 import）
產物: data/01_pair_structure_audit.json
判據:
  A1  946 價對 = C(44,2)；|Δ| 類 43，類大小恰 44−Δ
  A2  parity(Σ) ≡ parity(Δ) 對所有整數恆真（Σ−Δ = 2a）⟹ 零檢定力（恆真，非結構定理）
  A3  43 類不可為任何群軌道：軌大小必整除群階；43∤88、42∤…（逐一驗）
  A4  載體誘導作用 census：由 D88 誘導到 44-模集之良定義映射只有 V4={e,r^44,s_0,s_44}
      ⟹ 946 對上 484 軌；ℤ44 標籤重標作用 ⟹ 22 軌；兩者皆非 3
  A5  陷阱記錄: 對 D88 全部 276 個子群做（非法）軌道普查，恰有 1 個給 3 軌
      (V4=<r^44,r^43s>)；良定義檢定: 反射 s_k (k∉{0,44}) 把模類映到非模類
      （例: 位置 42 與 46 同屬模 42，s_43 映 42→1、46→3）⟹ 該 3 軌分割係偽
"""
import json
import os
from collections import Counter

L = 88
M = 44
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")
os.makedirs(OUT, exist_ok=True)
report = {}

# ---------- helpers ----------
def mode_of(j):
    """position j in Z88 -> mode class n in 1..44 (n ~ 88-n; 44 = Nyquist)."""
    j %= L
    if j == 0:
        return 44
    x = min(j, L - j)
    return 44 if x == 44 else x

def gen_rot(a):
    return tuple(mode_of(n + a) for n in range(1, M + 1))

def gen_ref(k):
    return tuple(mode_of(k - n) for n in range(1, M + 1))

pairs = [(a, b) for a in range(1, M + 1) for b in range(a + 1, M + 1)]

def orbit_partition(pair_list, gens):
    seen = set()
    orbs = []
    for p in pair_list:
        if p in seen:
            continue
        comp = {p}
        frontier = [p]
        while frontier:
            a, b = frontier.pop()
            for g in gens:
                x, y = g[a - 1], g[b - 1]
                r = (x, y) if x < y else (y, x)
                if r not in comp:
                    comp.add(r)
                    frontier.append(r)
        seen |= comp
        orbs.append(sorted(comp))
    return orbs

# ---------- A1 ----------
delta_cls = {}
for a, b in pairs:
    delta_cls.setdefault(b - a, []).append((a, b))
A1 = {
    "n_pairs": len(pairs),
    "expected_C44_2": M * (M - 1) // 2,
    "n_delta_classes": len(delta_cls),
    "class_size_equals_44_minus_delta": all(len(v) == M - d for d, v in delta_cls.items()),
    "sum_of_class_sizes": sum(len(v) for v in delta_cls.values()),
    "min_max_class_size": [min(len(v) for v in delta_cls.values()), max(len(v) for v in delta_cls.values())],
}
assert A1["n_pairs"] == A1["expected_C44_2"] == 946
assert A1["n_delta_classes"] == 43
assert A1["class_size_equals_44_minus_delta"] and A1["sum_of_class_sizes"] == 946
report["A1_delta_classification"] = A1

# ---------- A2 ----------
bad_parity = [(a, b) for a, b in pairs if ((a + b) - (b - a)) % 2 != 0]
A2 = {
    "claim": "parity(Sigma) == parity(Delta)",
    "violations": len(bad_parity),
    "identity": "(a+b)-(b-a) = 2a",
    "verdict": "恆真（所有整數對），非結構定理，零檢定力",
}
assert len(bad_parity) == 0
report["A2_parity_tautology"] = A2

# ---------- A3 ----------
# Orbit size of ANY subgroup G <= D88 must divide |G|, hence must divide |D88| = 176.
# Delta classes have sizes 1..43; only sizes dividing 176 could possibly be orbits.
divs176 = sorted(d for d in range(1, 177) if 176 % d == 0)
sizes = sorted(len(v) for v in delta_cls.values())
impossible = [s for s in sizes if 176 % s != 0]
A3 = {
    "orbit_sizes": sizes,
    "divisors_of_176": divs176,
    "fact": "任一子群 G<=D88 之軌大小整除 |G|，故整除 |D88| = 176",
    "sizes_not_dividing_176": impossible,
    "n_impossible": len(impossible),
    "carrier_group_orders": {"D88": 176, "V4": 4, "Z44_label": 44},
    "verdict": (
        f"43 類之大小 {sizes[0]}..{sizes[-1]} 中 {len(impossible)} 個不整除 176 ⟹ "
        "43 類不可能是任何 D88 子群之軌道分割；43 只係集合論類數（整除性證明，補強 M14 docs/22）"
    ),
}
report["A3_no_group_orbits_of_43_classes"] = A3

# ---------- A4 ----------
def well_defined_rot(a):
    for n in range(1, M + 1):
        if n == M:
            continue
        if mode_of(n + a) != mode_of((L - n) + a):
            return False
    return True

def well_defined_ref(k):
    for n in range(1, M + 1):
        if n == M:
            continue
        if mode_of(k - n) != mode_of(k - (L - n)):
            return False
    return True

valid_rot = [a for a in range(L) if well_defined_rot(a)]
valid_ref = [k for k in range(L) if well_defined_ref(k)]

# carrier-induced group: {r^0, r^44, s_0, s_44} (Klein four); verify closure on modes
def compose(p, q):
    return tuple(p[q[i] - 1] for i in range(M))

V4_gens = [gen_rot(0), gen_rot(44), gen_ref(0), gen_ref(44)]
V4_set = set(V4_gens)
closure_ok = all(compose(p, q) in V4_set for p in V4_gens for q in V4_gens)
orbs_carrier = orbit_partition(pairs, [gen_rot(44), gen_ref(0)])

# (ii) pure LABEL relabeling on the 44 mode indices (NOT induced by positions): n -> ((n-1+k) mod 44)+1
def label_shift(k):
    return tuple(((n - 1 + k) % M) + 1 for n in range(1, M + 1))
orbs_z44 = orbit_partition(pairs, [label_shift(1)])
orbs_z44_half = orbit_partition(pairs, [label_shift(2)])

# (iii) folded maps n -> mode_of(n+k) for k not in {0,44} are ill-defined: reject, do not count
folded_bad = [a for a in range(L) if a not in valid_rot]

A4 = {
    "valid_rotations_on_modes": valid_rot,
    "valid_reflections_on_modes": valid_ref,
    "carrier_induced_group": "V4 = {e, r^44, s_0, s_44}",
    "V4_closure_on_modes": closure_ok,
    "orbits_under_carrier_V4": len(orbs_carrier),
    "carrier_orbit_size_histogram": dict(Counter(len(o) for o in orbs_carrier)),
    "orbits_under_Z44_label_relabel": len(orbs_z44),
    "orbits_under_Z22_label_relabel": len(orbs_z44_half),
    "folded_maps_rejected_ill_defined": len(folded_bad),
    "any_gives_3": 3 in {len(orbs_carrier), len(orbs_z44), len(orbs_z44_half)},
    "verdict": "載體誘導良定義作用只得 V4（484 軌）；純標籤重標 ℤ44 給 22 軌、ℤ22 給 ?；折疊映射若非 k∈{0,44} 則不良定義，已拒算；皆非 3",
}
assert closure_ok
report["A4_carrier_action_census"] = A4

# ---------- A5 trap log ----------
divs = [d for d in range(1, L + 1) if L % d == 0]
subs = []
for d in divs:
    subs.append((f"<r^{d}>", [gen_rot(d)]))
    for k in range(d):
        subs.append((f"<r^{d}, r^{k}s>", [gen_rot(d), gen_ref(k)]))
for k in range(L):
    subs.append((f"<r^{k}s>", [gen_ref(k)]))

dist = Counter()
three_subs = []
for name, gens in subs:
    c = len(orbit_partition(pairs, gens))
    dist[c] += 1
    if c == 3:
        three_subs.append(name)

# counter-example of ill-definedness
demo = {
    "mode": 42,
    "representatives": [42, L - 42],
    "s_43_images": [mode_of(43 - 42), mode_of(43 - (L - 42))],
    "same_mode": mode_of(43 - 42) == mode_of(43 - (L - 42)),
}
A5 = {
    "census_scope": "D88 之全部子群（276 個，含非法誘導映射）",
    "orbit_count_distribution_head": {str(k): dist[k] for k in sorted(dist)[:12]},
    "n_subgroups_with_exactly_3_orbits": len(three_subs),
    "the_lure": three_subs,
    "ill_defined_demo": demo,
    "verdict": "★陷阱：恰一個子群給 3 軌，但其生成元含 s_43（反射），把同一模類的兩個代表位置映到不同模 ⟹ 該『3 軌』為偽，禁止引用",
}
assert len(three_subs) == 1 and not demo["same_mode"]
report["A5_trap_three_orbit_lure"] = A5

with open(os.path.join(OUT, "01_pair_structure_audit.json"), "w", encoding="utf-8") as f:
    json.dump(report, f, ensure_ascii=False, indent=2)

print("=== M35 scripts/01 — 階2有向價對 結構層審計 ===")
print(f"A1  946 價對 | 43 類 | 類大小 44−Δ: {A1['class_size_equals_44_minus_delta']} | Σ={A1['sum_of_class_sizes']}")
print(f"A2  parity(Σ)≡parity(Δ) 違例 {A2['violations']} —— 恆真，零檢定力")
print(f"A3  軌大小必整除 |D88|=176 ⟹ 43 類中 {A3['n_impossible']} 個大小不可能係軌道（不整除 176）")
print(f"A4  良定義旋轉 {valid_rot} / 反射 {valid_ref} ⟹ 載體群 V4，軌數 {A4['orbits_under_carrier_V4']}；"
      f"ℤ44 標籤重標 {A4['orbits_under_Z44_label_relabel']}；ℤ22 {A4['orbits_under_Z22_label_relabel']}；"
      f"折疊映射拒算 {A4['folded_maps_rejected_ill_defined']} 個")
print(f"A5  276 子群非法普查：3 軌者 {len(three_subs)} 個 → {three_subs}；良定義反例 mode42 代表 {demo['representatives']} → {demo['s_43_images']}")
print(f"data -> {os.path.join(OUT, '01_pair_structure_audit.json')}")
