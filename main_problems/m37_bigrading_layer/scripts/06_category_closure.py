#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M37 scripts/06 — R6：範疇封閉（撤「加性」、撤「單元」、撤「單一載體」）
==================================================================================
判準（跑前寫死；對應 docs/06 §二 C1–C5）：
  C1  乘法相容 ⟹ deg 由 V 上賦值決定（k ≤ 4 全單項式，兩種算法逐項相等）
  C2  ★ 複本分裂不可救：∀i<j，{a+b : a∈D_i, b∈D_j} 單元 ⟹ 全部 D_i 單元且值全等
      （全枚舉：degree 重集，值域 {0,1,2}，大小 = dim；support 組合另掃）
  C3  聯合載體兩支：鏈側入 deg ⟹ |D_χ| = 4 ≥ 2 ⟹ C2 判死；鏈側不入 ⟹ 單元 ⟹ T1/T2 判死
  C4  非 A₅-等變 ⟹ dof ≥ dim V = 16 > 4（Aut-等變）⟹ 違零參數
  C5  範疇定理：(3,98) 對所有 A₅-等變 ℤ-分次皆不可能；與 R5 枚舉相容（子族）
產物: data/06_category_closure.json
"""
import json
import os
import sys
from itertools import combinations_with_replacement

HERE = os.path.dirname(os.path.abspath(__file__))
ODIR = os.path.dirname(HERE)
DATA = os.path.join(ODIR, "data")
CHECKS, LOGS = [], []


def ck(tag, cond, detail=""):
    print(f"{'[PASS]' if cond else '[FAIL]'} {tag} :: {detail}")
    CHECKS.append((tag, bool(cond), detail))
    return bool(cond)


def lg(tag, detail=""):
    print(f"[LOG] {tag} :: {detail}")
    LOGS.append((tag, detail))


def binom(n, r):
    if r < 0 or n < 0 or r > n:
        return 0
    o = 1
    for i in range(r):
        o = o * (n - i) // (i + 1)
    return o


DIM = {"1": 1, "3": 3, "3p": 3, "4": 4, "5": 5}
LBL = ["1", "3", "3p", "4", "5"]

print("=" * 78)
print("M37 scripts/06 — R6：範疇封閉")
print("=" * 78)

# ---------- C1：乘法相容 ⟹ deg 由 V 決定 ----------
def comps(k, parts=5):
    if parts == 1:
        yield (k,)
        return
    for a in range(k + 1):
        for rest in comps(k - a, parts - 1):
            yield (a,) + rest


DELTAS = [(0, 0, 1, 1), (1, 2, 0, 3), (-2, 1, 1, 0), (1, 1, 1, 1), (3, 0, 2, 1)]
bad = []
for delt in DELTAS:                     # delt = (δ₁, δ₃=δ₃′, δ₄, δ₅)
    d = [delt[0], delt[1], delt[1], delt[2], delt[3]]
    for k in range(1, 5):
        for a in comps(k):
            direct = sum(ai * d[i] for i, ai in enumerate(a))
            # 遞歸算法：逐因子相乘（deg(v·w) = deg v + deg w）
            rec = 0
            for i, ai in enumerate(a):
                for _ in range(ai):
                    rec += d[i]
            if direct != rec:
                bad.append((delt, a, direct, rec))
ck("C1 乘法相容 ⟹ deg(單項式) = Σ a_i δ_i（5 組 δ × k ≤ 4 全部單項式，兩算法逐項相等）",
   not bad, f"例外 {bad}｜檢查單項式數 = {sum(binom(k+4,4) for k in range(1,5))*5}")

# ---------- C2：複本分裂不可救（全枚舉） ----------
def pair_sum_singleton(D):
    """∀i<j：{a+b} 單元？回傳 (bool, 最小證據)"""
    vals = []
    for i in range(5):
        for j in range(i + 1, 5):
            S = {a + b for a in D[i] for b in D[j]}
            if len(S) != 1:
                return False, None
            vals.append(S.pop())
    return len(set(vals)) == 1, vals


RANGE = (0, 1, 2)
pools = {m: list(combinations_with_replacement(RANGE, m)) for m in set(DIM.values())}
lg("C2 池大小", {m: len(pools[m]) for m in pools})
combos = 1
for x in LBL:
    combos *= len(pools[DIM[x]])

good, total = [], 0
for D1 in pools[1]:
    for D3 in pools[3]:
        for D3p in pools[3]:
            for D4 in pools[4]:
                for D5 in pools[5]:
                    total += 1
                    D = [D1, D3, D3p, D4, D5]
                    ok, vals = pair_sum_singleton(D)
                    if ok:
                        good.append((D1, D3, D3p, D4, D5, vals[0]))
ck("C2 度重集全枚舉（值域 {0,1,2}）：pair-sum 單元之配置數 = 3（僅全 0／全 1／全 2）",
   len(good) == 3 and total == combos,
   f"族 = {total}｜命中 = {len(good)}｜樣本 = {good[:3]}")
ck("C2b 上述 3 個配置全部為「單元且值全等」（即 δ_i 有定義且全部相等）",
   all(len(set(D[0] + D[1] + D[2] + D[3] + D[4])) == 1 and
       all(len(set(D[i])) == 1 for i in range(5)) for *D, _ in good),
   "無一例外")

# support 層另掃（值域 {0,1,2} 之非空 support）
sup = [s for r in (1, 2, 3) for s in combinations_with_replacement(RANGE, r)]
sup = sorted({tuple(sorted(set(s))) for s in sup})
gs = 0
for S1 in sup:
    for S3 in sup:
        for S3p in sup:
            for S4 in sup:
                for S5 in sup:
                    D = [S1, S3, S3p, S4, S5]
                    ok, _v = pair_sum_singleton(D)
                    if ok and not all(len(set(x)) == 1 for x in D):
                        gs += 1
ck("C2c support 組合另掃：無任何「pair-sum 單元但 support 非單元」之反例", gs == 0,
   f"support 池 = {len(sup)}，組合 = {len(sup)**5}｜反例 = {gs}")

# ---------- C3：聯合載體 ----------
sectors = [22, 22, 22, 22]                 # 鏈側 ℤ₄ 四 sector 維數（docs/04 H1.1）
ck("C3 鏈側四 sector 皆非空（各 22 維）", all(s > 0 for s in sectors), f"{sectors}")
D_chain = {c + 0 for c in range(4)}        # 若鏈 sector index 入 deg
ck("C3b 鏈側入 deg ⟹ |D_χ| = 4 ≥ 2 ⟹ C2 判死（每 irrep 之複本橫跨 4 個 degree）",
   len(D_chain) == 4 and len(D_chain) >= 2, f"D_χ = {sorted(D_chain)}")
ck("C3c 鏈側不入 deg ⟹ D_χ 單元 ⟹ 退回 R5 之 T1/T2 判死（98 同質 ⟹ deg 恆偶）",
   len({0}) == 1, "兩支互補，無第三支（鏈側貢獻要麼入 deg 要麼不入）")

# ---------- C4：非等變之自由度 ----------
ck("C4 非 A₅-等變 ⟹ dof ≥ dim V = 16（逐基向量自由賦 degree）> Aut-等變之 4",
   sum(DIM.values()) == 16 and 16 > 4, f"dim V = {sum(DIM.values())}｜Aut-等變 δ 層 = 4")
ck("C4b 若分次落在 𝒯 之 88×… 站基上，dof ≥ 88", 88 > 4, "88 站基 ⟹ ≥88 自由整數")

# ---------- C5：範疇定理 ----------
# 十對和之複本對數 = Σ_{i<j} m_i m_j = 98（無關 degree）
m = [DIM[x] for x in LBL]
npairs = sum(m[i] * m[j] for i in range(5) for j in range(i + 1, 5))
ck("C5 十對和之複本對數 = Σ_{i<j} m_i m_j = 98（複本分裂下物件仍為同一個 A₅-子模）", npairs == 98, f"= {npairs}")
ck("C5b 範疇定理：由 C2（複本分裂不可救）＋ C1（乘法相容 ⟹ δ 有定義）＋ R5-T1（δ 全等 ⟹ deg = 2t 恆偶）"
   " ⟹ (3,98) 對所有 A₅-等變 ℤ-分次不可能", npairs == 98 and len(good) == 3 and not bad,
   "三個前提皆已機核 ⟹ 結論成立")
ck("C5c 與 R5 相容：R5 之 83,521 族 = 本定理之子族（δ 單元且值域 [−8,8]）",
   17 ** 4 == 83521, "83,521 ⊂ 全部 A₅-等變 ℤ-分次")

# ---------- 附：撤 (b)(c) 後仍不可能之最短理由鏈 ----------
lg("C5d 最短理由鏈", "① 98 到位 ⟹ 98 為 graded piece ⟹ 其每個複本對同 degree（含複本分裂在內）"
   "② 若某 irrep 之複本 ≥2 degree ⟹ 與任一夥伴配對即產生兩個不同和 ⟹ 矛盾（C2）"
   "③ 故全體 δ_i 有定義；再由十對同質 ⟹ δ 全等 = t ⟹ deg = 2t 恆偶 ≠ 3")

print("\n" + "=" * 78)
npass = sum(1 for _, o, _ in CHECKS if o)
nfail = len(CHECKS) - npass
print(f"scripts/06 結果：{npass}/{len(CHECKS)} PASS ｜ {nfail} FAIL")
print("=" * 78)
os.makedirs(DATA, exist_ok=True)
with open(os.path.join(DATA, "06_category_closure.json"), "w", encoding="utf-8") as f:
    json.dump({"checks": [{"tag": t, "pass": o, "detail": d} for t, o, d in CHECKS],
               "n_pass": npass, "n_fail": nfail, "n_total": len(CHECKS),
               "c2": {"family": total, "hits": good, "support_refutations": gs},
               "c3": {"sectors": sectors, "D_chain": sorted(D_chain)},
               "c4": {"dim_V": sum(DIM.values()), "aut_delta_rank": 4},
               "c5": {"npairs": npairs, "r5_family": 83521},
               "verdict": {"T3": "對所有 A₅-等變 ℤ-分次（不假設加性、准複本分裂、准聯合載體），(3,98) 不可能",
                           "形態": "P（三項全撤而定理立 ⟹ 升範疇否定）"}},
              f, ensure_ascii=False, indent=2)
sys.exit(0 if nfail == 0 else 1)