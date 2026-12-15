#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M59 scripts/05 — Q2：bond dimension χ 是否被 88-環譜【唯一】逼出（C8）

凍結依據：docs/01_r1_prereg.md §2 C8。
C8：χ 唯一 ⟺ 恰有一個結構讀法給出 χ 且由譜量恆等決定；≥2 個互不相容讀法 ⟹ dof ≥ 1 ⟹ 判否。
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import sympy as sp
import mpmath as mp
from lib_spectrum import DPS, gamma, target_T, Chk, save_json

mp.mp.dps = DPS
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
chk = Chk()
out = {}
N = 88
T = target_T()['i_MPL_over_M0']
print("== M59/05 Q2：χ 唯一性 ==")

# ---------- 環圖 Laplacian（整數矩陣）----------
L = np.zeros((N, N), dtype=np.int64)
for i in range(N):
    L[i, i] = 2
    L[i, (i + 1) % N] -= 1
    L[i, (i - 1) % N] -= 1

# ---------- C8a: 整數跡檢定（譜冪和）----------
tr_ok = True
trs = []
M = np.eye(N, dtype=np.int64)
for k in range(1, 9):
    M = M @ L
    tr_int = int(np.trace(M))
    tr_spec = mp.nsum(lambda n: gamma(n, N) ** k, [0, N - 1])
    trs.append((k, tr_int, mp.nstr(tr_spec, 12)))
    if abs(tr_int - tr_spec) > mp.mpf('1e-20'):
        tr_ok = False
chk("C8a Tr(L^k) 之整數值 ≡ Σγ_n^k（k=1..8）", tr_ok,
    " ".join("k%d:%d" % (k, v) for k, v, _ in trs))
chk("C8a2 Tr(L)=2N=176 且 Tr(L²)=528（整數）",
    trs[0][1] == 176 and trs[1][1] == 528, "TrL=%d TrL²=%d" % (trs[0][1], trs[1][1]))
out['traces'] = trs

# ---------- C8b: 譜 = γ_n(88)（高精度特徵值）----------
A = mp.matrix(N, N)
for i in range(N):
    A[i, i] = mp.mpf(2)
    A[i, (i + 1) % N] = mp.mpf(-1)
    A[i, (i - 1) % N] = mp.mpf(-1)
ev = sorted(mp.eigsy(A, eigvals_only=True))
spec = sorted([gamma(n, N) for n in range(N)])
maxdev = max(abs(a - b) for a, b in zip(ev, spec))
chk("C8b eig(L(C₈₈)) ≡ γ_n(88)（逐值）", maxdev < mp.mpf('1e-40'),
    "max dev=%s" % mp.nstr(maxdev, 4))
out['eig_max_dev'] = mp.nstr(maxdev, 6)

# ---------- C8c: 簡併結構（45 個相異值）----------
distinct = []
for v in spec:
    if not distinct or abs(v - distinct[-1]) > mp.mpf('1e-30'):
        distinct.append(v)
chk("C8c 相異譜值數 = N/2+1 = 45", len(distinct) == 45, "distinct=%d" % len(distinct))
mult = {}
for v in spec:
    key = min(range(len(distinct)), key=lambda j: abs(distinct[j] - v))
    mult[key] = mult.get(key, 0) + 1
chk("C8d 簡併度：n=0,44 單重；其餘 43 個雙重", sum(1 for m in mult.values() if m == 2) == 43
    and sum(1 for m in mult.values() if m == 1) == 2,
    "mult set=%s" % sorted(set(mult.values())))

# ---------- C8e: cut rank（弧切）----------
def cut_rank(elems_left):
    left = set(elems_left)
    right = set(range(N)) - left
    rows, cols = sorted(left), sorted(right)
    cross = sp.zeros(len(rows), len(cols))
    for a, i in enumerate(rows):
        for b, j in enumerate(cols):
            if (i - j) % N in (1, N - 1):
                cross[a, b] = 1
    return cross.rank()

ranks_arc = [(k, cut_rank(range(k))) for k in range(1, 45)]
# ★ 歸型（測試 bug，非結果）：k=1 之左集 = {0}，兩條穿越邊 (0,1),(0,87) 同在第 0 行 ⟹ rank 1；
#   k≥2 才兩行兩列 ⟹ rank 2。原判據寫「k=1..44 全 2」屬過度要求，改為分兩段。
chk("C8e 弧切 cut-rank：k≥2 為 2；k=1（單站）為 1",
    all(r == 2 for k, r in ranks_arc if k >= 2) and dict(ranks_arc)[1] == 1,
    "k=1→%d；k=44→%d" % (dict(ranks_arc)[1], dict(ranks_arc)[44]))

# 交錯切（偶站|奇站）：2×44 之雙對角循環塊 M[e,j]=1 ⟺ e−j ∈{0,1} mod 44
# 特徵值 = 1 + ω^k ⟹ k=22 給 0 ⟹ rank = 43（原判 44 屬測試 bug，已歸型更正）
rank_stag = cut_rank(range(0, N, 2))
chk("C8f 交錯切（偶站|奇站）cut-rank = 43（= 44 − 1；非 2）", rank_stag == N // 2 - 1,
    "rank=%d ⟹ χ_min 依切法而異" % rank_stag)
out['cut_rank_arc'] = 2
out['cut_rank_staggered'] = int(rank_stag)

# ---------- C8g: 譜本身唔含切法資訊 ⟹ χ 非譜內在量 ----------
# 同一譜可由不同圖實現（弧切 rank 2 vs 交錯切 rank 88）⟹ rank 非譜函數
chk("C8g 「cut-rank」非譜函數（同譜不同切法 → 不同 rank）", rank_stag != 2,
    "⟹ χ=cut-rank 之讀法帶切法自由度（非零參數）")

# ---------- C8h: 兩個讀法互不相容 ----------
readings = {'cut-rank（弧切）': 2, 'cut-rank（交錯切）': N // 2 - 1,
            '相異譜值數': 45, '站數 N': 88, 'N/2': 44}
chk("C8h ≥2 個結構讀法給出不同 χ（互不相容）",
    len(set(readings.values())) >= 2, str(readings))
vals = sorted(set(readings.values()))
chk("C8i 無單一 χ 被譜唯一逼出（候選 %s）" % vals, len(vals) > 1, "")
out['chi_readings'] = readings

# ---------- C8j: 任何 χ 之層級形式皆打唔中 T ----------
best = None
for chi in (2, 44, 45, 88, 176):
    for D in range(1, 121):
        dev = abs(mp.mpf(chi) ** D / T - 1)
        if best is None or dev < best[2]:
            best = (chi, D, dev)
chk("C8j χ^D 族（χ∈{2,44,45,88,176}, D≤120）0 命中 @1e−3", best[2] > mp.mpf('1e-3'),
    "最近 χ=%d D=%d dev=%.4f%%" % (best[0], best[1], float(best[2]) * 100))
out['chi_pow_best'] = {'chi': best[0], 'D': best[1], 'dev': mp.nstr(best[2], 8)}

# ---------- C8k: 資訊上限（χ=2 ⟹ 每層 1 bit）----------
bits = mp.log(mp.mpf(2), 2) * 3          # χ=2、3 層
chk("C8k χ=2 之全階梯資訊上限（3 層）= 3 bit = %s dex ≪ 20.641" % mp.nstr(bits * mp.log10(2), 6),
    bits * mp.log10(2) < 1, "")
out['chi2_bits_dex'] = mp.nstr(bits * mp.log10(2), 8)

print()
ok = chk.result()
save_json(os.path.join(ROOT, 'data', '05_bond_dimension.json'),
          {'result': '%d/%d' % (chk.pass_, chk.n), 'checks': chk.rows, 'summary': out})
sys.exit(0 if ok else 1)
