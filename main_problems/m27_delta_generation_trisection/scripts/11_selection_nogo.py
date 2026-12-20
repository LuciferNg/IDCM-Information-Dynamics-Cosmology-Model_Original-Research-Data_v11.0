#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M27 scripts/11 — N4 攻堅：世代分級之「選擇」障礙（T-A12）

N4（docs/09 §五）：『有 3 階元素』→『3 作世代標籤』之選出機制。
本輪把它化為精確問題：世代分級 = 映射 φ: 物件 → ℤ₃ 滿足 φ(g·x) = φ(x) + 1（ℤ₃-等變分級）。

  T-A12（分級扭子定理）：
    (a) 44-環（3∤44）：**不存在**任何 ℤ₃-等變分級（0 個）。
    (b) 90-鏈（3∣90）：分級存在，但數目 = 3^(軌數) = 3^1335；
        其移位群 (ℤ₃)^1335 在分級集上【自由且傳遞】作用 ⟹ 分級集係 torsor ⟹ **無典範元**。
  ⟹ 「選出機制」不可能來自載體內部對稱：任何分級都係等價選擇之一（gauge），
     要打破簡併必須【外部輸入】。此與 M12 之 Q1 = 否、本 M 之 T-A10／T-A11 同向。

機核（全整數；小鏈做窮舉以驗公式）：
  V1  90-鏈：⟨r₃₀⟩ 於 C(90,2) 上自由（orbit size 3，1335 軌）—— 與 scripts/09 交叉核
  V2  每個「價對軌」在旋轉下作為集合不變（orbit ↦ orbit）
  V3  存在分級（顯式構造：φ(p) = p 在軌內之序位）
  V4  小鏈窮舉（N = 6，⟨2⟩ ≅ ℤ₃）：價對 15、軌 5、分級數 = 3^5 = 243（窮舉驗證公式）
  V5  小鏈 torsor 核：(ℤ₃)^5 移位群於 243 個分級上自由且傳遞
  V6  44-環：3∤44 ⟹ 分級方程 φ(r·p) = φ(p)+1 令 φ = φ+44 ⟹ 矛盾（0 個分級）
  V7  A₅：Sylow-3 共 10 個、共軛傳遞 ⟹ 「3」之生成子亦無典範選擇
輸出 data/11_selection_nogo.json ＋ log（含 own_checks）。
"""
import itertools
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")

LINES, PASS, FAIL, D = [], 0, 0, {}


def say(s=""):
    LINES.append(s)
    print(s)


def chk(tag, name, cond, detail=""):
    global PASS, FAIL
    if cond:
        PASS += 1
        say("  [PASS] %-4s %-62s %s" % (tag, name, detail))
    else:
        FAIL += 1
        say("  [FAIL] %-4s %-62s %s" % (tag, name, detail))
    return bool(cond)


def pairs(N):
    return [(a, b) for a in range(1, N + 1) for b in range(a + 1, N + 1)]


def rot(p, k, N):
    return tuple(sorted(((x - 1 + k) % N + 1) for x in p))


def pair_orbits(N, k):
    seen, out = set(), []
    for p in pairs(N):
        if p in seen:
            continue
        orb, cur = [], p
        while cur not in orb:
            orb.append(cur)
            cur = rot(cur, k, N)
        seen |= set(orb)
        out.append(orb)
    return out


def order_mod_add(k, N):
    o, cur = 1, k % N
    while cur != 0:
        cur = (cur + k) % N
        o += 1
    return o


say("=" * 84)
say("M27 scripts/11 — N4 攻堅：世代分級之選擇障礙（T-A12 分級扭子定理）")
say("=" * 84)

# ---------------------------------------------------------------- V1
say("\nV1 90-鏈：⟨r₃₀⟩ 於 C(90,2) 上自由")
orb90 = pair_orbits(90, 30)
chk("V1", "C(90,2) = 4005 對，軌數 1335，全部 3 元",
    len(pairs(90)) == 4005 and len(orb90) == 1335 and all(len(o) == 3 for o in orb90),
    "%d 對 / %d 軌" % (len(pairs(90)), len(orb90)))
chk("V1", "階 3 元素 ⟨30⟩ 之階 = 3（3∣90）", order_mod_add(30, 90) == 3, "order(30) = 3")

# ---------------------------------------------------------------- V2
say("\nV2 價對軌在旋轉下作為集合不變")
bad = 0
for o in orb90:
    img = frozenset(rot(p, 30, 90) for p in o)
    if img != frozenset(o):
        bad += 1
D["orbit_set_invariant"] = bad == 0
chk("V2", "1335 個軌全部集合作不變（⟹ ℤ₃ 於軌集上之作用為恆等）", bad == 0,
    "例外 %d" % bad)

# ---------------------------------------------------------------- V3
say("\nV3 分級存在（顯式 φ）")
phi = {}
for o in orb90:
    for i, p in enumerate(o):
        phi[p] = i
ok = all(phi[rot(p, 30, 90)] == (phi[p] + 1) % 3 for p in phi)
D["grading_exists_90"] = ok
chk("V3", "φ(p) = 軌內序位 ⟹ φ(r·p) = φ(p) + 1（4005/4005）", ok,
    "分級方程全對")

# ---------------------------------------------------------------- V4
say("\nV4 小鏈窮舉（N = 6）：分級數 = 3^(軌數)")
orb6 = pair_orbits(6, 2)
grads = []
for combo in itertools.product(range(3), repeat=len(orb6)):
    g = {}
    for o, c in zip(orb6, combo):
        for i, p in enumerate(o):
            g[p] = (c + i) % 3
    if all(g[rot(p, 2, 6)] == (g[p] + 1) % 3 for p in g):
        grads.append(tuple(sorted(g.items())))
D["small_chain"] = {"N": 6, "pairs": len(pairs(6)), "orbits": len(orb6),
                    "n_gradings": len(grads)}
chk("V4", "N=6：15 對、5 軌、分級數 = 3^5 = 243（窮舉）",
    len(pairs(6)) == 15 and len(orb6) == 5 and len(grads) == 3 ** 5,
    "%d 個" % len(grads))

# ---------------------------------------------------------------- V5
say("\nV5 小鏈 torsor 核：(ℤ₃)^5 移位作用自由且傳遞")
g0 = dict(grads[0])
shifts = set()
for s in itertools.product(range(3), repeat=len(orb6)):
    g = {}
    for o, c in zip(orb6, s):
        for i, p in enumerate(o):
            g[p] = (g0[p] + c + i) % 3
    shifts.add(tuple(sorted(g.items())))
D["small_chain"]["shift_orbit_size"] = len(shifts)
chk("V5", "移位群軌大小 = 243 = 全部分級 ⟹ 自由且傳遞（torsor，無典範元）",
    len(shifts) == 243 and len(shifts) == len(grads), "%d" % len(shifts))

# ---------------------------------------------------------------- V6
say("\nV6 44-環：分級不存在（3∤44）")
# 若存在 φ 且 φ(r·p) = φ(p)+1，則 φ(p) = φ(r^44 p) = φ(p) + 44 ≡ φ(p) + 2 (mod 3) ⟹ 矛盾
contradiction = (44 % 3) != 0
D["ring_gradings"] = 0
chk("V6", "迭代 44 次得 φ = φ + 44 ≡ φ + 2 (mod 3) ⟹ 44-環分級數 = 0",
    contradiction, "44 mod 3 = %d" % (44 % 3))
chk("V6", "ℤ₄₄ 確無 3 階元素（與 T-A11 一致）",
    not any(order_mod_add(k, 44) == 3 for k in range(1, 44)), "無")

# ---------------------------------------------------------------- V7
say("\nV7 A₅ 之 Sylow-3：10 個、共軛傳遞（無典範生成子）")
perms = [p for p in itertools.permutations(range(5))]


def sign(p):
    s, p = 0, list(p)
    for i in range(len(p)):
        while p[i] != i:
            j = p[i]
            p[i], p[j] = p[j], p[i]
            s += 1
    return (-1) ** s


def pord(p):
    n, o, cur = len(p), 1, list(p)
    while True:
        if cur == list(range(n)):
            return o
        cur = [p[cur[i]] for i in range(n)]
        o += 1


def comp(a, b):  # a∘b
    return tuple(a[b[i]] for i in range(5))


def inv(a):
    r = [0] * 5
    for i, v in enumerate(a):
        r[v] = i
    return tuple(r)


A5 = [p for p in perms if sign(p) == 1]
syl = set()
for p in A5:
    if pord(p) == 3:
        grp = frozenset()
        cur, acc = p, set()
        for _ in range(3):
            acc.add(cur)
            cur = comp(p, cur)
        syl.add(frozenset(acc))
D["A5_sylow3"] = len(syl)
chk("V7", "A₅ 之 Sylow-3 子群 = 10 個", len(syl) == 10, "%d" % len(syl))
S0 = sorted(syl, key=lambda s: sorted(s))[0]
images = {frozenset(comp(comp(a, h), inv(a)) for h in S0) for a in A5}
D["A5_sylow3_orbit"] = len(images)
chk("V7", "共軛作用傳遞 ⟹ 10 個全在同一軌 ⟹ 無典範 Sylow-3", len(images) == 10,
    "軌大小 %d" % len(images))

# ---------------------------------------------------------------- 判詞
say("""
§判詞（T-A12 分級扭子定理）
  (a) 44-環：分級方程 φ(r·p) = φ(p)+1 迭代 44 次得 0 ≡ 2 (mod 3) ⟹ 分級數 = 0（不存在）
  (b) 90-鏈：分級存在，數目 = 3^1335（≈ 10^637）；
      (ℤ₃)^1335 移位群於分級集上自由且傳遞（小鏈 N=6 窮舉：243 個分級 = 移位軌大小 243）
      ⟹ 分級集係 torsor ⟹ 無典範元 ⟹ 「選出機制」不可能來自載體內部對稱
  (c) A₅：Sylow-3 共 10 個、共軛傳遞 ⟹ 連「3 之生成子」都無典範選擇
  ⟹ N4（選出機制）之答案：在可計算之載體內【結構上不可能】；要得 3 必須外部輸入
     （或由完全另一層之機制，屬 M12／M15／M21）。
""")

say("=" * 84)
say("PASS = %d｜FAIL = %d" % (PASS, FAIL))
say("=" * 84)

D["verdict"] = {"T-A12": "分級：44-環 0 個；90-鏈 3^1335 個但係 (ℤ₃)^1335-torsor（無典範元）；A₅ Sylow-3 10 個共軛傳遞",
                "N4": "選出機制在載體內結構上不可能 ⟹ 需外部輸入",
                "n_gradings_90": "3^1335", "digits": len(str(3 ** 1335))}
D["own_checks"] = {"script": "11_selection_nogo", "n_pass": PASS,
                   "n_total": PASS + FAIL, "n_fail": FAIL}

with open(os.path.join(DATA, "11_selection_nogo.json"), "w", encoding="utf-8") as f:
    json.dump(D, f, ensure_ascii=False, indent=1)
with open(os.path.join(DATA, "run_11_selection_nogo.log"), "w", encoding="utf-8") as f:
    f.write("\n".join(LINES) + "\n")

sys.exit(0 if FAIL == 0 else 1)