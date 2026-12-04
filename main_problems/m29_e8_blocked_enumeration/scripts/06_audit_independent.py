#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M29 §06 獨立審計（跑完之後）：三類機械核，不 import 02 之狀態

A1 全枚舉證據：每塊 digest 之 paths == 3,696 × n（未剪枝：84 移除 × 44 add × n 源）
A2 覆蓋：Σ n == NQ9；220 塊無重無漏；每 acc size == NQ7*8+128
A3 跨實作：抽 3 塊 × 100k 源，用 naive kernel（逐 (rm,j) 重數重算，鏡像 C.op）與
            rankfast kernel 重算同一子區間 ⟹ 必須【逐位相同】
A4 digest 表 sha256 ↔ combine JSON 記錄一致
"""
import hashlib
import json
import os
import sys

import numpy as np
from math import comb

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")
sys.path.insert(0, HERE)
import m29_kernel as K
import e7chain_frozen as C

NQ7, NQ9 = comb(50, 7), comb(52, 9)
SIZE7 = NQ7 * 8 + 128
PATHS_PER_SRC = len(K.REMS31) * 44          # 84 × 44 = 3,696

res, fails = {}, []


def gate(name, ok, detail):
    res[name] = {"ok": bool(ok), "detail": detail}
    print(f"[{'PASS' if ok else 'FAIL'}] {name}: {detail}", flush=True)
    if not ok:
        fails.append(name)


def main():
    tag = sys.argv[1] if len(sys.argv) > 1 else "runA"
    nw = int(os.environ.get("M29_NW", "12"))
    CK = f"/home/wsl/idcm_ckpt/M29/data/{tag}"

    rows, bad_paths, tot_n = [], [], 0
    for k in range(nw):
        with open(f"{CK}/dig_w{k}.jsonl") as fh:
            for line in fh:
                r = json.loads(line)
                rows.append(r)
                tot_n += r["n"]
                if r["paths"] != PATHS_PER_SRC * r["n"]:
                    bad_paths.append((r["b"], r["paths"], r["n"]))
    rows.sort(key=lambda r: r["b"])
    gate("A1_unpruned_paths", not bad_paths and len(rows) == 220,
         f"{len(rows)} 塊，每塊 paths == 3,696×n；違例 {bad_paths[:2]}")

    cov = sorted(r["b"] for r in rows)
    gate("A2_coverage", cov == list(range(220)) and tot_n == NQ9 and
         all(os.path.getsize(f"{CK}/acc_w{k}.npy") == SIZE7 for k in range(nw)),
         f"塊={len(cov)}｜Σn={tot_n:,} / {NQ9:,}｜acc 全 {SIZE7:,}B")

    # A3 跨實作（3 塊 × 100k 源）
    okA3, det = True, []
    for b in (17, 101, 203):
        lo, hi = 16, 100000
        base = b * (1 << 24) + 16
        rks = np.arange(base, base + hi, dtype=np.int64)
        M9, phi = K.phi9_of(rks)
        cnt = K.counts_lut(M9)
        o1 = np.zeros(NQ7); o2 = np.zeros(NQ7)
        K.apply_31(M9, phi, o1, mode="naive", unpruned=True)
        K.apply_31_rankfast(M9, phi, o2, cnt=cnt, unpruned=True)
        bit = bool(np.array_equal(o1.view(np.uint64), o2.view(np.uint64)))
        okA3 &= bit
        det.append(f"b{b}: bit={bit}")
    gate("A3_cross_implementation", okA3, "；".join(det))

    # A4 digest sha256 ↔ combine JSON
    tbl = "\n".join(f"{r['b']:03d} {r['lo']} {r['hi']} {r['n']} {r['paths']} "
                    f"{r['norm']:.17e} {r['sum']:.17e} {r['nnz']}" for r in rows) + "\n"
    h = hashlib.sha256(tbl.encode()).hexdigest()
    cj = f"/home/wsl/idcm_ckpt/M29/results/combine_{tag}.json"
    cj_local = os.path.join(DATA, f"03_combine_{tag}.json")
    src = cj_local if os.path.exists(cj_local) else cj
    rec = json.load(open(src))["digest_sha256"] if os.path.exists(src) else None
    gate("A4_digest_sha", rec == h, f"重算 {h[:16]}…｜combine 記錄 {str(rec)[:16]}…（來源 {os.path.basename(src)}）")

    out = {"tag": tag, "gates": res, "fails": fails, "digest_sha256": h,
           "tot_n": tot_n, "nblocks": len(rows)}
    out["checks"] = {"script": "06_audit_independent",
                     "n_pass": sum(1 for v in res.values() if v["ok"]),
                     "n_total": len(res), "n_fail": len(fails)}
    json.dump(out, open(os.path.join(DATA, f"06_audit_{tag}.json"), "w"), indent=1)
    print(f"\n== {sum(1 for v in res.values() if v['ok'])}/{len(res)} PASS；FAIL {len(fails)}")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
