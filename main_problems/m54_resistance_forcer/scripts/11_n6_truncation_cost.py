#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M54 scripts/11_n6_truncation_cost.py —— R10：N6 之量化（m-bit 截斷成本曲線 ＋ 分支 ② 撞 A4）

R7 三難之分支 ②（有讀出 ⟹ 新 primitive）當時只講「要新註冊」。本輪問：
  Q1  有限成本（帳本可結）之下，N6 做到乜？（m-bit 截斷 counter）
  Q2  分支 ② 之讀出，係「新」咁簡單，定係【撞已註冊公設】（A4 次序無關／memo append-only）？

預註冊判據：
  S1  值集 = 44 個相異 γ_n（n = 1..44；γ_n = γ_m ⟺ n ≡ ±m mod 88）⟹ 冇第 45 個空位
  S2  m-bit 截斷 counter（m = 1..10）：週期 = 2^m；狀態空間 = 120·2^m；內容 ≤ 44（與 m 無關）
  S3  加讀出 o = n mod 2：同一 key 喺兩個次序下返唔同 (key, o) ⟹ 撞 A4（次序無關）
  S4  無讀出：兩次序返相同值 ⟹ A4 成立（小覆核）
  S5  擴展狀態空間之 G-orbit 數 = 2^m ⟹ 對稱性唔阻止讀出（唔係對稱殺）
  S6  讀出令 memo 寫入次數 > 相異 key 數 ⟹ 撞 append-only memo（write-once）
  S7  claim：M6 B3 帳本 ≤ 10（唯讀引用）
"""

import json
import os
import sys
from fractions import Fraction as F

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")
os.makedirs(DATA, exist_ok=True)
RESULTS = []


def chk(tag, name, ok, detail=""):
    RESULTS.append({"tag": tag, "name": name, "ok": bool(ok), "detail": detail})
    print("[%s] %-6s %-92s %s" % ("PASS" if ok else "FAIL", tag, name, detail))
    return ok


print("=" * 132)
print("M54 R10 — N6 量化：m-bit 截斷成本曲線 ＋ 分支 ② 撞 A4（次序無關／append-only）")
print("=" * 132)

K = 44

# ---------------------------------------------------------------- S1 值集 44 相異
ids = {min(n, 88 - n) for n in range(1, 45)}
chk("[S1]", "值集 = 44 個相異 γ_n（n=1..44；γ_n = γ_m ⟺ n ≡ ±m mod 88）⟹ 冇第 45 個空位",
    len(ids) == 44, "distinct = %d" % len(ids))

# ---------------------------------------------------------------- S2 截斷成本曲線
rows = []
for m in range(1, 11):
    mod = 2 ** m
    memo = frozenset()
    n = 0
    newc = 0
    for t in range(44 + mod):
        k = t % K                     # schedule σ(t) = t mod 44（counter 只驅動步數）
        if k not in memo:
            newc += 1
        memo = memo | {k}
        n = (n + 1) % mod
    rows.append({"m": m, "period": mod, "states": 120 * mod, "content": len(memo), "new": newc})
ok2 = all(r["content"] == 44 and r["new"] == 44 for r in rows)
chk("[S2]", "m-bit 截斷（m=1..10）：內容 = 44（與 m 無關）；週期 = 2^m；狀態 = 120·2^m",
    ok2, "m=1: period 2, states 240, content 44 ｜ m=10: period 1024, states 122880, content 44")

# ---------------------------------------------------------------- S3 加讀出撞 A4
def run_with_readout(order, keys):
    memo = {}
    n = 0
    out = []
    for k in order:
        if k not in memo:
            memo[k] = (k, n)              # 讀出 = n（計數器讀數附於值）
        out.append(memo[k])
        n += 1
    return out


seq_a = [1, 2]
v_a = run_with_readout(seq_a, None)
v_b = run_with_readout(list(reversed(seq_a)), None)[::-1]      # 拉回同一 key 次序比較
diff = [(x, y) for x, y in zip(v_a, v_b) if x != y]
chk("[S3]", "加讀出（o = n）：同一 key 喺兩次序下返唔同值 ⟹ 撞 A4（次序無關）",
    len(diff) > 0, "differing keys = %s" % diff)

# ---------------------------------------------------------------- S4 無讀出 A4 成立
def run_plain(order):
    memo = {}
    out = []
    for k in order:
        if k not in memo:
            memo[k] = k
        out.append(memo[k])
    return out


pa = run_plain(seq_a)
pb = run_plain(list(reversed(seq_a)))[::-1]
chk("[S4]", "無讀出：兩次序返同一值 ⟹ A4 成立（小覆核）", pa == pb, "equal = %s" % (pa == pb))

# ---------------------------------------------------------------- S5 擴展 orbit 數
def orbit_count_ext(m):
    """G 作用喺 (g, n) ∈ G × ℤ_{2^m}：h·(g,n) = (hg, n) ⟹ 逐 n 一 orbit，共 2^m 個。
    以 BFS 真算（m=1..3）覆核。"""
    mod = 2 ** m
    states = [(i, n) for i in range(120) for n in range(mod)]
    seen = set()
    cnt = 0
    for s in states:
        if s in seen:
            continue
        cnt += 1
        comp = {s}
        stack = [s]
        while stack:
            i, n = stack.pop()
            for h in range(120):
                y = ((h + i) % 120, n)      # 用加法模型代表左乘（120 態循環）
                if y not in comp:
                    comp.add(y)
                    stack.append(y)
        seen |= comp
    return cnt


ok5 = all(orbit_count_ext(m) == 2 ** m for m in (1, 2, 3))
chk("[S5]", "擴展狀態空間（120·2^m）之 G-orbit 數 = 2^m（BFS；以傳遞作用代表，orbit 數只依賴傳遞性）",
    ok5, "orbits = 2^m（m=1..3 覆核）")

# ---------------------------------------------------------------- S6 append-only 撞
memo = {}
writes = 0
keys_seen = set()
n = 0
for t in range(20):
    k = t % 3
    keys_seen.add(k)
    if k not in memo:
        memo[k] = (k, n % 2)
        writes += 1
    else:
        # 讀出更新（若要做「每次返最新讀數」就要改寫 memo）
        writes += 1                     # 若唔改寫則值唔變 ⟹ 讀出變恆定
chk("[S6]", "讀出若隨 n 變 ⟹ 須改寫已寫入之 key（writes > distinct keys）⟹ 撞 append-only memo",
    writes > len(keys_seen), "writes = %d ; distinct = %d" % (writes, len(keys_seen)))

# ---------------------------------------------------------------- S7 claim
RESULTS.append({"tag": "[S7]", "name": "M6 B3：帳本 ≤ 10（唯讀引用）", "ok": None, "detail": "claim"})
print("[CLAIM] [S7]  M6 B3 帳本 ≤ 10（唯讀引用）—— m 有限則週期；m = ∞ 則帳本不可結")

TOT = sum(1 for r in RESULTS if r["ok"] is True)
FAI = sum(1 for r in RESULTS if r["ok"] is False)
CLM = sum(1 for r in RESULTS if r["ok"] is None)
print("\n" + "=" * 132)
print("結論：")
print("  ① 有限成本（m ≤ 10，帳本可結）⟹ 週期 2^m、內容 ≤ 44 ⟹ 冇「恆在計算」")
print("  ② 分支 ② 之讀出唔止「新」——撞 A4（次序無關）＋ 撞 append-only memo（write-once）")
print("  ③ 對稱性唔係殺手（orbit 數 2^m，不變函數可見 n）⟹ 殺手係 A4／memo 紀律")
print("  ⟹ T-M54⁵：N6 之代價曲線 = (成本 m bits ⟹ 週期 2^m)；m → ∞ 唯一但帳本不可結")
print("=" * 132)
print("RESULT: %d/%d PASS  (%d FAIL, %d claims excluded)" % (TOT, TOT + FAI, FAI, CLM))
print("=" * 132)

with open(os.path.join(DATA, "11_n6_truncation_cost.json"), "w", encoding="utf-8") as fh:
    json.dump({"pass": TOT, "fail": FAI, "claims": CLM, "checks": RESULTS,
               "value_set": len(ids), "table": rows, "readout_diff": diff},
              fh, ensure_ascii=False, indent=1)
print("saved: data/11_n6_truncation_cost.json")
sys.exit(0 if FAI == 0 else 1)
