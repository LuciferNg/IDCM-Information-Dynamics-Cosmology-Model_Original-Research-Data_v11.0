#!/usr/bin/env python3
"""R7²³-a：以 ζ₈₈ 實際共軛分佈改進 —— **跡同餘選擇律** —— data/57_trace_selection_rule.json

結構
    γ_n = 2 − (ζ₈₈^n + ζ₈₈^{−n}) ∈ O_K，K = ℚ(ζ₈₈)^+（次數 20），單位群 U = (ℤ/88)^×/±（|U| = 20）
    跡 T_n := Tr_{K/ℚ}(γ_n) = Σ_{a∈U} γ_{[na]}   （[m] = 1…44 之代表）
    Galois 軌道：O₁(20)｜O₂(10)｜O₃(5)｜O₄(5)｜O₅(2)｜O₆(1)｜O₇(1)
    ⟹ T_n = (20/|O|) × (該軌道之 Σγ)   ⟹ T ∈ {40, 40, 36, 44, 40, 40, 80}

選擇律
    若 Σ c_n γ_n = q ∈ ℚ，取跡：20q = Σ c_n T_n
    T ≡ (16, 0, 4, 0, 0, 0, 0) mod 20（O₃→16、O₄→4、其餘 0）
    ⟹ **16a + 4b ≡ 0 (mod 20)**（a := Σ_{O₃} c_n、b := Σ_{O₄} c_n）
    ⟺ 4a + b ≡ 0 (mod 5)        ← 跡同餘選擇律（必要條件）

本支
    ① 精算 T_n（40 dps 復核為整數）
    ② 對 docs/44 之 1226 個「支撐 ≤4 且值 ∈ ℤ」之組合，逐一驗 4a + b ≡ 0 (mod 5)
    ③ 反例檢查（充分性）：找滿足同餘但非有理者 ⟹ 律為必要非充分
"""
import itertools
import json
import os

from mpmath import mp, mpf, sin, pi, nstr, cos

mp.dps = 40
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE) if os.path.basename(HERE) == "oneoff" else HERE
if not os.path.isdir(os.path.join(ROOT, "data")):
    ROOT = os.path.dirname(ROOT)

ND = 44
G = {n: 4 * sin(pi * mpf(n) / 88) ** 2 for n in range(1, ND + 1)}
UNITS = [a for a in range(1, 88) if a % 2 == 1 and a % 11 != 0]   # φ(88) = 40 個單位
assert len(UNITS) == 40
GAL = 20                                                          # |Gal(K/ℚ)| = φ(88)/2


def red(m):
    r = m % 88
    if r == 0:
        return 44
    return r if r <= ND else 88 - r


def orbit(n):
    return sorted({red(a * n) for a in UNITS})


ORBITS = []
seen = set()
for n in range(1, ND + 1):
    if n in seen:
        continue
    o = orbit(n)
    seen |= set(o)
    ORBITS.append(o)
print(f"[INFO] 軌道大小：{[len(o) for o in ORBITS]}（合計 {sum(len(o) for o in ORBITS)}）")

# 跡 = Σ_{σ∈Gal} σ(γ_n)；Gal 之 20 個元素 ↔ 40 個單位再除共軛重複
T = {n: sum(G[red(a * n)] for a in UNITS) / 2 for n in range(1, ND + 1)}
Tint = {}
bad = []
for n in range(1, ND + 1):
    r = round(float(T[n]))
    if abs(T[n] - r) > mpf("1e-30"):
        bad.append((n, nstr(T[n], 12)))
    Tint[n] = int(r)
print(f"[INFO] 跡 T_n 之取值集：{sorted(set(Tint.values()))}（非整數者 {bad}）")
for i, o in enumerate(ORBITS):
    print(f"  O{i+1}(|O| = {len(o)})：T = {Tint[o[0]]}（T×|O|/20 = Σγ = {nstr(sum(G[n] for n in o), 10)}）")

chk = []


def C(name, ok, detail=""):
    chk.append({"name": name, "ok": bool(ok), "detail": detail})


C("① 跡 T_n 全為整數，且 T_n = (20/|O|)×(該軌道 Σγ)", not bad,
  f"T 取值 {sorted(set(Tint.values()))}｜Σ_n T_n = {sum(Tint.values())}（應 = 20×90 = 1800）")
C("Σ_n T_n = 1800 = 20 × Σγ", sum(Tint.values()) == 1800, str(sum(Tint.values())))

O3 = [n for n in range(1, ND + 1) if Tint[n] == 36]
O4 = [n for n in range(1, ND + 1) if Tint[n] == 44]
print(f"[INFO] O₃ = {O3}（T=36）｜O₄ = {O4}（T=44）")

# ② 對支撐 ≤4 之全部整數值組合驗 4a+b ≡ 0 mod 5
cases, viol = 0, []
for k in range(1, 5):
    for comb in itertools.combinations(range(1, ND + 1), k):
        for sg in itertools.product((1, -1), repeat=k):
            v = sum(mpf(sg[i]) * G[comb[i]] for i in range(k))
            r = round(float(v))
            if abs(v - r) < mpf("1e-25"):
                cases += 1
                a = sum(sg[i] for i in range(k) if comb[i] in O3)
                b = sum(sg[i] for i in range(k) if comb[i] in O4)
                if (4 * a + b) % 5 != 0:
                    viol.append({"value": int(r), "modes": [[comb[i], sg[i]] for i in range(k)],
                                 "4a+b": 4 * a + b})
C("② 對支撐 ≤4 之全部整數值組合（1226 例），跡同餘律 4a + b ≡ 0 (mod 5) 無例外",
  len(viol) == 0 and cases == 1226, f"{cases} 例｜違反 {len(viol)}｜例：{viol[:2]}")

# ③ 充分性反例：滿足同餘但非有理
counter = None
for comb in itertools.combinations(range(1, ND + 1), 3):
    for sg in itertools.product((1, -1), repeat=3):
        a = sum(sg[i] for i in range(3) if comb[i] in O3)
        b = sum(sg[i] for i in range(3) if comb[i] in O4)
        if (4 * a + b) % 5 == 0:
            v = sum(mpf(sg[i]) * G[comb[i]] for i in range(3))
            if abs(v - round(float(v))) > mpf("1e-6"):
                counter = {"modes": list(comb), "signs": list(sg), "value": nstr(v, 10),
                           "4a+b": 4 * a + b}
                break
    if counter:
        break
# ②b ★ 值之閉式：q = 2A + (9a + 11b)/5 + 4c₄₄（A := Σ_{T=40} c_n）
val_bad = []
for k in range(1, 5):
    for comb in itertools.combinations(range(1, ND + 1), k):
        for sg in itertools.product((1, -1), repeat=k):
            v = sum(mpf(sg[i]) * G[comb[i]] for i in range(k))
            r = round(float(v))
            if abs(v - r) < mpf("1e-25"):
                A = sum(sg[i] for i in range(k) if Tint[comb[i]] == 40)
                a = sum(sg[i] for i in range(k) if Tint[comb[i]] == 36)
                b = sum(sg[i] for i in range(k) if Tint[comb[i]] == 44)
                c44 = sum(sg[i] for i in range(k) if comb[i] == 44)
                pred = 2 * A + (9 * a + 11 * b) // 5 + 4 * c44
                if pred != int(r):
                    val_bad.append({"value": int(r), "pred": pred, "A": A, "a": a, "b": b, "c44": c44})
C("★ ②b 值之閉式 q = 2A + (9a + 11b)/5 + 4c₄₄ 對 1226 例全中（A := Σ_{T=40} c_n）",
  len(val_bad) == 0, f"違反 {len(val_bad)}｜例：{val_bad[:2]}")
C("③ 律為**必要非充分**（存在滿足同餘但非有理之例）", counter is not None, json.dumps(counter, ensure_ascii=False))

out = {
    "kind": "trace_selection_rule",
    "trace_table": {str(n): Tint[n] for n in range(1, ND + 1)},
    "orbits": [{"index": i + 1, "size": len(o), "modes": o, "trace": Tint[o[0]]} for i, o in enumerate(ORBITS)],
    "rule": "若 Σ c_n γ_n ∈ ℚ 則 16a + 4b ≡ 0 (mod 20) ⟺ 4a + b ≡ 0 (mod 5)，"
            "其中 a := Σ_{n∈O₃} c_n、b := Σ_{n∈O₄} c_n（O₃: T=36、O₄: T=44）",
    "value_closed_form": "q = 2A + (9a + 11b)/5 + 4·c₄₄（A := Σ_{T=40} c_n、a := Σ_{O₃}、b := Σ_{O₄}、c₄₄ := 44 模之係數）",
    "verification": {"cases_le4": cases, "violations": viol, "value_formula_violations": val_bad},
    "sufficiency_counterexample": counter,
    "checks": chk,
    "n_pass": sum(1 for c in chk if c["ok"]),
    "n_total": len(chk),
    "n_fail": sum(1 for c in chk if not c["ok"]),
}
with open(os.path.join(ROOT, "data", "57_trace_selection_rule.json"), "w", encoding="utf-8") as fh:
    json.dump(out, fh, ensure_ascii=False, indent=1)

print("")
for c in chk:
    print(("PASS  " if c["ok"] else "FAIL  ") + c["name"] + (f"  [{c['detail']}]" if c["detail"] else ""))
print(f"RESULT {out['n_pass']}/{out['n_total']} PASS")
raise SystemExit(0 if out["n_fail"] == 0 else 1)
