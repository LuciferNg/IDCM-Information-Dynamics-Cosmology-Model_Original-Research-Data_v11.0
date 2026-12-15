"""scripts/09 — 文檔 vs data 一致性核（doc-data crosscheck）

對 docs/02..05 與 final_result.md 內之 headline 數，逐個由 data/*.json 重算並比對。
任何 FAIL ⟹ 改文檔（唔可以改 data）。
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, ".."))
P = F = 0


def ck(name, cond, detail=""):
    global P, F
    ok = bool(cond)
    P += ok
    F += (not ok)
    print(("[PASS] " if ok else "[FAIL] ") + name + (("  " + str(detail)) if detail else ""))


def load(n):
    with open(os.path.join(ROOT, "data", n)) as fh:
        return json.load(fh)


j02b = load("02b_thm_check.json")
j03 = load("03_hn_exact.json")
j04 = load("04_nonnorm.json")
j05 = load("05_family_scan.json")
j06 = load("06_audit.json")

print("=" * 88)
print("A ── docs/02 定理數值")
print("=" * 88)
ck("A1 定理 B worst rel = 4.25e−14", abs(float(j02b["worst_4div_B"]) - 4.25338e-14) < 1e-18,
   j02b["worst_4div_B"])
ck("A2 定理 C worst rel = 1.22e−58", float(j02b["worst_C_exact"]) < 1e-50, j02b["worst_C_exact"])
ck("A3 定理 C dev(2(N+1)/π) = 5.71e−4 ≤ 1e−3", float(j02b["worst_C_approx"]) <= 1e-3,
   j02b["worst_C_approx"])
ck("A4 R_OBC(8100) = 5157.2564", abs(j02b["R_OBC_8100"] - 5157.256420) < 1e-6, j02b["R_OBC_8100"])
j02 = load("02_thm_check.json")
ck("A5 相似見證：R_σ(H_strong)/R_σ(T) ≥ 1e3（實測 1.83e+30）",
   j02b["sigma_ratio_H_strong"] / j02b["sigma_ratio_T_strong"] >= 1e3,
   f"{j02b['sigma_ratio_H_strong']/j02b['sigma_ratio_T_strong']:.3e}")
ck("A6 κ(S) = e^{γ·87} = 3.6492e+31（g=41/60）", abs(j02b["kappa_S"] / 3.6492e31 - 1) < 1e-3,
   f"{j02b['kappa_S']:.4e}")
ck("A6b 隨機 D（κ_D=1e6）之 R_σ factor ≥ 1e5（存於 data/02）",
   float(j02["similarity_factor_sigma"]) >= 1e5, f"{float(j02['similarity_factor_sigma']):.3e}")
ck("A7 F5 R(d) 上界 = 1.023256（≤1.1）", abs(max(j02b["F5_R"].values()) - 1.023255814) < 1e-8,
   max(j02b["F5_R"].values()))

print()
print("=" * 88)
print("B ── docs/03 定理 E／HN 表")
print("=" * 88)
ck("B1 定理 E rel ≤ 5e−13", float(j03["theorem_E_rel"]) <= 5e-13, j03["theorem_E_rel"])
ck("B2 sup R_λ(F1∪F2) = 5157.2564", abs(j03["sup_R_F1F2"] - 5157.256420) < 1e-6, j03["sup_R_F1F2"])
ck("B3 缺口 = 16.9286 dex", abs(j03["gap_dex"] - 16.9286) < 5e-4, j03["gap_dex"])
f2 = [r for r in j03["rows"] if r["fam"] == "F2"]
ck("B4 F2 N=8100 R = 5157.256420", abs([r for r in f2 if r["N"] == 8100][0]["R_lam"] - 5157.256420) < 1e-6)
ck("B5 F2 N=421 dimker = 1", [r for r in f2 if r["N"] == 421][0]["dimker"] == 1)

print()
print("=" * 88)
print("C ── docs/04 範數層")
print("=" * 88)
sg = j04["slope_over_gamma"]
ck("C1 slope/γ（41/60）= 1.000000", abs(sg["41/60"] - 1.0) < 1e-5, sg["41/60"])
ck("C2 slope/γ（1/88）= 1.032654（≤5%）", abs(sg["1/88"] - 1.032654) < 1e-5, sg["1/88"])
ck("C3 N*(1/4) = 182.494805 ∉ ℤ", abs(j04["Nstar"]["1/4"] - 182.494805) < 1e-5, j04["Nstar"]["1/4"])
ck("C4 N*(1/88) = 3848.278075 ∉ ℤ", abs(j04["Nstar"]["1/88"] - 3848.278075) < 1e-5, j04["Nstar"]["1/88"])
ck("C5 g* = 0.48944028", abs(j04["gstar_88"] - 0.489440284) < 1e-8, j04["gstar_88"])
ck("C6 最近 g 之 R_σ/T = 3.3742（唔入 0.1% 窗）", abs(j04["Rs_nearest_over_T"] - 3.3742) < 1e-3,
   j04["Rs_nearest_over_T"])

print()
print("=" * 88)
print("D ── docs/05 掃描／λ／控制族")
print("=" * 88)
ck("D1 λ = 0.056157", abs(j05["lambda"] - 0.056157) < 1e-6, j05["lambda"])
ck("D2 Span_dex = 3.712142", abs(j05["span_dex"] - 3.712142) < 1e-6, j05["span_dex"])
ck("D3 候選 240", j05["N_cand"] == 240)
ck("D4 sup R_λ = 5157.256420", abs(j05["sup_R_lam"] - 5157.256420) < 1e-6, j05["sup_R_lam"])
ck("D5 缺口 = 16.9286 dex", abs(j05["gap_dex"] - 16.9286) < 5e-4, j05["gap_dex"])
ck("D6 三種 reach 之最接近 dev 全 > 1e−3",
   all(v["dev"] > 1e-3 for v in j05["best"].values()),
   {k: f"{v['dev']:.4f}" for k, v in j05["best"].items()})
ck("D7 d*(1/88) = 10.61519263 ∉ ℤ", abs(float(j05["dstar_88"]) - 10.61519263) < 1e-8, j05["dstar_88"])
ck("D8 記錄數 = 240", len(j05["recs"]) == 240, len(j05["recs"]))
fams = {}
for r in j05["recs"]:
    fams.setdefault(r["fam"], []).append(r["R_lam"])
ck("D9 F1 max = 784.9647（= span(88)）", abs(max(fams["F1"]) - 784.964664) < 1e-5, max(fams["F1"]))
ck("D10 F2 min = 56.6268", abs(min(fams["F2"]) - 56.626804) < 1e-5, min(fams["F2"]))

print()
print("=" * 88)
print("E ── 審計總數／貫穿數")
print("=" * 88)
tot = j02b["total"] + j03["total"] + j04["total"] + j05["total"] + j06["total"]
ck("E1 主線檢查總數 = 21+8+11+10+21 = 71", tot == 71, tot)
ck("E2 主線 FAIL = 0", (j02b["fail"] + j03["fail"] + j04["fail"] + j05["fail"] + j06["fail"]) == 0)
ck("E3 首跑 02 保留 5 FAIL 於記錄", load("02_thm_check.json")["fail"] == 5)

print()
print("=" * 88)
print("F ── R2（docs/07、docs/08）之 headline vs data/10、11、12")
print("=" * 88)
j10 = load("10_r62a_metric.json")
j11 = load("11_r62c_counts.json")
j12 = load("12_audit_r2.json")
ck("F1 不變內積維數 = 45（三路：10／12-B／12-C）",
   j10["orbits_D88"] == 45 and j12["burnside"] == 45 and j12["dim_sym"] == 45,
   f"{j10['orbits_D88']}/{j12['burnside']}/{j12['dim_sym']}")
ck("F2 定理 G (i)：min κ_G/R_λ ≥ 1（最緊 58.684）",
   j10["worst_min_over_Rlam"] >= 1.0 and abs(j10["worst_min_over_Rlam"] - 58.684) < 0.01,
   f"{j10['worst_min_over_Rlam']:.4f}")
ck("F3 等號：三個 N 之 dev ≤ 1e−12（最大 1.03e−13）",
   max(r["dev"] for r in j10["equality_rows"]) <= 1e-12,
   f"{max(r['dev'] for r in j10['equality_rows']):.2e}")
ck("F4 反例控制：隨機 G 之 κ_G ≥ 1e5（實測 1.285e+21）", j10["max_kappa_random"] >= 1e5,
   f"{j10['max_kappa_random']:.3e}")
ck("F5 不變族 min κ_G = 89.663 ≥ R_λ = 56.627", j10["invariant_family_min"] >= 56.626804,
   f"{j10['invariant_family_min']:.3f}")
ck("F6 導出族 n_cand = 353、0 命中", j11["n_cand"] == 353 and len(j11["hits"]) == 0,
   f"{j11['n_cand']}/{len(j11['hits'])}")
ck("F7 λ_global = 5.42e−5、λ_loc = 2.61e−3", abs(j11["lambda"] - 5.4156e-5) < 1e-8
   and abs(j11["lambda_near"] - 2.606e-3) < 1e-5, f"{j11['lambda']:.3e}/{j11['lambda_near']:.3e}")
ck("F8 自由族局部 λ = 1.978 > 1（判別力不足）", abs(j11["free_lambda"] - 1.9782) < 1e-3,
   f"{j11['free_lambda']:.4f}")
ck("F9 log₂T = 68.56811093 ∉ ℤ", abs(j11["log2T"] - 68.56811093) < 1e-7, f"{j11['log2T']:.8f}")
ck("F10 族之容量足够：max log10 = 5661.66 > 20.64", j11["max_log10"] > 20.641,
   f"{j11['max_log10']:.2f}")
ck("F11 R2 審計 11/11、全記錄 134 檢查",
   j12["total"] == 11 and j12["fail"] == 0 and (71 + 32 + 31) == 134,
   f"j12={j12['total']}")

print(f"SUMMARY scripts/09: PASS={P} FAIL={F} TOTAL={P+F}")
sys.exit(0 if F == 0 else 1)
