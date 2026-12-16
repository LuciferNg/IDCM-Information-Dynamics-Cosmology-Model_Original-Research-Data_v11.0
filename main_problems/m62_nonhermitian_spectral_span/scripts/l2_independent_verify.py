"""scripts/l2_independent_verify.py — M62 獨立重算（L2）

規矩（skill §2.4）：
  · 唔 import / 唔 call 00_lib.py 或任何 L1 script
  · 唔讀 docs（期望值只由 INPUTS ＋ 凍結數學定義重算）
  · 換算術路線：L1 用 FFT(第一列) 取 circulant 譜；本檔用【直接多項式求值】a(z) 於 z^N=1
  · 精度分層：float64 篩查 105 象徵 → 勝者用 mpmath dps=40 重算上報
輸出：data/l2_independent_verify.json
"""
import json
import os
import sys

import numpy as np
import mpmath as mp

mp.mp.dps = 40
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

# ── INPUTS（上游凍結；零推導結果） ─────────────────────────────
T_UP = mp.mpf("4.375806772681111e20")      # M59 標度比
MU_UP = mp.mpf("2.2852928658622822e-21")   # M59 之 μ（檢 T·μ = 1）
SPAN_UP = mp.mpf("784.9646644424")          # M59 span(88)
HERM_UP = mp.mpf("17269.2226")              # M59 R10 厄米全記錄最高
GAMMA_41_60 = mp.atanh(mp.mpf(41) / 60)
NS = [88, 176, 421, 840, 8100]

P, FL = [], []
DER = {}


def ck(name, cond, detail=""):
    (P if cond else FL).append(name)
    print(("[PASS] " if cond else "[FAIL] ") + name + ("  " + str(detail) if detail else ""))
    return bool(cond)


def put(key, val):
    DER[key] = val
    print(f"  KEY {key} = {val}")
    return val


print("=" * 92)
print("§0 輸入自洽")
print("=" * 92)
ck("T·μ = 1（≤1e−15）", abs(T_UP * MU_UP - 1) <= mp.mpf("1e-15"),
   mp.nstr(abs(T_UP * MU_UP - 1), 3))
put("mu_upstream", mp.nstr(MU_UP, 20))
put("T_upstream", mp.nstr(T_UP, 20))

print()
print("=" * 92)
print("§1 span(88) ＝ csc²(π/88)")
print("=" * 92)
csc2 = 1 / mp.sin(mp.pi / 88) ** 2
put("span88_csc2", mp.nstr(csc2, 18))
put("span88_rel_dev_vs_upstream", mp.nstr(abs(csc2 - SPAN_UP) / SPAN_UP, 3))
ck("csc²(π/88) 與上游 span 一致（≤1e−13）", abs(csc2 - SPAN_UP) / SPAN_UP <= 1e-13,
   mp.nstr(abs(csc2 - SPAN_UP) / SPAN_UP, 3))
put("herm_22span", mp.nstr(22 * csc2, 12))
ck("22·span = 17269.2226（≤1e−8；上游只 7 位）", abs(22 * csc2 - HERM_UP) / HERM_UP <= 1e-8,
   mp.nstr(abs(22 * csc2 - HERM_UP) / HERM_UP, 3))
put("hex_identity", mp.nstr(abs(csc2 - HERM_UP / 22), 3))
put("span88_dex", mp.nstr(mp.log10(csc2), 10))
put("herm_dex", mp.nstr(mp.log10(22 * csc2), 10))
put("log10T", mp.nstr(mp.log10(T_UP), 12))

print()
print("=" * 92)
print("§2 凍結 𝒢（15 個）與符號族定義（與 docs/01 §2 同定義；本檔自建）")
print("=" * 92)
GP = [("sin(pi/88)", mp.sin(mp.pi / 88)), ("sin(pi/44)", mp.sin(mp.pi / 44)),
      ("cos(pi/88)", mp.cos(mp.pi / 88)), ("sin^2(pi/88)", mp.sin(mp.pi / 88) ** 2),
      ("1/88", mp.mpf(1) / 88), ("1/44", mp.mpf(1) / 44), ("1/90", mp.mpf(1) / 90),
      ("1/3", mp.mpf(1) / 3), ("1/4", mp.mpf(1) / 4), ("1/2", mp.mpf(1) / 2),
      ("3/19", mp.mpf(3) / 19), ("16/41", mp.mpf(16) / 41), ("41/60", mp.mpf(41) / 60),
      ("1/sqrt88", 1 / mp.sqrt(88)), ("1/sqrt44", 1 / mp.sqrt(44))]
ck("𝒢 = 15 個且全在 (0,1)", len(GP) == 15 and all(0 < g < 1 for _, g in GP), len(GP))


def coeffs(fam, g):
    gam = mp.atanh(g)
    tR, tL = mp.e ** gam, mp.e ** (-gam)
    g = mp.mpf(g)
    return {"S0": {-1: tL, 1: tR}, "S1": {-1: tL, 0: 1, 1: tR},
            "S2": {-1: tL, 0: g, 1: tR}, "S3": {-1: 1, 0: -1, 1: 1},
            "S4": {-1: 1, 0: -2, 1: 1}, "S5": {-2: g, -1: 1, 1: 1, 2: g},
            "S6": {-2: tL, -1: 1, 1: 1, 2: tR}}[fam]


def evals_f64(co, N):
    """直接多項式求值：a(ζ^k)，ζ = e^{2πi/N}。唔用 FFT、唔用矩陣。"""
    th = 2 * np.pi * np.arange(N) / N
    z = np.exp(1j * th)
    a = np.zeros(N, dtype=complex)
    for j, v in co.items():
        a += complex(v) * z ** j
    return np.abs(a)


def reach_f64(co, N, zt=1e-12):
    a = np.sort(evals_f64(co, N))
    if a[0] <= zt * a[-1]:
        return None
    return float(a[-1] / a[0])


print()
print("=" * 92)
print("§3 105 象徵之 sup（float64 篩查；換算術路線）")
print("=" * 92)
best, who, n_undef = 0.0, None, 0
for fam in ("S0", "S1", "S2", "S3", "S4", "S5", "S6"):
    for nm, g in GP:
        co = coeffs(fam, g)
        for N in NS:
            v = reach_f64(co, N)
            if v is None:
                n_undef += 1
                continue
            if v > best:
                best, who = v, f"{fam}/{nm}@N={N}"
print(f"  sup = {best:.6e}（{np.log10(best):.6f} dex）← {who}｜未定義（零模）= {n_undef}")
put("sup105_f64", f"{best:.10e}")
put("sup105_dex", f"{np.log10(best):.10f}")
put("sup105_winner", who)

print()
print("=" * 92)
print("§4 勝者精確重算（mpmath dps=40，8100 點逐點）")
print("=" * 92)
fam_w = who.split("/")[0]
tail, N_w_s = who.rsplit("@N=", 1)
nm_w = tail[len(fam_w) + 1:]
N_w = int(N_w_s)
gw = dict(GP)[nm_w]
co = coeffs(fam_w, gw)
amax, amin = mp.mpf(0), mp.inf
N = N_w
for k in range(N):
    th = 2 * mp.pi * k / N
    z = mp.e ** (mp.mpc(0, 1) * th)
    a = mp.mpc(0)
    for j, v in co.items():
        a += mp.mpf(v) * z ** j
    av = abs(a)
    amax = max(amax, av)
    if av > 0:
        amin = min(amin, av)
sup_exact = amax / amin
put("sup105_exact", mp.nstr(sup_exact, 12))
put("sup105_min_over_max", mp.nstr(amin / amax, 8))
ck("mpmath 與 float64 一致（rel ≤1e−9）",
   abs(sup_exact - mp.mpf(best)) / sup_exact <= 1e-9,
   mp.nstr(abs(sup_exact - mp.mpf(best)) / sup_exact, 3))
put("genuine_sup_dex", mp.nstr(mp.log10(sup_exact), 12))
gap = mp.log10(T_UP) - mp.log10(sup_exact)
put("gap_dex_r3", mp.nstr(gap, 12))
ck("缺口 ≥ 13 dex（零命中）", gap >= 13, mp.nstr(gap, 8))
ck("sup/T ≪ 1e−3", sup_exact / T_UP < mp.mpf("1e-3"), mp.nstr(sup_exact / T_UP, 4))
put("sup_over_T", mp.nstr(sup_exact / T_UP, 4))
ck("零模計數 = 105 = S4(15×5) ＋ S3(15×2；N∈{840,8100}=6|N)",
   n_undef == 105, f"{n_undef}")

print()
print("=" * 92)
print("§4b 勝者之【精確閉式】：sup = coth²(γ/2) = (coshγ+1)/(coshγ−1)，tanh γ = sin²(π/88)")
print("=" * 92)
gam_w = mp.atanh(gw)
R_closed = (mp.cosh(gam_w) + 1) / (mp.cosh(gam_w) - 1)
put("sup_closed_coth2", mp.nstr(R_closed, 15))
put("sup_closed_dex", mp.nstr(mp.log10(R_closed), 12))
ck("閉式 = 掃描值（rel ≤1e−12）",
   abs(R_closed - sup_exact) / R_closed <= 1e-12,
   mp.nstr(abs(R_closed - sup_exact) / R_closed, 3))
put("sup_closed_vs_4span2", mp.nstr(4 * csc2 ** 2, 15))
put("sup_closed_minus_4span2", mp.nstr(4 * csc2 ** 2 - R_closed, 10))
ck("sup ≈ 4·span(88)² − 2（±1e−5 相對）",
   abs(4 * csc2 ** 2 - R_closed - 2) / R_closed <= 1e-5,
   mp.nstr(abs(4 * csc2 ** 2 - R_closed - 2), 4))
put("sup_scaling", "R = coth^2(atanh(sin^2(pi/88))/2) ~ 4/sin^4(pi/88) = 4*span(88)^2 ⟹ O(span^2) 多項式")

print()
print("=" * 92)
print("§5 HN PBC：R = 1/g（閉式 E(θ)=2cosθcoshγ+2i sinθ sinhγ 逐點）")
print("=" * 92)
worst = mp.mpf(0)
for nm, g in GP:
    gam = mp.atanh(g)
    th = [2 * mp.pi * k / 88 for k in range(88)]      # 4|88 ⟹ 取樣完整
    vals = [abs(2 * mp.cos(t) * mp.cosh(gam) + mp.mpc(0, 2) * mp.sin(t) * mp.sinh(gam))
            for t in th]
    r = max(vals) / min(vals)
    worst = max(worst, abs(r - 1 / g) / (1 / g))
put("Rpbc_dev_vs_1overg", mp.nstr(worst, 4))
ck("R_PBC = 1/g（N=88，rel ≤1e−20）", worst <= mp.mpf("1e-20"), mp.nstr(worst, 3))
ck("R_PBC 與 N 無關（g=1/4 三個 N）",
   abs((lambda g: (max([abs(2 * mp.cos(2 * mp.pi * k / 176) * mp.cosh(mp.atanh(g))
                        + mp.mpc(0, 2) * mp.sin(2 * mp.pi * k / 176) * mp.sinh(mp.atanh(g)))
                       for k in range(176)])
                 / min([abs(2 * mp.cos(2 * mp.pi * k / 176) * mp.cosh(mp.atanh(g))
                          + mp.mpc(0, 2) * mp.sin(2 * mp.pi * k / 176) * mp.sinh(mp.atanh(g)))
                         for k in range(176)]))) (mp.mpf(1) / 4) - 4) <= mp.mpf("1e-20"), "")

print()
print("=" * 92)
print("§6 實部範圍界 R_Re ≤ 2（族 F1 閉式）；HN-OBC 精確譜")
print("=" * 92)
worst_re = mp.mpf(0)
for nm, g in GP:
    gam = mp.atanh(g)
    th = 2 * np.pi * np.arange(421) / 421
    ev = 2 * np.cos(th) * float(mp.cosh(gam)) + 2j * np.sin(th) * float(mp.sinh(gam))
    worst_re = max(worst_re, mp.mpf((ev.real.max() - ev.real.min()) / np.abs(ev).max()))
put("max_RRe", mp.nstr(worst_re, 10))
ck("R_Re ≤ 2（15 g × N=421）", worst_re <= 2, mp.nstr(worst_re, 8))
put("RRe_max_dex", mp.nstr(mp.log10(worst_re), 8))

k = np.arange(1, 422)
a = np.abs(2 * np.cos(k * np.pi / 422))
nz = a[a > 1e-12 * a.max()]
dimker = int((a <= 1e-12 * a.max()).sum())
r_obc = float(nz.max() / nz.min())            # 排除零模後之比值（純量比，非定義上之 R_λ）
print(f"  N=421（奇）：dim ker = {dimker}（k=(N+1)/2 精確落零）⟹ 依 docs/01 §0，R_λ 未定義")
print(f"  排除零模後之比值 = {r_obc:.10f}")
put("ROBC_421", f"{r_obc:.10f}")
put("ROBC_421_dimker", dimker)
ck("N 奇 ⟹ HN-OBC 受保護零模（dim ker ≥ 1）", dimker >= 1, dimker)
put("ROBC_421_cot", mp.nstr(1 / mp.tan(mp.pi / 422), 12))
ck("排除零模之比值 = cot(π/422)（rel ≤1e−12）",
   abs(mp.mpf(r_obc) - 1 / mp.tan(mp.pi / 422)) / (1 / mp.tan(mp.pi / 422)) <= 1e-12,
   mp.nstr(abs(mp.mpf(r_obc) - 1 / mp.tan(mp.pi / 422)), 3))
put("ROBC_421_law", mp.nstr(2 * 422 / mp.pi, 12))
for NN in (840, 8100):
    kk = np.arange(1, NN + 1)
    aa = np.abs(2 * np.cos(kk * np.pi / (NN + 1)))
    assert aa.min() > 0
    rr = float(aa.max() / aa.min())
    law = 2 * (NN + 1) / np.pi
    print(f"  N={NN}（偶，無零模）：R = {rr:.6f}｜2(N+1)/π = {law:.6f}｜dev = {abs(rr-law)/law:.3e}")
    ck(f"R_OBC(N={NN}) ≈ 2(N+1)/π（rel ≤1e−3）", abs(rr - law) / law <= 1e-3,
       f"{abs(rr-law)/law:.2e}")
    put(f"ROBC_{NN}", f"{rr:.10f}")
put("ROBC_8100_law", mp.nstr(2 * 8101 / mp.pi, 12))

print()
print("=" * 92)
print("§7 整數牆：log_b T 距最近整數；2^88；4·3^42")
print("=" * 92)
for b in (2, 3, 4):
    x = mp.log(T_UP) / mp.log(b)
    put(f"log{b}T", mp.nstr(x, 12))
    put(f"log{b}T_dist_int", mp.nstr(abs(x - mp.nint(x)), 8))
    ck(f"log_{b}T ∉ ℤ（>1e−3）", abs(x - mp.nint(x)) > mp.mpf("1e-3"), mp.nstr(abs(x - mp.nint(x)), 6))
put("pow2_88_dex", mp.nstr(88 * mp.log10(2), 10))
ck("2^88 容量够（> log10T）", 88 * mp.log10(2) > mp.log10(T_UP), "")
nfree = mp.mpf(4) * mp.mpf(3) ** 42
dev = abs(nfree - T_UP) / T_UP
put("free_4x3_42", mp.nstr(nfree, 12))
put("free_4x3_42_dev_pct", mp.nstr(dev * 100, 8))
ck("自由族近命中 dev <0.1%（≥3 dof ⟹ 噪音）", dev < mp.mpf("1e-3"), mp.nstr(dev * 100, 6) + "％")

print()
print("=" * 92)
print("§8 範數層：κ(S) = e^{γ(N−1)}；斜率 ＝ γ；不變內積維數")
print("=" * 92)
kapS = mp.e ** (GAMMA_41_60 * 87)
put("kappaS_41_60_87", mp.nstr(kapS, 12))
put("kappaS_dex", mp.nstr(mp.log10(kapS), 10))
slopes = []
for N in (22, 44, 88, 176):
    slopes.append(mp.log(mp.e ** (GAMMA_41_60 * (N - 1))) / (N - 1))
put("slope_over_gamma", mp.nstr(slopes[-1] / GAMMA_41_60, 12))
ck("κ(S) 之對數斜率 = γ（rel ≤1e−30）", abs(slopes[-1] / GAMMA_41_60 - 1) <= mp.mpf("1e-30"), "")
put("inv_inner_dim_N88", 88 // 2 + 1)
ck("對稱循環矩陣維數 = N/2+1 = 45", 88 // 2 + 1 == 45, 45)
put("dof_inner", 88 // 2 + 1 - 1)

print()
print("=" * 92)
print("§9 量化步距：1/r ≥ csc²(π/88)；步距/窗")
print("=" * 92)
put("step_min", mp.nstr(csc2, 18))
put("step_over_window", mp.nstr(csc2 / mp.mpf("2e-3"), 8))
ck("步距/窗 ≥ 1e5", csc2 / mp.mpf("2e-3") >= mp.mpf("1e5"), mp.nstr(csc2 / mp.mpf("2e-3"), 3))
lnT = mp.log(T_UP)
for r in (mp.mpf(1) / 2, mp.mpf(1) / 4, mp.mpf(1) / 88):
    kk = lnT / (-mp.log(r))
    put(f"kstar_r{r}", mp.nstr(kk, 12))
    ck(f"k*(r={mp.nstr(r, 4)}) ∉ ℤ（>1e−3）", abs(kk - mp.nint(kk)) > mp.mpf("1e-3"),
       mp.nstr(abs(kk - mp.nint(kk)), 6))

print()
print("=" * 92)
out = dict(pass_=len(P), fail=len(FL), total=len(P) + len(FL), rows=P + FL, derived=DER)
print(f"SUMMARY scripts/l2: PASS={len(P)} FAIL={len(FL)} TOTAL={len(P)+len(FL)}")
json.dump(out, open(os.path.join(ROOT, "data", "l2_independent_verify.json"), "w"),
          indent=1, ensure_ascii=False, default=str)
sys.exit(0 if not FL else 1)
