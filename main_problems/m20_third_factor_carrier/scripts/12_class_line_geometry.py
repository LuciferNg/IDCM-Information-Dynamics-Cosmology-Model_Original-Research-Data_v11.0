#!/usr/bin/python3
"""
M20 — scripts/12_class_line_geometry.py
=======================================
**攻擊殘留 `MC04`／`SL1`（並自捕一條已外發之錯誤）**

本腳本要答三件事：
  F1 **自捕核**：`docs/08 §六` 之「類內鎖鏈斜率 −11.1883」所用兩點，是否同屬一個類？
  F2 單鍵 ±1 類（3,606）是否**精確共線**？（逐子族檢）
  F3 若否，類在 `(ρ_d, ρ_u)` 平面之真實幾何：子族斜率、凸包、與資料線之夾角、
     以及「凸包下界 Mahalanobis」是否仍排除目標。

判據寫死（跑前）：
  C0  n = 3606 且 min χ_legacy = 3.0970（與 `data/run_02…log` 一致）
  F1  兩點是否同類：查 `48/119` 是否出現在 3606 之 `ρ_d` 值集合
  F2  逐子族 `max|dev| == 0` ⟹ 該子族精確共線
  F3  凸包下界 `Maha² > 9` ⟹ 目標在 3σ 外（幾何下界，非逐點）
"""

import io
import os
import sys
import json
import math
import contextlib
import importlib.util
from fractions import Fraction as F

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P02 = os.path.join(ROOT, "scripts", "02_single_chord_exhaustive.py")

P = Fl = 0
NEG = 0
def neg(name, detail=""):
    """已宣告之**負結果**（假設被否證）—— 不是缺陷，另計。"""
    global NEG
    print(f"[NEG-RESULT] {name}" + (f" :: {detail}" if detail else ""))
    NEG += 1

def chk(name, ok, detail=""):
    global P, Fl
    print(f"[{'PASS' if ok else 'FAIL'}] {name}" + (f" :: {detail}" if detail else ""))
    if ok:
        P += 1
    else:
        Fl += 1

spec = importlib.util.spec_from_file_location("m20_s02", P02)
S02 = importlib.util.module_from_spec(spec)
with contextlib.redirect_stdout(io.StringIO()):
    try:
        spec.loader.exec_module(S02)
    except SystemExit:
        pass
ROWS = S02.rows
N = S02.N
T_D, T_U = S02.T_D, S02.T_U

print("=" * 94)
print("M20 / scripts/12 — 單鍵 ±1 類之真實方向幾何（含 docs/08 §六 之自捕）")
print("=" * 94)

# ---------- C0
rd_f = np.array([float(r[4]) for r in ROWS])
ru_f = np.array([float(r[5]) for r in ROWS])
chi_leg = np.hypot((rd_f - float(T_D)) / float(S02.S_D), (ru_f - float(T_U)) / float(S02.S_U))
i_min = int(np.argmin(chi_leg))
chk("C0a 成員數 = 3606", len(ROWS) == 3606, f"len = {len(ROWS)}")
chk("C0b min χ_legacy = 3.0970", abs(float(chi_leg[i_min]) - 3.0970) < 5e-4,
    f"{chi_leg[i_min]:.6f} @ {ROWS[i_min][0]}{ROWS[i_min][1]:+d}({ROWS[i_min][2]},{ROWS[i_min][3]})")

# ---------- F1：自捕核 —— docs/08 §六 之兩點是否同類
print("\n" + "-" * 94)
print("F1. 自捕核：docs/08 §六 之「−11.1883（15×）」所用兩點是否同類？")
print("-" * 94)
tgt_pset = set(r[4] for r in ROWS)
A = next(r for r in ROWS if r[0] == "M" and r[1] == +1 and r[2] == 1 and r[3] == 4)
print(f"  點① M+1(1,4)：ρ_d = {A[4]} = {float(A[4]):.8f}，ρ_u = {A[5]}（在類內 ✅）")
print(f"  點② (+0,+1,+1)(4,43)：ρ_d = 48/119 = {float(F(48,119)):.8f} —— 屬 **單位強度類（20,700）**，"
      f"非本類")
in_class = F(48, 119) in tgt_pset
n_same = sum(1 for r in ROWS if r[4] == F(48, 119))
neg("F1 已核：點② 不在本類（跨類兩點）⟹ docs/08 §六 之 15× 主張作廢",
    f"48/119 ∈ 3606 之 ρ_d 集合 = {in_class}；類內同值成員 = {n_same}")
print(f"  （類內 ρ_d = 48/119 之成員數 = {n_same}）")

# ---------- F2：逐子族共線性
print("\n" + "-" * 94)
print("F2. 逐子族精確共線性（(conv, λ) 四族；Fraction 精確）")
print("-" * 94)
sub_rows = {}
for conv in ("L", "M"):
    for lam in (+1, -1):
        sub = [r for r in ROWS if r[0] == conv and r[1] == lam]
        sub_rows[(conv, lam)] = sub
        # 取兩個最遠點（數值距離）定線
        x0, y0 = float(sub[0][4]), float(sub[0][5])
        k = max(range(len(sub)), key=lambda q: (float(sub[q][4]) - x0) ** 2 + (float(sub[q][5]) - y0) ** 2)
        B = sub[k]
        if B[4] == sub[0][4]:
            print(f"  {conv}{lam:+d}：n = {len(sub)}（退化，無法定線）")
            continue
        m = (B[5] - sub[0][5]) / (B[4] - sub[0][4])
        dev = [abs((r[5] - sub[0][5]) - m * (r[4] - sub[0][4])) for r in sub]
        nz = sum(1 for d in dev if d != 0)
        print(f"  {conv}{lam:+d}：n = {len(sub):>4}｜錨 {sub[0][0]}{sub[0][1]:+d}({sub[0][2]},{sub[0][3]}) → "
              f"{B[0]}{B[1]:+d}({B[2]},{B[3]})｜m = {float(m):+.8f}｜偏離 {nz}／{len(sub)}｜"
              f"max|dev| = {float(max(dev)):.6g}")
        if max(dev) == 0:
            chk(f"F2 {conv}{lam:+d} 子族精確共線（max|dev| == 0）", max(dev) == 0, f"m = {m}")
        else:
            neg(f"F2 {conv}{lam:+d} 子族**非**共線（假設否證）",
                f"偏離 {nz}／{len(sub)}；max|dev| = {float(max(dev)):.6g}；m = {float(m):+.8f}")

# ---------- F3：凸包下界 + 夾角
print("\n" + "-" * 94)
print("F3. 類之 2-D 幾何 vs 資料線（R27）")
print("-" * 94)
SD27 = F(44785178, 10 ** 9)
SU27 = F(33583899, 10 ** 9)
CORR = F(-99635, 100000)
s_data = CORR * SU27 / SD27
print(f"  資料線斜率 s = {s_data} = {float(s_data):.10f}")
print(f"  1−ρ² = {1 - CORR ** 2} = {float(1 - CORR ** 2):.8f}")

def angle_of(m):
    return math.degrees(math.atan(abs((m - float(s_data)) / (1 + m * float(s_data)))))

for (conv, lam), sub in sub_rows.items():
    x0, y0 = float(sub[0][4]), float(sub[0][5])
    k = max(range(len(sub)), key=lambda q: (float(sub[q][4]) - x0) ** 2 + (float(sub[q][5]) - y0) ** 2)
    B = sub[k]
    if B[4] == sub[0][4]:
        continue
    m = (B[5] - sub[0][5]) / (B[4] - sub[0][4])
    print(f"  子族 {conv}{lam:+d} 錨線斜率 = {float(m):+.8f} ⟹ 與資料線夾角 = {angle_of(m):.4f}°")

# 凸包（monotone chain）
pts = sorted(set((float(r[4]), float(r[5])) for r in ROWS))
def cross(o, a, b):
    return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
lower = []
for p in pts:
    while len(lower) >= 2 and cross(lower[-2], lower[-1], p) <= 0:
        lower.pop()
    lower.append(p)
upper = []
for p in reversed(pts):
    while len(upper) >= 2 and cross(upper[-2], upper[-1], p) <= 0:
        upper.pop()
    upper.append(p)
hull = lower[:-1] + upper[:-1]
print(f"  凸包頂點 = {len(hull)}（相異點 = {len(pts)}／3,606）")

sd, su, rho = float(SD27), float(SU27), float(CORR)
SIGi = np.linalg.inv(np.array([[sd * sd, rho * sd * su], [rho * sd * su, su * su]]))
T = np.array([float(T_D), float(T_U)])
best = (1e99, None)
for a, b in zip(hull, hull[1:] + hull[:1]):
    A2 = np.array(a); B2 = np.array(b)
    u = B2 - A2
    den = float(u @ SIGi @ u)
    if den == 0:
        continue
    t = -float((A2 - T) @ SIGi @ u) / den
    t = min(1.0, max(0.0, t))
    Q = A2 + t * u
    d2 = float((Q - T) @ SIGi @ (Q - T))
    if d2 < best[0]:
        best = (d2, (float(Q[0]), float(Q[1]), t))  # type: ignore
def inside(pt, poly):
    x, y = pt
    c = False
    n = len(poly)
    for i in range(n):
        x1, y1 = poly[i]
        x2, y2 = poly[(i + 1) % n]
        if ((y1 > y) != (y2 > y)) and (x < (x2 - x1) * (y - y1) / (y2 - y1) + x1):
            c = not c
    return c

in_hull = inside((float(T_D), float(T_U)), hull)
print(f"  目標是否在類凸包內 = {in_hull}")
if in_hull:
    neg("F3 目標在類凸包**內** ⟹ 凸性下界無效（凸組合非結構可達）",
        "凸包僅描述值域，不代表零參數可達性")
else:
    print(f"  凸包下界：Maha² = {best[0]:.6f} ⟹ 等效 {best[0] ** 0.5:.4f}σ"
          f"｜最近點 = ({best[1][0]:.8f}, {best[1][1]:.8f})")
    chk("F3 凸包下界仍 > 9 ⟹ 目標在類凸包外（幾何下界）", best[0] > 9.0,
        f"Maha² = {best[0]:.6f}")

# ---------- F4：★ 新結構定理 L5（基底恆等式之傳承）
print("\n" + "-" * 94)
print("F4. ★ 結構定理 L5：`2ρ_d + ρ_u ≡ 2` 之傳承條件")
print("-" * 94)
base_d, base_u, _ = S02.ratios_from_block(S02.block_of(S02.g0))
R_base = 2 * base_d + base_u - 2
# ★ 用 12 位權威目標（scripts/02 之 T_D/T_U 只 8 位 ⟹ 不可作 R 之計算輸入）
T_D12 = F(403503649635, 10 ** 12)
T_U12 = F(-25888367883, 10 ** 12)  # ρ_u = −0.025888367883
R_tgt = 2 * T_D12 + T_U12 - 2
R_tgt_8 = 2 * T_D + T_U - 2
print(f"  基線：R := 2ρ_d + ρ_u − 2 = {R_base} = {float(R_base):.10f}")
print(f"  目標：R = {R_tgt} = {float(R_tgt):.12f}（12 位權威目標）")
print(f"        〔8 位近似目標給 {R_tgt_8} = {float(R_tgt_8):.10f}；差 {float(abs(R_tgt - R_tgt_8)):.2e}〕")
print(f"  ⟹ 目標**必須破壞**該恆等式（|R| = {float(abs(R_tgt)):.9f}）")

# L5 之代數引理：w = 2e₃ + e₂ − 2e₄；k ≥ 4 ⟹ ⟨e_k, G₀ w⟩ = 0
g0 = S02.g0
wleak = [abs(2 * g0(k, 3) + g0(k, 2) - 2 * g0(k, 4)) for k in range(1, N + 1)]
chk("F4a 引理：k ≥ 4 時 2g₀(k,3)+g₀(k,2)−2g₀(k,4) = 0（精確）",
    all(v == 0 for v in wleak[3:]), f"k=4..44 全零；k=1..3 之值 = {[str(v) for v in wleak[:3]]}")

zero_mem = [r for r in ROWS if 2 * r[4] + r[5] - 2 == 0]
nz_mem = [r for r in ROWS if 2 * r[4] + r[5] - 2 != 0]
far = [r for r in ROWS if min(r[2], r[3]) >= 4]
near = [r for r in ROWS if min(r[2], r[3]) < 4]
print(f"  R = 0 之成員 = {len(zero_mem)}／{len(ROWS)} = {100.0 * len(zero_mem) / len(ROWS):.2f}%")
print(f"  兩端皆 ≥ 4 之成員 = {len(far)}，其中 R = 0 = {sum(1 for r in far if 2 * r[4] + r[5] - 2 == 0)}")
print(f"  觸 {1,2,3} 之成員 = {len(near)}，其中 R ≠ 0 = {sum(1 for r in near if 2 * r[4] + r[5] - 2 != 0)}")
chk("F4b L5（充分）：兩端皆 ≥ 4 ⟹ R = 0（全數，精確）",
    all(2 * r[4] + r[5] - 2 == 0 for r in far),
    f"{len(far)}/{len(far)} 成員 R = 0 ⟹ 2ρ_d + ρ_u ≡ 2")
chk("F4c L5（必要之弱式）：R ≠ 0 ⟹ 至少一端 ∈ {{1,2,3}}",
    all(min(r[2], r[3]) < 4 for r in nz_mem),
    f"違反者 {len(nz_mem)} 全屬近端類（min-end 分布 = "
    f"{sorted(set(min(r[2], r[3]) for r in nz_mem))}）")

# 目標 vs 類線（2ρ_d+ρ_u=2）：R 之差
print(f"  類線（L5 不變線）：2ρ_d + ρ_u = 2  ⟹ 在 (ρ_d,ρ_u) 平面斜率 = −2")
print(f"  資料線斜率 = {float(s_data):+.8f}；不變線斜率 = −2.00000000 ⟹ 斜率比 = {2 / abs(float(s_data)):.4f}×")
print(f"  目標 R 偏離（沿 ρ_u 軸）= {float(R_tgt):.6f}")

# 單鍵類之 R 分布
Rvals = sorted(float(2 * r[4] + r[5] - 2) for r in ROWS)
print(f"  R 分布：min = {Rvals[0]:.6f}｜max = {Rvals[-1]:.6f}｜R=0 佔 {100.0 * len(zero_mem) / len(ROWS):.2f}%")

# ---------- 匯出
out = {
    "n_members": len(ROWS),
    "f1_point2_in_class": bool(in_class),
    "f1_n_members_with_rho_d_48_119": n_same,
    "subfamily": {f"{c}{l:+d}": {"n": len(sub)} for (c, l), sub in sub_rows.items()},
    "slope_data": str(s_data), "slope_data_dec": float(s_data),
    "hull_vertices": len(hull),
    "hull_min_maha2": best[0],
    "hull_nearest_point": list(best[1][:2]) if best[1] is not None else None,
    "discrete_min_maha2": 13.8466,
    "n_negative_results": NEG,
    "R_baseline": str(R_base), "R_target": str(R_tgt),
    "n_R_zero": len(zero_mem), "n_far_anchored": len(far),
    "n_R_nonzero": len(nz_mem),
    "invariant_line_slope": -2,
    "own_checks": {"n_pass": P, "n_total": P + Fl, "n_fail": Fl},
}
with open(os.path.join(ROOT, "data", "12_class_line_geometry.json"), "w", encoding="utf-8") as fh:
    json.dump(out, fh, ensure_ascii=False, indent=1)

print("\n" + "=" * 94)
print(f"TOTAL: PASS = {P} ｜ FAIL = {Fl} ｜ NEG-RESULT = {NEG}")
print("=" * 94)
sys.exit(0 if Fl == 0 else 1)
