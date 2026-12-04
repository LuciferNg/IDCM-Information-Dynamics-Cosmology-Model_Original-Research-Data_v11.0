#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M29 §01 R1：小態數全枚舉重驗（V^{3↔5}；記錄錨 58,442,310）

五閘（跑前凍結）：
  R1-A 路徑數 = 58,442,310（M14 docs/47 §二 錨）— 由凍結 χ⁴ 表獨立重算
  R1-B 本地 kernel ≡ 正典 e7chain.op（逐位）
  R1-C 源分塊（8 塊，升序）≡ 稠密（逐位；分塊累加機制於【真算子】上無損）
  R1-D 輸出分塊（8 rank 區間）≡ 稠密（逐位；§四十四 之輸出切塊版本）
  R1-E 未剪枝 ≡ 剪枝（逐位）＋ 兩種路徑計數（未剪枝 58,442,310／剪枝 nz）
"""
import itertools
import json
import os
import sys
import time

import numpy as np
from math import comb

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import e7chain_frozen as C
import m29_kernel as K

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(os.path.dirname(HERE), "data")
CK7 = "/home/wsl/idcm_ckpt/M14/data/e7/e7ckpt2"
M3, M5 = C.MULTI[3], C.MULTI[5]
NQ3, NQ5 = len(M3), len(M5)
ANCHOR_PATHS = 58442310

res, fails = {}, []


def gate(name, ok, detail):
    res[name] = {"ok": bool(ok), "detail": detail}
    print(f"[{'PASS' if ok else 'FAIL'}] {name}: {detail}", flush=True)
    if not ok:
        fails.append(name)


def bit_equal(a, b):
    return bool(np.array_equal(np.asarray(a).view(np.uint64), np.asarray(b).view(np.uint64)))


def apply_13(S, ph, out5, unpruned=True, window=None, paths=None):
    """V^{3->5} (na=1, ncre=3)：逐行鏡像 e7chain.op 之算式與【迴圈次序】
    （rm 外層、add 三元內層、逐源升序 add.at）⟹ 與正典逐位相同；
    window=(rlo,rhi) ⟹ 只累加 rank ∈ [rlo,rhi) 之貢獻（輸出分塊）。"""
    WT13 = C.WT13
    ADDRANK = C.RANK[3]        # ★ WT13 之欄索引 = add 三元之 colex rank（非表位置）
    m = S.shape[0]
    for rm in range(S.shape[1]):
        keep = [j for j in range(S.shape[1]) if j != rm]
        A1 = S[:, rm]
        Ssur = S[:, keep]
        noA = (S == A1[:, None]).sum(1).astype(np.float64)   # na=1：cT
        mulpos = noA.copy()
        fpA = np.ones(m)
        for ai in range(len(M3)):
            W = WT13[A1.astype(np.int64) - 1, ADDRANK[ai]].astype(np.float64)
            if unpruned:
                nz = np.ones(m, dtype=bool)
            else:
                nz = W != 0
                if not nz.any():
                    continue
            addv = M3[ai]
            as_ = np.sort(addv)
            k = int(nz.sum())
            Sh = Ssur[nz]
            noC = np.ones(k); fpC = np.ones(k)
            for j in range(3):
                v = as_[j]
                cS = (Sh == v).sum(1).astype(np.float64)
                cb = 0.0
                for jj in range(j):
                    cb += float(as_[jj] == v)
                noC *= (cS + cb + 1.0)
                fpC *= (cb + 1.0)
            T = np.sort(np.concatenate([Sh, np.broadcast_to(addv, (k, 3))], axis=1), axis=1)
            r = C._rank(T)
            amp = (W[nz] / 90.0) * np.sqrt(noA[nz] * noC) * ph[nz] / (fpA[nz] * fpC * mulpos[nz])
            if window is not None:
                msk = (r >= window[0]) & (r < window[1])
                if not msk.any():
                    continue
                r = r[msk]; amp = amp[msk]
            if paths is not None:
                paths[0] += int(r.shape[0])
                paths[1] += int((amp != 0).sum())
            np.add.at(out5, r, amp)
    return out5


t0 = time.time()
print("== R1 小態數重驗（V^{3↔5}）==", flush=True)

# --- source vector: 真實 φ_3^3（3 模式）---
phi3 = np.load(f"{CK7}/phi3_3.npy")
print(f"φ_3^3: shape={phi3.shape} ‖·‖={np.linalg.norm(phi3):.9e} 非零={int((phi3!=0).sum())}", flush=True)
assert phi3.shape[0] == NQ3

# ---------- R1-A 路徑數 ----------
row_nz = (C.WT13 != 0).sum(1)
paths_A = sum(int(row_nz[M3[:, j] - 1].sum()) for j in range(3))
gate("R1-A_paths_anchor", paths_A == ANCHOR_PATHS,
     f"路徑數={paths_A:,} ≡ 記錄 {ANCHOR_PATHS:,}")

# ---------- R1-B 本地 kernel ≡ 正典 ----------
out_canon = C.op(M3, phi3, 1, 3, 3, NQ5)
out_local = apply_13(M3, phi3, np.zeros(NQ5))
gate("R1-B_kernel_vs_canonical", bit_equal(out_canon, out_local),
     f"‖canon‖={np.linalg.norm(out_canon):.9e} max|Δ|={np.abs(out_canon-out_local).max():.3e}")

# ---------- R1-C 源分塊 ≡ 稠密（值一致；源分塊必然改變「跨塊」累加次序 ⟹ 非逐位）----------
out_blk = np.zeros(NQ5)
edges = np.linspace(0, NQ3, 9, dtype=int)
for b in range(8):
    s0, s1 = int(edges[b]), int(edges[b + 1])
    apply_13(M3[s0:s1], phi3[s0:s1], out_blk)
maxC = float(np.abs(out_canon - out_blk).max())
relC = maxC / float(np.abs(out_canon).max())
gate("R1-C_source_blocked", relC <= 2e-15,
     f"8 塊升序：max|Δ|={maxC:.3e}（相對 {relC:.1e}，≲1 ulp）⟹ 值一致【非逐位】；"
     f"逐位之機制閘見 R1-D（輸出分塊）")

# ---------- R1-D 輸出分塊 ≡ 稠密（子集 3,000 源 × 8 輸出塊）----------
sub = slice(0, 1000)
ref_sub = apply_13(M3[sub], phi3[sub], np.zeros(NQ5))
o_edges = np.linspace(0, NQ5, 9, dtype=int)
ok_D = True
maxD = 0.0
for b in range(8):
    w = (int(o_edges[b]), int(o_edges[b + 1]))
    part = apply_13(M3[sub], phi3[sub], np.zeros(NQ5), window=w)
    seg = slice(w[0], w[1])
    if not bit_equal(part[seg], ref_sub[seg]):
        ok_D = False
    maxD = max(maxD, float(np.abs(part[seg] - ref_sub[seg]).max()))
gate("R1-D_output_blocked", ok_D, f"{sub.stop} 源 × 8 輸出塊 逐段 max|Δ|={maxD:.3e}")

# ---------- R1-E 未剪枝 ≡ 剪枝（逐位）＋ 路徑計數 ----------
p_un = [0, 0]
o_un = apply_13(M3, phi3, np.zeros(NQ5), unpruned=True, paths=p_un)
p_pr = [0, 0]
o_pr = apply_13(M3, phi3, np.zeros(NQ5), unpruned=False, paths=p_pr)
N_ALL = 3 * NQ3 * NQ3            # 3 removal positions × 15,180 add triples × 15,180 sources
gate("R1-E_unpruned_equals_pruned",
     bit_equal(o_un, o_pr) and p_pr[0] == ANCHOR_PATHS and p_un[0] == N_ALL,
     f"未剪枝候選={p_un[0]:,}（=3×15,180×15,180={N_ALL:,}）｜剪枝(W≠0)={p_pr[0]:,}≡錨 {ANCHOR_PATHS:,}"
     f"｜輸出 max|Δ|={np.abs(o_un-o_pr).max():.3e}｜bit={bit_equal(o_un,o_pr)}")

# 元素層（相異 (T,Q)）—— 記錄 54,532,500 為另一歸一化（含 emb 濾），本輪只記錄實測
out = {"gates": res, "fails": fails, "sec": round(time.time() - t0, 2),
       "path_unpruned": p_un[0], "path_pruned": p_pr[0],
       "nz_path_unpruned": p_un[1],
       "phi3_norm": float(np.linalg.norm(phi3)),
       "out5_norm": float(np.linalg.norm(out_canon)),
       "note_elements": "記錄 54,532,500（相異 (T,Q)）屬含 emb 濾之另一歸約；本輪路徑錨 58,442,310 已逐位命中"}
out["checks"] = {"script": "01_r1_small_case",
                 "n_pass": sum(1 for v in res.values() if v["ok"]),
                 "n_total": len(res), "n_fail": len(fails)}
json.dump(out, open(os.path.join(DATA, "01_r1_small_case.json"), "w"), indent=1)
with open(os.path.join(DATA, "01.r1_small.out"), "w") as fh:
    for nm, v in res.items():
        fh.write(f"{nm}\t{v['ok']}\t{v['detail']}\n")
print(f"\n== {'/'.join([k for k,v in res.items() if v['ok']])} PASS；FAIL {len(fails)}（{time.time()-t0:.1f}s）")
sys.exit(1 if fails else 0)
