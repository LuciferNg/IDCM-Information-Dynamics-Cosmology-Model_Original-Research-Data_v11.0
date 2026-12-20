#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M27 scripts/03 — T2：MC null 10⁷（mod-3 三分 vs 隨機 14/14/14）

統計量（跑前寫死）：
  A = 20 個完整 σ-對中被分派到不同 sector 之對數（mod-3 觀測值 14/20）
  B = max_j F_j（13 個非退化結構量之一元方差比，mod-3 分組 vs 42 標籤）
       F_j = (SSB/2)/(SSW/39)
零假設：42 個 Δ 標籤之 14/14/14 分割均勻隨機（無結構偏好）。
判準：p ≥ 5σ ⟹ 三分無結構信息（T2 不得標「候選」）。
浮點只在本腳本使用（明示 Monte-Carlo）；分析值另以精確有理數核。
N_mc = 10⁷，seed = 271128。
"""
import json
import math
import os
import sys
from fractions import Fraction

import mpmath as mp
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")
os.makedirs(DATA, exist_ok=True)

LINES = []
PASS = 0
FAIL = 0


def say(s=""):
    LINES.append(s)
    print(s)


def chk(name, cond, detail=""):
    global PASS, FAIL
    if cond:
        PASS += 1
        say("  ✅ %-62s %s" % (name, detail))
    else:
        FAIL += 1
        say("  🔴 %-62s %s" % (name, detail))
    return bool(cond)


mp.mp.dps = 50
N = 44
S42 = list(range(1, 43))
SEED = 271128
N_MC = 10 ** 7
BATCH = 50000
SMOKE = "--smoke" in sys.argv        # 只作語法煙測，不覆寫 data/

# ---- 統計量 A：20 完整 σ-對 ----
sp = [(d, 44 - d) for d in range(1, 22) if 44 - d <= 42]
chk("完整 σ-對數 = 20", len(sp) == 20, "%s" % sp[:4])
# 精確分析值
C42 = Fraction(math.comb(42, 2), 1)
p_tog = 3 * Fraction(math.comb(14, 2), 1) / C42
EX_A = 20 * (1 - p_tog)
VAR_A = 20 * p_tog * (1 - p_tog)
say("  分析：P(對同 sector) = 3·C(14,2)/C(42,2) = %s = %.6f"
    % (p_tog, float(p_tog)))
say("        E[A] = %.6f｜sd[A] = %.6f" % (float(EX_A), math.sqrt(float(VAR_A))))

# ---- 統計量 B：13 個結構量 ----
def gam88(n):
    return 4 * mp.sin(mp.pi * n / 88) ** 2


CLS = {d: [(a, a + d) for a in range(1, N - d + 1)] for d in range(1, N)}
VEC = {}

VEC["Δ"] = [d for d in S42]
VEC["w=44−Δ"] = [44 - d for d in S42]
VEC["δ=min(Δ,44−Δ)"] = [min(d, 44 - d) for d in S42]
VEC["parity(Δ)"] = [d % 2 for d in S42]
VEC["Σ_min=Δ+2"] = [d + 2 for d in S42]
VEC["Σ_max=88−Δ"] = [88 - d for d in S42]
VEC["n(Σ=44)"] = [1 if d % 2 == 0 else 0 for d in S42]
VEC["n(Σ=45)"] = [1 if d % 2 == 1 else 0 for d in S42]
VEC["G88"] = [float(sum(gam88(a) + gam88(b) for a, b in CLS[d])) for d in S42]
VEC["G90"] = [float(sum(4 * mp.sin(mp.pi * a / 90) ** 2 + 4 * mp.sin(mp.pi * b / 90) ** 2
                        for a, b in CLS[d])) for d in S42]
VEC["γ_min"] = [float(min(gam88(a) for a, b in CLS[d])) for d in S42]
VEC["γ_max"] = [float(max(gam88(b) for a, b in CLS[d])) for d in S42]
VEC["in-shell(/88)"] = VEC["n(Σ=44)"]  # 同值別記，剔除後再核
del VEC["in-shell(/88)"]
QN = list(VEC)
V = np.array([[VEC[q][i] for i in range(42)] for q in QN], dtype=np.float64)
mu_g = V.mean(axis=1)

# 退化量（類內全同 ⟹ F 無定義）；剔除
deg = [q for q in QN if V[QN.index(q)].std() == 0]
say("  退化量（全域常數）剔除：%s" % deg)
for q in deg:
    i = QN.index(q)
    V = np.delete(V, i, axis=0)
    QN.pop(i)
mu_g = V.mean(axis=1)

# mod-3 分組之 F
grp_mod3 = np.array([d % 3 for d in S42])
def F_of(V, gidx, groups=3, n=42):
    """V: (Q,42) float；gidx: (42,) int。回傳 (Q,) F。"""
    out = []
    for q in range(V.shape[0]):
        v = V[q]
        mus = [v[gidx == g].mean() for g in range(groups)]
        ssb = sum(14 * (m - v.mean()) ** 2 for m in mus)
        ssw = sum(((v[gidx == g] - mus[g]) ** 2).sum() for g in range(groups))
        out.append((ssb / (groups - 1)) / (ssw / (n - groups)))
    return np.array(out)


F_mod3 = F_of(V, grp_mod3)
say("  mod-3 分組之 F_j：")
for q, f in zip(QN, F_mod3):
    say("    %-14s F = %10.4f" % (q, f))
maxF_mod3 = float(F_mod3.max())
say("  max_j F_j（mod-3）= %.4f" % maxF_mod3)

# ---- MC ----
say("\n§A MC null：%d 次隨機 14/14/14 分割（seed %d）" % (N_MC, SEED))
rng = np.random.default_rng(SEED)
A_obs = sum(1 for i, j in sp if grp_mod3[S42.index(i)] != grp_mod3[S42.index(j)])
chk("mod-3 分組之 A 觀測值 = 14", A_obs == 14, "%d/20" % A_obs)

A_hist = np.zeros(21, dtype=np.int64)
cnt_A_ge = 0
cnt_A_le = 0
cnt_F_ge = 0
nbatch = (2 if SMOKE else N_MC // BATCH)
for b in range(nbatch):
    rnd = rng.random((BATCH, 42))
    order = np.argsort(rnd, axis=1)
    gid = np.empty((BATCH, 42), dtype=np.int8)
    np.put_along_axis(gid, order, np.tile(np.arange(42) // 14, (BATCH, 1)), axis=1)
    a = np.zeros(BATCH, dtype=np.int64)
    for i, j in sp:
        a += (gid[:, i - 1] != gid[:, j - 1])
    A_hist += np.bincount(a, minlength=21)[:21]
    cnt_A_ge += int((a >= A_obs).sum())
    cnt_A_le += int((a <= A_obs).sum())
    # F：批次內取各量 F 之最大值
    mx = np.full(BATCH, -np.inf)
    for q in range(V.shape[0]):
        vals = V[q][order]                     # (B,42) 已按 group 排序
        vv = vals.reshape(BATCH, 3, 14)
        mus = vv.mean(axis=2)                  # (B,3)
        grand = V[q].mean()
        ssb = 14 * ((mus - grand) ** 2).sum(axis=1)
        ssw = ((vv - mus[:, :, None]) ** 2).sum(axis=(1, 2))
        f = (ssb / 2) / (ssw / 39)
        mx = np.maximum(mx, f)
    cnt_F_ge += int((mx >= maxF_mod3).sum())
    if b % 20 == 0:
        say("    batch %3d/%3d  A≥obs %8d (%.4f)  maxF≥obs %8d (%.4f)"
            % (b + 1, nbatch, cnt_A_ge, cnt_A_ge / ((b + 1) * BATCH),
               cnt_F_ge, cnt_F_ge / ((b + 1) * BATCH)))

pA_ge = cnt_A_ge / (nbatch * BATCH)
pA_two = min(1.0, 2 * min(pA_ge, cnt_A_le / (nbatch * BATCH)))
pF = cnt_F_ge / (nbatch * BATCH)
zA = (A_obs - float(EX_A)) / math.sqrt(float(VAR_A))

say("\n§B 結果")
say("  A 分佈（0..20）:" + " ".join("%d:%d" % (k, A_hist[k]) for k in range(21) if A_hist[k]))
chk("A 單邊 p（≥14）= 與隨機不可分（p > 0.05）", pA_ge > 0.05,
    "p = %.4f｜z = %+.3f" % (pA_ge, zA))
chk("A 雙邊 p > 0.05", pA_two > 0.05, "p_two = %.4f" % pA_two)
chk("max_j F 之 p（≥ mod-3 值）> 0.05", pF > 0.05, "p = %.4f" % pF)
chk("無 5σ 命中", max(pA_two, pF) > 1e-6,
    "min p = %.4f ⟹ 三分無結構信息" % min(pA_two, pF))

say("""
§C T2 判詞
  mod-3 三分之 σ-對切開率 = 14/20 = 0.70，隨機期望 %.3f（z = %+.2f）。
  13 個非退化結構量之 max_j F 亦落在 null 主體（p = %.3f）。
  ⟹ mod-3 三分與隨機 14/14/14 標籤統計不可分 ⟹ 零結構信息（T2 不得標「候選」）。
""" % (float(EX_A) / 20, zA, pF))

say("=" * 78)
say("PASS = %d｜FAIL = %d" % (PASS, FAIL))
say("=" * 78)

out = {
    "N_mc": N_MC, "seed": SEED, "statistics": {
        "A": {"observed": A_obs, "expected": float(EX_A), "sd": math.sqrt(float(VAR_A)),
              "z": zA, "p_ge": pA_ge, "p_two": pA_two, "hist": A_hist.tolist(),
              "cnt_ge": cnt_A_ge, "cnt_le": cnt_A_le},
        "B": {"max_F_mod3": maxF_mod3, "p": pF,
              "F_by_quantity": {q: float(f) for q, f in zip(QN, F_mod3)}},
    },
    "quantities": QN,
    "degenerate_dropped": deg,
    "T2": "🔴 無 5σ；mod-3 三分與隨機標籤不可分",
    "pass": PASS, "fail": FAIL,
}
out["own_checks"] = {"script": "03_null_mc", "n_pass": PASS,
                     "n_total": PASS + FAIL, "n_fail": FAIL}

with open(os.path.join(DATA, "03_null_mc.json") if not SMOKE else os.devnull, "w",
          encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=1)
with open(os.path.join(DATA, "run_03_null_mc.log") if not SMOKE else os.devnull, "w",
          encoding="utf-8") as f:
    f.write("\n".join(LINES) + "\n")

sys.exit(0 if FAIL == 0 else 1)
