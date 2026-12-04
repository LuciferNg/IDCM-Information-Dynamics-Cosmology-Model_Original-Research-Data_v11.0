#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M29 §03 合併／比對：worker 累加器 → V^{9→7}φ_4^9；與歷史剪枝格（p97C）比對

用法：03_combine.py <run_tag> [<run_tag2>]
  ① 核 12 片 acc size == NQ7*8+128、ledger 覆蓋 220 塊（無重無漏）
  ② 依 worker 次序求和 → V97_<tag>.npy（固定次序 ⟹ 可重現）
  ③ 印 canonical digest 表（按塊號排序，無耗時欄）⟹ T3 之 stdout
  ④ 與 p97C（歷史剪枝、8 段）比對：‖·‖、max|Δ|、相對差、差異態數
  ⑤ 若給 run_tag2：digest jsonl byte-identical ＋ 兩跑 V97 逐位相同
"""
import hashlib
import json
import os
import sys

import numpy as np
from math import comb

NQ7, NQ9 = comb(50, 7), comb(52, 9)
SIZE7 = NQ7 * 8 + 128
PATHS_PER_SRC = 84 * 44                      # 未剪枝：84 移除 × 44 add（T2 身份）
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")
CKH = "/home/wsl/idcm_ckpt/M14/data/e8"
ANCHOR_V97 = 105.8650302892153

res, fails = {}, []


def gate(name, ok, detail):
    res[name] = {"ok": bool(ok), "detail": detail}
    print(f"[{'PASS' if ok else 'FAIL'}] {name}: {detail}", flush=True)
    if not ok:
        fails.append(name)


def load_run(tag, nw, nb):
    CK = os.environ.get("M29_CK", f"/home/wsl/idcm_ckpt/M29/data/{tag}")
    accs, blocks_done = [], []
    for k in range(nw):
        p = f"{CK}/acc_w{k}.npy"
        if not (os.path.exists(p) and os.path.getsize(p) == SIZE7):
            return None, None, f"acc_w{k} 缺／截斷"
        accs.append(np.load(p))
        with open(f"{CK}/led_w{k}.json") as fh:
            led = json.load(fh)
        blocks_done += [int(b) for b in led["done"]]
    if sorted(blocks_done) != list(range(nb)):
        return None, None, f"塊覆蓋 {len(set(blocks_done))}/{nb}"
    v97 = np.zeros(NQ7)
    for a in accs:                      # 固定 worker 次序 ⟹ 決定性
        v97 += a
    return v97, blocks_done, None


def digest_table(tag, nw):
    CK = os.environ.get("M29_CK", f"/home/wsl/idcm_ckpt/M29/data/{tag}")
    rows = []
    for k in range(nw):
        with open(f"{CK}/dig_w{k}.jsonl") as fh:
            for line in fh:
                rows.append(json.loads(line))
    rows.sort(key=lambda r: r["b"])
    lines = []
    for r in rows:
        lines.append(f"{r['b']:03d} {r['lo']} {r['hi']} {r['n']} {r['paths']} "
                     f"{r['norm']:.17e} {r['sum']:.17e} {r['nnz']}")
    return "\n".join(lines) + "\n"


def main():
    tag = sys.argv[1]
    tag2 = sys.argv[2] if len(sys.argv) > 2 else None
    NW = int(os.environ.get("M29_NW", "12"))
    NB = int(os.environ.get("M29_NB", "220"))
    v97, bd, e = load_run(tag, NW, NB)
    gate("C1_run_coverage", e is None, e or f"{NW} acc 完整；{NB} 塊無重無漏")

    if v97 is None:
        print("🔴 覆蓋不足，停止後續比對")
        sys.exit(1)

    tbl = digest_table(tag, NW)
    sys.stdout.write("# canonical digest table (block lo hi n paths norm sum nnz)\n")
    sys.stdout.write(tbl)
    hsh = hashlib.sha256(tbl.encode()).hexdigest()
    # C2 必須係真閘（禁 gate(..., True) 恆真；見 skill idcm-gate-blindspots §1c）
    rows = [ln.split() for ln in tbl.strip().split("\n")]
    ok_rows = len(rows) == NB
    ok_n = all(int(r[3]) == (1 << 24) for r in rows[:-1]) and int(rows[-1][3]) == (NQ9 - (NB - 1) * (1 << 24))
    ok_paths = all(int(r[4]) == PATHS_PER_SRC * int(r[3]) for r in rows)
    ok_finite = all(np.isfinite(float(r[5])) and np.isfinite(float(r[6])) for r in rows)
    gate("C2_digest_table", ok_rows and ok_n and ok_paths and ok_finite,
         f"digest sha256={hsh[:16]}…｜{len(rows)} 行｜n 域={ok_n}｜paths≡{PATHS_PER_SRC}×n={ok_paths}｜全 finite={ok_finite}")

    hist = np.zeros(NQ7)
    for k in range(8):
        p = f"{CKH}/p97C_{k}.npy"
        assert os.path.getsize(p) == SIZE7, p
        hist += np.load(p)
    n_new = float(np.linalg.norm(v97))
    n_hist = float(np.linalg.norm(hist))
    rel = abs(n_new - n_hist) / n_hist
    d = v97 - hist
    gate("C3_vs_historical_pruned",
         rel < 1e-12,
         f"‖V97φ_4^9‖ 新={n_new:.17g}｜歷史={n_hist:.17g}｜相對差={rel:.3e}｜max|Δ|={np.abs(d).max():.3e}"
         f"｜‖Δ‖/‖hist‖={np.linalg.norm(d)/n_hist:.3e}｜差異態={int((d!=0).sum())}")
    gate("C4_anchor_record", abs(n_new - ANCHOR_V97) / ANCHOR_V97 < 1e-12,
         f"記錄錨 {ANCHOR_V97} ⟹ 相對差 {abs(n_new-ANCHOR_V97)/ANCHOR_V97:.3e}")

    out = {"tag": tag, "digest_sha256": hsh, "norms": {"new": n_new, "hist": n_hist, "anchor": ANCHOR_V97},
           "rel_vs_hist": rel, "max_abs_diff": float(np.abs(d).max()),
           "rel_l2_diff": float(np.linalg.norm(d) / n_hist),
           "n_diff_states": int((d != 0).sum()), "gates": res, "fails": fails}

    if tag2 is not None:
        tbl2 = digest_table(tag2, NW)
        v2, bd2, e2 = load_run(tag2, NW, NB)
        same_tbl = tbl.encode() == tbl2.encode()
        bit_vec = bool(np.array_equal(v97.view(np.uint64), v2.view(np.uint64)))
        gate("C5_two_runs_identical", same_tbl and bit_vec and e2 is None,
             f"digest byte-identical={same_tbl}｜V97 逐位相同={bit_vec}"
             f"｜run2 覆蓋 220 塊={e2 is None}"
             + ("" if bit_vec else f"｜max|Δ|={np.abs(v97-v2).max():.3e}"))
        out["run2"] = {"digest_sha256": hashlib.sha256(tbl2.encode()).hexdigest(),
                       "digest_identical": same_tbl, "vector_bit_identical": bit_vec}

    os.makedirs("/home/wsl/idcm_ckpt/M29/data", exist_ok=True)
    np.save(f"/home/wsl/idcm_ckpt/M29/data/V97_{tag}.npy", v97)
    out["checks"] = {"script": "03_combine_compare",
                     "n_pass": sum(1 for v in res.values() if v["ok"]),
                     "n_total": len(res), "n_fail": len(fails)}
    json.dump(out, open(f"/home/wsl/idcm_ckpt/M29/results/combine_{tag}.json", "w"), indent=1)
    local = f"03_combine_{tag}.json" if tag2 is None else f"03_combine_{tag}_vs_{tag2}.json"
    os.makedirs(DATA, exist_ok=True)
    json.dump(out, open(os.path.join(DATA, local), "w"), indent=1)
    print(f"\n== PASS {sum(1 for v in res.values() if v['ok'])}/{len(res)}；FAIL {len(fails)}")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
