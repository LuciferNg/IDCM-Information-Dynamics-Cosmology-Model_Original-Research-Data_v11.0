#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M29 R1 anchor probe (v2): reproduce BOTH record integers for V^{3<->5}.

  paths   = 58,442,310   (COO 路徑數: tri35 / qidx35 各 58,442,310)
  elements= 54,532,500   (相異 (T,Q) 元素; 平均 1.0716968780 路徑/元素)
Independent recomputation from the canonical chi4 tables (WT13/WT31), no import of
M14's builder — only the chi4 table construction itself (C.build_WT13).
"""
import sys, json, itertools
from fractions import Fraction
import numpy as np

sys.path.insert(0, "/home/wsl/idcm_ckpt/M14/data/e8")
import e7chain as C

N = 44
MULTI3 = C.MULTI[3]
WT13 = C.build_WT13()
WT31 = C.build_WT31()
row_nz = (WT13 != 0).sum(1).astype(np.int64)

# ---- paths (1,3) ----
paths13 = 0
for j in range(3):
    paths13 += int(row_nz[MULTI3[:, j] - 1].sum())

# ---- distinct elements (T,Q): per source Q, union of T ranks over removals x adds ----
elems = 0
per_src = np.zeros(len(MULTI3), dtype=np.int64)
for s in range(len(MULTI3)):
    S = MULTI3[s]
    Ts = []
    for j in range(3):
        keep = [x for x in range(3) if x != j]
        Ssur = S[keep]
        idx = np.nonzero(WT13[S[j] - 1])[0]
        if len(idx) == 0:
            continue
        adds = MULTI3[idx]
        T = np.sort(np.concatenate([np.broadcast_to(Ssur, (len(idx), 2)), adds], axis=1), axis=1)
        Ts.append(C._rank(T))
    if Ts:
        per_src[s] = len(np.unique(np.concatenate(Ts)))
    elems += int(per_src[s])

ratio = Fraction(paths13, elems)
out = {
    "paths_13": paths13, "elements_13": elems,
    "paths_per_element": [ratio.numerator, ratio.denominator],
    "anchor_paths": 58442310, "anchor_elements": 54532500,
    "anchor_ratio": [1946077, 1817750],
    "match_paths": paths13 == 58442310,
    "match_elements": elems == 54532500,
    "match_ratio": (ratio.numerator, ratio.denominator) == (1946077, 1817750),
    "per_source_min": int(per_src.min()), "per_source_max": int(per_src.max()),
}
print(json.dumps(out, indent=1), flush=True)
json.dump(out, open("/home/wsl/idcm_ckpt/M29/results/probe_r1_anchor.json", "w"), indent=1)
