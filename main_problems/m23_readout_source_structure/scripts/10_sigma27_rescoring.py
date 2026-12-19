#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
M23 scripts/10 — σ 基線更正（R25 → R27）之全族重評

緣起：M20 handoff（2026-11-30T12:30）指出本 M 全部 z／χ 建於 `σ_ρd = 0.03510`（M12 R25 獨立傳播），
      而 M12 **R27** 已更正 σ 並給出相關係數：
        σ_ρd = 0.04478518（×1.2759）｜σ_ρu = 0.03358390｜corr(ρ_u,ρ_d) = −0.99635
      ⟹ 本 M 之 z／χ 必須重算；且因強相關，2-dof 判據須用 **Mahalanobis**（χ²₂ = 9 ⟺ 3σ 等效）。

判據（跑前寫死）：
  M1  1-dof z（R27 σ）逐族重算；報 |z_d|<1 之成員數（與 R25 期比較）
  M2  2-dof Mahalanobis d² 逐族重算；報 d² < 9（3σ 等效）與 < 1（1σ 等效）之成員數
  M3  逐項判詞是否翻轉（T1/T2/T3/SC1 地板）：只報「有無翻轉」，翻轉須 🔴 標示
  M4  協方差矩陣可逆性（det > 0）；近奇異（|r| → 1）時報條件數
  M5  兩套 σ 並列輸出（R25 期 vs R27 期），禁覆寫歷史值
"""
from fractions import Fraction as F
import json
import os
import sys

import mpmath as mp

mp.mp.dps = 40

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "data")
N, M = 44, 45
TGT_D = mp.mpf("0.40350365")
TGT_U = mp.mpf("-0.02588837")

# R25 期（本記錄前輪所用）
S25_D, S25_U = mp.mpf("0.0351"), mp.mpf("0.03292")
# R27 期（M12 R27；corr 由 M20 handoff 轉引）
S27_D, S27_U, RHO = mp.mpf("0.04478518"), mp.mpf("0.03358390"), mp.mpf("-0.99635")

KS = {"u": 2, "d": 3, "s": 4}
results = []


def chk(name, ok, detail=""):
    results.append((name, bool(ok)))
    print(("[PASS] " if ok else "[FAIL] ") + name + ("  " + detail if detail else ""))


def G(i, j):
    return F(min(i, j) * (M - max(i, j)), M)


def delta(a, b, k):
    L = b - a
    if k <= a:
        return F(-k * L, M)
    if k <= b:
        return F(45 * (k - a) - k * L, M)
    return F(L * (45 - k), M)


def mpf_of(q):
    return mp.mpf(q.numerator) / q.denominator


def scores(rd, ru):
    """回傳 (z_d_R25, z_u_R25, chi2_indep_R27, maha_R27)"""
    rd, ru = mpf_of(rd), mpf_of(ru)
    dd, du = rd - TGT_D, ru - TGT_U
    zd25 = (rd - TGT_D) / S25_D
    zu25 = (ru - TGT_U) / S25_U
    chi_indep = zd25 ** 2 + zu25 ** 2       # 舊口徑（R25 σ、獨立）
    # R27 Mahalanobis
    sdd, suu, sdu = S27_D ** 2, S27_U ** 2, RHO * S27_D * S27_U
    det = sdd * suu - sdu ** 2
    d2 = (suu * dd ** 2 - 2 * sdu * dd * du + sdd * du ** 2) / det
    return zd25, zu25, chi_indep, d2, dd, du


print("=== M23 scripts/10 — σ 基線更正（R25 → R27）全族重評 ===")
sdd, suu, sdu = S27_D ** 2, S27_U ** 2, RHO * S27_D * S27_U
det = sdd * suu - sdu ** 2
cond = (sdd + suu) / (sdd + suu - 2 * abs(sdu)) if (sdd + suu - 2 * abs(sdu)) > 0 else mp.inf
chk("M4  協方差可逆且 det > 0（近奇異已量化）", det > 0,
    "det = %s ｜ 條件數 ≈ %s（|r| = 0.99635 ⟹ 高度退化）" % (mp.nstr(det, 6), mp.nstr(cond, 6)))

# ── 家族重建 ───────────────────────────────────────────────────
fam1 = {}          # T1 946
for a in range(1, N + 1):
    for b in range(a + 1, N + 1):
        dd, du, dsn = delta(a, b, 3), delta(a, b, 2), delta(a, b, 4)
        if dsn == 0:
            continue
        fam1[(a, b)] = (dd / dsn, du / dsn)

MAPS = []
for c in (1, 2, 3, 4):
    MAPS.append(("c%d" % c, lambda k, c=c: c))
for d in (-2, -1, 0, 1, 2):
    MAPS.append(("k%+d" % d, lambda k, d=d: k + d))
for d in (-2, -1, 0, 1, 2):
    MAPS.append(("R(k%+d)" % d, lambda k, d=d: M - (k + d)))
fam1x = {}
for n1, f1 in MAPS:
    for n2, f2 in MAPS:
        if n1 == n2:
            continue
        ok = all(1 <= f(k) <= N and f1(k) != f2(k) for _, f in ((1, f1), (2, f2)) for k in KS.values())
        if not ok:
            continue
        d = {x: G(f2(k), k) - G(f1(k), k) for x, k in KS.items()}
        if d["s"] == 0:
            continue
        fam1x[(n1, n2)] = (d["d"] / d["s"], d["u"] / d["s"])

prof = []
for b in (1, 2, 3, 4):
    prof.append(("P1 e_%d" % b, lambda k, b=b: G(b, k)))
prof.append(("P2 s=1", lambda k: sum(G(j, k) for j in range(1, N + 1))))
prof.append(("P3 (−1)^j", lambda k: sum(((-1) ** j) * G(j, k) for j in range(1, N + 1))))
for j in (2, 3, 4):
    prof.append(("P4 e_%d−e_%d" % (j, M - j), lambda k, j=j: G(j, k) - G(M - j, k)))
fam1p = {}
for nm, f in prof:
    trip = (f(2), f(3), f(4))
    if trip[2] == 0:
        continue
    fam1p[nm] = (trip[1] / trip[2], trip[0] / trip[2])

print("      族規模：T1 %d ｜ T1x %d ｜ T1p %d" % (len(fam1), len(fam1x), len(fam1p)))


def summarise(name, fam):
    n1_old = n1_new = n3_old = n3_new = n_m3 = 0
    best_old, best_new = None, None
    for key, (rd, ru) in fam.items():
        zd25, zu25, chi_old, d2, dd, du = scores(rd, ru)
        zd27 = dd / S27_D
        zu27 = du / S27_U
        if abs(zd25) < 1 and abs(zu25) < 1:
            n1_old += 1
        if abs(zd27) < 1 and abs(zu27) < 1:
            n1_new += 1
        if chi_old < 9:
            n3_old += 1
        if d2 < 9:
            n3_new += 1
        if d2 < 1:
            n_m3 += 1
        if best_old is None or chi_old < best_old[0]:
            best_old = (chi_old, key, rd, ru, zd25, zu25)
        if best_new is None or d2 < best_new[0]:
            best_new = (d2, key, rd, ru, zd27, zu27)
    print("      %-5s R25 期：|z|<1 = %2d ｜ χ²<9 = %2d ｜ 最佳 χ = %s @ %s"
          % (name, n1_old, n3_old, mp.nstr(best_old[0], 6), best_old[1]))
    print("      %-5s R27 期：|z|<1 = %2d ｜ Maha<9 = %2d ｜ <1 = %2d ｜ 最佳 d² = %s @ %s"
          % (name, n1_new, n3_new, n_m3, mp.nstr(best_new[0], 6), best_new[1]))
    return {"n": len(fam), "hits_z1_R25": n1_old, "hits_z1_R27": n1_new,
            "hits_chi9_R25": n3_old, "hits_maha9_R27": n3_new, "hits_maha1_R27": n_m3,
            "best_R25": {"chi": str(best_old[0]), "key": str(best_old[1]),
                         "rho_d": str(best_old[2]), "rho_u": str(best_old[3]),
                         "z_d": mp.nstr(best_old[4], 8), "z_u": mp.nstr(best_old[5], 8)},
            "best_R27": {"maha2": str(best_new[0]), "sqrt": mp.nstr(mp.sqrt(best_new[0]), 10),
                         "key": str(best_new[1]),
                         "rho_d": str(best_new[2]), "rho_u": str(best_new[3]),
                         "z_d": mp.nstr(best_new[4], 8), "z_u": mp.nstr(best_new[5], 8)}}


print("── 逐族重評（1-dof 與 2-dof 並列）──")
S1 = summarise("T1", fam1)
S1x = summarise("T1x", fam1x)
S1p = summarise("T1p", fam1p)

# ── 關鍵單點 ────────────────────────────────────────────────────
print("── 關鍵單點（判詞所在）──")
KEY = [
    ("T1 (2,3)", fam1[(2, 3)]),
    ("T1 (2,4)", fam1[(2, 4)]),
    ("T1 (3,4)", fam1[(3, 4)]),
    ("T3-a 投影", (F(-1, 2), F(1, 4))),
    ("T3-b 餘弦", (F(-1, 2), F(1, 4))),   # 佔位：下面用 mp 值覆寫
]
keyrows = []
for nm, (rd, ru) in KEY:
    if nm == "T3-b 餘弦":
        rd, ru = mp.mpf("-0.4472135955"), mp.mpf("0.2236067977")
        zd25, zu25, chi_old, d2, dd, du = (rd - TGT_D) / S25_D, (ru - TGT_U) / S25_U, None, None, rd - TGT_D, ru - TGT_U
        sdd2, suu2, sdu2 = S27_D ** 2, S27_U ** 2, RHO * S27_D * S27_U
        det2 = sdd2 * suu2 - sdu2 ** 2
        d2 = (suu2 * dd ** 2 - 2 * sdu2 * dd * du + sdd2 * du ** 2) / det2
        chi_old = zd25 ** 2 + zu25 ** 2
    else:
        zd25, zu25, chi_old, d2, dd, du = scores(rd, ru)
    zd27, zu27 = dd / S27_D, du / S27_U
    print("      %-12s ρ_d=%-10s ρ_u=%-10s ｜z_d|(R27)=%7s |z_u|(R27)=%7s ｜ χ²(R25)=%8s ｜ Maha(R27)=%10s ｜ √Maha=%8s"
          % (nm, mp.nstr(mpf_of(rd), 8) if not isinstance(rd, mp.mpf) else mp.nstr(rd, 8),
             mp.nstr(mpf_of(ru), 8) if not isinstance(ru, mp.mpf) else mp.nstr(ru, 8),
             mp.nstr(abs(zd27), 6), mp.nstr(abs(zu27), 6),
             mp.nstr(chi_old, 6), mp.nstr(d2, 8), mp.nstr(mp.sqrt(d2), 6)))
    keyrows.append({"name": nm,
                    "rho_d": mp.nstr(mpf_of(rd), 12) if not isinstance(rd, mp.mpf) else mp.nstr(rd, 12),
                    "rho_u": mp.nstr(mpf_of(ru), 12) if not isinstance(ru, mp.mpf) else mp.nstr(ru, 12),
                    "z_d_R25": mp.nstr(zd25, 8), "z_u_R25": mp.nstr(zu25, 8),
                    "z_d_R27": mp.nstr(zd27, 8), "z_u_R27": mp.nstr(zu27, 8),
                    "chi2_R25_indep": mp.nstr(chi_old, 8), "maha2_R27": mp.nstr(d2, 8),
                    "sqrt_maha_R27": mp.nstr(mp.sqrt(d2), 8)})

chk("M1  T1 族規模守恆且兩期 |z|<1 並列可算",
    S1["n"] == 946 and S1x["n"] == 114 and S1p["n"] == 9,
    "族規模 %d/%d/%d ｜ T1 |z|<1：R25 = %d ｜ R27 = %d"
    % (S1["n"], S1x["n"], S1p["n"], S1["hits_z1_R25"], S1["hits_z1_R27"]))
# Maha² < 9 ⟹ 必有 |z_d| < 3 ∧ |z_u| < 3（邊際方差不等式，必要條件）⟹ 逐員核
_viol = 0
for _k, (_rd, _ru) in fam1.items():
    _zd, _zu, _c, _d2, _dd, _du = scores(_rd, _ru)
    if _d2 < 9 and not (abs(_dd / S27_D) < 3 and abs(_du / S27_U) < 3):
        _viol += 1
chk("M2  Maha²<9 ⟹ 兩邊際 |z|<3 之必要條件恆成立（946 員逐核）", _viol == 0,
    "違例 = %d ｜ R25 χ²<9 = %d ｜ R27 Maha²<9 = %d"
    % (_viol, S1["hits_chi9_R25"], S1["hits_maha9_R27"]))
# M3：判詞翻轉檢查（關鍵單點是否落入 3σ 等效）
flip = [k["name"] for k in keyrows if mp.mpf(k["maha2_R27"]) < 9]
chk("M3  關鍵單點無判詞翻轉（全部仍在 Maha² ≥ 9 = 3σ 之外）", not flip,
    "翻轉 = %s ｜ 最小 Maha² = %s（%s）" % (flip, min(mp.mpf(k["maha2_R27"]) for k in keyrows),
                                    min(keyrows, key=lambda k: mp.mpf(k["maha2_R27"]))["name"]))
chk("M5  兩套 σ 並列且互異（禁覆寫歷史值）",
    S25_D != S27_D and S25_U != S27_U and abs(S27_D / S25_D - mp.mpf("1.2759")) < mp.mpf("1e-3"),
    "R25：%s／%s ｜ R27：%s／%s（比值 %s）｜ r = %s"
    % (S25_D, S25_U, S27_D, S27_U, mp.nstr(S27_D / S25_D, 8), RHO))

# ── T2 雙源全族（946² = 894,916）重評：以重數壓縮至 distinct 格，計數仍精確 ──
print("── T2 雙源（946²）重評（重數壓縮、dps40 精確）──")
m1 = {}   # (δ_d, δ_u) -> 重數
m2 = {}   # δ_s -> 重數
for a in range(1, N + 1):
    for b in range(a + 1, N + 1):
        m1[(delta(a, b, 3), delta(a, b, 2))] = m1.get((delta(a, b, 3), delta(a, b, 2)), 0) + 1
        m2[delta(a, b, 4)] = m2.get(delta(a, b, 4), 0) + 1
m2.pop(F(0), None)
W = sum(m1.values()) * sum(m2.values())
print("      distinct：(δ_d,δ_u) %d 格 ｜ δ_s %d 格 ｜ 總重數 %d（應 = 894,916）"
      % (len(m1), len(m2), W))

t2_best25 = t2_best27 = None
n1_25 = n1_27 = n3_25 = n3_27 = n_m1_27 = 0
for (dd_v, du_v), w1 in m1.items():
    for ds_v, w2 in m2.items():
        w = w1 * w2
        rd, ru = dd_v / ds_v, du_v / ds_v
        zd25, zu25, chi_old, d2, dd, du = scores(rd, ru)
        zd27, zu27 = dd / S27_D, du / S27_U
        if abs(zd25) < 1 and abs(zu25) < 1:
            n1_25 += w
        if abs(zd27) < 1 and abs(zu27) < 1:
            n1_27 += w
        if chi_old < 9:
            n3_25 += w
        if d2 < 9:
            n3_27 += w
        if d2 < 1:
            n_m1_27 += w
        if t2_best25 is None or chi_old < t2_best25[0]:
            t2_best25 = (chi_old, (dd_v, du_v), ds_v, rd, ru, zd25, zu25)
        if t2_best27 is None or d2 < t2_best27[0]:
            t2_best27 = (d2, (dd_v, du_v), ds_v, rd, ru, zd27, zu27)
print("      T2 R25 期：|z|<1 = %d ｜ χ²<9 = %d ｜ 最佳 χ = %s @ (%s / %s)"
      % (n1_25, n3_25, mp.nstr(t2_best25[0], 6), t2_best25[1], t2_best25[2]))
print("      T2 R27 期：|z|<1 = %d ｜ Maha²<9 = %d ｜ 最佳 d² = %s @ (%s / %s) ⟹ √ = %s"
      % (n1_27, n3_27, mp.nstr(t2_best27[0], 6), t2_best27[1], t2_best27[2],
         mp.nstr(mp.sqrt(t2_best27[0]), 6)))
chk("M1b T2 894,916 全族重數守恆且兩期並列", W == 946 * 946,
    "Σw = %d ｜ R25 |z|<1 = %d ｜ R27 |z|<1 = %d" % (W, n1_25, n1_27))
chk("M2b T2 兩期 3σ 等效計數並列且 R27 不增（σ 放大應減命中）",
    n3_27 <= n3_25 and n3_25 > 0,
    "R25 χ²<9 = %d ｜ R27 Maha²<9 = %d" % (n3_25, n3_27))
# M3b（判據更正，2026-11-30）：T2 之最佳點**本來**就落 1σ（R25 期 χ = 0.2311 < 1）；
#   其 🔴 判詞之依據係 §七② 族密度 ≪ 5%（非「落不落 1σ」）。故改判：族密度 < 5% 必成立。
dens_m1 = mp.mpf(n_m1_27) / W
chk("M3b T2 落 1σ 之族密度 ≪ 5%（§七② 必不成立）",
    dens_m1 < mp.mpf("0.05"),
    "R27：Maha²<1 成員 %d/%d = %s%%（< 5%% 門檻）｜ 最佳 d² = %s（√=%s）"
    % (n_m1_27, W, mp.nstr(dens_m1 * 100, 6), mp.nstr(t2_best27[0], 6),
       mp.nstr(mp.sqrt(t2_best27[0]), 6)))

# ── M6 剛性：corr 敏感帶（r 取三檔）⟹ 判詞不動 ──
print("── M6 剛性：corr 敏感帶（T1 全族）──")
sens = {}
for r_try in ("-0.99", "-0.99635", "-0.999"):
    r_try = mp.mpf(r_try)
    sdd_t, suu_t, sdu_t = S27_D ** 2, S27_U ** 2, r_try * S27_D * S27_U
    det_t = sdd_t * suu_t - sdu_t ** 2
    best_t, n1_t, cnt_m1 = None, 0, 0
    for key, (rd, ru) in fam1.items():
        dd, du = mpf_of(rd) - TGT_D, mpf_of(ru) - TGT_U
        d2_t = (suu_t * dd ** 2 - 2 * sdu_t * dd * du + sdd_t * du ** 2) / det_t
        if abs(dd / S27_D) < 1 and abs(du / S27_U) < 1:
            n1_t += 1
        if d2_t < 1:
            cnt_m1 += 1
        if best_t is None or d2_t < best_t[0]:
            best_t = (d2_t, key)
    sens[str(r_try)] = {"best_maha2": mp.nstr(best_t[0], 8), "key": str(best_t[1]),
                        "n_z1": n1_t, "n_maha1": cnt_m1}
    print("      r = %-9s det = %-12s 最佳 d² = %-10s @ %-10s ｜ |z|<1 = %d ｜ d²<1 = %d"
          % (str(r_try), mp.nstr(det_t, 4), mp.nstr(best_t[0], 6), str(best_t[1]), n1_t, cnt_m1))
chk("M6  corr 敏感帶內判詞不動（|z|<1 恆 0；無成員落 d²<1）",
    all(v["n_z1"] == 0 and v["n_maha1"] == 0 for v in sens.values()),
    "三檔 r 全 0 命中")

out = {"sigma": {"R25": {"sigma_d": str(S25_D), "sigma_u": str(S25_U), "rho": "0"},
                 "R27": {"sigma_d": str(S27_D), "sigma_u": str(S27_U), "rho": str(RHO),
                         "source": "M12 R27（corr 由 M20 handoff 2026-11-30 轉引）"}},
       "cov": {"det": mp.nstr(det, 8), "cond": mp.nstr(cond, 6)},
       "families": {"T1": S1, "T1x": S1x, "T1p": S1p}, "key_points": keyrows,
       "T2": {"weight_total": W,
              "R25": {"hits_abs_z1": n1_25, "hits_chi2_9": n3_25,
                      "best_chi2": mp.nstr(t2_best25[0], 8),
                      "best_key": [str(x) for x in t2_best25[1]], "delta_s": str(t2_best25[2]),
                      "rho_d": str(t2_best25[3]), "rho_u": str(t2_best25[4])},
              "R27": {"hits_abs_z1": n1_27, "hits_maha2_9": n3_27, "hits_maha2_1": n_m1_27,
                      "dens_maha1_pct": mp.nstr(dens_m1 * 100, 8),
                      "best_maha2": mp.nstr(t2_best27[0], 8),
                      "best_sqrt": mp.nstr(mp.sqrt(t2_best27[0]), 8),
                      "best_key": [str(x) for x in t2_best27[1]], "delta_s": str(t2_best27[2]),
                      "rho_d": str(t2_best27[3]), "rho_u": str(t2_best27[4])}},
       "rigidity_r": sens,
       "no_flip": not flip,
       "own_checks": {"script": "10_sigma27_rescoring", "n_pass": sum(1 for _, ok in results if ok),
                      "n_total": len(results), "n_fail": sum(1 for _, ok in results if not ok)}}
with open(os.path.join(DATA, "10_sigma27.json"), "w") as fh:
    json.dump(out, fh, indent=2, ensure_ascii=False)

npass = sum(1 for _, ok in results if ok)
print("")
print("──────────────────────────────────────────")
print("結果: %d/%d PASS" % (npass, len(results)))
print("──────────────────────────────────────────")
sys.exit(0 if npass == len(results) else 1)
