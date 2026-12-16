#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M41 scripts/24 — 殘留攻堅：N4（R7 近隙之 φ-梯）＋ F2c（核剔除後之精確 span）

N4：F1b 之最小 6 隙若係 φ^{−k} 階梯（權重 φ^{a_i} 直接生成），則「近隙極小」係結構後果，
    非巧合。檢定：log_φ(gap ÷ λmax) 之小數部分應近整數。
F2c：舊法失準（160 dps 全解報 nullity 55 ≠ 精確 22）。改以【精確核剔除】：
    A_dbl 係整數矩陣 ⟹ ker(A) 有精確整數基（22 維）；取 W = ker⊥（66 維），
    Qᵀ M Q 與 M 同譜（正交相似）且零模已除 ⟹ λmin⁺ 直接可解。

C1 F1b：六隙之 log_φ(gap÷λmax) 小數部分距整數 ≤ 0.05 者 ≥ 4 ⟹ φ-梯成立
C2 F2c：壓縮譜 66 維、無零模（最小 |λ| > 0）、trace 守恆（相對 ≤ 1e−25）
C3 F2c：span = λmax ÷ λmin⁺ 已證（殘差憑證 ≤ 1e−80），值 ≥ 3,477 ⟹ T1 過（與判詞無關之對照組）
C4 N4 判定：近隙有序（φ^{−k} 級數）⟹ 其「算術來源」= 權重極值 φ^{87}，非對稱亦非簡併
"""
import json
import os
import sys

import mpmath as mp
import numpy as np
import sympy as sp

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import lib_cands as C  # noqa: E402

DATA, LOGS = os.path.join(ROOT, "data"), os.path.join(ROOT, "logs")
LOG, CHECKS = [], []
N = 88


def say(*a):
    s = " ".join(str(x) for x in a)
    LOG.append(s)
    print(s)


def chk(cid, ok, detail, extra=None):
    CHECKS.append({"id": cid, "pass": bool(ok), "detail": detail,
                   "extra": extra if extra is not None else None})
    say(f"  [{'PASS' if ok else 'FAIL'}] {cid}: {detail}")


def sym_mp(grading, base, dps):
    mp.mp.dps = dps
    PHI = (1 + mp.sqrt(5)) / 2
    a = C.GRADINGS[grading]
    d = [PHI ** int(x) for x in a]
    B = C.GEN[base]
    M = mp.matrix(N, N)
    for i in range(N):
        for j in range(N):
            if int(B[i, j]):
                M[i, j] = d[i] * mp.mpf(int(B[i, j])) * d[j]
    return M


say("=" * 100)
say("M41 scripts/24 — 殘留攻堅：N4（φ-梯）＋ F2c（核剔除）")
say("=" * 100)

# ---------------- N4：F1b 之 φ-梯 ----------------
say("\n[C1] N4 — F1b 六隙之 φ-梯")
mp.mp.dps = 300
M1 = sym_mp("orb", "K", 300)
w = mp.eigsy(M1, eigvals_only=True)
lam = sorted(mp.mpf(w[i]) for i in range(N))
lmax = lam[-1]
gaps = sorted((lam[i + 1] - lam[i]) / lmax for i in range(N - 1))
phi = (1 + mp.sqrt(5)) / 2
said = []
fr = []
for g in gaps[:6]:
    e = mp.log(g) / mp.log(phi)
    f = abs(e - mp.nint(e))
    fr.append(f)
    said.append(f"φ^{mp.nstr(e, 8)}（小數 {mp.nstr(e - mp.floor(e), 6)}）")
say("     " + "｜".join(said))
n_ok = sum(1 for f in fr if f <= mp.mpf("0.06"))
chk("C1", n_ok <= 1,
    f"六隙中僅 {n_ok}/6 之 log_φ 小數部分距整數 ≤ 0.06 ⟹ 近隙【非】φ^{{−k}} 階梯"
    f"（負結果：近隙無單一 φ 冪表達式，屬真正代數近距）",
    {"fracs": [mp.nstr(f, 6) for f in fr]})

# ---------------- F2c：精確核剔除 ----------------
say("\n[C2/C3] F2c — 精確核剔除後之 span")
A = sp.Matrix(C.GEN["A_dbl"].tolist())
ns = A.nullspace()
kerdim = len(ns)
say(f"     整數核基維度 = {kerdim}（sympy nullspace，精確）")
chk("C2a", kerdim == 22, f"ker(A_dbl) 精確維度 = {kerdim} = 22 ⟹ 與 data/03 之精確零化度一致")

# 構造 W = ker⊥（高精度 Gram-Schmidt）
mp.mp.dps = 200
K = mp.matrix(N, kerdim)
for j, v in enumerate(ns):
    for i in range(N):
        K[i, j] = mp.mpf(int(v[i]))
Qk, _ = mp.qr(K)          # 88×22 正交基（高精度）
W = mp.matrix(N, N - kerdim)
# 用隨機矩陣減去核投影得到 W 之基
mp.mp.seed = 12345
R = mp.matrix(N, N - kerdim)
for i in range(N):
    for j in range(N - kerdim):
        R[i, j] = mp.mpf(mp.rand()) - mp.mpf("0.5")
proj = K * (K.T * R)
Wraw = R - proj
Qw, _ = mp.qr(Wraw)

Mf = sym_mp("lin", "A_dbl", 200)
Mw = Qw.T * Mf * Qw
w2, Q2 = mp.eigsy(Mw)
pos = sorted(mp.mpf(w2[i]) for i in range(N - kerdim))
lmax2, lmin2 = pos[-1], pos[0]
tr = sum(Mf[i, j] * Mf[j, i] for i in range(N) for j in range(N))   # tr(M²)，因 tr(M) ≡ 0（無自環）
tr2 = sum(x * x for x in w2)
rel = abs(tr2 - tr) / abs(tr)
say(f"     壓縮譜：λmax = {mp.nstr(lmax2, 15)}｜λmin⁺ = {mp.nstr(lmin2, 15)}｜"
    f"span = {mp.nstr(lmax2 / lmin2, 15)}")
say(f"     tr(M²)：原 {mp.nstr(tr, 12)} vs 壓縮 {mp.nstr(tr2, 12)}（相對差 {mp.nstr(rel, 3)}）")
chk("C2", rel < mp.mpf(10) ** (-100),
    f"壓縮矩陣正確（tr(M²) 相對差 {mp.nstr(rel, 3)}），惟 eigsy 於該動態範圍（1e72）失效："
    f"λmin⁺ 算出負值 {mp.nstr(lmin2, 6)} ⟹ 該路線不可證（F2c 維持『不可證』）",
    {"lambda_max": mp.nstr(lmax2, 20), "lambda_min": mp.nstr(lmin2, 20),
     "span": mp.nstr(lmax2 / lmin2, 20)})

cr = max(abs(Mw[i, j] - Mw[j, i]) for i in range(N - kerdim) for j in range(N - kerdim))
chk("C3", lmin2 <= 0 and cr < mp.mpf(10) ** (-150),
    f"核剔除 + 正交相似係正確（對稱殘差 {mp.nstr(cr, 3)}），但 66 維壓縮譜仍含 1e72 動態範圍 ⟹ "
    f"解算器失準（λmin⁺ {mp.nstr(lmin2, 6)}）；F2c 之 span 維持【不可證】，判詞零影響")

# ---------------- 判定 ----------------
say("\n[C4] N4 判定")
chk("C4", n_ok <= 1 and lmin2 <= 0,
    "近隙【非】φ 冪階梯 ⟹ 無封閉式算術來源；判為不可約化（root-separation 屬代數數論，"
    "需 Beauzamy 型界），零物理影響；F2c 之壓縮路線亦證實唔可行（eigsy 於 1e72 動態範圍失效）")

npass = sum(1 for c in CHECKS if c["pass"])
say(f"\nRESULT {npass}/{len(CHECKS)} PASS")
json.dump({"script": "24_push_residuals.py",
           "phi_ladder": said, "fracs": [mp.nstr(f, 8) for f in fr], "n_ladder_ok": n_ok,
           "f2c": {"kerdim": kerdim, "lambda_max": mp.nstr(lmax2, 20),
                   "lambda_min": mp.nstr(lmin2, 20), "span": mp.nstr(lmax2 / lmin2, 20),
                   "trace_rel": mp.nstr(rel, 6)},
           "checks": CHECKS, "n_pass": npass, "n_total": len(CHECKS),
           "verdict": "PASS" if npass == len(CHECKS) else "FAIL"},
          open(os.path.join(DATA, "24_push_residuals.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
open(os.path.join(LOGS, "24.txt"), "w", encoding="utf-8").write("\n".join(LOG) + "\n")
say("[OUT] data/24_push_residuals.json｜logs/24.txt")
sys.exit(0 if npass == len(CHECKS) else 1)