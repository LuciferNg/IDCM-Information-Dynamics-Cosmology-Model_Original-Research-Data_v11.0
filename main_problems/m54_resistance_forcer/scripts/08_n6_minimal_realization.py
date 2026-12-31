#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M54 scripts/08_n6_minimal_realization.py —— R7：N6 之最小實現 ＋ 觀測等價（counter 只係 gauge）

承接 R6（docs/11）：N6 之公理必須引入【無限載體】（ℕ 計數器）。
本輪問兩件事（預註冊，跑前寫死）：
  Q1  N6 之最小實現係乜？（形式化一部帶 ℕ 計數器之 44-key 求值機器）
  Q2  引入計數器之後，有冇任何【可觀測】差異？（若無 ⟹ 公理係 gauge ⟹ 觀測上恆真、不可證偽）

判準：
  F1  cyclic schedule（44 週期）：新內容步數恰 = 44（首 44 步各中一鍵），之後 0（精確計數）
  F2  200 個隨機 schedule（長 300）：first-occurrence 總數 ≤ 44（必然）
  F3  2-adic odometer mod 2^m（m = 4..10）：週期恰 = 2^m；總進位數 = 2^m − 1
  F4  odometer 之任何 m-bit 讀出 = 有限 ⟹ 週期（m = 8 逐位精確枚舉）
  F5  trilemma：① 無讀出 ⟹ 觀測由 memo 因式分解 ⟹ gauge（兩跑同 memo trace，counter 異）
      ② 加讀出 ⟹ 出現新觀測（可觀測差異，構造例）③ 非確定 ⟹ A1/A8 禁（R1 G5，唯讀引用）
  F6  狀態增長 vs 內容增長：500 步 → 501 個相異狀態，但相異 memo 內容 ≤ 45（飽和後不變）
"""

import json
import os
import random
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")
os.makedirs(DATA, exist_ok=True)

RESULTS = []
K = 44                                                        # 凍結值集（memo keys）
KEYS = tuple(range(K))


def chk(tag, name, ok, detail=""):
    RESULTS.append({"tag": tag, "name": name, "ok": bool(ok), "detail": detail})
    print("[%s] %-6s %-92s %s" % ("PASS" if ok else "FAIL", tag, name, detail))
    return ok


print("=" * 132)
print("M54 R7 — N6 最小實現（帶 ℕ 計數器之 44-key 機器）＋ 觀測等價（gauge 定理）")
print("=" * 132)

# ---------------------------------------------------------------- F1 cyclic schedule
memo = frozenset()
new_steps = 0
for n in range(500):
    k = KEYS[n % K]
    if k not in memo:
        new_steps += 1
    memo = memo | {k}
saturated_at = next(n for n in range(1, 500) if len(frozenset(KEYS[:n % K] if n < K else KEYS[:K])) == K)
chk("[F1]", "cyclic schedule：新內容步數 = 44；飽和步 = 44；其後 456 步零新內容",
    new_steps == 44 and saturated_at == K, "new = %d ; 飽和 @ %d ; |memo| = %d" % (new_steps, saturated_at, len(memo)))

# ---------------------------------------------------------------- F2 random schedules
rng = random.Random(20261231)
worst = 0
for _ in range(200):
    sched = [rng.randrange(K) for _ in range(300)]
    seen = set()
    first = 0
    for k in sched:
        if k not in seen:
            seen.add(k)
            first += 1
    worst = max(worst, first)
chk("[F2]", "200 個隨機 schedule（長 300）：first-occurrence ≤ 44（值集封頂）",
    worst <= K, "max first-occurrence = %d" % worst)

# ---------------------------------------------------------------- F3/F4 2-adic odometer
ok_per = True
ok_carry = True
for m in range(4, 11):
    mod = 2 ** m
    x = 0
    per = 0
    carries = 0
    seq = []
    while True:
        seq.append(x)
        y = (x + 1) % mod
        # trailing ones of x = carry chain length
        c = 0
        t = x
        while t & 1:
            c += 1
            t >>= 1
        carries += c
        x = y
        per += 1
        if x == 0:
            break
    ok_per &= (per == mod)
    ok_carry &= (carries == mod - 1)
chk("[F3]", "2-adic odometer mod 2^m（m = 4..10）：週期恰 = 2^m；總進位 = 2^m − 1",
    ok_per and ok_carry, "m=4..10 全部 exact")
# F4: 任何 m-bit 讀出（含 counter 本身）週期 = 2^m ⟹ 有限
m = 8
mod = 2 ** m
seen = {}
x = 0
steps = 0
while x not in seen:
    seen[x] = steps
    x = (x + 1) % mod
    steps += 1
pre, per = seen[x], steps - seen[x]
chk("[F4]", "odometer 之 m-bit 讀出（m=8）：preperiod = 0、週期 = 256 ⟹ 有限 ⟹ 週期",
    pre == 0 and per == 256, "pre = %d ; period = %d" % (pre, per))

# ---------------------------------------------------------------- F5 trilemma
# ① 無讀出：兩跑 counter 不同、memo trace 相同 ⟹ counter 唔可觀測
def run_ext(sched, steps, start_n=0):
    memo = frozenset()
    n = start_n
    trace = []
    for _ in range(steps):
        k = KEYS[sched(n)]
        memo = memo | {k}
        trace.append(frozenset(memo))
        n += 1
    return trace


t1 = run_ext(lambda n: n % K, 50, start_n=0)
memo = frozenset()
t2 = []
for n in range(50, 100):
    memo = memo | {KEYS[n % K]}
    t2.append(frozenset(memo))
# 兩跑 counter 相差 50；飽和（第 44 步之後）memo trace 恆定 ⟹ 尾部逐位相同
sat1, sat2 = sorted(t1[K - 1]), sorted(t2[K - 1])
tail_same = sat1 == sat2 and all(sorted(a) == sorted(b) for a, b in zip(t1[K - 1:], t2[K - 1:]))
# memo 唔決定 n：同一 memo 對應多個 counter 值（飽和段）
memo_of = {}
noninject = False
for idx, (mm, nn) in enumerate(zip(t1, range(50))):
    key = tuple(sorted(mm))
    if key in memo_of and memo_of[key] != nn:
        noninject = True
        break
    memo_of[key] = nn
chk("[F5.1]", "無讀出 ⟹ gauge：飽和後 memotrace 相同（counter 差 50 不可分）＋ memo 唔決定 n",
    tail_same and noninject, "tail identical = %s ; memo ↛ n (non-injective) = %s" % (tail_same, noninject))

# ② 加讀出：加「counter 之最低位」作觀測 ⟹ 兩跑即分（觀測差異出現）
def obs_with_bit(trace_len, start_n):
    out = []
    for i in range(trace_len):
        out.append((start_n + i) % 2)
    return out


bit_a, bit_b = obs_with_bit(50, 0), obs_with_bit(50, 1)      # counter 差 1（奇偶不同）⟹ mod 2 讀出即分
chk("[F5.2]", "加讀出（counter mod 2）⟹ 兩跑即刻分開（出現可觀測差異 ⟹ 新 primitive）",
    bit_a != bit_b, "observably different = %s" % (bit_a != bit_b))

# ③ 非確定：A1/A8 禁（唯讀引用 R1 G5）—— 不屬可算項，記 claim
RESULTS.append({"tag": "[F5.3]", "name": "非確定逃路 ⟹ A1/A8 禁（R1 G5 已證多值後門被拒；唯讀引用）",
                "ok": None, "detail": "claim：非確定性已封"})
print("[CLAIM] [F5.3] 非確定性逃路：A1/A8 明禁（R1 G5 已證多值後門被拒）；屬唯讀引用，非本輪計算")

# ---------------------------------------------------------------- F6 state growth vs content
states = set()
contents = set()
memo = frozenset()
for n in range(500):
    states.add((memo, n))
    contents.add(memo)
    memo = memo | {KEYS[n % K]}
states.add((memo, 500))
contents.add(memo)
chk("[F6]", "500 步：相異狀態 501（計數器逐值不同），相異 memo 內容 ≤ 45（飽和後不變）",
    len(states) == 501 and len(contents) <= 45,
    "states = %d ; contents = %d" % (len(states), len(contents)))

# ---------------------------------------------------------------- 總結
TOT = sum(1 for r in RESULTS if r["ok"] is True)
FAI = sum(1 for r in RESULTS if r["ok"] is False)
CLM = sum(1 for r in RESULTS if r["ok"] is None)
print("\n" + "=" * 132)
print("結論：")
print("  ① N6 最小實現 = (memo ⊆ 44 keys, n ∈ ℕ)，step 只係把 schedule σ(n) 餵入 memo")
print("  ② 無讀出 ⟹ counter 由 memo trace 因式分解 ⟹ gauge（F5.1）⟹ 公理觀測上恆真")
print("  ③ 加讀出 ⟹ 新觀測（F5.2）⟹ 新 primitive（超出 M54 範圍，須另行註冊＋可證偽檢定）")
print("  ④ 非確定 ⟹ A1/A8 禁（F5.3）")
print("  ⟹ T-M54″：N6 型公理三難 —— 要麼 gauge（空）、要麼新 primitive（新物理）、要麼違 A1/A8")
print("=" * 132)
print("RESULT: %d/%d PASS  (%d FAIL, %d claims excluded)" % (TOT, TOT + FAI, FAI, CLM))
print("=" * 132)

with open(os.path.join(DATA, "08_n6_minimal_realization.json"), "w", encoding="utf-8") as fh:
    json.dump({"pass": TOT, "fail": FAI, "claims": CLM, "checks": RESULTS,
               "K": K, "cyclic_new_steps": new_steps, "random_max_first_occurrence": worst,
               "odometer_period_m8": per, "states_500": len(states), "contents_500": len(contents),
               "trilemma": ["gauge", "new primitive", "violates A1/A8"]},
              fh, ensure_ascii=False, indent=1)
print("saved: data/08_n6_minimal_realization.json")
sys.exit(0 if FAI == 0 else 1)
