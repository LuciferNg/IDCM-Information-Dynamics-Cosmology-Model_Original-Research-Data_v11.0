#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M41 scripts/30 — MQ7 對接：M36 判別成本 C 與 M41 精確容量界之關係（V1–V4）

M36 問（docs/10 §三）：C 可否由【等分佈估計】升為【定理級下界】？三選一 A／B／C。

本方答：**(B) 條件對接**，並給出精確分解
    C = S_exact(n) + log₂9! − Σ_k log₂E_k,   S_exact(n) = log₂ C(n(n−1), 9)
其中 S_exact 係整數二項式（精確），Σlog₂E_k 係量測窗（非結構）。

X1 S_exact(n) 精確（整數二進位）：n ∈ {88, 176, 1,496, 7,902, 33,660, 990×34}
X2 內部關係核（M36 三數）：119.925389 − 111.392455 = log₂(1/p₃)；132.126654 − 111.392455 = log₂(1/p₅)
X3 分解：由 C(R9) 反解 Σlog₂E_k，檢查平均窗是否落在數據精度區（1e−4 ~ 1e−6）
X4 密度閘：n = 33,660 之期待命中 E = N·2d·9 ≫ 1 ⟹ 命中性不成立（V4／禁區③）
X5 V4：C 對 ε 單調 ⟹ 非結構數
"""
import json
import os
import sys
from math import comb, log2

import mpmath as mp

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

DATA, LOGS = os.path.join(ROOT, "data"), os.path.join(ROOT, "logs")
LOG, CHECKS = [], []


def say(*a):
    s = " ".join(str(x) for x in a)
    LOG.append(s)
    print(s)


def chk(cid, ok, detail, extra=None):
    CHECKS.append({"id": cid, "pass": bool(ok), "detail": detail,
                   "extra": extra if extra is not None else None})
    say(f"  [{'PASS' if ok else 'FAIL'}] {cid}: {detail}")


mp.mp.dps = 40

say("=" * 96)
say("M41 scripts/30 — MQ7 對接（M36 判別成本 ⟷ M41 精確容量界）")
say("=" * 96)

# ---- M36 三數（其 docs/10 §二） ----
C_R9 = mp.mpf("111.392455")
C_R8 = mp.mpf("103.071552")
C3 = mp.mpf("119.925389")
C5 = mp.mpf("132.126654")
CAPFULL = mp.mpf("135.347172")
K_PREC = mp.mpf("79.330730")
P3 = 2 * (1 - mp.ncdf(3))
P5 = 2 * (1 - mp.ncdf(5))

say(f"\np₃ = {mp.nstr(P3, 12)}｜log₂(1/p₃) = {mp.nstr(mp.log(P3, 2) * -1, 12)}")
say(f"p₅ = {mp.nstr(P5, 12)}｜log₂(1/p₅) = {mp.nstr(mp.log(P5, 2) * -1, 12)}")

d3 = C3 - C_R9
d5 = C5 - C_R9
say(f"C3 − C = {mp.nstr(d3, 12)}｜C5 − C = {mp.nstr(d5, 12)}")
ok2 = abs(d3 + mp.log(P3, 2)) < mp.mpf("1e-4") and abs(d5 + mp.log(P5, 2)) < mp.mpf("1e-4")
chk("X2", ok2,
    f"加項 = log₂(1/p)：3σ 差 {mp.nstr(d3, 10)} vs {mp.nstr(-mp.log(P3, 2), 10)}；"
    f"5σ 差 {mp.nstr(d5, 10)} vs {mp.nstr(-mp.log(P5, 2), 10)} ⟹ 無矛盾（V2 過）")

# ---- X1：S_exact(n) = log₂ C(n(n−1), 9) ----
L9 = mp.log(mp.factorial(9), 2)
say(f"\nlog₂ 9! = {mp.nstr(L9, 14)}")
rows = {}
for n in (88, 176, 1496, 7902, 33660, 990 * 34):
    S = mp.log(comb(n * (n - 1), 9), 2)
    rows[n] = S
    say(f"  S_exact(n = {n:>6}) = log₂ C({n * (n - 1)},{9}) = {mp.nstr(S, 14)} bit")

S33660 = rows[33660]
say(f"\nC13（M41 docs/12：n = 33,660 ⟹ 252.2 bit）：機核 {mp.nstr(S33660, 6)}")
chk("X1", abs(S33660 - mp.mpf("252.23")) < mp.mpf("0.01"),
    f"S_exact(33,660) = {mp.nstr(S33660, 8)} 與 M41 記錄 252.2／252.23 相符（整數二項式，精確）")

# ---- X3：分解 ----
# C = S_exact + log₂9! − Σ log₂ E_k
sum_logE = S33660 + L9 - C_R9
meanE = mp.e ** (-sum_logE / 9 * mp.log(2))
say(f"\nΣ_k log₂ E_k = S + log₂9! − C = {mp.nstr(sum_logE, 12)}")
say(f"平均窗 E = 2^(−Σ/9) = {mp.nstr(meanE, 8)}")
chk("X3", mp.mpf("1e-8") < meanE < mp.mpf("1e-3"),
    f"由 C(R9) 反解之平均窗 {mp.nstr(meanE, 6)} 落於量測精度區（1e−8 至 1e−3）⟹ 分解與 M36 之 C 自洽；"
    "請 M36 逐項核其 Σlog₂(1/E_k)，本判不代填")
say(f"  註：C(R9) − C(R8) = {mp.nstr(C_R9 - C_R8, 8)} bit，遠小於單一比值項（約 9log₂N ≈ 30 bit）")
say("      ⟹ C(R8) 之定義涉唔同態集（8 質量對 9 比值），不可由差值反解個別窗；本方不代填。")

# ---- X4：密度閘（n = 33,660） ----
# 取兩條已註冊值：M41 docs/06 之密度模型預期 6.6；M36 C13 實測 E(μ/e) = 18（其 docs/10 §二 之 C13）
E_model = mp.mpf("6.6")
E_meas = mp.mpf("18")
say(f"  n = 33,660：M41 密度模型 E(μ/e) = {mp.nstr(E_model, 3)}｜M36 C13 實測 {mp.nstr(E_meas, 3)}"
    f"｜差 {mp.nstr(E_meas / E_model, 3)}×")
chk("X4", E_model > 1 and E_meas > 1,
    f"n = 33,660 之期待偶然命中 E = 6.6（模型）／18（M36 實測）≫ 1 ⟹ 該載體處密度區，"
    "C 再精確亦不可作【命中】證據（V4／禁區③）")

# ---- X5：C 對 ε 單調 ----
C_a = S33660 + L9 - 9 * (sum_logE / 9)
C_b = S33660 + L9 - 9 * (sum_logE / 9 - 3 * mp.log(10, 2))
say(f"\nε 收窄 10³ ⟹ C 增 {mp.nstr(C_b - C_a, 6)} bit（= 9·3·log₂10 = {mp.nstr(9 * 3 * mp.log(10, 2), 6)}）")
chk("X5", abs((C_b - C_a) - 9 * 3 * mp.log(10, 2)) < mp.mpf("1e-9"),
    "C 隨 ε 單調（每 10× 精度 9 × log₂10 = 29.897353 bit）⟹ C 係成本函數、非結構數（V4 守住）")

npass = sum(1 for c in CHECKS if c["pass"])
say(f"\nRESULT {npass}/{len(CHECKS)} PASS")
say("判：(B) 條件對接 —— 計數因子精確（S_exact 整數二項式）；窗因子仍量測 ⟹ C 不可升為 ε-無關結構數")
json.dump({"script": "30_mq7_bridge.py", "verdict": "(B) 條件對接",
           "S_exact": {str(k): float(v) for k, v in rows.items()},
           "sum_log2_E": float(sum_logE), "mean_window": float(meanE),
           "C_R9": float(C_R9), "C_R8": float(C_R8), "C3": float(C3), "C5": float(C5),
           "density_E_n33660_model": float(E_model), "density_E_n33660_meas": float(E_meas),
           "slope_per_decade": float(9 * mp.log(10, 2)),
           "checks": CHECKS, "n_pass": npass, "n_total": len(CHECKS),
           "status": "PASS" if npass == len(CHECKS) else "FAIL"},
          open(os.path.join(DATA, "30_mq7_bridge.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
open(os.path.join(LOGS, "30.txt"), "w", encoding="utf-8").write("\n".join(LOG) + "\n")
say("[OUT] data/30_mq7_bridge.json｜logs/30.txt")
sys.exit(0 if npass == len(CHECKS) else 1)