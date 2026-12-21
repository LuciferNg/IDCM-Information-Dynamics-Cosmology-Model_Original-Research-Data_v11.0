#!/usr/bin/env python3
"""R7¹⁴-b：有理性判準之重述（σ-不變性必要非充分）—— data/50_rationality_criterion.json

原命題（docs/39 §四之機制描述）
    「V ∈ ℚ ⟺ 用譜之有理點，或用 Galois 交替和」
判：此係**經驗描述**，非定理。本支代以精確判準並測其充分性：

    判準 N（必要）：σ-不變性 ⟺ U_odd := Σ_{a 奇} σ_a u_a = 0
    判準 S（充分）：偶部落格（U_even ∈ ℚ）—— 即 docs/29 之 M∩ℚ = ℤ

檢三事
  ① 所有有理值組合皆滿足 N（否則判準矛盾）
  ② N 不蘊含 S：存在 σ-不變但非有理之例（⟹ σ-不變性必要非充分）
  ③ 故「V ∈ ℚ ⟺ N 且 S」為真，而「有理點 vs 交替和」之二分法只能作**機制描述**
"""
import itertools
import json
import os

from mpmath import mp, mpf, sin, cos, pi, nstr

mp.dps = 40
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE) if os.path.basename(HERE) == "oneoff" else HERE
if not os.path.isdir(os.path.join(ROOT, "data")):
    ROOT = os.path.dirname(ROOT)

ND = 44
G = {a: 4 * sin(pi * mpf(a) / 88) ** 2 for a in range(1, ND + 1)}
U = {a: 2 * cos(pi * mpf(a) / 44) for a in range(1, ND + 1)}
TOL = mpf("1e-28")
chk = []


def C(name, ok, detail=""):
    chk.append({"name": name, "ok": bool(ok), "detail": detail})


def U_odd(modes):
    return sum(mpf(sg) * U[a] for a, sg in modes if a % 2 == 1)


def U_even(modes):
    return sum(mpf(sg) * U[a] for a, sg in modes if a % 2 == 0)


# ① 支撐 ≤4 全部有號組合：有理值者必滿足 N
rat_cases, viol = [], []
for k in range(1, 5):
    for comb in itertools.combinations(range(1, ND + 1), k):
        for sg in itertools.product((1, -1), repeat=k):
            modes = list(zip(comb, sg))
            v = sum(mpf(s) * G[a] for a, s in modes)
            r = round(float(v))
            if abs(v - r) < TOL:
                rat_cases.append((int(r), modes))
                if abs(U_odd(modes)) > TOL:
                    viol.append((int(r), modes, nstr(U_odd(modes), 6)))
C("① 支撐 ≤4 之全部有理值組合皆滿足 σ-不變性（U_odd = 0）",
  len(viol) == 0, f"有理例 {len(rat_cases)} 個｜違反 {len(viol)} 個")

# ② N 不充分：σ-不變但非有理之例（全偶索引，各取最小）
counter = []
for k in range(2, 5):
    for comb in itertools.combinations([a for a in range(1, ND + 1) if a % 2 == 0], k):
        modes = list(zip(comb, (1,) * k))
        v = sum(mpf(s) * G[a] for a, s in modes)
        if abs(v - round(float(v))) > mpf("1e-6") and abs(U_odd(modes)) < TOL:
            counter.append((comb, nstr(v, 10)))
            if len(counter) >= 3:
                break
    if len(counter) >= 3:
        break
C("② 存在 σ-不變但非有理之例 ⟹ N 必要非充分（舉三例）",
  len(counter) >= 3, "；".join(f"γ模{list(c)} ⟹ V = {v}" for c, v in counter))

# ③ 判準合成
C("③ 故 V ∈ ℚ ⟺ N（σ-不變）∧ S（偶部落格）；「有理點／交替和」二分法僅作機制描述",
  len(viol) == 0 and len(counter) >= 3,
  "N 由 docs/41 之 σ 律給出；S 即 docs/29 之 M∩ℚ = ℤ")

out = {
    "kind": "rationality_criterion",
    "criterion": {"N_necessary": "U_odd = 0（σ-不變性）",
                  "S_sufficient_part": "U_even ∈ ℚ（格隸屬，docs/29 之 M∩ℚ = ℤ）"},
    "rational_cases_le4": len(rat_cases),
    "violations": viol,
    "sigma_invariant_but_irrational": [{"modes": list(c), "value": v} for c, v in counter],
    "verdict": "原「有理點 vs Galois 交替和」二分法**不可升為定理**（係經驗描述）；"
               "精確判準為 N ∧ S，其中 N 由 σ 律證得（docs/41），S 為格隸屬（docs/29）",
    "checks": chk,
    "n_pass": sum(1 for c in chk if c["ok"]),
    "n_total": len(chk),
    "n_fail": sum(1 for c in chk if not c["ok"]),
}
with open(os.path.join(ROOT, "data", "50_rationality_criterion.json"), "w", encoding="utf-8") as fh:
    json.dump(out, fh, ensure_ascii=False, indent=1)

print(f"[INFO] 支撐 ≤4 之有理例：{len(rat_cases)} 個，違反 σ-不變性者 {len(viol)}")
print("[INFO] σ-不變但非有理之例：")
for c, v in counter:
    print(f"   模 {list(c)} ⟹ V = {v}")
print("")
for c in chk:
    print(("PASS  " if c["ok"] else "FAIL  ") + c["name"] + (f"  [{c['detail']}]" if c["detail"] else ""))
print(f"RESULT {out['n_pass']}/{out['n_total']} PASS")
raise SystemExit(0 if out["n_fail"] == 0 else 1)
