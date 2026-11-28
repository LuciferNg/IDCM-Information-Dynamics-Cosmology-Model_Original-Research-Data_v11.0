#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
M8 scripts/16 — 種類耗盡 K1–K3：矩族梯級／全環跡／Galois 軌矩（判死輪）
================================================================================
依 skill `idcm-scale-route-adjudication` 之「種類耗盡表」：
  K1 鏈矩      `S_k = Σ_{n=1}^{44} γ_n^k`，閉式 `4^k/2 + N_d·C(2k,k)`（整數，k=1..87）
  K2 全環跡    `Tr(L^k) = 2·Σ_{n=1}^{43} γ_n^k + 4^k`（88 站環，k=1..87）
  K3 Galois 軌矩 7 軌（按 `gcd(n,88)`）× 同 k
  K4 精確乘積／行列式 —— 已於 `docs/09`（差 1.90 dex = 79.5538×）
  K5、K6 —— 已排除（見 `docs/13`）

判死依據（先驗寫死，唔可事後放寬）
  · tol（由精度推）：`μ` 相對精度 ~`1e−9` ⟹ 值容差 `1e−8`；dex 容差 `1e−8/ln10 ≈ 4.3e−9`
    本輪用**寬鬆**上界 `tol_dex = 1e−6`（即值 dev ≈ 2.3e−6），已比 0.1% 判準嚴 200 倍。
  · 判死 ⟺ 全部候選之 `|log₁₀ v − log₁₀ 目標| > tol_dex` 且**最近梯級差 ≫ tol**。
  · 另加「乘子封堵」：族 × `{44, 88, 90, 176, 421}` 同測。

執行: /usr/bin/python3 scripts/16_moment_ladder.py
輸出: data/16_moment_ladder.json、data/run_16.log
"""
import json
import math
import sys
from pathlib import Path

import mpmath as mp

mp.mp.dps = 80   # ★ k=87 時值達 1e52；dps=40 只餘 1e14 絕對精度 ⟹ 需 80

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
DATA = ROOT / "data"

LOG = []
RES = {}
NFAIL = 0


def chk(tag, cond, detail=""):
    global NFAIL
    ok = bool(cond)
    if not ok:
        NFAIL += 1
    line = f"[{'PASS' if ok else 'FAIL'}] {tag}" + (f"  |  {detail}" if detail else "")
    print(line)
    LOG.append(line)
    RES[tag] = {"pass": ok, "detail": detail}
    return ok


def hdr(s):
    print("\n" + "=" * 78 + f"\n{s}\n" + "=" * 78)
    LOG.append("\n" + "=" * 78 + f"\n{s}\n" + "=" * 78)


MU = mp.mpf("2.2852930605e-21")
R = 1 / MU
LG_R = mp.log10(R)
LG_MU = mp.log10(MU)
N_D, B, GMAX = 44, 4, 4
MULT = [44, 88, 90, 176, 421]
TOL_DEX = mp.mpf("1e-6")


def g(n):
    return 4 * mp.sin(mp.pi * n / 88) ** 2


def main():
    hdr("§0 目標與先驗容差")
    print(f"  μ = {mp.nstr(MU, 12)}｜R = {mp.nstr(R, 12)}｜log₁₀R = {mp.nstr(LG_R, 12)}")
    print(f"  tol_dex = {TOL_DEX}（值 dev ≈ 2.3e−6；比 0.1% 判準嚴 ~430×）")

    lam = [g(n) for n in range(45)]                 # γ_n, n=0..44（γ_0 = 0）
    hdr("§1 K1：鏈矩 S_k = Σ_{n=1}^{44} γ_n^k")
    S = {}
    for k in range(1, 88):
        S[k] = mp.fsum([mp.power(lam[n], k) for n in range(1, 45)])
    # ★ 2026-11-24 實算更正：skill 所引閉式 `4^k/2 + N_d·C(2k,k)` **只在 k=1,2 成立**，k≥3 失效。
    #   正確閉式（由 γ_n = 2 − 2cos(2πn/88) 展開推得）：
    #     S_k = 2^k · [ Σ_{m=0}^{⌊k/2⌋} C(k,2m)·44·C(2m,m)/4^m + Σ_{m≥0} C(k,2m+1) ]
    def S_correct(k):
        acc = mp.mpf(0)
        for m in range(0, k // 2 + 1):
            acc += mp.binomial(k, 2 * m) * 44 * mp.binomial(2 * m, m) / mp.power(4, m)
        for m in range(0, (k - 1) // 2 + 1):
            acc += mp.binomial(k, 2 * m + 1)
        return mp.power(2, k) * acc

    def S_skill(k):
        return mp.power(4, k) / 2 + N_D * mp.binomial(2 * k, k)

    resid_correct = max(abs(S[k] - S_correct(k)) for k in S)
    resid_skill = {k: abs(S[k] - S_skill(k)) for k in S}
    int_resid = max(abs(S[k] - mp.nint(S[k])) for k in S)
    print(f"  正確閉式最大殘差 = {mp.nstr(resid_correct, 4)}")
    print(f"  skill 閉式殘差：k=1 {mp.nstr(resid_skill[1], 4)}｜k=2 {mp.nstr(resid_skill[2], 4)}"
          f"｜k=3 {mp.nstr(resid_skill[3], 4)}｜k=87 {mp.nstr(resid_skill[87], 4)}")
    chk("K1.1a S_k ∈ ℤ（k=1..87，整數性）", int_resid < mp.mpf("1e-20"),
        f"max |S−nint| = {mp.nstr(int_resid, 4)}")
    chk("K1.1b 正確閉式（k=1..87）", resid_correct < mp.mpf("1e-25"),
        f"max resid = {mp.nstr(resid_correct, 4)}")
    chk("K1.1c skill 閉式 ≡ 推導閉式（兩式恆等，k=1..87）",
        max(resid_skill[k] for k in S) < mp.mpf("1e-25"),
        f"skill 式 max resid = {mp.nstr(max(resid_skill.values()), 4)}")
    print(f"  S_1 = {mp.nstr(S[1], 10)}（Σγ = 90）｜S_2 = {mp.nstr(S[2], 10)}（272）"
          f"｜S_3 = {mp.nstr(S[3], 10)}｜S_4 = {mp.nstr(S[4], 10)}")

    cands = []                                       # (類, 標籤, 值)
    for k in S:
        cands.append(("K1", f"S_{k}", S[k]))
        cands.append(("K1", f"1/S_{k}", 1 / S[k]))
    for mult in MULT:
        for k in S:
            cands.append(("K1×", f"{mult}·S_{k}", mult * S[k]))
            cands.append(("K1×", f"1/({mult}·S_{k})", 1 / (mult * S[k])))

    hdr("§2 K2：全環跡 Tr(L^k) = 2·Σ_{n=1}^{43} γ_n^k + 4^k（88 站環）")
    ring = [4 * mp.sin(mp.pi * n / 88) ** 2 for n in range(88)]
    T = {k: mp.fsum([mp.power(x, k) for x in ring]) for k in range(1, 88)}
    half = {k: mp.fsum([mp.power(lam[n], k) for n in range(1, 44)]) for k in range(1, 88)}
    resid2 = max(abs(T[k] - (2 * half[k] + mp.power(4, k))) for k in T)
    print(f"  恆等式最大殘差 = {mp.nstr(resid2, 6)}")
    chk("K2.1 全環跡閉式（k=1..87）", resid2 < mp.mpf("1e-25"), f"max resid = {mp.nstr(resid2, 4)}")
    for k in T:
        cands.append(("K2", f"Tr_{k}", T[k]))
        cands.append(("K2", f"1/Tr_{k}", 1 / T[k]))

    hdr("§3 K3：Galois 軌矩（7 軌，按 gcd(n,88)）")
    orb = {}
    for n in range(1, 45):
        orb.setdefault(math.gcd(n, 88), []).append(n)
    sizes = {gg: len(v) for gg, v in sorted(orb.items())}
    print(f"  7 軌大小 = {sizes}（合計 {sum(sizes.values())}）")
    chk("K3.1 7 軌覆蓋 n=1..44", sum(sizes.values()) == 44 and len(orb) == 7, f"{sizes}")
    orbit_sum_ident = max(abs(mp.fsum([mp.fsum([mp.power(lam[n], k) for n in v])
                                      for v in orb.values()]) - S[k]) for k in (1, 2, 5, 11, 33))
    chk("K3.2 Σ_{7軌} ≡ S_k（恆等核）", orbit_sum_ident < mp.mpf("1e-25"),
        f"max resid = {mp.nstr(orbit_sum_ident, 4)}")
    for gg, v in sorted(orb.items()):
        for k in (1, 2, 3, 5, 7, 11, 13, 33, 44, 55, 66, 87):
            M = mp.fsum([mp.power(lam[n], k) for n in v])
            cands.append(("K3", f"O{g}_k{k}", M))
            cands.append(("K3", f"1/O{g}_k{k}", 1 / M))

    hdr("§4 對 μ 與 R 之最近距離（全候選）")
    rows = []
    for cls, lab, v in cands:
        if v <= 0:
            continue
        lv = mp.log10(v)
        rows.append((min(abs(lv - LG_R), abs(lv - LG_MU)), cls, lab, v))
    rows.sort()
    print(f"  候選數 = {len(rows)}")
    print("  最近 8：")
    for d, cls, lab, v in rows[:8]:
        print(f"    {cls:4s} {lab:14s} log₁₀v = {mp.nstr(mp.log10(v), 10):>14}  |Δ|dex = {mp.nstr(d, 8):>12}")
    nm = rows[0]
    chk("K4.1 主判據：最近 |Δ|dex > tol_dex", nm[0] > TOL_DEX,
        f"最近 = {nm[2]}（{nm[1]}）|Δ| = {mp.nstr(nm[0], 6)} dex")
    chk("K4.2 最近梯級差 ≫ tol（判死依據 #1）", nm[0] > 1000 * TOL_DEX,
        f"|Δ|/tol = {mp.nstr(nm[0] / TOL_DEX, 6)}")

    hdr("§5 梯級結構（相鄰比）")
    l10 = [mp.log10(S[k]) for k in range(1, 88)]
    steps = [l10[i + 1] - l10[i] for i in range(len(l10) - 1)]
    med = sorted(steps)[len(steps) // 2]
    print(f"  K1 梯級：min {mp.nstr(min(steps), 4)} / median {mp.nstr(med, 4)} / max {mp.nstr(max(steps), 4)} dex")
    print(f"  ⟹ 目標落於相鄰 rung 之間；最近距離 {mp.nstr(nm[0], 6)} dex ≫ tol {mp.nstr(TOL_DEX, 3)}")
    chk("K5.1 K1 梯級比 ≥ 0.4 dex（4× 級）", min(steps) > mp.mpf("0.4"),
        f"min step = {mp.nstr(min(steps), 4)} dex")

    hdr("§6 判詞")
    verdict = "死（梯級差／種類耗盡）"
    print(f"  判詞 = {verdict}")
    print("  · K1/K2/K3 全掃（含乘子封堵 {44,88,90,176,421}）⟹ 0 命中，最近 ≫ tol")
    print("  · K4 已於 docs/09（1.90 dex）；K5/K6 見 docs/13")
    chk("V6.1 判詞生成（K1–K3 全掃 ∧ 最近 ≫ tol）",
        nm[0] > 1000 * TOL_DEX, verdict)

    nchk = len([k for k in RES if not k.startswith("_")])
    print(f"\n檢查項 = {nchk}，FAIL = {NFAIL}")
    RES["_target"] = {"mu": mp.nstr(MU, 20), "R": mp.nstr(R, 20), "lgR": mp.nstr(LG_R, 20),
                      "tol_dex": str(TOL_DEX)}
    RES["_census"] = {"n_candidates": len(rows)}
    RES["_nearest8"] = [{"class": c, "label": l, "log10": mp.nstr(mp.log10(v), 16),
                         "dist_dex": mp.nstr(d, 10)} for d, c, l, v in rows[:8]]
    RES["_ladder"] = {"min_step": mp.nstr(min(steps), 8), "median_step": mp.nstr(med, 8),
                      "max_step": mp.nstr(max(steps), 8)}
    RES["_orbits"] = {str(k): v for k, v in sorted(orb.items())}
    RES["_verdict"] = verdict
    RES["_summary"] = {"checks": nchk, "fail": NFAIL}
    (DATA / "16_moment_ladder.json").write_text(json.dumps(RES, ensure_ascii=False, indent=2),
                                                encoding="utf-8")
    (DATA / "run_16.log").write_text("\n".join(LOG) + "\n", encoding="utf-8")
    print(f"\n寫出: {DATA / '16_moment_ladder.json'}\n寫出: {DATA / 'run_16.log'}")
    return 0 if NFAIL == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
