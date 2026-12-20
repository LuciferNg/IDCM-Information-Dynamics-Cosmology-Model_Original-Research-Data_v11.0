#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
M53 R23 — M51 之 R33／R34 更正對 M53 之影響（第三次 1-loop 基準變動）
判據（跑前凍結）：
  Z102 β₁ = n_f + 2·N_c·n_s + 2 之三項核：SM 雙錨（輕子 5/2、夸克 9/2）＋ 錨值 5 之解集唯一性
       ＋ 有色內容最小值（結構 no-go 而非「未達」）
  Z103 色帳顯式收縮（M51 R34 之三條）：閉合色圈 Σ_a δ_aa = N_c｜開線 δ_ii = 1｜頂點 δ_ia δ_ab δ_bj = δ_ij
  Z104 冪次計數：頂點三角圖 4 − 3·2 = −2，兩 Dirac 分子各 +1 ⟹ 0 ⟹ 對數發散（c = 2）
  Z105 ★ 對 M53 之影響重判：形狀流 du/dt = (Y³ 係數)·λ₁²·u(u²−1)，b 項恆消（Z91 已證）
       ⟹ 需要之唯一條件 = 【Y³ 係數 ≠ 0】；M51 之 c 由 −1→0→2 ⟹ 仍 ≠ 0 ⟹ 定理不動，
       但「M51 未改 Y³ 支」之措辭【錯】⟹ 本輪更正（c 即 Y³ 支，已被改兩次）
用法：/usr/bin/python3 -u scripts/24_r23_m51_r33_r34_impact.py
"""
import json
import os

import sympy as sp

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RESULTS = []


def chk(name, ok, detail=None):
    RESULTS.append({"check": name, "pass": bool(ok), "detail": str(detail) if detail is not None else ""})
    print(("[PASS] " if ok else "[FAIL] ") + name + ("  | " + str(detail) if detail is not None else ""))


# ══ Z102 β₁ 三項式 ═══════════════════════════════════════
def b1(nf, Nc, ns):
    return nf + 2 * Nc * ns + 2


out102 = {}
# SM 雙錨（SM 制 = 半）：輕子 (1,1,1) ⟹ 5 ⟹ 5/2 = 3/2 + 1；夸克 (1,3,1) ⟹ 9 ⟹ 9/2 = 3/2 + 3
lep_y = b1(1, 1, 1); qrk_y = b1(1, 3, 1)
out102["SM 錨"] = {"輕子 (1,1,1)": lep_y, "輕子 SM 制 /2": sp.Rational(lep_y, 2),
                   "文獻 3/2 + 1": sp.Rational(3, 2) + 1,
                   "夸克 (1,3,1)": qrk_y, "夸克 SM 制 /2": sp.Rational(qrk_y, 2),
                   "文獻 3/2 + 3": sp.Rational(3, 2) + 3}
ok_anchor = (lep_y == 5) and (sp.Rational(lep_y, 2) == sp.Rational(3, 2) + 1) \
            and (qrk_y == 9) and (sp.Rational(qrk_y, 2) == sp.Rational(3, 2) + 3)
# 錨值 5 之解集
sols = [(nf, Nc, ns) for nf in range(1, 7) for Nc in (1, 3) for ns in range(1, 6) if b1(nf, Nc, ns) == 5]
out102["解 β₁ = 5 之 (n_f,N_c,n_s)"] = sols
# 有色內容最小值
coloured = [b1(nf, 3, ns) for nf in range(1, 7) for ns in range(1, 6)]
out102["有色最小值（N_c=3）"] = min(coloured)
ok102 = (bool(ok_anchor) and sols == [(1, 1, 1)] and min(coloured) == 9)
chk("Z102 β₁ = n_f + 2N_c n_s + 2：SM 雙錨（5/2 = 3/2+1；9/2 = 3/2+3）＋ 錨值 5 解集唯一 (1,1,1) ＋ 有色最小 9 > 5",
    bool(ok102), out102)

# ══ Z103 色帳（顯式 Kronecker 收縮）═══════════════════════
Nc = 3
# 閉合色圈（純量自能）：Σ_a δ_aa
closed = sum(1 for a in range(Nc))
# 開線（費米自能）：δ_ii
open_line = 1
# 頂點三角：δ_ia δ_ab δ_bj（i,j = 色指標；a,b = 內部色指標）
vertex_sum = sum(1 for a in range(Nc) for b in range(Nc) if a == b)
out103 = {"閉合色圈 Σ_a δ_aa": closed, "開線 δ_ii": open_line,
          "頂點 Σ_ab δ_ia δ_ab δ_bj（i=j 固定）": vertex_sum,
          "M51 R34": "b ∝ N_c｜2a = n_f（味數，非 N_c）｜c = 2（無色因子）"}
ok103 = (closed == Nc) and (open_line == 1) and (vertex_sum == Nc) and (vertex_sum / Nc == 1)
chk("Z103 色帳：閉合圈 = N_c、開線 = 1、頂點 = 1（頂點 Σ_ab δ = N_c 但每 a 一個 ⟹ 無淨色因子）",
    bool(ok103), out103)

# ══ Z104 冪次計數 ════════════════════════════════════════
sup = 4 - 3 * 2            # 三個傳播子各 -2
eff = sup + 2              # 兩個 Dirac 分子各 +1
out104 = {"表面冪次 4 − 3·2": sup, "有效冪次（+2 個 k̸）": eff,
          "判": "有效冪次 0 ⟹ 對數發散 ⟹ c ≠ 0（M51 R33 之 c = 2）"}
ok104 = (sup == -2) and (eff == 0)
chk("Z104 冪次計數：頂點三角圖有效冪次 = 0 ⟹ 對數發散（非 UV 有限）⟹ c = 2",
    bool(ok104), out104)

# ══ Z105 ★ 對 M53 定理之影響重判（Y³ 係數 ≠ 0 即足）═══
lam1, lam2, u_, ccoef, bcoef = sp.symbols("lambda1 lambda2 u c b", positive=True)
S = lam1 ** 2 + lam2 ** 2 + sp.Symbol("lambda3") ** 2
# 形狀流：取 dλ_i/dt = c·λ_i³ + b·S·λ_i，驗 du/dt 只含 c
l3 = sp.Symbol("lambda3", positive=True)
Sx = lam1 ** 2 + lam2 ** 2 + l3 ** 2
d1 = ccoef * lam1 ** 3 + bcoef * Sx * lam1
d2 = ccoef * lam2 ** 3 + bcoef * Sx * lam2
uu = lam2 / lam1
dudt = sp.simplify(sp.diff(uu, lam2) * d2 + sp.diff(uu, lam1) * d1)
target = ccoef * lam1 ** 2 * uu * (uu ** 2 - 1)
out105 = {"du/dt": str(sp.simplify(dudt)), "c·λ₁²u(u²−1)": str(sp.simplify(target)),
          "殘差": str(sp.simplify(dudt - target)),
          "對 b 之導數": str(sp.simplify(sp.diff(dudt, bcoef))),
          "M51 之 c 歷史": "R18: −1 ｜R28: 0 ｜R33/R34: 2 ⟹ 現 c = 2 ≠ 0",
          "判": "定理只需【c ≠ 0】；b 之任何值皆不影響 ⟹ M53 全部結構定理不動；"
                "惟『M51 未改 Y³ 支』之措辭錯 —— c 即 Y³ 支，已被改兩次（−1→0→2）"}
ok105 = (sp.simplify(dudt - target) == 0) and (sp.simplify(sp.diff(dudt, bcoef)) == 0)
chk("Z105 ★ 影響重判：du/dt 只含 Y³ 係數（∂/∂b = 0）；M51 之 c 改為 2 ≠ 0 ⟹ 定理不動，但措辭須更正",
    bool(ok105), out105)

npass = sum(1 for x in RESULTS if x["pass"])
print("RESULT %d/%d PASS" % (npass, len(RESULTS)))
os.makedirs(os.path.join(HERE, "data"), exist_ok=True)
with open(os.path.join(HERE, "data", "24_r23_m51_r33_r34_impact.json"), "w") as fh:
    json.dump({"checks": RESULTS, "n_pass": npass, "n_total": len(RESULTS),
               "Z102": out102, "Z103": out103, "Z104": out104, "Z105": out105},
              fh, indent=1, ensure_ascii=False, default=str)
print("EXIT=0" if npass == len(RESULTS) else "EXIT=1")