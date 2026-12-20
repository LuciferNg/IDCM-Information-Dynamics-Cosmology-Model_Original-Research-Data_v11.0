#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
M53 R24 — M51 R35 之 (A,B) 分解核（併入 R23 之 c 更正）
判據（跑前凍結）：
  Z106 (A,B) 分解：A = n_f + 2（費米腿 ＋ 頂點）｜B = 2·N_c·n_s（純量自能）；
       夸克 (n_f,N_c,n_s) = (1,3,1) ⟹ (A,B) = (3,6)，與 R28 之 (2a,b) = (3,6)【逐值相同】
  Z107 「相同係巧合」之機核：n_f = 2 ⟹ A = 4 ≠ N_c = 3 ⟹ 一分離即不同（M51 之警告成立）
  Z108 β₁ = A + B ≡ n_f + 2·N_c·n_s + 2（與 R34 式逐項相同）
  Z109 我方措辭更正：Y³ 係數 = A（非 c）；c = 2 只係 A 之頂點部分
用法：/usr/bin/python3 -u scripts/25_r24_m51_r35_ablation.py
"""
import json
import os

import sympy as sp

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RESULTS = []


def chk(name, ok, detail=None):
    RESULTS.append({"check": name, "pass": bool(ok), "detail": str(detail) if detail is not None else ""})
    print(("[PASS] " if ok else "[FAIL] ") + name + ("  | " + str(detail) if detail is not None else ""))


def AB(nf, Nc, ns):
    return nf + 2, 2 * Nc * ns


def beta1(nf, Nc, ns):
    A, B = AB(nf, Nc, ns)
    return A + B


# ══ Z106 夸克情形之逐值相同 ═══════════════════════════════
nf, Nc, ns = 1, 3, 1
A_q, B_q = AB(nf, Nc, ns)
# R28 舊參數化：2a = N（N = 含色 Dirac = 3）、b = 2·N·n_s（n_s = 1）
old_2a, old_b = 3, 2 * 3 * 1
out106 = {"R34 (A,B)": [A_q, B_q], "R28 (2a,b)": [old_2a, old_b],
          "逐值相同": [A_q == old_2a, B_q == old_b],
          "巧合之來源": "A = n_f + 2 = 1 + 2 = 3 = N_c（數值巧合）"}
ok106 = (A_q == old_2a) and (B_q == old_b) and (A_q == Nc)
chk("Z106 (A,B) 分解：夸克 (1,3,1) ⟹ (A,B) = (3,6) 與 R28 之 (2a,b) 逐值相同（巧合因 n_f+2 = N_c）",
    bool(ok106), out106)

# ══ Z107 一換內容即分離 ══════════════════════════════════
out107 = {}
ok107 = True
for (a_, b_, c_) in ((1, 3, 1), (2, 3, 1), (3, 3, 1), (1, 1, 1), (1, 3, 2)):
    A_, B_ = AB(a_, b_, c_)
    out107[str((a_, b_, c_))] = {"A": A_, "N_c": b_, "A == N_c": A_ == b_, "β₁": A_ + B_}
    if (a_, b_, c_) == (2, 3, 1):
        ok107 &= (A_ != b_)
ok107 &= (AB(1, 3, 1)[0] == 3)
chk("Z107 「相同係巧合」：n_f = 2 時 A = 4 ≠ N_c = 3 ⟹ 一分離即不同（M51 之警告成立）",
    bool(ok107), out107)

# ══ Z108 β₁ = A + B ≡ n_f + 2N_c n_s + 2 ════════════════
ok108 = True
detail108 = {}
for (a_, b_, c_) in ((1, 1, 1), (1, 3, 1), (1, 3, 2), (2, 3, 1), (1, 1, 5)):
    lhs = beta1(a_, b_, c_)
    rhs = a_ + 2 * b_ * c_ + 2
    detail108[str((a_, b_, c_))] = [lhs, rhs]
    ok108 &= (lhs == rhs)
chk("Z108 β₁ = A + B ≡ n_f + 2·N_c·n_s + 2（五組內容逐項相同）", bool(ok108), detail108)

# ══ Z109 措辭更正（Y³ 係數 = A，非 c）══════════════════════
y1, y2, y3, A_, B_ = sp.symbols("y1 y2 y3 A B", positive=True)
S = y1 ** 2 + y2 ** 2 + y3 ** 2
d1 = A_ * y1 ** 3 + B_ * S * y1
d2 = A_ * y2 ** 3 + B_ * S * y2
u2 = y2 / y1
du2 = sp.simplify(sp.diff(u2, y2) * d2 + sp.diff(u2, y1) * d1)
target = A_ * y1 ** 2 * u2 * (u2 ** 2 - 1)
out109 = {"du₂/dt": str(sp.simplify(du2)), "A·y₁²·u₂(u₂²−1)": str(sp.simplify(target)),
          "殘差": str(sp.simplify(du2 - target)), "∂/∂B": str(sp.simplify(sp.diff(du2, B_))),
          "措辭更正": "Y³ 係數 = A = n_f + 2（費米腿 ＋ 頂點 c = 2）；R23 寫「c 即 Y³ 係數」不精確"}
ok109 = (sp.simplify(du2 - target) == 0) and (sp.simplify(sp.diff(du2, B_)) == 0)
chk("Z109 措辭更正：形狀流只由 A = n_f + 2（費米腿＋頂點）決定，B 恆消 ⟹ R23 之「c 即 Y³ 係數」改為 A",
    bool(ok109), out109)

npass = sum(1 for x in RESULTS if x["pass"])
print("RESULT %d/%d PASS" % (npass, len(RESULTS)))
os.makedirs(os.path.join(HERE, "data"), exist_ok=True)
with open(os.path.join(HERE, "data", "25_r24_m51_r35_ablation.json"), "w") as fh:
    json.dump({"checks": RESULTS, "n_pass": npass, "n_total": len(RESULTS),
               "Z106": out106, "Z107": out107, "Z108": detail108, "Z109": out109},
              fh, indent=1, ensure_ascii=False, default=str)
print("EXIT=0" if npass == len(RESULTS) else "EXIT=1")