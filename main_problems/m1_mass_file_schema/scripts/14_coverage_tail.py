#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M1 scripts/14 — coverage 曲線尾段（R5）

§A 精確 k = 1..9（以「分段區間併集」增量法；記憶體只承載支持恰為 k 之和集）
§B k ≥ 10 之材料化成本（誠實上界：記憶體與時間），並給出可行性判詞
§C 首動差啟發（E[ρ(k)]）—— 明標非閘、非證據

輸出：data/19_coverage_tail.json
"""
import json
import math
from pathlib import Path

import numpy as np
from mpmath import mp, mpf, sin, pi, nstr, fsum

mp.dps = 40
ROOT = Path(__file__).resolve().parent.parent
RAW = json.loads((ROOT / "data/inputs.json").read_text(encoding="utf-8"))
ND = RAW["N_d"]; Bc = RAW["B"]; EPS = float(RAW["eps"])
G = [Bc * sin(pi * mpf(n) / (2 * ND)) ** 2 for n in range(1, ND + 1)]
GF = np.array([float(g) for g in G], dtype=np.float64)
SUM_G = float(fsum(G))
HALF = ND // 2
A = [np.sort(np.array([0.0]))]  # placeholder replaced below
TAB = []
for lo, hi in ((0, HALF), (HALF, ND)):
    sums = np.zeros(1); sizes = np.zeros(1, dtype=np.int8)
    for mid in range(lo, hi):
        g = GF[mid]
        sums = np.concatenate([sums, sums + g])
        sizes = np.concatenate([sizes, sizes + 1])
    TAB.append([np.sort(sums[sizes == k]) for k in range(0, hi - lo + 1)])
A, B = TAB

out = {"meta": {"script": "14_coverage_tail", "eps": EPS, "N_d": ND}}
CK = []


def chk(name, cond, detail=""):
    CK.append({"name": name, "pass": bool(cond), "detail": detail})
    print(f"[{'PASS' if cond else 'FAIL'}] {name}" + (f"  | {detail}" if detail else ""))


# ============ §A 驗機（K ≤ 8）＋ 尾段（K ≤ 9） ============
def build_all_sums(K):
    """支持 ≤ K 之全部和（未排序）。記憶體 = Σ_{k≤K} C(44,k) × 8 B。"""
    n = sum(math.comb(ND, k) for k in range(0, K + 1))
    buf = np.empty(n, dtype=np.float64)
    buf[0] = 0.0
    pos = 1
    for k in range(1, K + 1):
        for ka in range(max(0, k - (ND - HALF)), min(k, len(A) - 1) + 1):
            kb = k - ka
            if kb < 0 or kb >= len(B):
                continue
            sa, sb = A[ka], B[kb]
            if sa.size == 0 or sb.size == 0:
                continue
            blk = (sa[:, None] + sb[None, :]).ravel()
            buf[pos:pos + blk.size] = blk
            pos += blk.size
    assert pos == n, (pos, n)
    return buf


def coverage_stream(sorted_s, eps, chunk=20_000_000):
    """排序和集之區間併集測度（串流；記憶體 O(chunk)）。

    段起始判据：lo_i > max(前塊全域最大 hi, 本塊 maxhi_{i-1})
    段閉合：於其後首個段起點處，以「到該點為止之最大 hi」閉合。
    已驗：與單塊（全陣列）法逐位相同（tiny 與隨機多塊測試）。
    """
    total = 0.0
    os_l = None
    os_h = None
    gmax = -np.inf
    for i in range(0, sorted_s.size, chunk):
        c = sorted_s[i:i + chunk]
        lo = c * (1.0 - eps)
        hi = c * (1.0 + eps)
        maxhi = np.maximum.accumulate(hi)
        prevmax = np.empty(c.size, dtype=np.float64)
        prevmax[0] = gmax
        if c.size > 1:
            np.maximum(maxhi[:-1], gmax, out=prevmax[1:])
        st = np.flatnonzero(lo > prevmax)
        m = st.size
        if m:
            if os_l is not None:
                h = max(os_h, float(maxhi[st[0] - 1])) if st[0] > 0 else os_h
                total += h - os_l
            if m > 1:
                total += float(np.sum(maxhi[st[1:] - 1] - lo[st[:-1]]))
            os_l = float(lo[st[-1]])
            os_h = float(maxhi[-1])
        elif os_l is not None:
            os_h = max(os_h, float(maxhi[-1]))
        gmax = max(gmax, float(maxhi[-1]))
    if os_l is not None:
        total += os_h - os_l
    return total


PREV = json.loads((ROOT / "data/11_residual_push.json").read_text(encoding="utf-8"))
REF = {int(k): float(v["coverage"]) for k, v in PREV["OA1"]["coverage"].items()}

s8 = build_all_sums(8); s8.sort()
cov8 = coverage_stream(s8, EPS) / SUM_G
print(f"  §A 驗機 K≤8: coverage = {cov8*100:.6f} %  (和集 {s8.size:,})")
del s8

s9 = build_all_sums(9); s9.sort()
cov9 = coverage_stream(s9, EPS) / SUM_G
print(f"  §A 尾段 K≤9: coverage = {cov9*100:.6f} %  (和集 {s9.size:,})")
del s9

chk("§A 驗機：K ≤ 8 復現 R3 之 34.2289 %（相對差 < 1e−11）",
    abs(cov8 / REF[8] - 1) < 1e-11, f"{nstr(mpf(repr(cov8))*100, 10)} %")
chk("§A coverage(9) 嚴格單調（> coverage(8)）", cov9 > cov8,
    f"{nstr(mpf(repr(cov9))*100, 10)} % > {nstr(mpf(repr(cov8))*100, 10)} %")
chk("§A 尾段增量 < 5 個百分點（趨飽和）",
    0 < (cov9 - cov8) * 100 < 5.0, f"增量 {(cov9-cov8)*100:.4f} 個百分點")
out["A_exact"] = {
    "k8": {"coverage": repr(cov8), "coverage_pct": nstr(mpf(repr(cov8)) * 100, 10),
           "cum_sums": sum(math.comb(ND, k) for k in range(0, 9))},
    "k9": {"coverage": repr(cov9), "coverage_pct": nstr(mpf(repr(cov9)) * 100, 10),
           "cum_sums": sum(math.comb(ND, k) for k in range(0, 10))},
}

# ============ §B k ≥ 10 材料化成本 ============
SEC_B = {}
for k in range(10, 15):
    n = sum(math.comb(ND, j) for j in range(0, k + 1))
    SEC_B[k] = {"cum_sums": n, "bytes": n * 8, "gib": n * 8 / 2**30}
    print(f"  §B k≤{k}: 累計和集 {n:,}  ⟹ {n*8/2**30:,.1f} GiB")
chk("§B k≤10 需 ≥ 18 GiB（單一 float64 陣列）⟹ 本機不可行",
    SEC_B[10]["gib"] >= 18.0, f"{SEC_B[10]['gib']:.1f} GiB")
chk("§B k≤12 需 ≥ 100 GiB ⟹ 結構性不可行",
    SEC_B[12]["gib"] >= 100.0, f"{SEC_B[12]['gib']:.0f} GiB")
out["B_cost"] = {str(k): v for k, v in SEC_B.items()}

# ============ §C 首動差啟發（非閘） ============
SEC_C = {}
for k in range(9, 23):
    e = math.comb(ND, k) * 2 * EPS
    SEC_C[k] = {"expected_hits": e}
chk("§C 首動差於 k=10 已 ≫ 1（⟹ 幾近必然覆蓋，僅作啟發）",
    SEC_C[10]["expected_hits"] > 100, f"E[ρ]={SEC_C[10]['expected_hits']:,.0f}")
out["C_first_moment"] = {str(k): v for k, v in SEC_C.items()}
out["C_flag"] = "非閘、非證據：首動差只示飽和趨勢，不可作 coverage 之上界"

out["checks"] = CK
out["summary"] = {"total": len(CK), "pass": sum(1 for c in CK if c["pass"])}
(ROOT / "data/19_coverage_tail.json").write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
print("\nsummary:", out["summary"])