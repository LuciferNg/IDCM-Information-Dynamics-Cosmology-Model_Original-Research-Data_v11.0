#!/usr/bin/env python3
"""R7¹⁰-a／b：核基之閉式 —— 生產 data/38_kernel_basis_closed_form.json

閉式（本支證明並驗證）
    對 T = y^k Φ(y)（k = 0…24，deg ≤ 44），設其 S-展開（n = 1…44）係數為 b_n，
    b_0 := (T − Σ_{n≥1} b_n S_n)/S_0（S_0 = 2），則：
        值  v_k := Σ_n b_n u_n = −2 b_0
        槽數 Σc = Σ_n b_n
    於 y = 2（即 x = 1，S_n(2) = 2 ∀n）取值：
        T(2) = 2 Σ_n b_n + 2 b_0 = 2^k · Φ(2) = 2^k        （Φ(2) = 1，已核）
    ⟹  **Σc = 2^{k−1} + v_k/2**         （精確恆等式，k ≥ 1）

觀測律（本支核）
    v_k = 0（k 奇）｜v_k = 2^{k/2}（k 偶，k ≤ 22）｜v_{24} = 2¹² − 2
    ⟹ 邊界：k + deg Φ = 44（= N_d）時，v 較 2^{k/2} 少 2
"""
import json
import os

import sympy as sp

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE) if os.path.basename(HERE) == "oneoff" else HERE
if not os.path.isdir(os.path.join(ROOT, "data")):
    ROOT = os.path.dirname(ROOT)

ND = 44
ORD = 88
y = sp.symbols("y")
alpha = sp.symbols("alpha")
chk = []


def C(name, ok, detail=""):
    chk.append({"name": name, "ok": bool(ok), "detail": detail})


Phi = sp.Poly(sp.minimal_polynomial(2 * sp.cos(2 * sp.pi / ORD), alpha).subs(alpha, y), y)
DEG = Phi.degree()
S = {0: sp.Integer(2), 1: sp.Poly(y, y)}
for n in range(2, ND + 1):
    S[n] = sp.Poly(sp.expand(y * S[n - 1].as_expr() - S[n - 2].as_expr()), y)

C("Φ(2) = 1（y = 2 ⟺ x = 1 之取值）", Phi.as_expr().subs(y, 2) == 1,
  f"Φ(2) = {Phi.as_expr().subs(y, 2)}")
C("S_n(2) = 2 ∀n（核）", all(S[n].as_expr().subs(y, 2) == 2 for n in range(1, ND + 1)), "")


def to_S(expr):
    rem = sp.Poly(sp.expand(expr), y)
    coef = [sp.Integer(0)] * (ND + 1)
    for n in range(ND, 0, -1):
        if rem.as_expr() != 0 and rem.degree() == n:
            lc = rem.LC()
            coef[n] = lc
            rem = sp.Poly(sp.expand(rem.as_expr() - lc * S[n].as_expr()), y)
    # 餘式必為常數 ⟹ b_0 = 常數/2
    if rem.as_expr() != 0:
        assert rem.degree() == 0
        coef[0] = sp.Rational(rem.as_expr(), 2)
    return coef


rows = []
for k in range(0, 25):
    T = sp.expand(y**k * Phi.as_expr())
    b = to_S(T)
    v = -2 * b[0]
    sc = sum(b[1:])
    rows.append({"k": k, "value": str(v), "sum_c": int(sc),
                 "identity_rhs": str(2**(k - 1) + sp.Rational(v, 2)) if k >= 1 else "n/a",
                 "identity_ok": (k == 0) or (sc == 2**(k - 1) + sp.Rational(v, 2)),
                 "boundary": (k + DEG) >= ND})

bad = [r for r in rows if not r["identity_ok"]]
C("★ 恆等式 Σc = 2^{k−1} + v/2 對 k = 1…24 全部成立", len(bad) == 0,
  "反例：" + json.dumps(bad, ensure_ascii=False) if bad else "24/24 成立")

# 值之規律
law = []
for r in rows:
    k, v = r["k"], sp.Integer(r["value"])
    if k % 2 == 1:
        law.append(v == 0)
    else:
        j = k // 2
        law.append(v == (2**j if (k + DEG) < ND else 2**j - 2))
C("值之規律：奇 k ⟹ 0；偶 k ⟹ 2^{k/2}（k + degΦ < 44）；邊界 k = 24 ⟹ 2¹² − 2",
  all(law), "k=24 例外：2¹² − 2 = 4094")

C("邊界判據 k + deg Φ = 44 ⟺ k = 24（唯一）", [r["k"] for r in rows if r["boundary"]] == [24],
  f"deg Φ = {DEG}")

out = {
    "kind": "kernel_basis_closed_form",
    "identity": "Σc = 2^{k−1} + v_k/2（k ≥ 1），由 T(2) = 2^k·Φ(2) = 2^k 與 S_n(2) = 2 得",
    "value_law": "v_k = 0（k 奇）｜2^{k/2}（k 偶且 k + degΦ < 44）｜2^{k/2} − 2（k = 24，邊界）",
    "phi_at_2": str(Phi.as_expr().subs(y, 2)),
    "rows": rows,
    "checks": chk,
    "n_pass": sum(1 for c in chk if c["ok"]),
    "n_total": len(chk),
    "n_fail": sum(1 for c in chk if not c["ok"]),
}
with open(os.path.join(ROOT, "data", "38_kernel_basis_closed_form.json"), "w", encoding="utf-8") as fh:
    json.dump(out, fh, ensure_ascii=False, indent=1)

print("[INFO] 閉式核對（k, v, Σc, 2^{k−1}+v/2）")
for r in rows:
    print(f"  k={r['k']:2d}｜v={r['value']:>6s}｜Σc={r['sum_c']:>8d}｜RHS={r['identity_rhs']:>20s}｜{r['identity_ok']}")
print("")
for c in chk:
    print(("PASS  " if c["ok"] else "FAIL  ") + c["name"] + (f"  [{c['detail']}]" if c["detail"] else ""))
print(f"RESULT {out['n_pass']}/{out['n_total']} PASS")
raise SystemExit(0 if out["n_fail"] == 0 else 1)
