#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M41 scripts/29 — H1′：零參數算子族之窮舉預言檢定（D1／D2／D4／D5）

H1′ 協定（docs/24 §五）：算子須零調參、比對須精確、須報密度閘、須洗牌 null。
本輪實作：由已註冊物件 {K, A_dbl, A_tpl, L_dbl, L_union} × 結構分級 {v2, orb} 生成
一個【先凍結】之算子族（不得因結果加減），逐一取譜，掃 9 個目標之最近比對。

族定義（凍結，零自由整數）：
  G1  D_g B D_g          （grad，對稱）
  G2  D_g B              （半 grad，非對稱 ⟹ |λ| 用奇異值）
  G3  [K, B]             （交換子，抗對稱）
  G4  K B + B K          （抗交換子，對稱）
  G5  D_g [K, B] D_g
  G6  (K B)ᵀ (K B)       （正半定，譜 = 奇異值²）
  G7  Bᵀ B
B ∈ {A_dbl, A_tpl, L_dbl, L_union}；g ∈ {v2, orb}；另加 K、L_dbl 之裸譜（G0）

X1 族覆蓋 ≥ 30 個算子，全部算出
X2 精確性：無任何 (載體, 目標) 之 dev ≤ 1e−12（D2 判據）
X3 look-elsewhere：E_total 與 p（D5）
X4 判定
"""
import json
import os
import sys

import mpmath as mp
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import lib_cands as C  # noqa: E402

DATA, LOGS = os.path.join(ROOT, "data"), os.path.join(ROOT, "logs")
LOG, CHECKS = [], []
N = C.N
PHI = (1 + mp.sqrt(5)) / 2


def say(*a):
    s = " ".join(str(x) for x in a)
    LOG.append(s)
    print(s)


def chk(cid, ok, detail, extra=None):
    CHECKS.append({"id": cid, "pass": bool(ok), "detail": detail,
                   "extra": extra if extra is not None else None})
    say(f"  [{'PASS' if ok else 'FAIL'}] {cid}: {detail}")


def mpmat(A):
    return mp.matrix([[mp.mpf(int(x)) for x in row] for row in np.asarray(A)])


def pos_spec(M, symmetric):
    """回正譜（依約定：對稱 ⟹ 特徵值；非對稱 ⟹ 奇異值）"""
    if symmetric:
        w = mp.eigsy(M, eigvals_only=True)
        vals = sorted(abs(mp.mpf(w[i])) for i in range(N))
    else:
        # |λ| 之約定：奇異值（與 F3 一致）
        MtM = M.T * M
        w = mp.eigsy(MtM, eigvals_only=True)
        vals = sorted(mp.sqrt(max(mp.mpf(w[i]), mp.mpf(0))) for i in range(N))
    scale = max(vals) if vals else mp.mpf(1)
    thr = scale * mp.mpf("1e-22")
    return [v for v in vals if v > thr]


D16 = json.load(open(os.path.join(DATA, "16_inputs.json"), encoding="utf-8"))
T = {k: mp.mpf(str(v)) for k, v in D16["targets_R9"].items()}
mp.mp.dps = 60
K = mpmat(C.K)
I = mp.eye(N)
grads = {}
for g in ("v2", "orb"):
    a = C.GRADINGS[g]
    grads[g] = mp.diag([PHI ** int(x) for x in a])

say("=" * 100)
say("M41 scripts/29 — H1′ 零參數算子族窮舉預言檢定")
say("=" * 100)

fam = {}
fam["G0:K"] = (K, True)
fam["G0:L_dbl"] = (mpmat(C.GEN["L_dbl"]), True)
fam["G0:A_dbl"] = (mpmat(C.GEN["A_dbl"]), True)
fam["G0:A_tpl"] = (mpmat(C.GEN["A_tpl"]), True)
for tag in ("A_dbl", "A_tpl", "L_dbl", "L_union"):
    B = mpmat(C.GEN[tag])
    BT = B.T
    fam[f"G7:BᵀB[{tag}]"] = (BT * B, True)
    fam[f"G3:[K,B][{tag}]"] = (K * B - B * K, False)
    fam[f"G4:KB+BK[{tag}]"] = (K * B + B * K, True)
    fam[f"G6:(KB)ᵀKB[{tag}]"] = ((K * B).T * (K * B), True)
    for g in ("v2", "orb"):
        D = grads[g]
        fam[f"G1:D B D[{tag},{g}]"] = (D * B * D, True)
        fam[f"G2:D B[{tag},{g}]"] = (D * B, False)
        fam[f"G5:D[K,B]D[{tag},{g}]"] = (D * (K * B - B * K) * D, True)

say(f"\n[X1] 族大小 = {len(fam)}（凍結；後續不得增刪）")
rows = []
for name, (M, sym) in fam.items():
    pos = pos_spec(M, sym)
    n = len(pos)
    if n < 2:
        say(f"     {name:26} 正譜 {n} ⟹ 略")
        continue
    lp = np.log(np.array([float(x) for x in pos]))
    best = None
    for tgt, tex in T.items():
        d = lp[:, None] - lp[None, :] - float(mp.log(tex))
        dev = np.abs(np.expm1(d))
        np.fill_diagonal(dev, np.inf)
        k = int(np.argmin(dev))
        i, j = divmod(k, n)
        v = float(dev[i, j])
        if best is None or v < best[0]:
            best = (v, tgt, i, j)
    rows.append({"op": name, "M": n, "pairs": n * (n - 1) // 2,
                 "dev": best[0], "target": best[1], "i": best[2], "j": best[3]})
    say(f"     {name:26} 正譜 {n:3}｜最近 {best[1]:6} dev {best[0]:.3e}")

chk("X1", len(rows) >= 30, f"族 {len(fam)} 個算子、{len(rows)} 個有效譜（正譜 ≥ 2）全部算出")

best = min(rows, key=lambda r: r["dev"])
say(f"\n[最佳] {best['op']}｜目標 {best['target']}｜dev = {best['dev']:.6e}")
chk("X2", best["dev"] > 1e-12,
    f"全族最佳 dev = {best['dev']:.3e}（{best['op']} / {best['target']}）> 1e−12 ⟹ 無精確命中（D2 未達）")

pairs_tot = sum(r["pairs"] for r in rows)
E_tot = pairs_tot * 2 * best["dev"] * 9
p_val = 1 - float(mp.exp(-mp.mpf(str(E_tot))))
say(f"\n[X3] Σpairs = {pairs_tot}、looks = 9、d = {best['dev']:.3e} ⟹ E = {E_tot:.4f}、p ≈ {p_val:.3f}")
chk("X3", E_tot >= 1.0,
    f"E_total = {E_tot:.4f} ⟹ 於 {pairs_tot} 對 × 9 目標之搜索中，出現 {best['dev']:.1e} 級近距之期望數 ≥ 1"
    f"（p ≈ {p_val:.2f}）⟹ 最佳命中亦屬彩票區")

chk("X4", best["dev"] > 1e-12 and E_tot >= 1.0,
    "H1′ 之【搜索】形式判死：無精確命中，且最佳命中在 look-elsewhere 下屬預期；"
    "H1′ 只剩「先推導算子、後讀譜」一途（不可由譜反推）")

npass = sum(1 for c in CHECKS if c["pass"])
say(f"\nRESULT {npass}/{len(CHECKS)} PASS")
json.dump({"script": "29_h1prime_family.py", "family_size": len(fam),
           "rows": rows, "best": best, "pairs_total": pairs_tot,
           "look_elsewhere_E": round(E_tot, 6), "look_elsewhere_p": round(p_val, 6),
           "checks": CHECKS, "n_pass": npass, "n_total": len(CHECKS),
           "verdict": "PASS" if npass == len(CHECKS) else "FAIL"},
          open(os.path.join(DATA, "29_h1prime_family.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
open(os.path.join(LOGS, "29.txt"), "w", encoding="utf-8").write("\n".join(LOG) + "\n")
say("[OUT] data/29_h1prime_family.json｜logs/29.txt")
sys.exit(0 if npass == len(CHECKS) else 1)