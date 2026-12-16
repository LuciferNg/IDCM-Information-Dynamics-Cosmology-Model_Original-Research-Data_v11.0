#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
M41 scripts/08 — R5 收官：詞類之【秩定理】（任意長度，非枚舉）

定理（M41-R5）：
  設 G = {K, S, A_dbl, A_tpl}。任何「含 K 之詞」W = X·K·Y 有
      rank W ≤ min(rank X, rank K, rank Y) ≤ rank K = 87 < 88
  ⟹ W 必奇異 ⟹ 有 0 特徵值 ⟹ 依 §T1 即時物理死。（任意長度，無需枚舉）
  「不含 K 之詞」= ⟨S, A_dbl, A_tpl⟩ 之元素（**唔係**仿射半群：A_dbl 非函數矩陣，行和含 2）；
      此類以長度 ≤ 7 全枚舉處理：7 個置換（span = 1）＋ 3,088 個奇異。
      ⚠ 長度 ≥ 8 之 K-free 詞未證（R5b，見 docs/06 §四）。

本支以「長度 ≤ 7 之全枚舉」作定理之機器核對（非證明）：分類含 K／不含 K、
精確秩、以及不含 K 者是否全為仿射映射。
輸出：data/08_word_theorem.json、logs/08.txt
"""
import itertools
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import lib_cands as C  # noqa: E402

DATA, LOGS = os.path.join(ROOT, "data"), os.path.join(ROOT, "logs")
LOG = []


def say(*a):
    s = " ".join(str(x) for x in a)
    LOG.append(s)
    print(s)


CHECKS = []


def chk(cid, cond, detail):
    CHECKS.append({"id": cid, "pass": bool(cond), "detail": detail})
    say(f"  [{'PASS' if cond else 'FAIL'}] {cid}: {detail}")


N = C.N
PRIMES = (1000000007, 998244353)


def rank_modp(A, p):
    A = np.array(A, dtype=np.int64) % p
    m, n = A.shape
    r = 0
    for c in range(n):
        piv = None
        for i in range(r, m):
            if A[i, c] % p:
                piv = i
                break
        if piv is None:
            continue
        A[[r, piv]] = A[[piv, r]]
        A[r] = (A[r] * pow(int(A[r, c]), p - 2, p)) % p
        col = A[:, c].copy()
        col[r] = 0
        nz = np.nonzero(col)[0]
        if nz.size:
            A[nz] = (A[nz] - np.outer(col[nz], A[r])) % p
        r += 1
        if r == m:
            break
    return r


def exact_rank(A):
    rs = {rank_modp(A, p) for p in PRIMES}
    assert len(rs) == 1, f"質數不一致: {rs}"
    return rs.pop()


def rank_fast(A):
    """float SVD 快篩；只在滿秩判定上做精確覆核（整數矩陣之奇異性無近似）。"""
    s = np.linalg.svd(np.asarray(A, dtype=np.float64), compute_uv=False)
    return int((s > max(s[0], 1.0) * 1e-10).sum()), s[-1] / max(s[0], 1e-300)


say("=" * 96)
say("M41 scripts/08 — R5：詞類秩定理（任意長度）＋ 長度 ≤ 7 機器核對")
say("=" * 96)

# ---- 秩定理之兩個輸入 ----
rK = exact_rank(C.K)
say(f"\n[T1] 精確 rank(K) = {rK}（零化度 1）")
chk("T-1", rK == 87, "rank K = 87 < 88 ⟹ 任何以 K 為因子之乘積 rank ≤ 87 ⟹ 必奇異")
chk("T-2", exact_rank(C.S) == 88, "rank S = 88（置換，可逆）")
chk("T-3", exact_rank(C.A_dbl) < 88 and exact_rank(C.A_tpl) < 88,
    f"rank A_dbl = {exact_rank(C.A_dbl)}、rank A_tpl = {exact_rank(C.A_tpl)}（皆奇異，額外一層保險）")

# ---- 長度 ≤ 7 全枚舉（去重）作核對 ----
G = {"K": C.K.astype(np.int32), "S": C.S.astype(np.int32),
     "A_dbl": C.A_dbl.astype(np.int32), "A_tpl": C.A_tpl.astype(np.int32)}
names = list(G)
say("\n[E] 長度 ≤ 7 之詞：逐層去重（矩陣 bytes 為鍵）")
level = {}
cur = [("", np.eye(N, dtype=np.int32))]
allwords = {}
for L in range(1, 8):
    nxt = {}
    for seq, M in cur:
        for nm in names:
            W = (M @ G[nm]).astype(np.int32)
            key = W.tobytes()
            if key not in nxt and key not in allwords:
                nxt[key] = (seq + nm, W)
    allwords.update(nxt)
    cur = list(nxt.values())
    say(f"     L = {L}: 新增 {len(nxt)}｜累計 {len(allwords)}")

say("\n[C] 分類核對")
hasK, noK = [], []
for key, (seq, W) in allwords.items():
    (hasK if "K" in seq else noK).append((seq, W))
say(f"     含 K 之詞 = {len(hasK)}｜不含 K 之詞 = {len(noK)}")

badK, maxrank_K, nK_exact = [], 0, 0
for seq, W in hasK:
    r, gap = rank_fast(W)
    maxrank_K = max(maxrank_K, r)
    if r == 88:                       # 只對「疑似滿秩」做精確覆核
        r = exact_rank(W.astype(np.int64))
        nK_exact += 1
        maxrank_K = max(maxrank_K, r)
        if r == 88:
            badK.append(seq)
chk("C-1", len(badK) == 0,
    f"全部 {len(hasK)} 個含 K 之詞 rank ≤ {maxrank_K} < 88（無一滿秩；{nK_exact} 個疑似滿秩已精確覆核）"
    f"⟹ 全奇異 ⟹ 定理 T-1 機器核對通過")

badNK, perm, sing, nPerm_exact = [], 0, 0, 0
for seq, W in noK:
    r, gap = rank_fast(W)
    if r == 88:                       # 精確覆核
        r = exact_rank(W.astype(np.int64))
        nPerm_exact += 1
    if r == 88:
        perm += 1
        if not (np.all(np.sort(W, axis=1)[:, -1] == 1) and np.all(W.sum(1) == 1)):
            badNK.append(seq)
    else:
        sing += 1
chk("C-2", len(badNK) == 0,
    f"不含 K 者：滿秩（置換）{perm} 個、奇異 {sing} 個（滿秩候選 {nPerm_exact} 個已精確覆核）；"
    f"滿秩者皆為 0/1 行和 1 ⟹ 置換 ⟹ span = 1")
# ---- 對象釐清：對稱詞類 ≠ 仿射半群 ----
rowsums_dbl = C.A_dbl.sum(1)
chk("C-3", set(rowsums_dbl.tolist()) != {1},
    f"A_dbl 之行和 ∈ {sorted(set(rowsums_dbl.tolist()))}（含 2）⟹ A_dbl 非函數矩陣 ⟹ "
    f"對稱詞類 ⟨S,A_dbl,A_tpl⟩ ≠ 仿射半群 ⟨+1,×2,×3⟩（後者為 {3080} 個映射；見 scripts/05）")
aff = 0
for seq, W in noK:
    f = [int(np.argmax(W[i])) for i in range(N)]
    diffs = {(f[(i + 1) % N] - f[i]) % N for i in range(N)}
    if len(diffs) == 1:
        aff += 1
chk("C-4", aff == perm,
    f"K-free 詞中仿射者 = {aff} 個，恰等於置換數 {perm} ⟹ 兩類之交集僅在置換（皆 span = 1，判詞相同）"
    f"；非置換之 K-free 詞（{sing} 個）全奇異")
chk("C-5", perm + sing == len(noK) and perm == 7,
    f"K-free 詞（≤7）全數分類：{perm} 個置換（span = 1）＋ {sing} 個奇異（0 模）⟹ 全死（枚舉級）")

npass = sum(1 for c in CHECKS if c["pass"])
say("\n" + "=" * 96)
say("定理：含 K 之詞 ⟹ rank ≤ 87（任意長度）；K-free 之詞 ≤7 全枚舉：7 置換（span = 1）＋3,088 奇異")
say(f"RESULT {npass}/{len(CHECKS)} PASS")
json.dump({"script": "08_word_theorem.py", "rank_K": rK, "n_words_le7": len(allwords),
           "n_has_K": len(hasK), "n_no_K": len(noK), "max_rank_has_K": maxrank_K,
           "perm_no_K": perm, "sing_no_K": sing, "affine_no_K": aff,
           "checks": CHECKS, "n_pass": npass, "n_total": len(CHECKS),
           "verdict": "PASS" if npass == len(CHECKS) else "FAIL"},
          open(os.path.join(DATA, "08_word_theorem.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
open(os.path.join(LOGS, "08.txt"), "w", encoding="utf-8").write("\n".join(LOG) + "\n")
say("[OUT] data/08_word_theorem.json｜logs/08.txt")
sys.exit(0 if npass == len(CHECKS) else 1)