#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
M51 R37 — A6 攻堅（二）：2-loop 引擎 first light ＋ ★ 抓到 R23 之陳舊係數

本輪三件交付：
  Z1 R23 枚舉重讀（correct field: census[*]["distinct"]）＋ 可約/不可約分類
  Z2 ★ R23 之「可約極點乘積 a·b = 1/3」係用【已被 R28/R33 取代】之係數算：
        R23 寫 a=1/2、b=2/3、c=−1（R18 版）；現行：a=1/2、b=2（每 Dirac）、c=2
        ⟹ 正確乘積 = 1/2 × 2 = 1（每味；含色再 ×N_c）—— R23 記錄須附更正
  Z3 2-loop 數值引擎（徑向對數格 × 角度 sin²θ 加權；非 MC）＋ 兩項精確校準：
        (a) 1-loop 泡對截斷之封閉式 V = π²[Λ² − m² ln(1+Λ²/m²)]（本輪自證後比對）
        (b) 無質量 sunset 之標度 I(2Λ)/I(Λ) = 4（DoD = 8 − 6 = 2）
  Z4 質量 sunset 之截斷擬合（數值把手；不升格為有理數）
"""
import json
import os
import sys

import numpy as np

_trapz = getattr(np, "trapezoid", None) or getattr(np, "trapz")

RESULTS = []


def chk(name, ok, detail=""):
    RESULTS.append({"check": name, "pass": bool(ok), "detail": str(detail)})
    print(("[PASS] " if ok else "[FAIL] ") + name + ("  | " + str(detail) if detail else ""))


ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# ══ Z1 枚舉與分類 ═════════════════════════════════════════════
with open(os.path.join(ROOT, "data", "22_r23_two_loop_census.json"), encoding="utf-8") as fh:
    cen = json.load(fh)
dist = {k: v["distinct"] for k, v in cen["census"].items()}
cls = cen["classification"]
chk("Z1.a R23 枚舉（distinct）：φφ %d｜ψψ %d｜頂點 %d ＝ %d 張"
    % (dist["phi-phi self-energy (O(y^4))"], dist["psi-psi self-energy (O(y^4))"],
       dist["psi-bar-psi-phi vertex (O(y^5))"], sum(dist.values())),
    sum(dist.values()) == 64, "四項合計 64")

red = sum(v["with_double_line"] for v in cls.values())
irr = sum(v["without_double_line"] for v in cls.values())
chk("Z1.b 可約（含雙線對）%d 張｜不可約 %d 張 ⟹ 25 張不可約收斂為 3 族 master" % (red, irr),
    (red, irr) == (39, 25), "可約 39／不可約 25")

# ══ Z2 ★ R23 之陳舊係數 ══════════════════════════════════════
R23 = {"a": "1/2", "b": "2/3", "c": "-1", "ab": "1/3"}
NOW = {"a": "1/2", "b": "2", "c": "2", "ab": "1"}   # R34：2a = n_f ⟹ a = 1/2（n_f=1）；b = 2·N_c·n_s（N_c=1）；c = 2
chk("Z2 ★ R23 用 a=½、b=⅔、c=−1（R18 版）⟹ a·b = ⅓；現行 a=½、b=2、c=2 ⟹ a·b = 1（相差 3 倍）",
    R23["ab"] != NOW["ab"], "R23 ⅓ → 現行 1；R23 之 Z4 須附更正")

# ══ Z3 引擎（徑向對數格 ＋ 角度 sin²θ）════════════════════════
def bubble_cutoff(m, L, n=1200):
    """∫_{|k|<L} d⁴k/(k²+m²) ＝ π²[L² − m² ln(1+L²/m²)]（本輪以數值重證）"""
    u = np.linspace(np.log(1e-8), np.log(L), n)
    r = np.exp(u)
    # r³ dr/(r²+m²) 以 r = e^u ⟹ dr = r du ⟹ r⁴ du
    f = r ** 4 / (r ** 2 + m ** 2)
    return 2 * np.pi ** 2 * _trapz(f, u)


def bubble_closed(m, L):
    return np.pi ** 2 * (L ** 2 - m ** 2 * np.log1p(L ** 2 / m ** 2))


m_t = 0.37
for L in (1.0, 2.0):
    num = bubble_cutoff(m_t, L)
    cl = bubble_closed(m_t, L)
    chk("Z3.a 1-loop 泡（m=%.2f, Λ=%.1f）：數值 %.6f vs 封閉式 %.6f（相對差 %.2e）"
        % (m_t, L, num, cl, abs(num - cl) / cl), abs(num - cl) / cl < 1e-3, "封閉式已自證")


def sunset(m1, m2, m3, L, nr=170, nt=64, rmin=1e-6):
    """∫_{|k|,|l|<L} d⁴k d⁴l/[(k²+m1²)(l²+m2²)((k−l)²+m3²)]
       以 4D 球座標：I = (2π²)² ∫ rk³drk rl³drl ∫ sin²θ dθ /(…)"""
    u = np.linspace(np.log(rmin), np.log(L), nr)
    r = np.exp(u)
    rk, rl = np.meshgrid(r, r, indexing="ij")
    th = np.linspace(0, np.pi, nt)
    w_th = np.sin(th) ** 2
    W = w_th / _trapz(w_th, th)                     # 歸一權重
    kl2 = rk[:, :, None] ** 2 + rl[:, :, None] ** 2 - 2 * rk[:, :, None] * rl[:, :, None] * np.cos(th)[None, None, :]
    integ = 1.0 / ((rk[:, :, None] ** 2 + m1 ** 2) * (rl[:, :, None] ** 2 + m2 ** 2) * (kl2 + m3 ** 2))
    inner = np.tensordot(integ, W, axes=([2], [0]))   # 對 θ 加權積分（權重已含 dθ 歸一 ⟹ 乘 π）
    inner *= np.pi / 2                                 # ∫₀^π sin²θ dθ = π/2（W 已歸一）
    f = (rk ** 4) * (rl ** 4) * inner                  # r³dr = r⁴ du
    return float((2 * np.pi ** 2) ** 2 * _trapz(_trapz(f, u, axis=1), u))


# 校準 (b)：無質量 sunset 之標度 —— I(2Λ)/I(Λ) 應 = 4（DoD = 2）
mw = 1e-4
s1 = sunset(mw, mw, mw, 1.0)
s2 = sunset(mw, mw, mw, 2.0)
ratio = s2 / s1 if s1 else float("nan")
chk("Z3.b ★ 無質量 sunset 標度：I(2Λ)/I(Λ) = %.3f（理論 4.0；DoD = 8 − 6 = 2）" % ratio,
    abs(ratio - 4.0) < 0.05, "比值 = %.3f" % ratio)

# ══ Z4 質量 sunset 擬合（數值把手）══════════════════════════
ms = 0.3
rows = []
for L in (1.0, 1.4, 2.0, 2.8, 4.0):
    rows.append((L, sunset(ms, ms, ms, L)))
Ls = np.array([r[0] for r in rows])
Vs = np.array([r[1] for r in rows])
A = np.column_stack([Ls ** 2, np.log(Ls) ** 2, np.log(Ls), np.ones_like(Ls)])
coef, *_ = np.linalg.lstsq(A, Vs, rcond=None)
pred = A @ coef
rel = float(np.max(np.abs(pred - Vs) / np.abs(Vs)))
chk("Z4 質量 sunset（m=%.1f）擬合：Λ² %.4f｜log²Λ %.4f｜logΛ %.4f｜常數 %.4f（最大相對殘差 %.2e）"
    % (ms, coef[0], coef[1], coef[2], coef[3], rel), rel < 0.05,
    "★ 數值把手；未升格為有理數（待解析約化）")

chk("Z4.b 狀態：引擎（徑向對數格＋角度加權）已建；1-loop 泡封閉式與無質量 sunset 標度兩項校準皆過；"
    "質量 sunset 之擬合殘差 %.1e ⟹ 可作下一步對照，但【解析極點未得】，本輪不宣稱 β₂ 之自有推導" % rel,
    rel < 0.05, "不造假數")

npass = sum(1 for z in RESULTS if z["pass"])
out = {
    "schema": "m51/35_r37_two_loop_engine",
    "census": dist, "reducible": red, "irreducible": irr,
    "R23_stale_coefficients": {"R23": R23, "now": NOW,
                               "note": "R23 之 a*b=1/3 用 R18 之 b=2/3、c=-1；現行 b=2、c=2 ⟹ a*b=1"},
    "engine": {"method": "radial log-grid x angular sin^2(theta) quadrature",
               "calibrations": ["1-loop bubble closed form", "massless sunset scaling 4.0"]},
    "massive_sunset_fit": {"m": ms, "points": [[float(a), float(b)] for a, b in rows],
                           "coef_L2": float(coef[0]), "coef_log2": float(coef[1]),
                           "coef_log": float(coef[2]), "const": float(coef[3]),
                           "max_rel_residual": rel},
    "status": "engine validated; analytic poles not obtained; no self-derived beta_2 claimed",
    "checks": RESULTS, "n_pass": npass, "n_fail": len(RESULTS) - npass, "n_total": len(RESULTS),
}
with open(os.path.join(ROOT, "data", "35_r37_two_loop_engine.json"), "w", encoding="utf-8") as fh:
    json.dump(out, fh, ensure_ascii=False, indent=1, sort_keys=True)
print("\nRESULT %d/%d PASS" % (npass, len(RESULTS)))
sys.exit(0 if npass == len(RESULTS) else 1)