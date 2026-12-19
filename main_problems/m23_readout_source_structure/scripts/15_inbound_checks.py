#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
M23 scripts/15 — 入向（M20／M12）三條回執之獨立核（不取對方數字）

背景：
  M20（2026-12-03）稱 `R*` 之 12 位權威值 = −1.218881068613，本 M 8 位給 −1.2188810700（差 1.39e−9，屬位數）。
  M12（2026-12-04）答 `NW3`：`σ_t = √(σ_u²+σ_d²+2·corr·σ_uσ_d) = 0.01168110949`，與 M13「迹精 3.834×」
  之 `σ_d/3.834 = 0.01168105895` 差 0.0004% ⟹ `corr = −0.99635` 可用但屬基底誘發。

預註冊判據（跑前寫死）：
  Y1  `σ_t(corr=−0.99635)` 與 `σ_d/3.834` 之相對差 < 0.001（即 0.1%）——核其 0.0004% 之宣稱
  Y2  由 `σ_t = σ_d/3.834` 反解 `corr` ⟹ 須在 `−0.99635` 之 1e−6 內（自洽）
  Y3  `R*` 8 位 vs 12 位之差 < 1e−8（屬輸入位數，非漂移）
  Y4  `(2,3)` 之鏈邊性：`|i−j| = 1`；M20 類域要求 `|i−j| ≥ 2` ⟹ 其類不含該對
"""
import json
import os
import sys

import mpmath as mp

mp.mp.dps = 30
HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "data")
SU, SD, CORR = mp.mpf("0.03358390"), mp.mpf("0.04478518"), mp.mpf("-0.99635")
TRACE_FACTOR = mp.mpf("3.834")
results = []


def chk(name, ok, detail=""):
    results.append((name, bool(ok)))
    print(("[PASS] " if ok else "[FAIL] ") + name + ("  " + detail if detail else ""))


print("=== M23 scripts/15 — 入向回執之獨立核 ===")

sigma_t = mp.sqrt(SU ** 2 + SD ** 2 + 2 * CORR * SU * SD)
sigma_t_trace = SD / TRACE_FACTOR
rel = abs(sigma_t - sigma_t_trace) / sigma_t_trace
print("      σ_t(corr) = %s ｜ σ_d/3.834 = %s" % (mp.nstr(sigma_t, 12), mp.nstr(sigma_t_trace, 12)))
chk("Y1  σ_t(corr=−0.99635) 與 σ_d/3.834 之相對差 < 0.1%（核其 0.0004% 宣稱）",
    rel < mp.mpf("0.001"),
    "相對差 = %s%%（宣稱 0.0004%%）" % mp.nstr(rel * 100, 9))

corr_back = (sigma_t_trace ** 2 - SU ** 2 - SD ** 2) / (2 * SU * SD)
chk("Y2  由 σ_t = σ_d/3.834 反解 corr 在 −0.99635 之 1e−6 內（自洽）",
    abs(corr_back - CORR) < mp.mpf("1e-6"),
    "corr_back = %s ｜ 差 = %s" % (mp.nstr(corr_back, 10), mp.nstr(abs(corr_back - CORR), 3)))

R_mine = 2 * mp.mpf("0.40350365") + mp.mpf("-0.02588837") - 2
R_theirs = mp.mpf("-1218881068613") / mp.mpf("10") ** 12
gap = abs(R_mine - R_theirs)
print("      R*(8 位) = %s ｜ R*(12 位) = %s" % (mp.nstr(R_mine, 12), mp.nstr(R_theirs, 15)))
chk("Y3  R* 8 位與 12 位之差 < 1e−8（屬輸入位數，非漂移）", gap < mp.mpf("1e-8"),
    "差 = %s" % mp.nstr(gap, 4))

i, j = 2, 3
chk("Y4  (2,3) 係鏈邊（|i−j| = 1）⟹ 不在 M20 之 chord 類（|i−j| ≥ 2）",
    abs(i - j) == 1,
    "|i−j| = %d ｜ M20 類域 min|i−j| = 2 ⟹ 該對被排除，兩域無矛盾" % abs(i - j))

out = {"sigma": {"sigma_u": str(SU), "sigma_d": str(SD), "corr": str(CORR)},
       "sigma_t_corr": mp.nstr(sigma_t, 12),
       "sigma_t_trace": mp.nstr(sigma_t_trace, 13),
       "rel_diff_pct": mp.nstr(rel * 100, 9),
       "corr_backsolved": mp.nstr(corr_back, 10),
       "R_star_8dp": mp.nstr(R_mine, 12), "R_star_12dp": mp.nstr(R_theirs, 15),
       "R_gap": mp.nstr(gap, 4),
       "chain_edge": {"pair": [2, 3], "abs_diff": 1, "m20_class_min": 2},
       "own_checks": {"script": "15_inbound_checks",
                      "n_pass": sum(1 for _, ok in results if ok),
                      "n_total": len(results), "n_fail": sum(1 for _, ok in results if not ok)}}
with open(os.path.join(DATA, "17_inbound_checks.json"), "w") as fh:
    json.dump(out, fh, indent=2, ensure_ascii=False)

npass = sum(1 for _, ok in results if ok)
print("")
print("──────────────────────────────────────────")
print("結果: %d/%d PASS" % (npass, len(results)))
print("──────────────────────────────────────────")
sys.exit(0 if npass == len(results) else 1)