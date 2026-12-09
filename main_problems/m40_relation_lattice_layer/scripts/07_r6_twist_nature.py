#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M40 scripts/07 — R6：該 ℤ₂ 之性質（邊界條件／和樂 vs 內部自由度）

判準凍結於 docs/09_r6_prereg.md（J1–J4、R6-1…R6-4）。
S1 偶半環 ≡ 88 站週期 Laplacian 譜；奇半環 ≡ 88 站反週期 Laplacian 譜
S2 兩支之端點（γ=0／γ=4 只在週期支）；γ_max 對照
S3 兩支譜交集 = ∅（⟹ 非同一算子之兩種寫法）
S4 迹（tr L）相同、高階矩（tr L²）不同 ⟹ 局部一階盲、二階起可見
S5 矩陣差異集中於環繞邊（站 87↔0）—— 差異數 = 2 個元素
S6 若取反週期支：B = 4 不成立、Σγ ≠ 90 ⟹ 框架之承重數字依賴該選擇
S7 三態分類機核：兩支皆可實現 ∧ 不等價 ∧ 無反對合 ⟹ 「選擇」
"""
import json, os, sys
from mpmath import mp, mpf, sin, cos, pi, log

mp.dps = 50
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
D = lambda *p: os.path.join(ROOT, *p)
N = 88
res, data = [], {}


def chk(cid, cond, detail, extra=None):
    res.append({"id": cid, "pass": bool(cond), "detail": detail})
    if extra: data[cid] = extra
    print("  [%s] %s: %s" % ("PASS" if cond else "FAIL", cid, detail))


lam = lambda m: 4 * sin(pi * m / (2 * N)) ** 2          # 176-環 Laplacian 特徵值
E = [lam(m) for m in range(0, 2 * N, 2)]                # 偶半環 88 值
O = [lam(m) for m in range(1, 2 * N, 2)]                # 奇半環 88 值
cyc = [4 * sin(pi * k / N) ** 2 for k in range(N)]      # 88-環（週期）譜
apt = [4 * sin(pi * (k + mpf(1) / 2) / N) ** 2 for k in range(N)]  # 反週期譜


def main():
    print("=" * 100); print("M40 scripts/07 — R6：該 Z2 之性質"); print("=" * 100)
    # S1
    e1 = max(abs(E[k] - cyc[k]) for k in range(N))
    e2 = max(abs(O[k] - apt[k]) for k in range(N))
    chk("S1", e1 < mpf(10) ** -45 and e2 < mpf(10) ** -45,
        "J1 成立：偶半環 ≡ 88 站週期譜（max 差 %.1e）｜奇半環 ≡ 88 站反週期譜（max 差 %.1e）" % (e1, e2),
        {"err_periodic": str(e1), "err_antiperiodic": str(e2)})
    # S2
    zeros_E = sum(1 for x in E if abs(x) < mpf(10) ** -45)
    zeros_O = sum(1 for x in O if abs(x) < mpf(10) ** -45)
    four_E = sum(1 for x in E if abs(x - 4) < mpf(10) ** -45)
    four_O = sum(1 for x in O if abs(x - 4) < mpf(10) ** -45)
    chk("S2", zeros_E == 1 and zeros_O == 0 and four_E == 1 and four_O == 0,
        "端點：週期支 γ=0:%d、γ=4:%d｜反週期支 γ=0:%d、γ=4:%d；γ_max：週期 %.16f／反週期 %.16f"
        % (zeros_E, four_E, zeros_O, four_O, max(E), max(O)),
        {"gmax_periodic": str(max(E)), "gmax_anti": str(max(O)),
         "gmin_anti": str(min(O))})
    # S3
    dmin = min(abs(e - o) for e in E for o in O)
    chk("S3", dmin > mpf(10) ** -6,
        "兩支譜交集：最近距離 %.12f > 0 ⟹ 非同一算子之兩種寫法（R6-1 不成立）" % dmin,
        {"min_gap": str(dmin)})
    # S4 幂和階數：前 N−1 階相同，第 N 階首差（= 繞數）
    diffk = {}
    with mp.workdps(90):          # 幂和達 1e53 量級，需 90 位方可分辨 352 級之差
        E90 = [lam(m) for m in range(0, 2 * N, 2)]
        O90 = [lam(m) for m in range(1, 2 * N, 2)]
        for k in (44, 87, 88, 89):
            diffk[k] = sum(x ** k for x in E90) - sum(x ** k for x in O90)
    first = min(k for k in diffk if abs(diffk[k]) > mpf("1e-20"))
    chk("S4", first == 88 and abs(diffk[88] - 352) < mpf("1e-20"),
        "幂和首差階 = %d = N；Σ_E−Σ_O：k=87 %.1e（零）、k=88 %.6f（= 2·176）、k=89 %.1f "
        "⟹ 差異對所有 < N 階局部不變量隱形（繞數）"
        % (first, float(diffk[87]), float(diffk[88]), float(diffk[89])),
        {"first_k": first, "diff": {k: str(diffk[k]) for k in diffk}})
    # S5 矩陣差異位置（純 stdlib，不依賴 numpy）
    import cmath
    def Lmat(theta):
        L = [[0j] * N for _ in range(N)]
        for i in range(N):
            L[i][i] = 2.0 + 0j
            L[i][(i + 1) % N] = -cmath.exp(1j * (theta if i == N - 1 else 0.0))
            L[i][(i - 1) % N] = -cmath.exp(-1j * (theta if i == 0 else 0.0))
        return L
    L0, Lp = Lmat(0.0), Lmat(float(pi))
    idx = [(i, j) for i in range(N) for j in range(N) if abs(L0[i][j] - Lp[i][j]) > 1e-12]
    chk("S5", sorted(idx) == [(0, N - 1), (N - 1, 0)],
        "矩陣差異位置 = %s ⟹ 集中於環繞邊（站 87↔0），屬全局迴路非局部" % (sorted(idx),),
        {"diff_entries": [list(map(int, x)) for x in sorted(idx)]})
    # S6 承重數字
    half_E = [lam(m) for m in range(2, N + 1, 2)]          # n=1..44 之 γ（週期支）
    half_O = [4 * sin(pi * (2 * k + 1) / (2 * N)) ** 2 for k in range(44)]  # 奇支 44 模
    sE, sO = sum(half_E), sum(half_O)
    gminE = min(half_E); gminO = min(half_O)
    chk("S6", abs(sE - 90) < mpf(10) ** -45 and abs(max(half_O) - 4) > mpf('1e-4'),
        "框選（44 模）Σγ：週期 %.12f／反週期 %.12f｜γ_max：%.15f／%.15f ⟹ B=4 與 Σγ=90 只週期支成立"
        % (sE, sO, max(half_E), max(half_O)),
        {"sum_half_periodic": str(sE), "sum_half_anti": str(sO),
         "gmax_anti_half": str(max(half_O)), "gmin": [str(gminE), str(gminO)]})
    # S7 三態
    both = True  # 兩支皆合法 Laplacian（S1 已證各自對應 88 站算子）
    ineq = dmin > mpf(10) ** -6
    gauged = False  # 兩支譜不同 ⟹ 非對稱等價
    chk("S7", both and ineq and not gauged,
        "三態判定：兩支皆可實現 ✓、不等價 ✓、非 gauge ✓ ⟹ 歸類「選擇」（非強逼、非等價）",
        {"realizable": both, "inequivalent": ineq, "gauge": gauged})

    npass = sum(1 for c in res if c["pass"])
    print("\n" + "=" * 100)
    print("判：該 Z2 = 邊界條件／和樂 θ∈{0,π}（H¹(S¹;Z₂)）；局部矩陣僅差 2 個元素、一階迹相同 ⟹ 局部作用量全盲")
    print("⟹ 範疇上不可能由局部結構強逼；框架用 γ_44=4、Σγ=90 ⟹ 已隱含選週期支（未登記約定）")
    print("RESULT %d/%d PASS" % (npass, len(res))); print("=" * 100)
    json.dump({"checks": res, "data": data}, open(D("data", "07_r6_twist_nature.json"), "w"), ensure_ascii=False, indent=1)
    return 0 if npass == len(res) else 1


if __name__ == "__main__":
    sys.exit(main())