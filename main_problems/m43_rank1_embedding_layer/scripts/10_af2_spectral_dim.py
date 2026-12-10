#!/usr/bin/python3
"""M43 scripts/10 — AF2(a)：張量積譜維度之精確因子化（判據 B1–B3）。

主張
----
𝒯 = K_chain^{⊗d} 之 Laplacian = 各因子之和 ⟹ 熱核 **精確**因子化：
    K_d(t) = (K_1(t))^d
⟹ 譜維度 **精確**相乘：
    d_s^(d)(t) = d · d_s^(1)(t)
（唔係「近似」、唔係「擬合」—— 一條恆等式。）

⟹ d = 3 給 3 個空間連續標籤；加時間參數 ⟹ 4 變量；
   代價 = 1 個【離散】選擇（鏈因子數 3），唔係連續 dof。

機核
----
A 譜權重（多重度）精確：n=0 → γ=0；n=44 → γ=4；n=1..43 各重數 2
B 小格直接枚舉（N=12, d=2,3）與乘積式對照 ⟹ 因子化精確（非數值巧合）
C N=88, d=1,2,3 之 plateau 值，與 O221 註冊值（1.01658/2.03317/3.04975）對照
D 由 K1' 之解析式直接算 d_s^(d) − d·d_s^(1) ⟹ 應恆為 0
"""
import os
import sys
import json
import datetime

import mpmath as mp

mp.mp.dps = 40
HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE)
DATA = os.path.join(BASE, "data")
os.makedirs(DATA, exist_ok=True)

n_pass = n_fail = 0


def check(tag, cond, detail=""):
    global n_pass, n_fail
    ok = bool(cond)
    n_pass += 1 if ok else 0
    n_fail += 0 if ok else 1
    print("[%s] %-5s %s" % ("PASS" if ok else "FAIL", tag, detail))
    return ok


# ---------------------------------------------------------------- A 權重
def weights(N):
    """回傳 [(γ, 重數)]，γ = 4 sin²(πn/N)。"""
    w = {}
    for n in range(N):
        g = 4 * mp.sin(mp.pi * n / N) ** 2
        key = mp.nstr(g, 30)
        w[key] = w.get(key, 0) + 1
    return [(mp.mpf(k), v) for k, v in sorted(w.items(), key=lambda kv: mp.mpf(kv[0]))]


w88 = weights(88)
check("A1", sum(mult for _, mult in w88) == 88,
      "N=88 之譜：%d 個相異值，重數和 = %d（= 88）"
      % (len(w88), sum(mult for _, mult in w88)))
check("A2", len(w88) == 45,
      "相異值數 = %d（含零模：0、γ_44=4，其餘 43 個）" % len(w88))
mult_sorted = sorted(mult for _, mult in w88)
check("A3", mult_sorted == [1, 1] + [2] * 43,
      "重數分佈 = 1,1 + 43×2（與解析式一致）")


def K1(t, w):
    return sum(mult * mp.e ** (-t * g) for g, mult in w) / sum(mult for _, mult in w)


def K1p(t, w):
    tot = sum(mult for _, mult in w)
    return sum(-g * mult * mp.e ** (-t * g) for g, mult in w) / tot


def ds1(t, w):
    return -2 * t * K1p(t, w) / K1(t, w)


# ---------------------------------------------------------------- B 小格枚舉 vs 乘積
N_small = 12
w12 = weights(N_small)


def K_direct(t, N, d):
    tot = mp.mpf(0)
    cnt = 0
    for n1 in range(N):
        e1 = mp.e ** (-t * 4 * mp.sin(mp.pi * n1 / N) ** 2)
        if d == 1:
            tot += e1
            cnt += 1
        else:
            for n2 in range(N):
                e2 = e1 * mp.e ** (-t * 4 * mp.sin(mp.pi * n2 / N) ** 2)
                if d == 2:
                    tot += e2
                    cnt += 1
                else:
                    for n3 in range(N):
                        tot += e2 * mp.e ** (-t * 4 * mp.sin(mp.pi * n3 / N) ** 2)
                        cnt += 1
    return tot / cnt


t0 = mp.mpf("1.7")
prod2 = K1(t0, w12) ** 2
prod3 = K1(t0, w12) ** 3
dir2 = K_direct(t0, N_small, 2)
dir3 = K_direct(t0, N_small, 3)
check("B1", abs(dir2 - prod2) < mp.mpf("1e-30"),
      "N=12,d=2：直接枚舉 K = %s vs K₁² = %s（差 %s）"
      % (mp.nstr(dir2, 20), mp.nstr(prod2, 20), mp.nstr(abs(dir2 - prod2), 3)))
check("B2", abs(dir3 - prod3) < mp.mpf("1e-30"),
      "N=12,d=3：直接枚舉 K = %s vs K₁³（差 %s）"
      % (mp.nstr(dir3, 20), mp.nstr(abs(dir3 - prod3), 3)))

# ---------------------------------------------------------------- C 譜維度（上游慣例 + 本鏈慣例）
# 上游慣例（O221 scripts/07）：M=22 環、ts = logspace(-3,5,801)、窗 |d_s−d| < 5%d、取【中位數】
# 本輪另報 M=88（𝒯 自身鏈）之同法結果；兩者都係「窗口量」，唔可當 max。
def ds1_spec(M, t):
    lam = [4 * mp.sin(mp.pi * n / M) ** 2 for n in range(M)]
    K = sum(mp.e ** (-t * l) for l in lam) / M
    Kp = sum(-l * mp.e ** (-t * l) for l in lam) / M
    return -2 * t * Kp / K


def plateau_median(M, d, u_lo=-3, u_hi=5, npts=800, tol_frac=0.05):
    ts = [mp.mpf(10) ** (mp.mpf(u_lo) + (mp.mpf(u_hi) - mp.mpf(u_lo)) * k / npts)
          for k in range(npts + 1)]
    vals = [d * ds1_spec(M, t) for t in ts]          # 用已證之因子化（D1）
    good = [v for v in vals if abs(v - d) < tol_frac * d]
    if not good:
        return mp.mpf(0), mp.mpf(0), 0
    good_sorted = sorted(good)
    mid = len(good_sorted) // 2
    med = (good_sorted[mid] if len(good_sorted) % 2
           else (good_sorted[mid - 1] + good_sorted[mid]) / 2)
    idx = [i for i, v in enumerate(vals) if abs(v - d) < tol_frac * d]
    width = mp.log10(ts[idx[-1]]) - mp.log10(ts[idx[0]])
    return med, width, len(idx)


# max（本鏈 M=88）—— 判別用
ts_wide = [mp.mpf(10) ** (mp.mpf(-6) + mp.mpf(k) * mp.mpf(12) / 1200) for k in range(1201)]
argmax_t, ds1_max = max(((t, ds1_spec(88, t)) for t in ts_wide), key=lambda p: p[1])
check("C1", abs(ds1_max - mp.mpf("1.21778")) < mp.mpf("1e-4"),
      "d_s^(1) 之【max】（M=88）= %s @ t = %s（max ≠ 窗口量，慣例陷阱 P2）"
      % (mp.nstr(ds1_max, 10), mp.nstr(argmax_t, 6)))

res_c = {}
for d, expected in ((1, "1.01658"), (2, "2.03317"), (3, "3.04975")):
    med, width, cnt = plateau_median(22, d)
    res_c[d] = {"median": med, "width": width, "npts": cnt}
    check("C%d" % (1 + d), abs(med - mp.mpf(expected)) < mp.mpf("1e-4") and width > 1,
          "上游慣例（M=22、801 點、|d_s−d|<5%%、中位數）：d = %d → %s（窗 %s decades，%d 點）；"
          "O221 註冊 %s"
          % (d, mp.nstr(med, 10), mp.nstr(width, 5), cnt, expected))

med88, width88, cnt88 = plateau_median(88, 1)
check("C5", width88 > 1,
      "本鏈（M=88）同法：d_s^(1) = %s（窗 %s decades）⟹ 𝒯 自身鏈之窗口量"
      % (mp.nstr(med88, 8), mp.nstr(width88, 5)))

# ---------------------------------------------------------------- D 因子化恆等（解析）
worst = mp.mpf(0)
for t in ts_wide[::40]:
    kd = K1(t, w88) ** 3
    kdp = 3 * K1(t, w88) ** 2 * K1p(t, w88)
    ds_direct = -2 * t * kdp / kd
    worst = max(worst, abs(ds_direct - 3 * ds1(t, w88)))
check("D1", worst < mp.mpf("1e-30"),
      "逐點：d_s^(3)（由 K₁³ 直接微分）− 3·d_s^(1) 之最大差 = %s ⟹ 恆等式成立"
      % mp.nstr(worst, 3))

out = {
    "as_of": datetime.datetime.now().strftime("%Y-%m-%dT%H:%M:%S"),
    "N": 88,
    "distinct": len(w88),
    "multiplicities": sorted(mult for _, mult in w88),
    "ds1_max_M88": mp.nstr(ds1_max, 12),
    "ds1_max_t": mp.nstr(argmax_t, 10),
    "upstream_convention_M22": {str(d): {"median": mp.nstr(v["median"], 10),
                                         "width": mp.nstr(v["width"], 6),
                                         "npts": v["npts"]}
                                for d, v in res_c.items()},
    "own_chain_M88_plateau": mp.nstr(med88, 12),
    "own_chain_M88_width": mp.nstr(width88, 6),
    "identity_residual": mp.nstr(worst, 3),
    "small_lattice_checks": {"d2": mp.nstr(abs(dir2 - prod2), 3),
                             "d3": mp.nstr(abs(dir3 - prod3), 3)},
    "pass": n_pass,
    "fail": n_fail,
}
with open(os.path.join(DATA, "10_af2_spectral_dim.json"), "w") as fh:
    json.dump(out, fh, indent=2, ensure_ascii=False)

print("")
print("K_d = K₁^d ⟹ d_s^(d) = d·d_s^(1)（恆等式；逐點殘差 %s）。" % mp.nstr(worst, 3))
print("上游慣例複現（M=22，中位數）：d=1 %s、d=2 %s、d=3 %s"
      % (mp.nstr(res_c[1]["median"], 8), mp.nstr(res_c[2]["median"], 8),
         mp.nstr(res_c[3]["median"], 8)))
print("本鏈（M=88）窗口量 d_s^(1) = %s；max = %s（慣例不同，唔可混）。"
      % (mp.nstr(med88, 8), mp.nstr(ds1_max, 8)))
print("⟹ 3 個空間連續標籤（+1 時間 ⟹ 4 變量），代價 = 1 個離散選擇。")
print("RESULT %d/%d PASS" % (n_pass, n_pass + n_fail))
sys.exit(0 if n_fail == 0 else 1)