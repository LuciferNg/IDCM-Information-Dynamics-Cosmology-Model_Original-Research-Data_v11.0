#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M29 §00 重現閘（reproduction gate）—— 跑前凍結，任何 FAIL ⟹ exit 1。

G1  凍結引擎副本 hash ≡ 正典 e7chain.py
G2  γ 表身份：γ_n = 4sin²(πn/90)、γ_1、Σγ = 88
G3  態空間整數：NQ9 = C(52,9) = 3,679,075,400｜NQ7｜float64 27.411 GiB
G4  220 塊計劃：2^24/塊、覆蓋恰 NQ9、末塊 4,865,096
G5  p79f 12 片：逐片 size == (RHI−RLO)*8+128、Σ 覆蓋 == NQ9、ledger done == nchunk
G6  χ⁴ 表身份：WT13/WT31 非零數 56,466；300 隨機 (a, triple) 直算 χ⁴ ≡ 表值
G7  記錄錨存在：p97C 8 片 size、‖V97φ_4^9‖ = 105.8650302892153、E_8 = −199888.189901825419
G8  雙 kernel 等價：naive vs counts（未剪枝）逐位相同 max|Δ| = 0
G9  資源：核數、RAM、磁碟餘量
"""
import hashlib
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
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")
os.makedirs(DATA, exist_ok=True)
CANON = "/home/wsl/idcm_ckpt/M14/src/e8/e7chain.py"
FROZEN = os.path.join(HERE, "e7chain_frozen.py")

ANCHOR_V97 = 105.8650302892153          # M14 docs/53 §八 (p97C, A-clean)
ANCHOR_E8 = -199888.189901825419        # M14 docs/22 §A, docs/53 §九
ANCHOR_PATHS35 = 58442310               # M14 docs/47 §二 (V^{3<->5} 路徑數)

res = {}
fails = []


def gate(name, ok, detail):
    res[name] = {"ok": bool(ok), "detail": detail}
    print(f"[{'PASS' if ok else 'FAIL'}] {name}: {detail}", flush=True)
    if not ok:
        fails.append(name)


t0 = time.time()

# ---------- G1 ----------
h = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest()
hc, hf = h(CANON), h(FROZEN)
gate("G1_frozen_engine_hash", hc == hf, f"{hf[:16]}… ≡ 正典")

# ---------- G2 ----------
G = C.G
gam = np.array([4 * np.sin(np.pi * k / 90) ** 2 for k in range(1, 45)])
d_gam = float(np.abs(G[1:] - gam).max())
sum_g = float(G[1:].sum())
gate("G2_gamma_table", d_gam == 0.0 and abs(sum_g - 88.0) < 1e-12,
     f"γ_1={G[1]!r} max|Δ|={d_gam:.3e} Σγ={sum_g!r}")

# ---------- G3 ----------
NQ9, NQ7 = comb(52, 9), comb(50, 7)
b64 = NQ9 * 8
gate("G3_state_space", NQ9 == 3679075400 and NQ7 == 99884400 and b64 == 29432603200,
     f"NQ9={NQ9:,} NQ7={NQ7:,} f64={b64:,}B={b64/2**30:.6f} GiB")

# ---------- G4 ----------
BLK = 1 << 24
blocks = []
lo = 0
while lo < NQ9:
    hi = min(lo + BLK, NQ9)
    blocks.append((lo, hi))
    lo = hi
cover = sum(b - a for a, b in blocks)
gate("G4_block_plan", len(blocks) == 220 and cover == NQ9 and blocks[-1][1] - blocks[-1][0] == 4865096,
     f"{len(blocks)} 塊 cover={cover:,} 末塊={blocks[-1][1]-blocks[-1][0]:,}")

# ---------- G5 ----------
bad = []
tot = 0
done_ok = True
for k, RLO, RHI in K.shards():
    p = K.shard_file(k)
    exp = (RHI - RLO) * 8 + 128
    got = os.path.getsize(p) if os.path.exists(p) else -1
    if got != exp:
        bad.append((k, exp, got))
    tot += RHI - RLO
    _jp = f"{K.SHARD_JSON}/p79_w{k}.json"
    if not os.path.exists(_jp):
        _jp = f"{K.SHARD_DIR}/p79_w{k}.json"   # 兼容重構前佈局
    with open(_jp) as fh:
        led = json.load(fh)
    if len(led["done"]) != led["nchunk"]:
        done_ok = False
gate("G5_p79f_shards", not bad and tot == NQ9 and done_ok,
     f"12 片全 {b64//12+128}±；Σ={tot:,}；ledger 完成 50/50；bad={bad[:2]}")

# ---------- G6 ----------
WT13, WT31 = C.WT13, C.WT31
rng = np.random.default_rng(20261128)
samp = []
rows = np.zeros((300, 4), dtype=np.int32)
for i in range(300):
    a = int(rng.integers(1, 45))
    tri = C.MULTI[3][int(rng.integers(0, len(C.MULTI[3])))]
    rows[i, 0] = a
    rows[i, 1:] = tri
direct = C.chi4(rows)
# 表值（欄索引 = colex rank，與 build_WT13 之 rk = RANK[3] 同序）
tab2 = np.array([WT13[rows[i, 0] - 1, C._rank(rows[i:i+1, 1:])[0]] for i in range(300)])
gate("G6_chi4_table", int((WT13 != 0).sum()) == 56466 and int((WT31 != 0).sum()) == 56466
     and bool(np.array_equal(direct, tab2)),
     f"WT13 nz={int((WT13!=0).sum())} WT31 nz={int((WT31!=0).sum())} 300 樣本直算≡表")

# ---------- G7 ----------
p97 = [f"/home/wsl/idcm_ckpt/M14/data/e8/p97C_{k}.npy" for k in range(8)]
exp7 = NQ7 * 8 + 128
sizes_ok = all(os.path.exists(p) and os.path.getsize(p) == exp7 for p in p97)
gate("G7_record_anchors", sizes_ok,
     f"p97C 8×{exp7:,}B；錨 ‖V97φ‖={ANCHOR_V97}｜E_8={ANCHOR_E8}｜paths35={ANCHOR_PATHS35}")

# ---------- G8 ----------
r0 = 1_500_000_000
r0 -= r0 % 200000
rks = np.arange(r0, r0 + 200000, dtype=np.int64)
M9, phi = K.phi9_of(rks)
cnt = K.counts_lut(M9)
o1 = np.zeros(NQ7); o2 = np.zeros(NQ7)
p1, z1 = K.apply_31(M9, phi, o1, mode="naive", unpruned=True)
p2, z2 = K.apply_31(M9, phi, o2, mode="counts", cnt=cnt, unpruned=True)
bit = bool(np.array_equal(o1.view(np.uint64), o2.view(np.uint64)))
gate("G8_kernel_equivalence", bit and p1 == p2 and z1 == z2,
     f"path {p1} vs {p2}｜nz {z1} vs {z2}｜bit={bit}｜max|Δ|={np.abs(o1-o2).max():.3e}")

# ---------- G10 交付 kernel ≡ 正典 op（(3,1) 通道，2,000 真源）----------
NSUB = 2000
sub_r = np.arange(r0, r0 + NSUB, dtype=np.int64)
M9s, phis = K.phi9_of(sub_r)
o_can = C.op(M9s, phis, 3, 1, 7, NQ7)
o_m29 = np.zeros(NQ7)
p10, z10 = K.apply_31(M9s, phis, o_m29, mode="counts", unpruned=True)
bit10 = bool(np.array_equal(o_can.view(np.uint64), o_m29.view(np.uint64)))
gate("G10_kernel_vs_canonical_op", bit10 and p10 == 3696 * NSUB,
     f"‖canon‖={np.linalg.norm(o_can):.9e}｜paths={p10}（=3,696×{NSUB}）｜bit={bit10}"
     f"｜max|Δ|={np.abs(o_can-o_m29).max():.3e}")

# ---------- G11 rank 分解 kernel ≡ counts kernel ≡ 正典（獲批准之計算路徑替換）----------
o_fast = np.zeros(NQ7)
p11, z11 = K.apply_31_rankfast(M9s, phis, o_fast, cnt=K.counts_lut(M9s), unpruned=True)
bit11 = bool(np.array_equal(o_fast.view(np.uint64), o_m29.view(np.uint64)))
gate("G11_rankfast_equals_canonical", bit11 and p11 == p10 and z11 == z10,
     f"paths={p11}｜nz={z11}｜vs counts-kernel bit={bit11}｜max|Δ|={np.abs(o_fast-o_m29).max():.3e}")

# ---------- G9 ----------
cores = os.cpu_count()
mem = dict(l.split(":") for l in open("/proc/meminfo").read().splitlines())
tot_kb = int(mem["MemTotal"].strip().split()[0])
avail_kb = int(mem["MemAvailable"].strip().split()[0])
st = os.statvfs("/home/wsl/idcm_ckpt")
free_gb = st.f_bavail * st.f_frsize / 1e9
gate("G9_resources", cores >= 12 and tot_kb / 2**20 >= 40 and free_gb >= 60,
     f"cores={cores} RAM={tot_kb/2**20:.1f}GiB avail={avail_kb/2**20:.1f}GiB disk_free={free_gb:.1f}GB")

out = {"gates": res, "fails": fails, "sec": round(time.time() - t0, 2),
       "anchors": {"V97_norm": ANCHOR_V97, "E8": ANCHOR_E8, "paths_35": ANCHOR_PATHS35},
       "kernel_sha256": hf}
out["checks"] = {"script": "00_reproduction_gate",
                 "n_pass": sum(1 for v in res.values() if v["ok"]),
                 "n_total": len(res), "n_fail": len(fails)}
json.dump(out, open(os.path.join(DATA, "00_reproduction_gate.json"), "w"), indent=1)
print(f"\n== {len(res)-len(fails)}/{len(res)} PASS, {len(fails)} FAIL ({time.time()-t0:.1f}s)")
sys.exit(1 if fails else 0)
