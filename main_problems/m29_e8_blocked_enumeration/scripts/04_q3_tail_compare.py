#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M29 §04 Q3：全枚舉結果是否改變 V^{9→7} 之既有結論 —— 以尾鏈 E_8 為判

  (a) 控制組：用【歷史】V97（p97C 8 段和）走 M14 尾鏈 ⟹ 必須復現記錄 E_8
  (b) 實驗組：用【本輪未剪枝 220 塊】V97 走同一尾鏈（V75／V53 重算）⟹ 比對 E_8
下游算子（V77／V57／V55／V35）取 M14 之正典快取（同一 κ：e7chain.op 未變、hash 相同）；
只把 V97 換成本輪結果，並重算受影響之下游（V75、V53）。

用法：04_q3_tail_compare.py <run_tag>
"""
import hashlib
import json
import multiprocessing as mp
import os
import sys
import time

import numpy as np
from math import comb

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")
sys.path.insert(0, HERE)
import e7chain_frozen as C

CK7 = "/home/wsl/idcm_ckpt/M14/data/e7/e7ckpt2"          # .npy（重構後 10_chains 慣例：data）
CK7R = "/home/wsl/idcm_ckpt/M14/results/e7/e7ckpt2"       # .json（重構後：results）
TABLE7 = "/home/wsl/idcm_ckpt/M14/data/e7/table7.npy"
CACHE = "/home/wsl/idcm_ckpt/M29/data/tail_ck"
NQ3, NQ5, NQ7 = comb(46, 3), comb(48, 5), comb(50, 7)
NQ9 = comb(52, 9)
REC_E8 = -199888.189901825419
REC_V97 = 105.8650302892153
os.makedirs(CACHE, exist_ok=True)
res, fails = {}, []


def gate(name, ok, detail):
    res[name] = {"ok": bool(ok), "detail": detail}
    print(f"[{'PASS' if ok else 'FAIL'}] {name}: {detail}", flush=True)
    if not ok:
        fails.append(name)


def L(nm, n=None):
    a = np.load(f"{CK7}/{nm}.npy")
    if n is not None and a.shape[0] != n:
        raise SystemExit(f"FATAL {nm} shape {a.shape} != ({n},)")
    return a


def _w(w, nw, srcfile, phi, na, ncre, out_dim, tag):
    src = np.load(srcfile, mmap_mode="r")
    sp = src.shape[0]
    step = (sp + nw - 1) // nw
    lo = w * step
    hi = min(lo + step, sp)
    if lo >= hi:
        np.save(f"{CACHE}/tmp_m29_{tag}_{w}.npy", np.zeros(out_dim))
        return
    np.save(f"{CACHE}/tmp_m29_{tag}_{w}.npy", C.op(src[lo:hi], phi[lo:hi], na, ncre, 0, out_dim))
    del src


def par_op(srcfile, phi, na, ncre, out_dim, tag, nw=12):
    final = f"{CACHE}/m29_{tag}.npy"
    if os.path.exists(final) and np.load(final, mmap_mode="r").shape[0] == out_dim:
        return np.load(final)
    ps = [mp.Process(target=_w, args=(w, nw, srcfile, phi, na, ncre, out_dim, tag)) for w in range(nw)]
    [p.start() for p in ps]
    [p.join() for p in ps]
    tot = np.zeros(out_dim)
    for w in range(nw):
        f = f"{CACHE}/tmp_m29_{tag}_{w}.npy"
        tot += np.load(f)
        os.remove(f)
    np.save(final, tot)
    return tot


def tail(V97, tag, recompute=False):
    """回傳 (E8, φ_5^7, φ_6^5, φ_7^3, 各中間範數)"""
    _jp = f"{CK7R}/chain_result.json"
    if not os.path.exists(_jp):
        _jp = f"{CK7}/chain_result.json"   # 兼容重構前佈局
    ch = json.load(open(_jp))
    E = {k: ch[k] for k in ("E2", "E3", "E4", "E5", "E6", "E7")}
    E3e, E5e, E7e = L("E_3", NQ3), L("E_5", NQ5), L("E_7", NQ7)
    DEN3, DEN5, DEN7 = C.G[1] - E3e, C.G[1] - E5e, C.G[1] - E7e
    phi4_7, phi4_5, phi3_7 = L("phi4_7", NQ7), L("phi4_5", NQ5), L("phi3_7", NQ7)
    phi5_5, phi5_3, phi4_3 = L("phi5_5", NQ5), L("phi5_3", NQ3), L("phi4_3", NQ3)
    phi3_5, phi3_3, phi2_5 = L("phi3_5", NQ5), L("phi3_3", NQ3), L("phi2_5", NQ5)
    phi2_3, phi6_3, phi1, b = L("phi2_3", NQ3), L("phi6_3", NQ3), L("phi1"), L("b")

    V77 = L("op_e8_t77", NQ7); V57 = L("op_e8_t57_p4_5", NQ7)
    V55 = L("op_e8_t55_p5_5", NQ5); V35 = L("op_e8_t35_p5_3", NQ5)
    V33 = L("op_e8_t33_p6_3", NQ3)
    phi5_7 = (V77 + V97 + V57 - E["E2"] * phi3_7) / DEN7
    if recompute:
        V75 = par_op(TABLE7, phi5_7, 3, 1, NQ5, f"t75_{tag}")
    else:
        V75 = L("op_e8_t75_p5_7", NQ5)
    phi6_5 = (V55 + V75 + V35 - E["E2"] * phi4_5 - E["E3"] * phi3_5 - E["E4"] * phi2_5) / DEN5
    if recompute:
        V53 = par_op(f"{CACHE}/qui5.npy" if os.path.exists(f"{CACHE}/qui5.npy") else _dump_qui(),
                     phi6_5, 3, 1, NQ3, f"t53_{tag}")
    else:
        V53 = L("op_e8_t53_p6_5", NQ3)
    phi7_3 = (V33 + V53 - E["E2"] * phi5_3 - E["E3"] * phi4_3 - E["E4"] * phi3_3
              - E["E5"] * phi2_3 - E["E6"] * phi1) / DEN3
    E8 = float(np.sum(b * phi7_3))
    return E8, phi5_7, phi6_5, phi7_3


def _dump_qui():
    f = f"{CACHE}/qui5.npy"
    np.save(f, C.COLEX[5])
    return f


def main():
    tag = sys.argv[1]
    t0 = time.time()
    h = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest()
    gate("Q3-0_engine_hash", h(f"{HERE}/e7chain_frozen.py") == h("/home/wsl/idcm_ckpt/M14/src/e8/e7chain.py"),
         "凍結引擎 ≡ 產出下游快取之引擎（同一檔）")

    hist = np.zeros(NQ7)
    for k in range(8):
        p = f"/home/wsl/idcm_ckpt/M14/data/e8/p97C_{k}.npy"
        if os.path.getsize(p) != NQ7 * 8 + 128:
            raise SystemExit(f"FATAL p97C_{k} size")
        hist += np.load(p)

    E8c, p57c, p65c, p73c = tail(hist, "ctrl", recompute=False)
    gate("Q3-A_control_reproduces_record", abs(E8c - REC_E8) / abs(REC_E8) < 2e-15,
         f"控制組 E_8={E8c:.17g}｜記錄 {REC_E8}｜相對差 {abs(E8c-REC_E8)/abs(REC_E8):.3e}")
    if os.environ.get("M29_CTRL_ONLY"):
        cout = {"tag": "ctrl-only", "gates": res, "fails": fails, "E8_control": E8c,
                "norm_V97_hist": float(np.linalg.norm(hist))}
        cout["checks"] = {"script": "04_q3_tail_compare",
                          "n_pass": sum(1 for v in res.values() if v["ok"]),
                          "n_total": len(res), "n_fail": len(fails)}
        json.dump(cout, open(os.path.join(DATA, "04_q3_tail_ctrlonly.json"), "w"), indent=1)
        print(f"\n== CTRL_ONLY：{sum(1 for v in res.values() if v['ok'])}/{len(res)} PASS；FAIL {len(fails)}")
        sys.exit(1 if fails else 0)

    new = np.load(f"/home/wsl/idcm_ckpt/M29/data/V97_{tag}.npy")

    E8n, p57n, p65n, p73n = tail(new, tag, recompute=True)
    drel = abs(E8n - E8c) / abs(E8c)
    gate("Q3-B_no_change", drel < 1e-12,
         f"實驗組 E_8={E8n:.17g}｜Δ={E8n-E8c:+.3e}｜相對差={drel:.3e}")

    out = {"tag": tag, "gates": res, "fails": fails,
           "E8_control": E8c, "E8_new": E8n, "E8_record": REC_E8,
           "rel_new_vs_control": drel,
           "norm_V97": {"new": float(np.linalg.norm(new)), "hist": float(np.linalg.norm(hist)),
                        "record": REC_V97},
           "phi5_7": {"control": float(np.linalg.norm(p57c)), "new": float(np.linalg.norm(p57n))},
           "phi6_5": {"control": float(np.linalg.norm(p65c)), "new": float(np.linalg.norm(p65n))},
           "phi7_3": {"control": float(np.linalg.norm(p73c)), "new": float(np.linalg.norm(p73n))},
           "sec": round(time.time() - t0, 1)}
    out["checks"] = {"script": "04_q3_tail_compare",
                     "n_pass": sum(1 for v in res.values() if v["ok"]),
                     "n_total": len(res), "n_fail": len(fails)}
    json.dump(out, open(os.path.join(DATA, f"04_q3_tail_{tag}.json"), "w"), indent=1)
    print(f"\n== {sum(1 for v in res.values() if v['ok'])}/{len(res)} PASS；FAIL {len(fails)}（{time.time()-t0:.0f}s）")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
