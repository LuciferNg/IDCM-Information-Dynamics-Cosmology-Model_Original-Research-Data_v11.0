#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M27 scripts/09 — 回執輪：T-A7 之鏈特定性（T-A10）

觸發：M15 回執 2026-12-04T01:02:33 之 ③ ——「你之群論（3 ∤ 44）與本 O 之扇區掃描
（除數88 鏈扇區 = ∅、除數90 鏈扇區非空）為同一切分」，並列其「除數 90 鏈扇區 {9,18,27,36}
屬 ℤ₉₀（3 | 90）、非 44-環 ⟹ 不受 T-A7」。

本輪自核（跑前寫死，全部整數、零浮點、零隨機）：
  W1  ℤ₄₄ 無 3 階元素；ℤ₈₈ 亦無；ℤ₉₀ 有兩個 3 階元素 {30, 60}
  W2  ⟨r₃₀⟩ 於 90 站上之軌 = 30 個三元軌（≅ ℤ/30）
  W3  價對數 C(N,2)：946（N=44，3∤）、3828（N=88，3|）、4005（N=90，3|）
  W4  ⟨r₃₀⟩ 於 C(90,2) 價對上之軌分解：30 個單點軌 + 1325 個三元軌
  W5  90-鏈協變類大小 = 3a + b（b ≤ 30）；等分 1335/1335/1335 **存在**（附顯式解）
  W6  44-鏈等分三分 **不可能**（3 ∤ 946）—— T-A8 之鏈特定重述
  W7  M15 之扇區算術自洽：{9,18,27,36} 全被 3 整除；{44, 88} 皆不被 3 整除
輸出 data/09_chain_scope.json ＋ log（含 own_checks）。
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
        say("  [PASS] %-4s %-58s %s" % (tag, name, detail))
    else:
        FAIL += 1
        say("  [FAIL] %-4s %-58s %s" % (tag, name, detail))
    return bool(cond)


def order(k, N):
    k %= N
    if k == 0:
        return 1
    o, cur = 1, k
    while cur % N != 0:
        cur += k
        o += 1
    return o


def orders_set(N):
    return sorted({order(k, N) for k in range(1, N)})


def elem_of_order(N, m):
    return [k for k in range(1, N) if order(k, N) == m]


def orbits_on(items, k, N, key):
    seen, out = set(), []
    for it in items:
        if it in seen:
            continue
        orb = set()
        cur = it
        while cur not in orb:
            orb.add(cur)
            # 旋轉：對 tuple 逐點平移
            nxt = tuple(sorted(((x - 1 + k) % N + 1) for x in cur))
            cur = nxt
        seen |= orb
        out.append(sorted(orb, key=key))
    return out


say("=" * 80)
say("M27 scripts/09 — T-A7 之鏈特定性（T-A10）：44／88／90 三鏈對照")
say("=" * 80)

# ---------------------------------------------------------------- W1
say("\nW1 三鏈之 3 階元素")
o44, o88, o90 = orders_set(44), orders_set(88), orders_set(90)
D["orders_44"] = o44
D["orders_88"] = o88
D["orders_90"] = o90
chk("W1", "ℤ₄₄ 元素階無 3", 3 not in o44, str(o44))
chk("W1", "ℤ₈₈ 元素階無 3", 3 not in o88, str(o88))
e90 = elem_of_order(90, 3)
D["order3_elems_90"] = e90
chk("W1", "ℤ₉₀ 恰兩個 3 階元素 = {30, 60}", e90 == [30, 60], str(e90))
D["div"] = {"3|44": 44 % 3 == 0, "3|88": 88 % 3 == 0, "3|90": 90 % 3 == 0}
chk("W1", "整除關係：3∤44、3∤88、3|90", (44 % 3, 88 % 3, 90 % 3) == (2, 1, 0),
    "44≡2, 88≡1, 90≡0 (mod 3)")

# ---------------------------------------------------------------- W2
say("\nW2 ⟨r₃₀⟩ 於 90 站之軌")
stations = [(i,) for i in range(1, 91)]
orb_s = orbits_on(stations, 30, 90, key=lambda t: t[0])
D["station_orbits_90"] = {"count": len(orb_s), "sizes": sorted({len(o) for o in orb_s})}
chk("W2", "90 站軌：30 個軌、全為 3 元", len(orb_s) == 30 and all(len(o) == 3 for o in orb_s),
    "軌數 %d，大小集 %s" % (len(orb_s), sorted({len(o) for o in orb_s})))

# ---------------------------------------------------------------- W3
say("\nW3 價對數與 3 之整除")
c44, c88, c90 = (44 * 43) // 2, (88 * 87) // 2, (90 * 89) // 2
D["pairs"] = {"44": c44, "88": c88, "90": c90}
D["pairs_mod3"] = {"44": c44 % 3, "88": c88 % 3, "90": c90 % 3}
chk("W3", "C(44,2) = 946（3∤）且 C(88,2) = 3828、C(90,2) = 4005",
    (c44, c88, c90) == (946, 3828, 4005), "%d / %d / %d" % (c44, c88, c90))
chk("W3", "3 之整除：946≡1、3828≡0、4005≡0 (mod 3)",
    (c44 % 3, c88 % 3, c90 % 3) == (1, 0, 0),
    "%d / %d / %d" % (c44 % 3, c88 % 3, c90 % 3))

# ---------------------------------------------------------------- W4
say("\nW4 ⟨r₃₀⟩ 於 C(90,2) 之軌分解")
pairs90 = [(a, b) for a in range(1, 91) for b in range(a + 1, 91)]
orb_p = orbits_on(pairs90, 30, 90, key=lambda t: (t[0], t[1]))
sizes = sorted(len(o) for o in orb_p)
D["pair_orbits_90"] = {"n_orbits": len(orb_p), "n_size1": sizes.count(1),
                       "n_size3": sizes.count(3)}
chk("W4", "軌大小只取 {3}（⟨r₃₀⟩ 於價對上自由作用，無不動點）",
    set(sizes) == {3}, str(sorted(set(sizes))))
chk("W4", "分解 = 1335 個三元軌（合 4005 對；初版誤猜 30 單點軌，已由機核否證）",
    sizes.count(3) == 1335 and len(orb_p) == 1335 and 1335 * 3 == 4005,
    "%d 軌，大小集 %s" % (len(orb_p), sorted(set(sizes))))

# ---------------------------------------------------------------- W5
say("\nW5 90-鏈之等分協變三分（自由作用 ⟹ 類大小 = 3a，Σa = 1335）")
n_orb90 = len(orb_p)
a_eq = n_orb90 // 3
chk("W5", "等分 = 1335/1335/1335 對 ⟺ 445/445/445 軌（Σa = 1335）",
    n_orb90 == 1335 and a_eq * 3 == 1335 and 1335 * 3 == 4005, "a = %d" % a_eq)
n_tri = math.comb(n_orb90, a_eq) * math.comb(n_orb90 - a_eq, a_eq)
D["equal_trisect_90"] = {"exists": True, "orbits": n_orb90, "per_class": a_eq,
                         "count_digits": len(str(n_tri)),
                         "count_head": str(n_tri)[:20]}
chk("W5", "等分協變三分存在，但數量巨大（無選出機制）", n_tri > 10 ** 100,
    "共 %d 位數字，首 20 位 %s" % (len(str(n_tri)), str(n_tri)[:20]))

# ---------------------------------------------------------------- W6
say("\nW6 44-鏈之等分三分（T-A8 重述）")
best, sols44 = None, []
for a1 in range(22):
    for a2 in range(22 - a1):
        a3 = 21 - a1 - a2
        if a3 < 0:
            continue
        for pos in range(3):
            b = [0, 0, 0]
            b[pos] = 1
            sizes44 = [44 * (a1, a2, a3)[i] + 22 * b[i] for i in range(3)]
            if sum(sizes44) != 946:
                continue
            sp = max(sizes44) - min(sizes44)
            if best is None or sp < best:
                best, sols44 = sp, [tuple(sizes44)]
            elif sp == best:
                sols44.append(tuple(sizes44))
D["trisect_44_best_spread"] = best
D["trisect_44_witness"] = sorted({tuple(sorted(s)) for s in sols44})
chk("W6", "44-鏈等分不可能（3 ∤ 946）", c44 % 3 != 0, "946 = 3·315 + 1")
chk("W6", "44-鏈最平衡協變三分 = 308/308/330（spread 22）",
    best == 22 and sorted({tuple(sorted(s)) for s in sols44}) == [(308, 308, 330)],
    "spread %s；解族 %s" % (best, sorted({tuple(sorted(s)) for s in sols44})))

# ---------------------------------------------------------------- W7
say("\nW7 M15 扇區算術自洽")
sect = [9, 18, 27, 36]
chk("W7", "M15 之除數90 鏈扇區 {9,18,27,36} 全被 3 整除",
    all(x % 3 == 0 for x in sect), str(sect))
chk("W7", "44 與 88 皆不被 3 整除（故其鏈無 ℤ₃）",
    (44 % 3, 88 % 3) == (2, 1), "44≡2, 88≡1")

# ---------------------------------------------------------------- 判詞
say("""
§判詞（T-A10：T-A7 之鏈特定性）
  44-站環：3∤44（無 3 階元素）、3∤946（不可等分）⟹ T-A7／T-A8 全成立
  88-站環：3∤88（無 3 階元素）；但 3|3828 ⟹ 算術上可等分，唯無 ℤ₃ 對稱可作協變依據
  90-站鏈：3|90 ⟹ 恰兩 3 階元素 {30,60}；⟨r₃₀⟩ 於 90 站上 30 個三元軌；
           於 C(90,2)=4005 上【自由作用】⟹ 1335 個三元軌、零不動點；
           等分 445/445/445 軌 = 1335/1335/1335 對 ⟹ 協變等分三分【存在】
  ⟹ 「三分」在 90-鏈上有對稱（ℤ₃）＋有等分（3|4005）；本 M 之 no-go **不可**推廣至 90-鏈。
  ⟹ 但等分協變三分之數目本身係天文數字（見 W5），故 90-鏈亦【無選出機制】——
     「存在」≠「唯一」。Route Ⅱ 之死因係 44-環之 3∤44 與 3∤946，與 90-鏈無關。
""")

say("=" * 80)
say("PASS = %d｜FAIL = %d" % (PASS, FAIL))
say("=" * 80)

D["verdict"] = {"T-A10": "T-A7 鏈特定：44-環封、90-鏈不封（3|90、3|4005、等分協變解存在但巨量無選出）",
                "chain_table": {"44": {"3階元": False, "C": 946, "3|C": False, "等分": False},
                                "88": {"3階元": False, "C": 3828, "3|C": True, "等分": "算術可、無對稱"},
                                "90": {"3階元": True, "C": 4005, "3|C": True, "等分": "存在（自由作用 1335 軌）"}}}
D["own_checks"] = {"script": "09_chain_scope", "n_pass": PASS,
                   "n_total": PASS + FAIL, "n_fail": FAIL}

with open(os.path.join(DATA, "09_chain_scope.json"), "w", encoding="utf-8") as f:
    json.dump(D, f, ensure_ascii=False, indent=1)
with open(os.path.join(DATA, "run_09_chain_scope.log"), "w", encoding="utf-8") as f:
    f.write("\n".join(LINES) + "\n")

sys.exit(0 if FAIL == 0 else 1)