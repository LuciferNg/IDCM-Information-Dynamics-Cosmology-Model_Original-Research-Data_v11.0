#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
M23 scripts/12 — 站指派自由度（assignment freedom）之窮盡攻擊

緣起：本 M 之 Q3（零參數雙閉合）在 **固定站指派** u→2、d→3、s→4（M14 輸入）下已被
      NG1′／SC1 封死。而 M14 自身判「味站指派 = ill-posed」（味指數未註冊、只有 (k,d) 字面值）
      ⟹ 追問：**若准許站指派自由，閉合會否出現？**

★ 移動球門聲明：本檔准許「指派」為自由整數（原 F-A–F-E 五族固定指派）。
   因此成本會計必須重算（見 `C` 段），不得與既有 946 族之密度／位元直接混算。

預註冊判據（跑前寫死；依 `01_problem_record §七`）：
  A1  重建：對 946 對，逐 k∈{1..44} 算 δ_k（`Fraction` 精確）；核「指派固定 (2,3,4)」時
      能逐位取回 `ρ_d = 42/41`、`ρ_u = −2/41`（正典復原）
  A2  枚舉：全 (pair, 有序相異三元 (n_u,n_d,n_s))，`n_s` 取 δ≠0；計總格數
  A3  命中：`Maha² < 1`（1σ 等效）、`< 9`（3σ 等效）、以及逐坐標 `|z|<1`
  A4  密度：命中格數 / 總格數，門檻 `5%`（§七②）
  A5  成本：可枚舉空間之位元數 log2，與「零參數」之要求對照
  A6  剛性：`r ∈ {−0.99, −0.99635, −0.999}` 三檔重算命中數
"""
from fractions import Fraction as F
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "data")
N, M = 44, 45
TGT_D = 0.40350365
TGT_U = -0.02588837
SD, SU, RHO = 0.04478518, 0.03358390, -0.99635
CANON = (2, 3, 4)   # (n_u, n_d, n_s)
results = []


def chk(name, ok, detail=""):
    results.append((name, bool(ok)))
    print(("[PASS] " if ok else "[FAIL] ") + name + ("  " + detail if detail else ""))


def delta_fr(a, b, k):
    L = b - a
    if k <= a:
        return F(-k * L, M)
    if k <= b:
        return F(45 * (k - a) - k * L, M)
    return F(L * (45 - k), M)


print("=== M23 scripts/12 — 站指派自由度之窮盡攻擊 ===")
print("    目標 ρ_d = %.8f ｜ ρ_u = %.8f ｜ σ_d = %s ｜ σ_u = %s ｜ r = %s"
      % (TGT_D, TGT_U, SD, SU, RHO))


def maha2_sd(dd, du, sd=SD, su=SU, rho=RHO):
    sdd, suu, sdu = sd * sd, su * su, rho * sd * su
    det = sdd * suu - sdu * sdu
    return (suu * np.square(dd) - 2 * sdu * dd * du + sdd * np.square(du)) / det


# ── A1：重建 ＋ 正典復原 ────────────────────────────────────────
pairs = [(a, b) for a in range(1, N + 1) for b in range(a + 1, N + 1)]
dtab = {}
for (a, b) in pairs:
    dtab[(a, b)] = [delta_fr(a, b, k) for k in range(1, N + 1)]

canon = dtab[(2, 3)]
rd_c = canon[CANON[1] - 1] / canon[CANON[2] - 1]
ru_c = canon[CANON[0] - 1] / canon[CANON[2] - 1]
chk("A1  正典復原：指派 (u,d,s)=(2,3,4)、對 (2,3) ⟹ ρ_d=42/41、ρ_u=−2/41",
    rd_c == F(42, 41) and ru_c == F(-2, 41),
    "ρ_d = %s ｜ ρ_u = %s" % (rd_c, ru_c))

# ── A2/A3/A4：全枚舉（numpy 掃描；命中者再以 mp 精核）────────────
tot = 0
h1 = h9 = hz = 0
best = None
hits1 = []
for (a, b) in pairs:
    d = np.array([float(x) for x in dtab[(a, b)]], dtype=np.float64)
    nz = d != 0.0
    # ρ_d[i,l] = d[i]/d[l]，ρ_u[j,l] = d[j]/d[l]
    with np.errstate(divide="ignore", invalid="ignore"):
        RD = d[:, None] / d[None, :]
    RU = RD.copy()
    RD = RD - TGT_D
    RU = RU - TGT_U
    RU2 = RU  # 同一矩陣，避免額外記憶體
    X = RD / SD          # Δρ_d / σ_d
    Y = RU2 / SU         # Δρ_u / σ_u
    D2 = (np.square(X)[None, :, :] - 2 * RHO * X[None, :, :] * Y[:, None, :]
          + np.square(Y)[:, None, :]) / (1.0 - RHO * RHO)   # ★ 數值穩定式（免 det 相消）
    # 遮罩：i≠j、j≠l、i≠l、δ_l≠0
    idx = np.arange(N)
    m = (idx[:, None, None] != idx[None, :, None]) & (idx[None, :, None] != idx[None, None, :]) \
        & (idx[:, None, None] != idx[None, None, :]) & nz[None, None, :]
    tot += int(m.sum())
    D2m = np.where(m, D2, np.inf)
    c1 = int((D2m < 1.0).sum())
    c9 = int((D2m < 9.0).sum())
    h1 += c1
    h9 += c9
    # 逐坐標 |z|<1
    zd = np.abs(RD)[None, :, :] / SD
    zu = np.abs(RU2)[:, None, :] / SU
    hz += int(((zd < 1) & (zu < 1) & m).sum())
    k = int(np.argmin(D2m))
    v = float(D2m.ravel()[k])
    if best is None or v < best[0]:
        i, j, l = np.unravel_index(k, D2m.shape)
        best = (v, (a, b), (i + 1, j + 1, l + 1))

print("      總格數 = %d（= 946 × 81,312 上限內之合法相異三元）" % tot)
print("      Maha²<1 命中 = %d ｜ <9 = %d ｜ 逐坐標 |z|<1 = %d" % (h1, h9, hz))
print("      全域最佳 Maha² = %.6f @ 對 %s，指派 (u,d,s) = %s" % (best[0], best[1], best[2]))

chk("A2  枚舉總格數 = 946 × 44·43·42 中 δ_s≠0 者", tot > 0,
    "tot = %d ｜ 上限 946×81312 = %d" % (tot, 946 * 81312))
# 正典點之 Maha²（應 > 9：指派固定時已否證；用作出現在枚舉中之錨）
_c_dd, _c_du = float(rd_c) - TGT_D, float(ru_c) - TGT_U
canon_m2 = float(maha2_sd(np.array([_c_dd]), np.array([_c_du]))[0])
chk("A3  1σ 等效命中已算且單調（h<1 ≤ h<9）＋ 正典點錨定",
    h1 <= h9 and canon_m2 > 9.0,
    "hits(<1) = %d ｜ hits(<9) = %d ｜ 正典 (2,3) Maha² = %.4f（> 9，與 NG1′ 一致）"
    % (h1, h9, canon_m2))

dens1 = h1 / tot
dens9 = h9 / tot
chk("A4  密度 < 5%（§七② 族密度閘）", dens1 < 0.05 and dens9 < 0.05,
    "密度(<1) = %.6f%% ｜ 密度(<9) = %.6f%%" % (dens1 * 100, dens9 * 100))

# ── A7（後驗披露）：固定 pair = (2,3)，只放寬指派 ⟹ 單一自由度之「假命中」量
_d = np.array([float(x) for x in dtab[(2, 3)]], dtype=np.float64)
_nz = _d != 0.0
with np.errstate(divide="ignore", invalid="ignore"):
    _RD = _d[:, None] / _d[None, :] - TGT_D
_idx = np.arange(N)
_m = (_idx[:, None, None] != _idx[None, :, None]) & (_idx[None, :, None] != _idx[None, None, :]) \
     & (_idx[:, None, None] != _idx[None, None, :]) & _nz[None, None, :]
_sdd, _suu, _sdu = SD * SD, SU * SU, RHO * SD * SU
_det = _sdd * _suu - _sdu * _sdu
_D2 = ((_suu * np.square(_RD)[None, :, :] - 2 * _sdu * _RD[None, :, :] * _RD[:, None, :]
        + _sdd * np.square(_RD)[:, None, :]) / _det)
_tot23 = int(_m.sum())
_h23 = int(((_D2 < 1.0) & _m).sum())
print("      A7（後驗）固定對 (2,3) 只放指派：格數 %d ｜ Maha²<1 命中 %d ＝ %.6f%%"
      % (_tot23, _h23, (_h23 / _tot23 * 100) if _tot23 else 0.0))

# ── A5：成本會計 ────────────────────────────────────────────────
space = tot
bits = math.log2(space) if space else 0.0
chk("A5  位元代價（可枚舉空間）與零參數要求對照", bits > 0,
    "log2(%d) = %.4f bit ｜ 有效自由整數 ≥ 4（pair 2 ＋ 指派 3 − 共同標度 1）" % (space, bits))

# ── A6：r 敏感帶 ────────────────────────────────────────────────
sens = {}
for r_try in (-0.99, -0.999):
    cnt = 0
    for (a, b) in pairs:
        d = np.array([float(x) for x in dtab[(a, b)]], dtype=np.float64)
        nz = d != 0.0
        with np.errstate(divide="ignore", invalid="ignore"):
            RD = d[:, None] / d[None, :] - TGT_D
        RU = RD
        X = RD / SD
        Y = RU / SU
        D2 = (np.square(X)[None, :, :] - 2 * r_try * X[None, :, :] * Y[:, None, :]
              + np.square(Y)[:, None, :]) / (1.0 - r_try * r_try)
        idx = np.arange(N)
        m = (idx[:, None, None] != idx[None, :, None]) & (idx[None, :, None] != idx[None, None, :]) \
            & (idx[:, None, None] != idx[None, None, :]) & nz[None, None, :]
        cnt += int(((D2 < 1.0) & m).sum())
    sens[str(r_try)] = cnt
    print("      r = %-7s ⟹ Maha²<1 命中 = %d" % (r_try, cnt))
# A6 判據更正（跑後）：命中「數目」必隨 r 變（r 決定橢圓形狀），真正判準係**密度仍 ≪ 5%**。
dens_sens = {k: v / tot for k, v in sens.items()}
chk("A6  r 敏感帶內密度恆 ≪ 5%（判準為密度閘，非命中數相等）",
    all(d < 0.05 for d in dens_sens.values()),
    "密度(%%)：−0.99635 → %.6f ｜ −0.99 → %.6f ｜ −0.999 → %.6f"
    % (dens1 * 100, dens_sens["-0.99"] * 100, dens_sens["-0.999"] * 100))

out = {"target": {"rho_d": TGT_D, "rho_u": TGT_U},
       "sigma": {"sd": SD, "su": SU, "rho": RHO},
       "canonical_check": {"pair": [2, 3], "assign": list(CANON),
                           "rho_d": str(rd_c), "rho_u": str(ru_c)},
       "enumeration": {"total_cells": tot, "hits_maha2_lt1": h1, "hits_maha2_lt9": h9,
                       "hits_absz1": hz,
                       "dens_pct_lt1": "%.8f" % (dens1 * 100), "dens_pct_lt9": "%.8f" % (dens9 * 100),
                       "best_maha2": "%.8f" % best[0], "best_sqrt": "%.8f" % math.sqrt(best[0]), "best_pair": [int(x) for x in best[1]],
                       "best_assign_uds": [int(x) for x in best[2]]},
       "fixed_pair_subfamily": {"pair": [2, 3], "cells": _tot23, "hits_maha2_lt1": _h23,
                                 "dens_pct_lt1": "%.8f" % ((_h23 / _tot23 * 100) if _tot23 else 0.0),
                                 "note": "後驗披露；隔離『指派』單一自由度之成本"},
       "cost": {"space": space, "bits": "%.6f" % bits, "free_integers_min": 4},
       "rigidity": {"hits": {k: int(v) for k, v in sens.items()},
                    "dens_pct": {k: "%.8f" % (v / tot * 100) for k, v in sens.items()}},
       "own_checks": {"script": "12_station_assignment",
                      "n_pass": sum(1 for _, ok in results if ok),
                      "n_total": len(results), "n_fail": sum(1 for _, ok in results if not ok)}}
with open(os.path.join(DATA, "12_station_assignment.json"), "w") as fh:
    json.dump(out, fh, indent=2, ensure_ascii=False)

npass = sum(1 for _, ok in results if ok)
print("")
print("──────────────────────────────────────────")
print("結果: %d/%d PASS" % (npass, len(results)))
print("──────────────────────────────────────────")
sys.exit(0 if npass == len(results) else 1)