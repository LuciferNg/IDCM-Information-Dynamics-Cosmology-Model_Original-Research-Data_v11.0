#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M29 §05 續跑閘：checkpoint 續跑 ≡ 一次過跑（逐位）

程序：
  ① 小 plan（4 塊 × 200k 源，散佈於不同 rank 區）＋ tag ref  → 12 worker 中只用 2 個
  ② 同 plan ＋ tag res，M29_CRASH_AFTER=1 ⟹ 每工人做完第一塊即 os._exit(9)（模擬 SIGKILL）
  ③ 重跑 res（無 crash）⟹ 由 ledger 續跑
  ④ 比對：acc_w{k} 逐位相同、digest jsonl byte-identical
"""
import json
import os
import subprocess
import sys
import time

import numpy as np
from math import comb

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(os.path.dirname(HERE), "data")
NQ7 = comb(50, 7)
SIZE7 = NQ7 * 8 + 128
BASE = "/home/wsl/idcm_ckpt/M29/data/gate_resume"
NW = 2

res, fails = {}, []


def gate(name, ok, detail):
    res[name] = {"ok": bool(ok), "detail": detail}
    print(f"[{'PASS' if ok else 'FAIL'}] {name}: {detail}", flush=True)
    if not ok:
        fails.append(name)


def run(tag, env_extra):
    env = dict(os.environ)
    env.update({"M29_PLAN": f"{BASE}/plan.json", "M29_CK": f"{BASE}/{tag}", "CH": "100000",
                "PYTHONDONTWRITEBYTECODE": "1"})
    env.update(env_extra)
    procs = []
    for w in range(NW):
        procs.append(subprocess.Popen(["/usr/bin/python3", f"{HERE}/02_r2_blocked_enum.py", str(w), str(NW), tag],
                                      env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True))
    outs = [p.communicate() for p in procs]
    return outs


def main():
    t0 = time.time()
    os.makedirs(BASE, exist_ok=True)
    blocks = [[0, 200000], [200000, 400000], [2_000_000_000, 2_000_200_000],
              [2_000_200_000, 2_000_400_000]]
    json.dump({"blocks": blocks}, open(f"{BASE}/plan.json", "w"))

    for d in ("ref", "res"):
        subprocess.run(["rm", "-rf", f"{BASE}/{d}"])

    o1 = run("ref", {})
    ok1 = all(os.path.exists(f"{BASE}/ref/acc_w{w}.npy") and os.path.getsize(f"{BASE}/ref/acc_w{w}.npy") == SIZE7
              for w in range(NW))
    gate("S1_ref_run", ok1, f"參考跑完成（{len(blocks)} 塊 × {NW} 工人；acc 齊全={ok1}）")

    o2 = run("res", {"M29_CRASH_AFTER": "1"})
    crashed = [pp for pp in o2]
    # 第一輪應在 1 塊後自殺：檢查 ledger 只有 1 塊
    led = json.load(open(f"{BASE}/res/led_w0.json"))
    gate("S2_crash_checkpoint", len(led["done"]) == 1, f"崩後 ledger done={sorted(led['done'])}")

    o3 = run("res", {})
    led2 = json.load(open(f"{BASE}/res/led_w0.json"))
    gate("S3_resume_complete", len(led2["done"]) == len([b for b in range(len(blocks)) if b % NW == 0]),
         f"續跑後 done={sorted(led2['done'])}")

    ok, maxd = True, 0.0
    for w in range(NW):
        a = np.load(f"{BASE}/ref/acc_w{w}.npy")
        b = np.load(f"{BASE}/res/acc_w{w}.npy")
        if not np.array_equal(a.view(np.uint64), b.view(np.uint64)):
            ok = False
            maxd = max(maxd, float(np.abs(a - b).max()))
    gate("S4_resume_bit_identical", ok, f"acc 逐位相同={ok}｜max|Δ|={maxd:.3e}")

    same = True
    for w in range(NW):
        x = open(f"{BASE}/ref/dig_w{w}.jsonl", "rb").read()
        y = open(f"{BASE}/res/dig_w{w}.jsonl", "rb").read()
        same &= (x == y)
    gate("S5_digest_identical", same, f"digest jsonl byte-identical={same}")

    out = {"gates": res, "fails": fails, "sec": round(time.time() - t0, 1), "blocks": blocks}
    out["checks"] = {"script": "05_resume_gate",
                     "n_pass": sum(1 for v in res.values() if v["ok"]),
                     "n_total": len(res), "n_fail": len(fails)}
    json.dump(out, open(os.path.join(DATA, "05_resume_gate.json"), "w"), indent=1)
    print(f"\n== {sum(1 for v in res.values() if v['ok'])}/{len(res)} PASS；FAIL {len(fails)}")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
