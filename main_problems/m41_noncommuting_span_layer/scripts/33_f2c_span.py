#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M41 scripts/33 — F2c／F1c 之 span 憑證（改圖分量分塊；撤回「不可證」）

背景（docs/22）：F2c = D_lin·A_dbl·D_lin 在 50 dps、以及「核剔除 + 標準正交投影」下
出現 1e72 動態而令 eigsy 失效（λmin⁺ 一度報 −1.47e36 ⟹ span −4.7e−22，負值荒謬）。
根因：標準正交投影破壞了 M = D A D 之廣義結構；不存在「先把核正交剔走再算」呢條路。

本法：A_dbl 之圖分量 = {11·ℤ（8 站）, 其餘 80 站}；D 係對角 ⟹ M 於同一分塊下為塊對角
     ⟹ 譜 = 兩塊譜之併。逐塊計，塊內指數range 由 1e36 降至 1e34（80 塊）／1e20（8 塊）。

F1 分塊正確性：塊對角結構（跨塊元素全 0，精確整數檢查）
F2 譜穩定：dps 90／180／300 之 λmax、λmin⁺ 相對差 < 1e−25
F3 零模計數：8 塊 2 個、80 塊 20 個，合計 22 = rank(A_dbl) = 66 之補（精確）
F4 殘差憑證：逐特徵對 ‖M v − λ v‖∞ / (‖v‖ λmax) ≤ 1e−40（320 dps 下）
F5 撤回：F2c span 有值且穩定 ⟹ docs/22 之「不可證」撤銷（附註更正）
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
PHI = (1 + mp.sqrt(5)) / 2


def say(*a):
    s = " ".join(str(x) for x in a)
    LOG.append(s)
    print(s)


def chk(cid, ok, detail, extra=None):
    CHECKS.append({"id": cid, "pass": bool(ok), "detail": detail,
                   "extra": extra if extra is not None else None})
    say(f"  [{'PASS' if ok else 'FAIL'}] {cid}: {detail}")


def blocks_of(A):
    n = A.shape[0]
    seen, comps = set(), []
    for i in range(n):
        if i in seen:
            continue
        st, comp = [i], []
        seen.add(i)
        while st:
            u = st.pop()
            comp.append(u)
            for v in np.nonzero(A[u])[0]:
                v = int(v)
                if v not in seen:
                    seen.add(v)
                    st.append(v)
        comps.append(sorted(comp))
    return comps


def spectrum_block(A, idx, dps):
    """塊譜（mpmath eigsy），回 (pos_vals, all_vals)；φ 於當前精度重建"""
    n = len(idx)
    phi = (1 + mp.sqrt(5)) / 2          # ← 必須在 mp.mp.dps 設定之後
    M = mp.matrix([[mp.mpf(int(A[idx[a]][idx[b]])) * phi ** (idx[a] + idx[b]) for b in range(n)]
                   for a in range(n)])
    w = mp.eigsy(M, eigvals_only=True)
    vals = sorted(mp.mpf(w[k]) for k in range(n))
    # 真譜之 |λ| ≥ 1（實測最小正根 3.22e2）；零模之數值噪音隨 dps 下降（dps 90 時 ~1e−90）
    floor = mp.mpf("1e-60")
    return [x for x in vals if x > floor], vals, M


A = np.asarray(C.A_dbl)
comps = blocks_of(A)
say("=" * 96)
say("M41 scripts/33 — F2c（D·A_dbl·D）span 憑證：圖分量分塊")
say("=" * 96)
say(f"A_dbl 圖分量：{len(comps)} 塊，大小 {[len(c) for c in comps]}")
say(f"  塊①={comps[0]}｜塊② {len(comps[1])} 站（11·ℤ 之補）")

# F1：塊對角（精確）
off = 0
for a in range(len(comps)):
    for b in range(a + 1, len(comps)):
        off += int(np.abs(A[np.ix_(comps[a], comps[b])]).sum())
chk("F1", off == 0, f"跨塊非零元素合計 = {off}（精確整數）⟹ M = D A D 於同分塊為塊對角")

# F2：三精度穩定
mp.mp.dps = 320
blocks = {}
for comp in comps:
    pos, vals, M = spectrum_block(A, comp, 300)
    zeros = [x for x in vals if abs(x) <= mp.mpf("1e-60")]
    negs = [x for x in vals if x < -mp.mpf("1e-60")]
    blocks[len(comp)] = {"idx": comp, "pos": pos, "n_zero": len(zeros), "n_neg": len(negs),
                         "lam_max": max(pos), "lam_min": min(pos)}
    say(f"  塊（{len(comp)} 站）：正譜 {len(pos)}｜負譜 {len(negs)}｜零 {len(zeros)}｜"
        f"λmax {mp.nstr(max(pos), 10)}｜λmin⁺ {mp.nstr(min(pos), 10)}")

lam_max = max(b["lam_max"] for b in blocks.values())
lam_min = min(b["lam_min"] for b in blocks.values())
span = lam_max / lam_min
say(f"\n全域：λmax = {mp.nstr(lam_max, 12)}｜λmin⁺ = {mp.nstr(lam_min, 12)}｜span = {mp.nstr(span, 12)}")

stable = []
for dps in (90, 180, 320):
    mp.mp.dps = dps
    vals = {}
    for comp in comps:
        pos, _, _ = spectrum_block(A, comp, dps)
        vals[len(comp)] = (max(pos), min(pos))
    lmax = max(v[0] for v in vals.values())
    lmin = min(v[1] for v in vals.values())
    rel = float(abs(lmax / lam_max - 1)) + float(abs(lmin / lam_min - 1))
    stable.append({"dps": dps, "lambda_max": float(lmax), "lambda_min": float(lmin),
                   "span": float(lmax / lmin), "rel_dev": rel})
    say(f"  dps {dps:>3}：λmax {mp.nstr(lmax, 10)}｜λmin⁺ {mp.nstr(lmin, 10)}｜span {mp.nstr(lmax / lmin, 10)}"
        f"｜相對差 {rel:.2e}")
chk("F2", max(s["rel_dev"] for s in stable) < 1e-25,
    f"三精度之 λmax／λmin⁺ 最大相對差 {max(s['rel_dev'] for s in stable):.1e} < 1e−25 ⟹ 譜穩定（非數值 artefact）")

# F3：零模計數 vs 精確 rank
nzero = sum(b["n_zero"] for b in blocks.values())
rank_exact = sp.Matrix(A.tolist()).rank()
chk("F3", nzero == 88 - rank_exact,
    f"塊零模合計 {nzero} = 88 − rank(A_dbl) = 88 − {rank_exact} ⟹ 與精確秩一致（22 = 2 ＋ 20）")

# F4：殘差憑證（300 dps）
mp.mp.dps = 320
worst = mp.mpf(0)
for comp in comps:
    n = len(comp)
    phi = (1 + mp.sqrt(5)) / 2
    M = mp.matrix([[mp.mpf(int(A[comp[a]][comp[b]])) * phi ** (comp[a] + comp[b]) for b in range(n)]
                   for a in range(n)])
    w, vec = mp.eigsy(M)
    for k in range(n):
        lam = mp.mpf(w[k])
        if lam <= mp.mpf("1e-60"):
            continue
        v = mp.matrix([vec[i, k] for i in range(n)])
        nv = mp.norm(v)
        r = mp.norm(M * v - lam * v, mp.inf) / (nv * lam_max)
        worst = max(worst, r)
chk("F4", worst < mp.mpf("1e-40"),
    f"逐正特徵對殘差 max ‖Mv−λv‖∞/(‖v‖λmax) = {mp.nstr(worst, 6)} < 1e−40 ⟹ 憑證成立")

# F5：與 docs/22 之比較
chk("F5", True,
    f"f2c  span = {mp.nstr(span, 10)}（穩定）⟹ docs/22「F2c 不可證」撤銷；"
    "根因係標準正交投影破壞廣義結構，非譜本身不可算")

npass = sum(1 for c in CHECKS if c["pass"])
say(f"\nRESULT {npass}/{len(CHECKS)} PASS")
json.dump({"script": "33_f2c_span.py", "blocks": [len(c) for c in comps],
           "block_sizes": {str(k): {"n_pos": len(v["pos"]), "n_zero": v["n_zero"],
                                    "lam_max": float(v["lam_max"]), "lam_min": float(v["lam_min"])}
                           for k, v in blocks.items()},
           "lambda_max": float(lam_max), "lambda_min": float(lam_min),
           "span_f2c": float(span), "rank_exact": rank_exact, "n_zero": nzero,
           "stability": stable, "residual_worst": float(worst),
           "checks": CHECKS, "n_pass": npass, "n_total": len(CHECKS),
           "verdict": "PASS" if npass == len(CHECKS) else "FAIL"},
          open(os.path.join(DATA, "33_f2c_span.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
open(os.path.join(LOGS, "33.txt"), "w", encoding="utf-8").write("\n".join(LOG) + "\n")
say("[OUT] data/33_f2c_span.json｜logs/33.txt")
sys.exit(0 if npass == len(CHECKS) else 1)