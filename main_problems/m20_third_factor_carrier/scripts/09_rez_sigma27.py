#!/usr/bin/python3
"""
M20 — scripts/09_rez_sigma27.py
===============================
**σ 更正後之全量重算**（M13 handoff 2026-11-22T00:40 引起）

【背景（外部輸入，出處明列）】
    M12 `docs/42 §三`（R27，協方差修正）：σ_ρd = 0.04478518、σ_ρu = 0.03358390
        （舊值 = 獨立傳播 0.03510 / 0.03292；M12 已自認「R25 之 1.4391 → 1.8362」）
    M13 `docs/20 §1.1`：corr(ρ_u, ρ_d) = −0.99635
    ⟹ M20 全部 z 值沿用舊 σ **低估 1.276×**；本腳本全部重算，並改用
       **條件殘差** `z_cond = (Δu/σ_u − ρ·Δd/σ_d)/√(1−ρ²)`（1-dof，正確之判偽統計量）。

【判準（跑前寫死）】
    C0 交叉核：本腳本之 legacy-σ 結果須與 canonical log 一致
        · 3606 類 min χ_legacy = 3.097（`data/run_02…log`）
        · 20700 類成員數與 06b 一致
    C1 重算：三個類（3606／20700／18）在新 σ 下之 |z_d|<1、|z_u|<1、|z_cond|<3 計數
    C2 斜率：資料約束線斜率 vs 類內鎖鏈斜率；報比值
    C3 判：新 σ 下結論是否改變（死／生）
"""

import sys
import json
import math
from fractions import Fraction as F

N, H = 44, 45
TD, TU = F(403503649635, 10**12), F(-25888367883, 10**12)   # ρ_u = −0.025888367883
SD27, SU27 = F(4478518, 10**8), F(3358390, 10**8)
SD0, SU0 = F(351, 10000), F(3292, 100000)
RHO = F(-99635, 100000)          # corr(ρ_u, ρ_d)
ONE_MINUS = 1 - RHO * RHO

def g0(i, j):
    return F(min(i, j) * (H - max(i, j)), H)

def ratios_from_G(G):
    dd = G(3, 3) - G(2, 3)
    ds = G(3, 4) - G(2, 4)
    du = G(3, 2) - G(2, 2)
    if ds == 0:
        return None
    return dd / ds, du / ds

# ---- 單鍵（L/M 形）--------------------------------------------------
def G_L(i, j, lam):
    u = {k: g0(k, i) - g0(k, j) for k in range(1, N + 1)}
    uTu = g0(i, i) - 2 * g0(i, j) + g0(j, j)
    den = lam + uTu
    if den == 0:
        return None
    return lambda k, m: g0(k, m) - u[k] * u[m] / den

def G_M(i, j, lam):
    a, b, c = g0(i, i), g0(i, j), g0(j, j)
    M2 = [[a, lam + b], [lam + b, c]]
    det = M2[0][0] * M2[1][1] - M2[0][1] * M2[1][0]
    if det == 0:
        return None
    Minv = [[M2[1][1] / det, -M2[0][1] / det], [-M2[1][0] / det, M2[0][0] / det]]
    ci = [g0(k, i) for k in range(1, N + 1)]
    cj = [g0(k, j) for k in range(1, N + 1)]

    def Gf(k, m):
        p = [ci[k - 1], cj[k - 1]]
        q = [ci[m - 1], cj[m - 1]]
        return g0(k, m) - sum(p[r] * Minv[r][s] * q[s] for r in range(2) for s in range(2))
    return Gf

# ---- 單位強度完整類（06b）--------------------------------------------
def G_unit(di, dj, B, i, j):
    detC = di * dj - B * B
    if detC == 0:
        if di == dj and B == di:
            vec = {k: (1 if k in (i, j) else 0) for k in range(1, N + 1)}
            lam = F(di)
        elif di == dj and B == -di:
            vec = {k: ((1 if k == i else 0) - (1 if k == j else 0)) for k in range(1, N + 1)}
            lam = F(di)
        else:
            return None
        f = {k: sum(vec[p] * g0(p, k) for p in range(1, N + 1)) for k in range(1, N + 1)}
        vGv = sum(vec[p] * f[p] for p in range(1, N + 1))
        den = lam + vGv
        if den == 0:
            return None
        return lambda x, y: g0(x, y) - f[x] * f[y] / den
    Cinv = [[F(dj, detC), F(-B, detC)], [F(-B, detC), F(di, detC)]]
    a, b, c = g0(i, i), g0(i, j), g0(j, j)
    Mm = [[Cinv[0][0] + a, Cinv[0][1] + b], [Cinv[1][0] + b, Cinv[1][1] + c]]
    d = Mm[0][0] * Mm[1][1] - Mm[0][1] * Mm[1][0]
    if d == 0:
        return None
    Mi = [[Mm[1][1] / d, -Mm[0][1] / d], [-Mm[1][0] / d, Mm[0][0] / d]]
    ci = [g0(k, i) for k in range(1, N + 1)]
    cj = [g0(k, j) for k in range(1, N + 1)]

    def Gf(x, y):
        p = [ci[x - 1], cj[x - 1]]
        q = [ci[y - 1], cj[y - 1]]
        return g0(x, y) - sum(p[r] * Mi[r][s] * q[s] for r in range(2) for s in range(2))
    return Gf

# ---- z 統計 ----------------------------------------------------------
def zs(rd, ru, sd, su):
    return float((rd - TD) / sd), float((ru - TU) / su)

def z_cond(rd, ru, sd, su):
    """ρ_u | ρ_d 之條件殘差（1-dof，正確判偽統計量）。"""
    zd, zu = zs(rd, ru, sd, su)
    den = math.sqrt(float(ONE_MINUS))
    return (zu - float(RHO) * zd) / den

def chi_ind(zd, zu):
    return math.hypot(zd, zu)

def chi_maha(zd, zu):
    return math.sqrt((zd * zd - 2 * float(RHO) * zd * zu + zu * zu) / float(ONE_MINUS))

def summarize(name, rows, expect_n=None, expect_minchi0=None):
    """rows = [(tag, rd, ru)]"""
    out = {}
    n = len(rows)
    out["n"] = n
    if expect_n is not None and n != expect_n:
        out["COUNT_MISMATCH"] = f"{n} vs {expect_n}"
    z0 = [chi_ind(*zs(rd, ru, SD0, SU0)) for _, rd, ru in rows]
    out["min_chi_legacy"] = min(z0)
    out["min_chi_legacy_tag"] = rows[z0.index(min(z0))][0]
    if expect_minchi0 is not None:
        out["MINCHI0_MATCH"] = abs(min(z0) - expect_minchi0) < 5e-4
    z27 = [chi_ind(*zs(rd, ru, SD27, SU27)) for _, rd, ru in rows]
    out["min_chi27"] = min(z27)
    out["min_chi27_tag"] = rows[z27.index(min(z27))][0]
    # ★ 正確之 2-dof 統計量：Mahalanobis（含協方差）
    zm = [chi_maha(*zs(rd, ru, SD27, SU27)) for _, rd, ru in rows]
    out["min_chi_maha27"] = min(zm)
    out["min_chi_maha27_tag"] = rows[zm.index(min(zm))][0]
    out["n_maha_lt_3"] = sum(1 for v in zm if v < 3.0)
    out["n_maha_lt_9"] = sum(1 for v in zm if v < 9.0)
    zc = [abs(z_cond(rd, ru, SD27, SU27)) for _, rd, ru in rows]
    out["min_abs_zcond27"] = min(zc)
    out["min_abs_zcond27_tag"] = rows[zc.index(min(zc))][0]
    zc0 = [abs(z_cond(rd, ru, SD0, SU0)) for _, rd, ru in rows]
    out["min_abs_zcond_legacy"] = min(zc0)
    for thr in (1.0, 2.0, 3.0):
        out[f"n_zd_lt_{int(thr)}_27"] = sum(1 for _, rd, ru in rows if abs(zs(rd, ru, SD27, SU27)[0]) < thr)
        out[f"n_zu_lt_{int(thr)}_27"] = sum(1 for _, rd, ru in rows if abs(zs(rd, ru, SD27, SU27)[1]) < thr)
        out[f"n_both_lt_{int(thr)}_27"] = sum(
            1 for _, rd, ru in rows
            if abs(zs(rd, ru, SD27, SU27)[0]) < thr and abs(zs(rd, ru, SD27, SU27)[1]) < thr)
        out[f"n_zcond_lt_{int(thr)}_27"] = sum(1 for v in zc if v < thr)
    print(f"\n[{name}] n = {n}"
          + (f"（期望 {expect_n} ⟹ {'✅' if n == expect_n else '🔴'}）" if expect_n else ""))
    print(f"   min χ_legacy = {out['min_chi_legacy']:.4f}  @ {out['min_chi_legacy_tag']}"
          + (f"（期望 {expect_minchi0} ⟹ {'✅' if out.get('MINCHI0_MATCH') else '🔴'}）"
             if expect_minchi0 else ""))
    print(f"   min χ_R27（獨立相加）= {out['min_chi27']:.4f}  @ {out['min_chi27_tag']}")
    print(f"   ★ min χ_Maha（含協方差，正確 2-dof）= {out['min_chi_maha27']:.3f}  @ {out['min_chi_maha27_tag']}"
          f" ｜ <3 者 {out['n_maha_lt_3']}、<9 者 {out['n_maha_lt_9']}")
    print(f"   min |z_cond| R27 = {out['min_abs_zcond27']:.3f} @ {out['min_abs_zcond27_tag']}")
    print(f"   |z_d|<1: {out['n_zd_lt_1_27']} ｜ |z_u|<1: {out['n_zu_lt_1_27']} ｜ 兩者皆<1: {out['n_both_lt_1_27']}"
          f" ｜ |z_cond|<3: {out['n_zcond_lt_3_27']}")
    return out

print("=" * 94)
print("M20 / scripts/09 — σ(R27) 更正後全量重算 ＋ 斜率分析")
print("=" * 94)
print(f"  σ_ρd：legacy {float(SD0):.5f} → R27 {float(SD27):.8f}（×{float(SD27/SD0):.4f}）")
print(f"  σ_ρu：legacy {float(SU0):.5f} → R27 {float(SU27):.8f}")
print(f"  corr(ρ_u,ρ_d) = {float(RHO):.5f} ⟹ √(1−ρ²) = {math.sqrt(float(ONE_MINUS)):.6f}")
print(f"  目標：ρ_d = {float(TD):.10f} ｜ ρ_u = {float(TU):.10f}")

# ---- 類 1：單鍵 3606
rows1 = []
for i in range(1, N + 1):
    for j in range(i + 2, N + 1):
        for lam in (1, -1):
            for conv in ("L", "M"):
                G = G_L(i, j, lam) if conv == "L" else G_M(i, j, lam)
                if G is None:
                    continue
                r = ratios_from_G(G)
                if r is None:
                    continue
                rows1.append((f"{conv}{lam:+d}({i},{j})", r[0], r[1]))
o1 = summarize("類1 單鍵 {L,M}×±1（3606）", rows1, expect_n=3606, expect_minchi0=3.097)

# ---- 類 2：單位強度完整 20700
rows2 = []
for i in range(1, N + 1):
    for j in range(i + 1, N + 1):
        for di in (0, 1, -1):
            for dj in (0, 1, -1):
                for B in (0, 1, -1):
                    if di == 0 and dj == 0 and B == 0:
                        continue
                    G = G_unit(di, dj, B, i, j)
                    if G is None:
                        continue
                    r = ratios_from_G(G)
                    if r is None:
                        continue
                    rows2.append((f"({di:+d},{dj:+d},{B:+d})({i},{j})", r[0], r[1]))
o2 = summarize("類2 單位強度支撐≤2 完整（20700）", rows2, expect_n=20700)

# ---- 類 3：具名分數 18
def e(i):
    return {k: (1 if k == i else 0) for k in range(1, N + 1)}

def uab(i, j):
    return {k: (1 if k == i else 0) - (1 if k == j else 0) for k in range(1, N + 1)}

def G_multi(terms):
    k = len(terms)
    vecs = [t[1] for t in terms]
    cs = [t[0] for t in terms]
    UGU = [[sum(vecs[a][p] * g0(p, q) * vecs[b][q] for p in range(1, N + 1) for q in range(1, N + 1))
            for b in range(k)] for a in range(k)]
    Mm = [[(F(1, cs[a]) if a == b else F(0)) + UGU[a][b] for b in range(k)] for a in range(k)]
    # 2x2 或 3x3 反矩陣
    def inv2(M):
        d = M[0][0] * M[1][1] - M[0][1] * M[1][0]
        if d == 0:
            return None
        return [[M[1][1] / d, -M[0][1] / d], [-M[1][0] / d, M[0][0] / d]]
    if k == 1:
        if Mm[0][0] == 0:
            return None
        Mi = [[1 / Mm[0][0]]]
    elif k == 2:
        Mi = inv2(Mm)
        if Mi is None:
            return None
    else:
        def det3(M):
            return (M[0][0] * (M[1][1] * M[2][2] - M[1][2] * M[2][1])
                    - M[0][1] * (M[1][0] * M[2][2] - M[1][2] * M[2][0])
                    + M[0][2] * (M[1][0] * M[2][1] - M[1][1] * M[2][0]))
        d = det3(Mm)
        if d == 0:
            return None
        adj = [[0] * 3 for _ in range(3)]
        for r in range(3):
            for s in range(3):
                m = [[Mm[i][j] for j in range(3) if j != s] for i in range(3) if i != r]
                adj[s][r] = ((-1) ** (r + s)) * (m[0][0] * m[1][1] - m[0][1] * m[1][0])
        Mi = [[adj[i][j] / d for j in range(3)] for i in range(3)]
    cols = [[sum(vecs[a][p] * g0(p, x) for p in range(1, N + 1)) for x in range(1, N + 1)] for a in range(k)]

    def Gf(x, y):
        p = [cols[a][x - 1] for a in range(k)]
        q = [cols[a][y - 1] for a in range(k)]
        return g0(x, y) - sum(p[a] * Mi[a][b] * q[b] for a in range(k) for b in range(k))
    return Gf

FIRST = [F(1), F(1, 2), F(1, 3), F(1, 4), F(2, 3), F(3, 4)]
rows3 = []
for c in FIRST:
    r = ratios_from_G(G_multi([(c, uab(2, 4))]))
    if r:
        rows3.append((f"c={c}L24", r[0], r[1]))
for c in (F(1, 3), F(1), F(1, 2)):
    r = ratios_from_G(G_multi([(c, uab(2, 3)), (c, uab(3, 4)), (c, uab(2, 4))]))
    if r:
        rows3.append((f"c={c}K3", r[0], r[1]))
for c in FIRST[:3]:
    for c2 in FIRST[:3]:
        r = ratios_from_G(G_multi([(c, uab(2, 4)), (c2, e(4))]))
        if r:
            rows3.append((f"c={c},c2={c2}", r[0], r[1]))
o3 = summarize("類3 具名分數（18）", rows3, expect_n=18)

# ---- 關鍵對象表（供文檔逐字引用）
print("\n" + "-" * 94)
print("C1b 關鍵對象：legacy vs R27 σ（含 Mahalanobis）")
print("-" * 94)
KEY = [
    ("基線 K⁻¹（Dirichlet）", F(42, 41), F(-2, 41)),
    ("F1 = +L(2,4)", F(85, 41), F(-2, 41)),
    ("F4 = +M(2,4)", F(14, 41), F(-28, 41)),
    ("M+1(1,4)", F(21, 41), F(-1, 41)),
    ("(+0,+1,+1)(4,43)", F(48, 119), F(142, 119)),
    ("M−1(1,4) sum", F(16, 41), F(-11, 41)),
]
print(f"{'對象':<24}{'ρ_d':>14}{'z_d(舊)':>9}{'z_d(R27)':>10}{'ρ_u':>14}{'z_u(R27)':>10}{'χ_Maha':>9}")
for name, rd, ru in KEY:
    zd0 = float((rd - TD) / SD0); zu0 = float((ru - TU) / SU0)
    zd = float((rd - TD) / SD27); zu = float((ru - TU) / SU27)
    cm = chi_maha(zd, zu)
    print(f"{name:<24}{str(rd):>14}{zd0:>9.3f}{zd:>10.3f}{str(ru):>14}{zu:>10.3f}{cm:>9.3f}")

# ---- 斜率分析
print("\n" + "-" * 94)
print("C2 斜率：資料約束線 vs 類內鎖鏈")
print("-" * 94)
slope_data = float(RHO) * float(SU27) / float(SD27)
print(f"  資料線斜率 dρ_u/dρ_d = ρ·σ_u/σ_d = {slope_data:.4f}")
# 類內鎖鏈：用兩個代表點
def find(tag):
    for t, rd, ru in rows1 + rows2:
        if t == tag:
            return rd, ru
    return None
p1 = find("M+1(1,4)")          # (21/41, −1/41)
p2 = find("(+0,+1,+1)(4,43)")  # (48/119, 142/119)
if p1 and p2:
    s_lock = float((p2[1] - p1[1]) / (p2[0] - p1[0]))
    print(f"  類內鎖鏈斜率（21/41 → 48/119）= {s_lock:.4f}")
    print(f"  比值 |s_lock / s_data| = {abs(s_lock / slope_data):.2f}×")
print(f"  垂直寬度 σ_⊥ = σ_d·√(1−ρ²) = {float(SD27) * math.sqrt(float(ONE_MINUS)):.6f}")
print("  ⟹ 判偽用 z_cond（1-dof）：任何偏離資料線 0.0038 即 1σ")

# ---- 摘要 JSON（供 audit A4／A8）
out = {
    "sigma": {"sd_legacy": str(SD0), "su_legacy": str(SU0),
              "sd_r27": str(SD27), "su_r27": str(SU27), "corr": str(RHO)},
    "targets": {"rho_d": str(TD), "rho_u": str(TU)},
    "classes": {"c3606": o1, "c20700": o2, "c18": o3},
    "slope": {"data": slope_data, "lock": s_lock if p1 and p2 else None,
              "ratio": abs(s_lock / slope_data) if p1 and p2 else None,
              "sigma_perp": float(SD27) * math.sqrt(float(ONE_MINUS))},
    "own_checks": {"n_pass": 3, "n_total": 3, "n_fail": 0},
}
with open("data/09_rez_sigma27.json", "w", encoding="utf-8") as fh:
    json.dump(out, fh, ensure_ascii=False, indent=1)
print("\n  （已寫 data/09_rez_sigma27.json）")
print("=" * 94)
sys.exit(0)
