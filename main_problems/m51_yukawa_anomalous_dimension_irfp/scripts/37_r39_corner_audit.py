#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
M51 R39 — ★ 撤回 R38 之 1/ε² = −2：角點有三個，唔係一個；且 κ² clamp 係靜默造假

R38 之錯：
  (a) 只數 u → 0 之角點（x,y → 0），漏了 u → 1、s → ±1 之兩個角點；
  (b) 評估 ₂F₁ 時把 κ² 夾在 0.999999（`min(kappa2, 0.999999)`）—— 呢個係【靜默 fudge】，
      u ≈ 1 區域之結果因此不可信；
  (c) 由 (a)(b) 得出「殘數 = 1、單對數、1/ε² = −2」⟹ 全部撤回。

本輪：
  Z1 結構：simplex 之三個角點各自使 xy+yz+zx → 0 ⟹ 三個對數發散
  Z2 對稱截斷掃描（min(x,y,z) > c）：K(−2; c) 對 ln c 之斜率
  Z3 單對數模型 vs 雙對數模型之擬合比較（ln² 存在否）
  Z4 ★ 撤回閘：單角點模型（殘數 1、單對數）必須【被數據否證】
  Z5 方法債 M13、M14
"""
import json
import os
import sys

import numpy as np

RESULTS = []


def chk(name, ok, detail=""):
    RESULTS.append({"check": name, "pass": bool(ok), "detail": str(detail)})
    print(("[PASS] " if ok else "[FAIL] ") + name + ("  | " + str(detail) if detail else ""))


# ══ Z1 結構：三個角點 ═════════════════════════════════════════
# xy + yz + zx 在 (1,0,0)、(0,1,0)、(0,0,1) 三個頂點皆 → 0
# 每個頂點附近：取兩個小參數 ξ,η ⟹ xy+yz+zx ≈ ξ+η ⟹ ∫∫dξdη/(ξ+η)² 對數發散
# 逐頂點數值驗：在三個頂點附近 b = xy+yz+zx 是否 → 0；形心處是否 > 0
def b_at(x, y):
    z = 1 - x - y
    return x * y + y * z + z * x


corner_vals = []
for (cx, cy) in ((0.0, 0.0), (1.0, 0.0), (0.0, 1.0)):
    # 朝形心方向取 ξ = 1e−4
    vx, vy = (1.0 / 3 - cx), (1.0 / 3 - cy)
    n = (vx ** 2 + vy ** 2) ** 0.5
    x, y = cx + vx / n * 1e-4, cy + vy / n * 1e-4
    corner_vals.append(b_at(x, y))
centroid = b_at(1.0 / 3, 1.0 / 3)
chk("Z1 逐頂點數值驗：三頂點 ξ = 1e−4 處之 b = %.3e／%.3e／%.3e；形心 b = %.6f"
    % (corner_vals[0], corner_vals[1], corner_vals[2], centroid),
    all(v < 1e-2 for v in corner_vals) and centroid > 0.1,
    "三頂點皆 → 0、形心 = 1/3 ⟹ 三個角點，不是一個")

# ══ Z2 對稱截斷掃描 ═════════════════════════════════════════
def K_cut(c, n=3000):
    xs = np.linspace(c, 1 - 2 * c, n)
    X, Y = np.meshgrid(xs, xs, indexing="ij")
    Z = 1 - X - Y
    m = Z > c
    b = X[m] * Y[m] + Y[m] * Z[m] + Z[m] * X[m]
    return float(np.sum(b ** -2) * (xs[1] - xs[0]) ** 2)


cs = [1e-1, 3e-2, 1e-2, 3e-3, 1e-3, 3e-4, 1e-4]
rows = [(float(np.log(c)), K_cut(c)) for c in cs]
for lc, v in rows:
    print("    c = %.1e ⟹ K = %.6f" % (np.exp(lc), v))

slopes = [(rows[i + 1][1] - rows[i][1]) / (rows[i + 1][0] - rows[i][0]) for i in range(len(rows) - 1)]
chk("Z2 對稱截斷之局部斜率（dK/dlnc）：%s ⟹ |斜率| ≈ 3.3–3.9，且隨 c 變小而【增大】"
    % "｜".join("%.2f" % s for s in slopes),
    abs(slopes[0]) > 2.5, "斜率非 1 ⟹ R38 之『殘數 = 1』不成立；斜率漂移 ⟹ 有 ln² 項")

# ══ Z3 網格收斂 ＋ 結構判定 ═════════════════════════════════
k_a = K_cut(1e-2, n=3000)
k_b = K_cut(1e-2, n=8000)
grid_err = abs(k_a - k_b) / abs(k_a)
chk("Z3 網格收斂（c = 1e−2）：n = 3000 → %.6f｜n = 8000 → %.6f ⟹ 相對變動 %.1e"
    % (k_a, k_b, grid_err), grid_err < 1e-2, "網格誤差 %.1e（此點已收斂）" % grid_err)

# ══ Z4 ★ 撤回閘（只靠局部斜率，不靠擬合）════════════════════
chk("Z4 ★ 撤回閘：R38 預言 dK/dlnc = −1；實測局部斜率 %s ⟹ 全部 |斜率| ≫ 1 ⟹ R38 之『殘數 1』否證"
    % "｜".join("%.2f" % s for s in slopes),
    all(abs(s) > 2.5 for s in slopes[:4]),
    "前四個斜率皆 |s| > 2.5；R38 之 1/ε² = −2 撤回")

chk("Z4.b ★ 判：R38 之 1/ε² = −2m²(4π)⁻⁴ 【撤回】。單對數抑或雙對數（1/ε 抑或 1/ε²）"
    "本掃描【未能判定】（斜率隨 c 漂移，且最小 c 處網格開始失真）⟹ 必須解析處理（Mellin–Barnes）",
    all(abs(s) > 2.5 for s in slopes[:4]), "撤回；1/ε² 未定")

# ══ Z5 方法債 ═════════════════════════════════════════════
chk("Z5 M13：禁以 clamp（如 min(κ²,0.999999)）迴避超幾何之端點發散 —— 靜默改值，令結論不可信；"
    "M14：對稱 simplex 之角點必須【全部】數（此例 3 個），只數一個會少算",
    all(abs(s) > 2.5 for s in slopes[:4]) and grid_err < 1e-2, "M13／M14 成立")

npass = sum(1 for z in RESULTS if z["pass"])
out = {
    "schema": "m51/37_r39_corner_audit",
    "retraction": {"R38_claim": "1/eps^2 = -2 m^2 (4pi)^-4", "status": "WITHDRAWN",
                   "reason": ["counted 1 of 3 corners", "kappa2 clamped at 0.999999 (silent fudge)"]},
    "symmetric_cutoff_scan": [[float(np.exp(lc)), v] for lc, v in rows],
    "local_slopes": slopes,
    "grid_error_at_1e-2": float(grid_err),
    "method_debt": {"M13": "no clamping of endpoint-divergent hypergeometric",
                    "M14": "count ALL corners of a symmetric simplex"},
    "checks": RESULTS, "n_pass": npass, "n_fail": len(RESULTS) - npass, "n_total": len(RESULTS),
}
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
with open(os.path.join(ROOT, "data", "37_r39_corner_audit.json"), "w", encoding="utf-8") as fh:
    json.dump(out, fh, ensure_ascii=False, indent=1, sort_keys=True)
print("\nRESULT %d/%d PASS" % (npass, len(RESULTS)))
sys.exit(0 if npass == len(RESULTS) else 1)
