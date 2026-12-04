#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M29 §07 狀態（只讀）：帳本優先、log 只輔助（skill §13）

usage: 07_status.py <run_tag> [nworker]
判別次序：screen/進程是否存在 → 重啟核對 → 帳本塊數 → 逐片 acc size → ETA（最慢工人）
"""
import json
import os
import subprocess
import sys
import time

import numpy as np
from math import comb

NQ7, NQ9 = comb(50, 7), comb(52, 9)
BLK = 1 << 24
SIZE7 = NQ7 * 8 + 128
NBLOCK = -(-NQ9 // BLK)


def main():
    tag = sys.argv[1] if len(sys.argv) > 1 else "run1"
    nw = int(sys.argv[2]) if len(sys.argv) > 2 else 12
    CK = f"/home/wsl/idcm_ckpt/M29/data/{tag}"
    print(f"== M29 狀態 {tag}  {time.strftime('%F %H:%M')}")
    up = subprocess.run(["uptime"], capture_output=True, text=True).stdout.strip()
    print("uptime:", up)

    alive = 0
    try:
        scr = subprocess.run(["screen", "-ls"], capture_output=True, text=True).stdout
        alive = scr.count(f"m29_{tag}")
    except Exception:
        pass
    ps = subprocess.run(["bash", "-lc", f"ps -eo pid,cmd | awk '$2 ~ /python3/ && /02_r2_blocked_enum/ && /{tag}/' | wc -l"],
                        capture_output=True, text=True).stdout.strip()
    print(f"screen={alive}｜python3 worker 進程={ps}")

    done_all, sizes_bad, rows = 0, [], []
    for w in range(nw):
        jf, af = f"{CK}/led_w{w}.json", f"{CK}/acc_w{w}.npy"
        d = 0
        if os.path.exists(jf):
            with open(jf) as fh:
                led = json.load(fh)
            d = len(led["done"])
        sz = os.path.getsize(af) if os.path.exists(af) else 0
        if sz != SIZE7 and d > 0:
            sizes_bad.append((w, sz))
        done_all += d
        rows.append((w, d, len([b for b in range(NBLOCK) if b % nw == w]), sz))
    print(f"帳本：{done_all}/{NBLOCK} 塊（{100*done_all/NBLOCK:.1f}%）")
    for w, d, tot, sz in rows:
        tag = "" if sz == SIZE7 else ("（未有 acc）" if sz == 0 else " ⚠size")
        print(f"  w{w:<2} {d:>3}/{tot:<3} acc={sz:,}{tag}")
    if sizes_bad:
        print("🔴 acc 截斷：", sizes_bad)

    # ETA：由每塊實測（digest 無時間，用 .err 尾行時間差；退化為平均）
    eta = None
    est = []
    for w in range(nw):
        ef = f"{CK}/w{w}.err"
        if not os.path.exists(ef):
            continue
        lines = [l for l in open(ef, errors="replace").read().splitlines() if "塊 " in l and "完成" in l]
        if len(lines) >= 2:
            # 尾行「塊 b 完成 Ns｜k/tot｜累計 X h」
            last = lines[-1]
            try:
                sec = float(last.split("完成 ")[1].split("s")[0])
                est.append((sec, w))
            except Exception:
                pass
    if est:
        sec, w = max(est)
        d = rows[w][1]
        tot = rows[w][2]
        eta = sec * (tot - d) / 3600
        print(f"最慢工人 w{w}：{sec:.0f} s/塊 ⟹ 該片剩 {tot-d} 塊 ⟹ ETA {eta:.1f} h")
    if done_all == NBLOCK:
        print("✅ 帳本齊 220 塊")


if __name__ == "__main__":
    main()
