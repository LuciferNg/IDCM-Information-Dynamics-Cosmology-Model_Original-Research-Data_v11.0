#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M29 §02 R2/R3：220 塊分塊【全枚舉】worker（未剪枝 (3,1) 通道）

用法：02_r2_blocked_enum.py <worker> <nworker> <run_tag>
  run_tag = run1 / run2（兩跑同碼；不同目錄）
env：M29_CK（預設 /home/wsl/idcm_ckpt/M29/data/<run_tag>）｜CH（內塊，預設 200000）

產物（每 worker）：
  acc_w{k}.npy   7 模式累加器（NQ7 float64，原子寫）
  led_w{k}.json  已完成【絕對塊號】清單（int 鍵，非工人索引）
  dig_w{k}.jsonl 每塊 digest（norm／sum／nnz）⟹ 兩跑 stdout byte-identical 之依據

紀律：✗ 剪枝｜✗ float32｜✗ 改容差｜耗時只落 stderr｜每塊原子寫＋size 核
"""
import json
import os
import sys
import time

import numpy as np
from math import comb

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m29_kernel as K
import e7chain_frozen as C

NQ7, NQ9 = comb(50, 7), comb(52, 9)
BLK = 1 << 24
SIZE7 = NQ7 * 8 + 128


def plan():
    pj = os.environ.get("M29_PLAN")
    if pj:
        with open(pj) as fh:
            return [tuple(int(x) for x in ab) for ab in json.load(fh)["blocks"]]
    out, lo = [], 0
    while lo < NQ9:
        hi = min(lo + BLK, NQ9)
        out.append((lo, hi))
        lo = hi
    return out


def log(m):
    print(m, flush=True)


def err(m):
    sys.stderr.write(f"[{time.strftime('%F %T')}] {m}\n")
    sys.stderr.flush()


def atomic_save(path, arr):
    tmp = path + ".tmp.npy"
    np.save(tmp, arr)
    os.replace(tmp, path)


def atomic_json(path, obj):
    tmp = path + ".tmp"
    with open(tmp, "w") as fh:
        json.dump(obj, fh)
    os.replace(tmp, path)


def main():
    wk = int(sys.argv[1])
    nw = int(sys.argv[2])
    tag = sys.argv[3]
    CK = os.environ.get("M29_CK", f"/home/wsl/idcm_ckpt/M29/data/{tag}")
    os.makedirs(CK, exist_ok=True)
    CH = int(os.environ.get("CH", "200000"))
    T0 = time.time()

    blocks = plan()
    mine = [b for b in range(len(blocks)) if b % nw == wk]
    ACC = f"{CK}/acc_w{wk}.npy"
    LED = f"{CK}/led_w{wk}.json"
    DIG = f"{CK}/dig_w{wk}.jsonl"

    done = set()
    if os.path.exists(ACC) and os.path.getsize(ACC) == SIZE7 and os.path.exists(LED):
        with open(LED) as fh:
            led = json.load(fh)
        done = {int(k) for k in led["done"]}
        bad = [b for b in done if b not in mine]
        if bad:
            raise SystemExit(f"FATAL ledger 塊號不屬本工人: {bad[:3]}")
        acc = np.load(ACC)
        err(f"續跑：已完成 {len(done)}/{len(mine)} 塊")
    else:
        acc = np.zeros(NQ7)
        done = set()
        if os.path.exists(ACC):
            err("WARN 舊 acc size 不合 ⟹ 作廢重來")

    WT31 = C.WT31
    KERNEL = os.environ.get("M29_KERNEL", "rankfast")
    if KERNEL not in ("rankfast", "counts"):
        raise SystemExit(f"FATAL 未知 kernel {KERNEL}")
    err(f"w{wk}/{nw} blocks={len(mine)} CH={CH} kernel={KERNEL} acc={np.linalg.norm(acc):.6e}")

    for b in mine:
        if b in done:
            continue
        lo, hi = blocks[b]
        part = np.zeros(NQ7)
        tb = time.time()
        paths = 0
        n = 0
        for s0 in range(lo, hi, CH):
            s1 = min(s0 + CH, hi)
            rks = np.arange(s0, s1, dtype=np.int64)
            M9, phi = K.phi9_of(rks)
            cnt = K.counts_lut(M9)
            if KERNEL == "rankfast":
                p, _ = K.apply_31_rankfast(M9, phi, part, WT31=WT31, cnt=cnt, unpruned=True)
            else:
                p, _ = K.apply_31(M9, phi, part, WT31=WT31, mode="counts", cnt=cnt, unpruned=True)
            paths += p
            n += (s1 - s0)
        acc += part
        done.add(b)
        dg = {"b": b, "lo": lo, "hi": hi, "n": n, "paths": paths,
              "norm": float(np.linalg.norm(part)), "sum": float(np.sum(part)),
              "nnz": int(np.count_nonzero(part)),
              "acc_norm": float(np.linalg.norm(acc))}
        atomic_save(ACC, acc)
        atomic_apply = {"wk": wk, "nw": nw, "tag": tag, "done": sorted(done),
                        "NQ7": NQ7, "BLK": BLK}
        atomic_json(LED, atomic_apply)
        with open(DIG, "a") as fh:
            fh.write(json.dumps(dg, sort_keys=True) + "\n")
        # 只印確定性內容（耗時走 stderr）
        log(f"BLOCK {b:03d} {lo} {hi} {n} {paths} {dg['norm']:.17e} {dg['sum']:.17e} {dg['nnz']} {dg['acc_norm']:.17e}")
        err(f"塊 {b} 完成 {time.time()-tb:.0f}s｜{len(done)}/{len(mine)}｜累計 {(time.time()-T0)/3600:.2f} h")
        if os.environ.get("M29_CRASH_AFTER") and len(done) >= int(os.environ["M29_CRASH_AFTER"]):
            err("模擬 SIGKILL（checkpoint 已落）")
            os._exit(9)

    err(f"DONE w{wk} 總耗時 {(time.time()-T0)/3600:.2f} h")


if __name__ == "__main__":
    main()
