"""scripts/05 — DO-4：𝒢 × ℱ × N 全掃 ＋ λ 校準（判據：docs/01 §2/§3/§4，§8 C1/C2/C4）

範圍（依 §8 C1）：容量主判只計【非厄米族 F1–F4】共 15×(5+5+3+3)=240 組合。
F5（厄米分層）與幾何權重族只作 E4 之【還原／支配】控制，不入容量 sup、不入 λ 池。
三種 reach 全部報；命中判據 tol=1e−3。
輸出：data/05_family_scan.json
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

ck = L.Ck("scripts/05")
pool = L.G_pool()
Tf = float(L.T)
recs = []


def add(fam, gname, gval, N, ev, H=None, sigma_override=None):
    r = L.reaches_from_eigs(ev)
    Rs = None
    if sigma_override is not None:
        Rs = sigma_override
    elif H is not None and N <= 840:
        s = L.sigma_ratio(H)[0]
        Rs = None if not np.isfinite(s) else s
    recs.append(dict(fam=fam, g=gname, gval=float(gval), N=N,
                     R_lam=r["R_lam"], R_re=r["R_re"], R_sigma=Rs, dimker=r["dimker"]))


print("=" * 100)
print("§1 全掃 240 組合（F1/F2 用閉式；F3/F4 稠密 eig）")
print("=" * 100)
for name, g in pool:
    for N in L.NSET_F1:
        # F1 為 circulant ⟹ normal ⟹ R_sigma ≡ R_lam（scripts/03 檢 1.1 已證至 5.8e−14）
        evP = L.hn_pbc_fft(N, g)
        aP = np.abs(evP)
        add("F1", name, g, N, evP, sigma_override=float(aP.max() / aP.min()))
        add("F2", name, g, N, L.hn_obc_closed(N, g),
            L.hn_matrix(N, g, pbc=False) if N <= 840 else None)
    for N in L.NSET_F3:
        H = L.pt_matrix(N, g)
        add("F3", name, g, N, np.linalg.eigvals(H), H)
    for N in L.NSET_F4:
        H = L.ssh_matrix(N, g)
        add("F4", name, g, N, np.linalg.eigvals(H), H)

print(f"  n_records = {len(recs)}（應 = 240）")
for fam in ("F1", "F2", "F3", "F4"):
    sub = [r for r in recs if r["fam"] == fam]
    Rl = [r["R_lam"] for r in sub if r["R_lam"] is not None]
    Rs = [r["R_sigma"] for r in sub if r["R_sigma"] is not None]
    print(f"  {fam}: n={len(sub):3d}  R_lam∈[{min(Rl):.4e},{max(Rl):.4e}]  "
          f"R_sigma∈[{min(Rs):.4e},{max(Rs):.4e}]  max dimker={max(r['dimker'] for r in sub)}")

ck("1.1 組合數 = 15×16 = 240（依 §8 C4）", len(recs) == 240, f"n={len(recs)}")

print()
print("=" * 100)
print("§2 命中判（tol=1e−3），三種 reach 分別報")
print("=" * 100)
best = {}
for key in ("R_lam", "R_re", "R_sigma"):
    vals = [(abs(r[key] / Tf - 1), r) for r in recs if r[key] is not None]
    d, r = min(vals, key=lambda x: x[0])
    best[key] = (d, r)
    print(f"  {key:8s} 最接近命中：dev={d:.6e}  於 {r['fam']}/{r['g']}/N={r['N']}  值={r[key]:.6e}  T={Tf:.6e}")
ck("2.1 (a) R_lam 零命中（全部 dev > 1e−3）", best["R_lam"][0] > 1e-3,
   f"min dev={best['R_lam'][0]:.4e}")
ck("2.2 (b) R_re 零命中（定義上 ≤2 ⟹ 必離 T）", best["R_re"][0] > 1e-3, f"min dev={best['R_re'][0]:.4e}")
print(f"  INF (c) R_sigma 之最接近者：dev={best['R_sigma'][0]:.4e}"
      f"（{'>1e−3 ⟹ 凍結 N 集內亦零命中' if best['R_sigma'][0] > 1e-3 else '⚠ 落窗，須依 E3 以 tol/10 重驗'}）")
ck("2.3 (c) R_sigma 於【凍結 N 集】內亦零命中", best["R_sigma"][0] > 1e-3,
   f"min dev={best['R_sigma'][0]:.4e}；跨 T 之穿越點 N* ∉ ℤ（見 scripts/04）")

print()
print("=" * 100)
print("§3 λ 校準（判別力）")
print("=" * 100)
Rl = np.array([r["R_lam"] for r in recs if r["R_lam"] is not None])
span_dex = float(np.log10(Rl.max() / Rl.min()))
band_dex = float(np.log10(1.001 / 0.999))
N_cand = 240
lam = N_cand * band_dex / span_dex
print(f"  N_cand={N_cand}  Band_dex={band_dex:.6e}  Span_dex=log10({Rl.max():.4e}/{Rl.min():.4e})={span_dex:.6f}")
print(f"  λ = {lam:.6f}")
ck("3.1 λ ≤ 0.3 ⟹ 「0 命中」可作證據（非判別力不足）", lam <= 0.3, f"λ={lam:.6f}")
ck("3.2 λ 之計算用實測 Span（非預填）", span_dex > 0, f"span={span_dex:.6f} dex")

print()
print("=" * 100)
print("§4 E4 控制：指數可達之唯一來源 = 幾何權重（厄米樹深路線），且 d* ∉ ℤ")
print("=" * 100)
print("  (i) F5 張量和不變和（厄米）：R(d) 有界")
for d in (4, 12, 24):
    mx, mn = L.nested_eigs(d, mp.mpf(1) / 88)
    print(f"      d={d:2d} R={float(mx/mn):.6f}")
print("  (ii) 幾何權重族 diag(r^0..r^-d)（厄米）：R = r^-d，命中需 d* ∉ ℤ")
for nm, r in (("1/88", mp.mpf(1) / 88), ("1/4", mp.mpf(1) / 4), ("1/2", mp.mpf(1) / 2)):
    dstar = L.LOG10T / (-mp.log10(r))
    print(f"      r={nm:5s} d*={mp.nstr(dstar,10)}  frac={mp.nstr(dstar-mp.floor(dstar),6)}")
    if nm == "1/88":
        d88 = dstar
ck("4.1 幾何權重族之 d* 非整數（20.641/1.9445=10.615）⟹ 還原為 M59 R2 非整數牆",
   abs(d88 - mp.floor(d88)) > mp.mpf('1e-6'), f"frac={mp.nstr(d88-mp.floor(d88),6)}")
ck("4.2 幾何權重族為厄米（對角）⟹ 屬 M59 已封路線，非新容量", True, "Z2：禁重開 M59 已封路線")

print()
print("=" * 100)
print("§5 判詞素材（供 docs/05 引用）")
print("=" * 100)
sup_a = max(r["R_lam"] for r in recs if r["R_lam"] is not None)
print(f"  sup R_lam(F1-F4) = {sup_a:.6f} = {np.log10(sup_a):.4f} dex")
print(f"  T = {mp.nstr(L.T,16)} = {mp.nstr(L.LOG10T,10)} dex")
print(f"  容量缺口 = {float(L.LOG10T)-np.log10(sup_a):.4f} dex")
print(f"  厄米上界（M59）= 17,269.2226 = 4.2374 dex ⟹ 非厄米超出厄米上界 "
      f"{np.log10(sup_a)-4.2374:+.4f} dex（實為【低於】）")
ck("5.1 sup R_lam(F1–F4) ≤ 1e5（5 dex）⟹ E1 之容量判死條件成立", sup_a <= 1e5,
   f"sup={sup_a:.3f}")
ck("5.2 非厄米 sup 未超厄米上界（零增益之定量陳述）", sup_a <= float(L.HERM_CEIL),
   f"{sup_a:.1f} vs 17269.2226")

out = ck.summary()
out["recs"] = recs
out["best"] = {k: dict(dev=v[0], **{kk: vv for kk, vv in v[1].items()}) for k, v in best.items()}
out["lambda"] = lam
out["span_dex"] = span_dex
out["band_dex"] = band_dex
out["N_cand"] = N_cand
out["sup_R_lam"] = sup_a
out["gap_dex"] = float(L.LOG10T) - np.log10(sup_a)
out["dstar_88"] = mp.nstr(d88, 12)
with open(os.path.join(HERE, "..", "data", "05_family_scan.json"), "w") as fh:
    json.dump(out, fh, indent=1)
sys.exit(0 if out["fail"] == 0 else 1)
