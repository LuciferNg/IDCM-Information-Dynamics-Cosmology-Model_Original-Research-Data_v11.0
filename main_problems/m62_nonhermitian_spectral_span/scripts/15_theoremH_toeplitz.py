"""scripts/15 — 定理 H：平移不變（banded Toeplitz／circulant）非厄米算子之 reach 分類

判據：docs/09_prereg_r3.md §1（H1–H4）、§3（E1–E3）。
三類：(i) 象徵無零點 ⟹ R 與 N 無關；(ii) 象徵有零點 ⟹ R = O(N)；(iii) 零點在網格上 ⟹ 零模 ⟹ R 未定義。
輸出：data/15_theoremH.json
"""
import importlib.util
import json
import os
import sys

import numpy as np
import mpmath as mp

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("m62lib", os.path.join(HERE, "00_lib.py"))
L = importlib.util.module_from_spec(spec)
spec.loader.exec_module(L)

ck = L.Ck("scripts/15")
pool = L.G_pool()
GMIN = float(pool[3][1])          # sin²(π/88) = 0.00127…（最小結構 g）
ZERO_TOL = 1e-12


def symbol(g_name, g, fam):
    """回 (coeffs dict j→c_j)。係數只可取凍結結構值（Z15）。"""
    gam = float(mp.atanh(mp.mpf(g)))
    tR, tL = np.exp(gam), np.exp(-gam)
    if fam == "S0":      # HN 非互易
        return {-1: tL, 1: tR}
    if fam == "S1":      # + 對角 1
        return {-1: tL, 0: 1.0, 1: tR}
    if fam == "S2":      # + 對角 g
        return {-1: tL, 0: float(g), 1: tR}
    if fam == "S3":      # 互易 + 對角 −1（象徵於 θ=π/3 有零）
        return {-1: 1.0, 0: -1.0, 1: 1.0}
    if fam == "S4":      # 互易 + 對角 −2（象徵於 θ=0 有零 ⟹ 恆零模）
        return {-1: 1.0, 0: -2.0, 1: 1.0}
    if fam == "S5":      # 互易次近鄰
        return {-2: float(g), -1: 1.0, 1: 1.0, 2: float(g)}
    if fam == "S6":      # 非互易次近鄰
        return {-2: tL, -1: 1.0, 1: 1.0, 2: tR}
    raise ValueError(fam)


def circ_eigs(co, N):
    c = np.zeros(N, dtype=complex)
    for j, v in co.items():
        c[j % N] += v
    return np.fft.fft(c)


def classify(co, npts=200000):
    """連續象徵之 min|a| 分類（有/無零點）。"""
    th = np.linspace(0, 2 * np.pi, npts, endpoint=False)
    a = np.zeros_like(th, dtype=complex)
    for j, v in co.items():
        a += v * np.exp(1j * j * th)
    mx = np.abs(a).max()
    mn = np.abs(a).min()
    return mn / mx, float(th[np.abs(a).argmin()])


def reach(ev, rmax_ref):
    a = np.sort(np.abs(ev))
    mx, mn = a[-1], a[0]
    if mn <= ZERO_TOL * rmax_ref:          # 精確零模 ⟹ 依 docs/01 §0 R 未定義
        return None, True
    return float(mx / mn), False


print("=" * 96)
print("§1 象徵分類（連續 min|a|/max|a|；<1e−9 ⟹ 有零點）")
print("=" * 96)
fams = ["S0", "S1", "S2", "S3", "S4", "S5", "S6"]
cls = {}
for fam in fams:
    for name, g in pool:
        co = symbol(name, g, fam)
        r, th = classify(co)
        cls[(fam, name)] = (r, th, co)
has_zero = {(k): v[0] < 1e-9 for k, v in cls.items()}
n_zero = sum(has_zero.values())
print(f"  象徵總數 = {len(cls)}（7 族 × 15 g）；有零點者 = {n_zero}")
for key in [("S3", "1/88"), ("S4", "1/88"), ("S0", "1/88"), ("S1", "1/88")]:
    if key in cls:
        print(f"    {key}: min|a|/max|a| = {cls[key][0]:.3e}  零點 θ* = {cls[key][1]:.6f}")
ck("1.1 有零點之象徵存在且可辨（≥2 個）", n_zero >= 2, f"{n_zero} 個")

print()
print("=" * 96)
print("§2 H1 ── 無零點象徵：R(N) 與 N 無關")
print("=" * 96)
NS = [88, 176, 421, 840, 8100]
worst_H1 = 0.0
n_H1 = 0
for (fam, name), (rz, th, co) in cls.items():
    if has_zero[(fam, name)]:
        continue
    vals = []
    for N in NS:
        ev = circ_eigs(co, N)
        R, undef = reach(ev, np.abs(ev).max())
        if undef:
            vals = None
            break
        vals.append(R)
    if vals is None:
        continue
    spread = (max(vals) - min(vals)) / max(vals)
    worst_H1 = max(worst_H1, spread)
    n_H1 += 1
    if n_H1 <= 5:
        print(f"  {fam} g={name:14s} R(N)={vals[0]:.6e}…{vals[-1]:.6e}  spread={spread:.2e}")
print(f"  無零點象徵數 = {n_H1}；worst N-偏差 = {worst_H1:.3e}")
ck("H1 無零點象徵之 R 與 N 無關（≤1e−10）", worst_H1 <= 1e-10, f"worst={worst_H1:.2e}")

print()
print("=" * 96)
print("§3 H2 ── 有零點象徵：R = O(N)（擬合 + 外推 8100）")
print("=" * 96)
fit_rows = []
for (fam, name), (rz, th, co) in cls.items():
    if not has_zero[(fam, name)]:
        continue
    Nfit = [88, 176, 352, 704, 840]
    xs, ys, undef_any = [], [], False
    for N in Nfit:
        ev = circ_eigs(co, N)
        R, undef = reach(ev, np.abs(ev).max())
        if undef:
            undef_any = True
            continue
        xs.append(N)
        ys.append(R)
    if undef_any or len(xs) < 3:
        fit_rows.append(dict(fam=fam, g=name, status="zero-mode (R undefined)", slope=None, R8100=None))
        continue
    slope, inter = np.polyfit(xs, ys, 1)
    R8100 = slope * 8100 + inter
    fit_rows.append(dict(fam=fam, g=name, status="O(N)", slope=float(slope), R8100=float(R8100)))
    print(f"  {fam} g={name:14s} θ*={th:.6f}  R(840)={ys[-1]:.4e}  slope={slope:.4e}  R(8100)≈{R8100:.4e}")
if not fit_rows:
    print("  （無）")
slopes_ok = all((r["slope"] is None) or r["slope"] > 0 for r in fit_rows)
ck("H2a 有零點象徵之斜率 > 0（R 隨 N 增長）", slopes_ok, f"n={len(fit_rows)}")
fin = [r["R8100"] for r in fit_rows if r["R8100"] is not None]
ck("H2b 外推 R(8100) ≤ 1e5（5 dex）", (not fin) or max(fin) <= 1e5,
   f"max={max(fin):.3e}" if fin else "n/a")

print()
print("=" * 96)
print("§4 H3 ── 零點對齊網格 ⟹ 精確零模 ⟹ R 未定義（不得計入 sup）")
print("=" * 96)
co4 = symbol("1/88", pool[3][1], "S4")
ev4 = circ_eigs(co4, 88)
abs4 = np.sort(np.abs(ev4))
n_undef = int((abs4 <= ZERO_TOL * abs4[-1]).sum())
print(f"  S4（零點 θ=0）N=88：|λ| 最小 = {abs4[0]:.3e}，零模數 = {n_undef}")
ck("H3 S4 於網格上恆有精確零模 ⟹ R 未定義（依 docs/01 §0）", n_undef >= 1, f"dimker={n_undef}")

print()
print("=" * 96)
print("§5 H4 ── sup over 全部象徵（外推至 8100，未定義者不計）")
print("=" * 96)
sup = 0.0
sup_who = None
for (fam, name), (rz, th, co) in cls.items():
    if has_zero[(fam, name)]:
        for r in fit_rows:
            if r["fam"] == fam and r["g"] == name and r["R8100"] is not None:
                if r["R8100"] > sup:
                    sup, sup_who = r["R8100"], f"{fam}/{name}（外推 8100）"
    else:
        ev = circ_eigs(co, 8100)
        R, undef = reach(ev, np.abs(ev).max())
        if (not undef) and R > sup:
            sup, sup_who = R, f"{fam}/{name}（N=8100）"
print(f"  sup R_λ = {sup:.6e} = {np.log10(sup):.4f} dex  ← {sup_who}")
print(f"  T = {float(L.T):.6e} = {float(L.LOG10T):.4f} dex ⟹ 缺口 {float(L.LOG10T)-np.log10(sup):.4f} dex")
print(f"  M59 厄米上界 = 17269.2226 = 4.2374 dex")
ck("H4 sup ≤ 1e5（5 dex）⟹ 容量死升級為定理（整類平移不變算子）", sup <= 1e5, f"sup={sup:.3e}")
ck("H4b sup 仍低於厄米上界（非厄米零增益）", sup <= 17269.2226, f"{sup:.1f} vs 17269.2")
ck("H4c 缺口 ≥15 dex", float(L.LOG10T) - np.log10(sup) >= 15,
   f"{float(L.LOG10T)-np.log10(sup):.4f} dex")

out = ck.summary()
out["n_symbols"] = len(cls)
out["n_zero_symbols"] = int(n_zero)
out["worst_H1_spread"] = worst_H1
out["zero_fit"] = fit_rows
out["sup_R"] = sup
out["sup_who"] = sup_who
out["gap_dex"] = float(L.LOG10T) - np.log10(sup)
with open(os.path.join(HERE, "..", "data", "15_theoremH.json"), "w") as fh:
    json.dump(out, fh, indent=1, default=str)
sys.exit(0 if out["fail"] == 0 else 1)
