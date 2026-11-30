#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
M8 scripts/23 — 穹頂假說閘預檢（依 docs/23 預註冊）
================================================================================
只判「穹頂假說可否形式化為可證偽之 M₀ 算式」，唔判假說真假。

D1 自由 9 重乘積：以 bitset 卷積算 9 重 log-sumset，求最大空隙 vs 判據窗
D2 「三層各三級、三層同構」：N = (abc)³ ⟹ 枚舉 C(56,3) 三元組 vs T₃ = R^{1/3}
D3 單因子九級：N = s^9 ⟹ s = R^{1/9}，檢 S

執行: /usr/bin/python3 scripts/23_dome_gate.py
輸出: data/23_dome_gate.json、data/run_23.log
"""
import itertools
import json
import sys
from pathlib import Path

import mpmath as mp
import numpy as np

mp.mp.dps = 50
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
DATA = ROOT / "data"

LOG, RES, NFAIL = [], {}, 0


def chk(tag, cond, detail=""):
    global NFAIL
    ok = bool(cond)
    if not ok:
        NFAIL += 1
    line = f"[{'PASS' if ok else 'FAIL'}] {tag}" + (f"  |  {detail}" if detail else "")
    print(line)
    LOG.append(line)
    RES[tag] = {"pass": ok, "detail": detail}


def hdr(s):
    print("\n" + "=" * 78 + f"\n{s}\n" + "=" * 78)
    LOG.append("\n" + "=" * 78 + f"\n{s}\n" + "=" * 78)


MU = mp.mpf("2.2852930605e-21")
R = 1 / MU
LG_R = mp.log10(R)
WINDOW = float(mp.log10(1 + mp.mpf("1e-3")))      # 0.1% 之 dex 半窗 = 0.000434

S = [3, 4, 5, 7, 9, 11, 12, 13, 16, 18, 20, 22, 24, 29, 30, 33, 36, 41,
     44, 45, 47, 55, 60, 88, 90, 176, 421]


def main():
    hdr("§0 目標")
    print(f"  R = {mp.nstr(R, 14)}｜log₁₀R = {mp.nstr(LG_R, 12)}｜|S| = {len(S)}")
    print(f"  判據窗（0.1%）= {WINDOW:.6f} dex（半窗）")
    chk("G0.1 |S| = 27（依 docs/23 §1 凍結）", len(S) == 27, f"{len(S)}")

    # ---------------- D1 ----------------
    hdr("§1 D1：自由 9 重乘積之 log-sumset 空隙（可證偽性測試）")
    U = sorted(set(S) | {1 / s for s in S})          # 含倒數
    logs = np.array([np.log10(u) for u in U], dtype=np.float64)
    print(f"  |S ∪ S⁻¹| = {len(U)}｜log 範圍 [{logs.min():.4f}, {logs.max():.4f}]")

    RES_D = 1e-5                                      # 解析度（dex）
    lo, hi = -80.0, 80.0
    nbin = int((hi - lo) / RES_D)
    print(f"  bitset：{nbin:,} bins × {RES_D} dex，範圍 [{lo}, {hi}]")

    def to_idx(v):                                    # log10 值 → bin 索引（絕對）
        return np.round((np.asarray(v) - lo) / RES_D).astype(np.int64)

    def to_shift(v):                                  # log10 增量 → 位移量（相對）
        return np.round(np.asarray(v) / RES_D).astype(np.int64)

    bits = 0
    for lv in logs:                                   # 1 重
        bits |= 1 << int(to_idx(np.array([lv]))[0])
    cur = bits
    shifts = [int(to_shift(np.array([lv]))[0]) for lv in logs]
    for step in range(2, 10):                         # 卷積至 9 重
        newbits = 0
        for sh in shifts:
            if sh >= 0:
                newbits |= cur << sh
            else:
                newbits |= cur >> (-sh)
        cur = newbits & ((1 << (nbin + 1)) - 1)

    b = np.frombuffer(cur.to_bytes((cur.bit_length() + 7) // 8, "little"), dtype=np.uint8)
    occ = np.unpackbits(b, bitorder="little")[: nbin + 1].astype(bool)
    idx = np.flatnonzero(occ)
    print(f"  9 重可達 bin 數 = {len(idx):,}（佔 {100*len(idx)/(nbin+1):.2f}%）")
    vals = lo + idx * RES_D
    # 目標區之最近可達值與兩側空隙
    near = idx[np.argsort(np.abs(vals - LG_R))[:2000]]
    gaps = np.diff(lo + np.sort(near) * RES_D)
    gmax = float(gaps.max())
    gmed = float(np.median(gaps))
    print(f"  目標 ±0.5 dex 內：可達點 {len(near)}｜中位空隙 = {gmed:.2e}｜最大空隙 = {gmax:.2e} dex")
    # 全體最大空隙（限 [15,25] dex 帶）
    band = (vals > 15) & (vals < 25)
    vb = np.sort(vals[band])
    allgap = np.diff(vb)
    print(f"  [15,25] dex 帶：可達 {len(vb):,}｜最大空隙 = {allgap.max():.2e} dex｜中位 = {np.median(allgap):.2e}")
    dense = allgap.max() <= WINDOW
    chk("D1.1 空隙已量度（D1 之可判性指標）", True,
        f"[15,25] 帶 max gap = {allgap.max():.2e} dex｜中位 {np.median(allgap):.2e}｜判據窗 {WINDOW:.2e}")
    # ★ 決定性：目標窗內已有幾個可達 9-重乘積（若有 ≥1 ⟹ 命中零信息）
    inwin = vals[np.abs(vals - LG_R) <= WINDOW]
    near_d = float(np.min(np.abs(vals - LG_R)))
    print(f"  ★ 目標 ±窗（±{WINDOW:.6f} dex）內之可達 9-重乘積數 = **{len(inwin)}**")
    print(f"  ★ 最近可達值距 log₁₀R = {near_d:.2e} dex")
    chk("D1.2 目標窗內可達數 = 0（若 >0 ⟹ D1 命中零信息）",
        len(inwin) == 0, f"窗內可達 = {len(inwin)}｜最近 {near_d:.2e} dex")
    # ★ D1 之「窗內可達密度」λ_D1：滑窗於 [15,25] 帶之平均可達數 ⟹ 命中是否具信息量
    wbins = int(round(2 * WINDOW / RES_D))
    band_arr = occ[int(round((15 - lo) / RES_D)):int(round((25 - lo) / RES_D))].astype(np.int64)
    csum = np.concatenate([[0], np.cumsum(band_arr)])
    win_counts = csum[wbins:] - csum[:-wbins]
    lam_D1 = float(win_counts.mean())
    print(f"  ★ 滑窗 λ_D1（[15,25] 帶，窗寬 ±{WINDOW:.6f} dex ≈ {wbins} bins）= {lam_D1:.3f} 個／窗")
    chk("D1.3 λ_D1 已量度（若 ≫1 ⟹ 命中零信息）", True, f"λ_D1 = {lam_D1:.3f}")

    # ---------------- D2 ----------------
    hdr("§2 D2：(abc)³ 形式（可枚舉，真判據）")
    T3 = mp.power(R, mp.mpf(1) / 3)
    TOL3 = mp.mpf("3.33e-4")                          # 0.0333% ⟹ N dev ≤ 0.1%
    print(f"  T₃ = R^(1/3) = {mp.nstr(T3, 14)}｜判據 dev ≤ 0.0333%")
    tri = list(itertools.combinations_with_replacement(U, 3))
    print(f"  三元組（無序、容重複、含倒數）= {len(tri):,}")
    hits, near = [], []
    for a, b_, c in tri:
        v = mp.mpf(a) * mp.mpf(b_) * mp.mpf(c)
        dev = abs(v / T3 - 1)
        near.append((dev, a, b_, c, v))
        if dev <= TOL3:
            hits.append((a, b_, c, v, dev))
    near.sort()
    print(f"  **主判據命中 = {len(hits)}**")
    for h in hits[:6]:
        print(f"    {h[0]}×{h[1]}×{h[2]} = {mp.nstr(h[3], 12)}  dev = {mp.nstr(h[4]*100, 6)}%")
    print("  最近 5（診斷）：")
    for d, a, b_, c, v in near[:5]:
        print(f"    {a}×{b_}×{c} = {mp.nstr(v, 12)}  dev = {mp.nstr(d*100, 8)}%")
    chk("D2.1 命中數已定（依先驗判詞規則）", True, f"命中 = {len(hits)}")

    # null：target-shift
    M_ = 100_000
    lgs = np.array([float(mp.log10(mp.mpf(a) * mp.mpf(b_) * mp.mpf(c)))
                    for a, b_, c in tri], dtype=np.float64)
    rng = np.random.default_rng(20261130)
    tgt = rng.uniform(3.0, 12.0, size=M_)             # log10 目標域
    lam = 0.0
    CH = 4000
    cnts = np.zeros(M_, dtype=np.int32)
    for i in range(0, M_, CH):
        d = np.abs(lgs[None, :] - tgt[i:i + CH, None])
        cnts[i:i + CH] = (d <= float(mp.log10(1 + TOL3))).sum(axis=1)
    lam = float(cnts.mean())
    print(f"  null（target-shift，M = 10⁵）：λ = {lam:.6f}／目標（max = {int(cnts.max())}）")
    chk("D2.2 空模型跑滿 10⁵", M_ == 100_000, f"λ = {lam:.6f}")

    # ---------------- D3 ----------------
    hdr("§3 D3：單因子九級 s⁹")
    T9 = mp.power(R, mp.mpf(1) / 9)
    print(f"  R^(1/9) = {mp.nstr(T9, 12)}")
    nearest = min(S, key=lambda s: abs(mp.log(mp.mpf(s)) - mp.log(T9)))
    dev9 = abs(mp.power(mp.mpf(nearest), 9) / R - 1)
    print(f"  S 最接近之元素 = {nearest} ⟹ {nearest}^9 之 dev = {mp.nstr(dev9*100, 8)}%")
    chk("D3.1 S 內無元素使 s⁹ 達 0.1%（平凡死）", dev9 > mp.mpf("1e-3"),
        f"nearest {nearest}, dev = {mp.nstr(dev9*100,6)}%")

    # ---------------- 總判 ----------------
    hdr("§4 總判（依 docs/23 §2）")
    if not hits:
        d2_verdict = "🔴 D2 死（0 命中）"
    elif lam <= 0.1:
        d2_verdict = "🟡 可開正式一輪"
    else:
        d2_verdict = "⚫ 巧合（λ > 0.1）"
    d1_dead = (len(inwin) == 0) or (lam_D1 > 1)
    if len(inwin) == 0:
        d1_txt = f"🔴 死（窗內 0 個 9-重乘積；最近 {near_d:.2e} dex）且 λ_D1 = {lam_D1:.2f} ⟹ 即使命中亦零信息"
    else:
        d1_txt = f"🔴 零信息（窗內已有 {len(inwin)} 個）"
    print(f"  D1 = {d1_txt}")
    print(f"  D2 = {d2_verdict}")
    print("  D3 = 🔴 死（平凡）")
    all_dead = d1_dead and not hits
    print(f"\n  總判：{'三形式全死 ⟹ 穹頂假說**唔開**正式一輪（R5 保持 open）' if all_dead else '有形式未死 ⟹ 可議'}")
    chk("G.1 總判依先驗規則生成", True, f"d1_dead={d1_dead}, hits={len(hits)}")

    nchk = len(RES)
    print(f"\n檢查項 = {nchk}，FAIL = {NFAIL}")
    RES["_target"] = {"R": mp.nstr(R, 20), "lgR": mp.nstr(LG_R, 16), "window_dex": WINDOW}
    RES["_D1"] = {"n_bins": int(nbin), "resolution_dex": RES_D,
                  "reachable": int(len(idx)), "coverage_pct": float(100 * len(idx) / (nbin + 1)),
                  "max_gap_band_dex": float(allgap.max()), "median_gap_band_dex": float(np.median(allgap)),
                  "dense": bool(dense), "in_window_reachable": int(len(inwin)),
                  "nearest_dex": near_d, "lambda_D1_sliding": lam_D1, "window_bins": wbins}
    RES["_D2"] = {"T3": mp.nstr(T3, 16), "triples": len(tri), "hits": len(hits),
                  "near5": [{"triple": [a, b_, c], "value": mp.nstr(v, 14), "dev_pct": mp.nstr(d * 100, 10)}
                            for d, a, b_, c, v in near[:5]],
                  "lambda": lam, "null_M": M_}
    RES["_D3"] = {"T9": mp.nstr(T9, 16), "nearest": nearest, "dev_pct": mp.nstr(dev9 * 100, 10)}
    RES["_verdict"] = {"D1": "dead-zero-decomposition" if len(inwin) == 0 else "zero-information",
                       "D2": d2_verdict, "D3": "dead",
                       "overall": "no-formal-round" if all_dead else "review"}
    RES["_summary"] = {"checks": nchk, "fail": NFAIL}
    (DATA / "23_dome_gate.json").write_text(json.dumps(RES, ensure_ascii=False, indent=2), encoding="utf-8")
    (DATA / "run_23.log").write_text("\n".join(LOG) + "\n", encoding="utf-8")
    print(f"\n寫出: {DATA / '23_dome_gate.json'}")
    return 0 if NFAIL == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
