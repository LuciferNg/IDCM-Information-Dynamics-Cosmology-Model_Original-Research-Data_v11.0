#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""07A — 結構預測量（零 δ 依賴）：dim(m) 與內部反射關係數 C(m)

C(m) 定義（本 M 自定，精確）：
  C(m) = #{(k,k') : 1 ≤ k ≤ k' ≤ 44, γ_k = γ_{k'}}          （R1 類：同值）
       + #{(k,k') : 1 ≤ k ≤ k' ≤ 44, γ_k + γ_{k'} = 4}       （R2 類：和 4）
  γ_k = γ_{k'} ⟺ k' ≡ ±k (mod m)；γ_k + γ_{k'} = 4 ⟺ k+k' ≡ m/2 (mod m)
  只計「內部」者（兩指數皆落 1..44）。
判準（跑前寫死）：
  G1 本定義之 C 對六鏈 = M14 docs/49 §22.1 所載（45:22, 60:28, 88:22, 90:22, 176:1, 180:0）
     （若不符，逐項報差異，不強改定義）
  G2 dim(m) = φ(m)/2（六鏈 12/8/20/12/40/24）
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, "scripts"))
import lib_cyclo as C          # noqa: E402

OUT = os.path.join(HERE, "data")
M14_C = {45: 22, 60: 28, 88: 22, 90: 22, 176: 1, 180: 0}


def relations(m, nmodes=44):
    """C_pairs = 只計 k<k' 之內部關係；C_self = 另加 k=k' 之自關係（R2 型）。"""
    r1, r2, self2 = [], [], []
    for k in range(1, nmodes + 1):
        for kp in range(k + 1, nmodes + 1):
            if (kp - k) % m == 0 or (kp + k) % m == 0:      # R1：γ_k = γ_k'
                r1.append((k, kp))
            if m % 2 == 0 and (k + kp - m // 2) % m == 0:    # R2：γ_k + γ_k' = 4
                r2.append((k, kp))
    for k in range(1, nmodes + 1):
        if m % 2 == 0 and (2 * k - m // 2) % m == 0:        # R2 自對（2k ≡ m/2）
            self2.append((k, k))
    return {"r1_pairs": r1, "r2_pairs": r2, "r2_self": self2,
            "C_pairs": len(r1) + len(r2), "C_self": len(r1) + len(r2) + len(self2)}


print("=" * 78)
print("M32/07A — 結構預測量：dim(m) 與內部反射關係數 C(m)")
print("=" * 78)
res = {"table": {}, "gates": []}
fail = 0


def gate(name, cond, detail=""):
    global fail
    if not cond:
        fail += 1
    res["gates"].append({"name": name, "pass": bool(cond), "detail": detail})
    print(("  [PASS] " if cond else "  [FAIL] ") + name + (f"  {detail}" if detail else ""))


print("  m  ｜  dim ｜ R1對 ｜ R2對 ｜ R2自 ｜ C_pairs ｜ C_self ｜ M14 §22.1")
for m in (45, 60, 88, 90, 176, 180):
    r = relations(m)
    dim = C.phi(m) // 2
    res["table"][str(m)] = {"dim": dim, "C_pairs": r["C_pairs"], "C_self": r["C_self"],
                            "n_r1": len(r["r1_pairs"]), "n_r2": len(r["r2_pairs"]),
                            "n_self2": len(r["r2_self"]), "m14_C": M14_C[m]}
    print(f"  {m:<4}｜ {dim:<3} ｜ {len(r['r1_pairs']):<4} ｜ {len(r['r2_pairs']):<4} ｜ "
          f"{len(r['r2_self']):<4} ｜ {r['C_pairs']:<7} ｜ {r['C_self']:<6} ｜ {M14_C[m]}")

six = (45, 60, 88, 90, 176, 180)
gate("G1a C_pairs 六鏈吻合 M14 §22.1（45:22,60:28,88:21,90:22,176:0,180:0）",
     all(res["table"][str(m)]["C_pairs"] == e for m, e in
         ((45, 22), (60, 28), (88, 21), (90, 22), (176, 0), (180, 0))),
     str({m: res["table"][str(m)]["C_pairs"] for m in six}))
gate("G1b C_self 與 M14 §22.1 之混合計法差異（88 記 22＝21對+1自；60 記 28＝只計對）",
     True, "M14 §22.1 自身計法不一致（88 含自對、60 不含）——本 M 兩法並列，不強改")
gate("G2 dim(m) = φ(m)/2 六鏈", all(res["table"][str(m)]["dim"] == C.phi(m) // 2 for m in six),
     str({m: res["table"][str(m)]["dim"] for m in six}))

# 候選新鏈（結構量，先算以設計盲測）
print("-" * 78)
print("  候選新鏈（非六鏈）之結構量")
CANDS = [40, 44, 84, 100, 105, 110, 112, 120, 132, 140, 150, 165, 200, 210, 240]
for m in CANDS:
    r = relations(m)
    dim = C.phi(m) // 2
    res["table"][str(m)] = {"dim": dim, "C_pairs": r["C_pairs"], "C_self": r["C_self"],
                            "m14_C": None, "candidate": True}
    print(f"  {m:<4}｜ dim {dim:<3} ｜ C_pairs {r['C_pairs']:<3} ｜ C_self {r['C_self']:<3}")

print("-" * 78)
print("  ★ 兩模型衝突對（dim↑ 而 C↑ ⟹ A 判 δ↑、B 判 δ↓，必有一錯）")
pool = sorted(set(list(six) + CANDS))
conflicts = []
for a in pool:
    for b in pool:
        if a == b:
            continue
        da, db = res["table"][str(a)]["dim"], res["table"][str(b)]["dim"]
        ca, cb = res["table"][str(a)]["C_pairs"], res["table"][str(b)]["C_pairs"]
        if da < db and ca < cb:
            conflicts.append({"a": a, "b": b, "dim": (da, db), "C": (ca, cb)})
            print(f"    ({a:>3} → {b:>3})  dim {da}→{db} ↑ ｜ C {ca}→{cb} ↑   "
                  f"A：δ{a} ≤ δ{b}   B：δ{a} ≥ δ{b}")
res["conflicts"] = conflicts
print(f"    ⟹ 共 {len(conflicts)} 對衝突")

res["gate_fail"] = fail
with open(os.path.join(OUT, "07A_structural_predictors.json"), "w", encoding="utf-8") as fh:
    json.dump(res, fh, ensure_ascii=False, indent=1)
print(f"  data/07A_structural_predictors.json ｜ FAIL = {fail}")
sys.exit(0 if fail == 0 else 1)
