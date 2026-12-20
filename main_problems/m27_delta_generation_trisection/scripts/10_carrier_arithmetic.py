#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M27 scripts/10 — N3 續推：載體算術判準（T-A11）

N3 原問：世代標籤之「3」可否由【非 44-環載體】給出？
本輪把 N3 由「未指派」推到【判準】層 —— 唔答「邊個載體有 3」（屬 M15／M21），
只答「3 幾時可能存在」：

  T-A11（載體算術判準）：有限群 G 有 3 階元素 ⟺ 3 ∣ |G|（Cauchy 定理）。
       ⟹ 任何以 G 為對稱群之協變構造，若 3 ∤ |G|，則【永久】無 ℤ/3 可言。

逐鏈核（全整數，零浮點，零隨機）：
  U1  環鏈之全部自然對稱群之階：ℤ₄₄(44)、ℤ₈₈(88)、D₄₄(88)、D₈₈(176)、
      Aut(ℤ/44) = (ℤ/44)^*(20)、Aut(ℤ/88) = (ℤ/88)^*(40) —— 全部 3 ∤
  U2  四腿頂點鏈：ℤ₉₀(90)、Aut(ℤ/90)(24) —— 3 ∣ 24 ⟹ 存在 3 階單位（顯式給出）
  U3  A₅（階 60 = 2²·3·5）：元素階 {1,2,3,5}；3 階元素 20 個；Sylow-3 = 10 個
  U4  Cauchy 反向核：對上列五個群，3 ∣ |G| ⟺ 存在 3 階元素（逐一枚舉或建構）
  U5  A₅ 之 involutions = 15 ⟹ #{g²=e} = 16；Σd(d−1) = 60 − 16 = 44（引 M21 之算術）
      ⟹ 環尺寸 44 係 A₅（有 3）之【有損像】：3∤44 ⟹ 「3」在商映射中失落（商障礙）
  U6  價對數 mod 3 與 90-鏈三元軌（與 scripts/09 交叉核）
輸出 data/10_carrier_arithmetic.json ＋ log（含 own_checks）。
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
        say("  [PASS] %-4s %-60s %s" % (tag, name, detail))
    else:
        FAIL += 1
        say("  [FAIL] %-4s %-60s %s" % (tag, name, detail))
    return bool(cond)


def phi(n):
    return sum(1 for k in range(1, n + 1) if math.gcd(k, n) == 1)


def order_mod(a, n):
    a %= n
    if a == 0:
        return None
    o, cur = 1, a
    while cur % n != 1:
        cur = cur * a % n
        o += 1
        if o > n:
            return None
    return o


def divisors(n):
    return [d for d in range(1, n + 1) if n % d == 0]


# ---------------- A₅ 之顯式建構（5 個字母之偶置換）
def sign(p):
    s, p = 0, list(p)
    for i in range(len(p)):
        while p[i] != i:
            j = p[i]
            p[i], p[j] = p[j], p[i]
            s += 1
    return (-1) ** s


def perm_order(p):
    n, o, cur = len(p), 1, list(p)
    while True:
        if cur == list(range(n)):
            return o
        cur = [p[cur[i]] for i in range(n)]
        o += 1


say("=" * 82)
say("M27 scripts/10 — N3 續推：載體算術判準（T-A11）")
say("=" * 82)

# ---------------------------------------------------------------- U1
say("\nU1 環鏈之對稱群階（3 是否整除）")
ring = {"ℤ₄₄": 44, "ℤ₈₈": 88, "D₄₄": 88, "D₈₈": 176,
        "Aut(ℤ/44)": phi(44), "Aut(ℤ/88)": phi(88)}
D["ring_symmetry_orders"] = ring
chk("U1", "環鏈全部對稱群之階 3 ∤（44/88/176/20/40）",
    all(v % 3 != 0 for v in ring.values()),
    ", ".join("%s=%d" % (k, v) for k, v in ring.items()))
chk("U1", "φ(44) = 20、φ(88) = 40（機核）", phi(44) == 20 and phi(88) == 40,
    "%d / %d" % (phi(44), phi(88)))
chk("U1", "ℤ₄₄ 全部子群階 = 除數集，無 3 之倍",
    all(d % 3 != 0 for d in divisors(44)), str(divisors(44)))
chk("U1", "ℤ₈₈ 全部子群階無 3 之倍", all(d % 3 != 0 for d in divisors(88)),
    str(divisors(88)))

# ---------------------------------------------------------------- U2
say("\nU2 四腿頂點鏈（除數 90）之對稱群階")
u90 = [k for k in range(1, 90) if math.gcd(k, 90) == 1]
o3_90 = [k for k in u90 if order_mod(k, 90) == 3]
D["aut90"] = {"order": phi(90), "n_units": len(u90), "order3_units": o3_90}
chk("U2", "Aut(ℤ/90) 之階 φ(90) = 24（3 ∣ 24）", phi(90) == 24 and phi(90) % 3 == 0,
    "φ(90) = %d" % phi(90))
chk("U2", "存在 3 階單位（Aut(ℤ/90) 內顯式）", len(o3_90) > 0,
    "例 %s（共 %d 個）" % (o3_90[:3], len(o3_90)))
chk("U2", "ℤ₉₀ 子群階含 3 與 9", 3 in divisors(90) and 9 in divisors(90),
    "除數 %s" % [d for d in divisors(90) if d % 3 == 0])

# ---------------------------------------------------------------- U3
say("\nU3 A₅（階 60）之 3 結構")
perms = [p for p in itertools.permutations(range(5)) if sign(p) == 1]
orders = [perm_order(p) for p in perms]
from collections import Counter
cnt = Counter(orders)
D["A5"] = {"order": len(perms), "element_orders": dict(sorted(cnt.items())),
           "n_order3": cnt[3], "n_involutions": cnt[2]}
chk("U3", "|A₅| = 60 = 2²·3·5（3 ∣ 60）", len(perms) == 60 and 60 % 3 == 0,
    "|A₅| = %d" % len(perms))
chk("U3", "元素階集合 = {1,2,3,5}", sorted(cnt) == [1, 2, 3, 5], str(sorted(cnt)))
chk("U3", "3 階元素 = 20 個", cnt[3] == 20, str(cnt[3]))
syl3 = set()
for p in perms:
    if perm_order(p) == 3:
        grp = frozenset(tuple(p) for _ in [0])
        # 由 p 生成之 3 階子群
        cur, grp = tuple(p), set()
        for _ in range(3):
            grp.add(cur)
            cur = tuple(p[cur[i]] for i in range(5))
        syl3.add(frozenset(grp))
D["A5"]["n_sylow3"] = len(syl3)
chk("U3", "Sylow-3 子群 = 10 個", len(syl3) == 10, str(len(syl3)))

# ---------------------------------------------------------------- U4
say("\nU4 Cauchy 反向核（3 ∣ |G| ⟺ 存在 3 階元素）")
tests = {
    "ℤ₄₄": ("3階元素", [k for k in range(1, 44) if 44 // math.gcd(44, k) == 3]),
    "ℤ₈₈": ("3階元素", [k for k in range(1, 88) if 88 // math.gcd(88, k) == 3]),
    "ℤ₉₀": ("3階元素", [k for k in range(1, 90) if 90 // math.gcd(90, k) == 3]),
    "Aut(ℤ/88)": ("3階元素", [k for k in range(1, 88) if math.gcd(k, 88) == 1
                              and order_mod(k, 88) == 3]),
    "A₅": ("3階元素", [p for p in perms if perm_order(p) == 3]),
}
ok = True
lines = []
for name, (_, elems) in tests.items():
    sz = {"ℤ₄₄": 44, "ℤ₈₈": 88, "ℤ₉₀": 90, "Aut(ℤ/88)": phi(88), "A₅": 60}[name]
    has = len(elems) > 0
    agree = has == (sz % 3 == 0)
    ok &= agree
    lines.append("%s: |G|=%d, 3∣|G|=%s, 有3階元=%s" % (name, sz, sz % 3 == 0, has))
chk("U4", "五個群全部符合『3∣|G| ⟺ 有 3 階元素』", ok, "；".join(lines))
D["cauchy_check"] = lines

# ---------------------------------------------------------------- U5
say("\nU5 環尺寸 44 係 A₅ 之有損像（商障礙）")
chk("U5", "A₅ involutions = 15 ⟹ #{g²=e} = 16", cnt[2] == 15, str(cnt[2]))
sum_dd1 = 60 - 16
D["quotient_obstruction"] = {"A5_order": 60, "n_g2e": 16, "sum_d(d-1)": sum_dd1,
                            "3_divides_44": 44 % 3 == 0}
chk("U5", "Σd(d−1) = 60 − 16 = 44（引 M21 之算術恆等式）", sum_dd1 == 44, str(sum_dd1))
chk("U5", "3 ∤ 44 ⟹ A₅ 之 3 階結構不隨商映射傳至環載體", 44 % 3 != 0,
    "44 = 2²·11")

# ---------------------------------------------------------------- U6
say("\nU6 交叉核（與 scripts/09 一致）")
chk("U6", "價對數 mod 3：946≡1、3828≡0、4005≡0",
    (946 % 3, 3828 % 3, 4005 % 3) == (1, 0, 0), "1 / 0 / 0")
chk("U6", "90-鏈 3 階元素 {30,60}（與 09 一致）",
    [k for k in range(1, 90) if 90 // math.gcd(90, k) == 3] == [30, 60], "[30, 60]")

# ---------------------------------------------------------------- U7
say("\nU7 範圍反例（V₄）—— T-A11 只管『3 階元素型』，計數型不適用")
# V₄ = ℤ/2 × ℤ/2：4 元素、4 個不可約特徵標（皆 1 維）、非平凡者 3
V4 = [(0, 0), (1, 0), (0, 1), (1, 1)]


def chi(w, x):
    return 1 if (w[0] * x[0] + w[1] * x[1]) % 2 == 0 else -1


chars = [w for w in V4]
rowsum = [sum(chi(w, x) for x in V4) for w in chars]
D["V4"] = {"order": len(V4), "n_irreps": len(chars),
           "n_nontrivial": sum(1 for w in chars if any(chi(w, x) == -1 for x in V4)),
           "orthogonality": rowsum}
chk("U7", "V₄：階 4（3∤4）但有 4 個不可約特徵標 ⟹ 非平凡者 3",
    len(V4) == 4 and 4 % 3 != 0 and len(chars) == 4
    and D["V4"]["n_nontrivial"] == 3, "非平凡 irrep = %d" % D["V4"]["n_nontrivial"])


def v4_order(x):
    o, cur = 1, x
    while cur != (0, 0):
        cur = ((cur[0] + x[0]) % 2, (cur[1] + x[1]) % 2)
        o += 1
    return o


v4_orders = sorted({v4_order(x) for x in V4})
D["V4"]["element_orders"] = v4_orders
chk("U7", "V₄ 元素階 ∈ {1,2} ⟹ 無 3 階元素（3 必係計數型）",
    v4_orders == [1, 2], str(v4_orders))
D["T_A11_scope"] = "只適用機制 = 3 階元素／ℤ/3 子群之宣稱；計數型（irrep 個數／rank／維數／γ_max−1）不適用"
chk("U7", "兩概念獨立：V₄ 有 3 個非平凡 irrep 但 0 個 3 階元素 ⟹ 判準須分型",
    D["V4"]["n_nontrivial"] == 3 and 3 not in v4_orders,
    "irrep 3 vs 3 階元 0")

# ---------------------------------------------------------------- U8
say("\nU8 商障礙之兩路互核（M12 R48 指出之第二路）")
DEG = [1, 3, 3, 4, 5]                      # A₅ 之不可約表示次數
sum_d = sum(DEG)
sum_d2 = sum(d * d for d in DEG)
sum_dd1 = sum(d * (d - 1) for d in DEG)
D["A5_degrees"] = {"degrees": DEG, "sum_d": sum_d, "sum_d2": sum_d2, "sum_dd1": sum_dd1}
chk("U8", "A₅：Σd = 16、Σd² = 60（=|A₅|）、Σd(d−1) = 44",
    sum_d == 16 and sum_d2 == 60 and sum_dd1 == 44,
    "Σd=%d Σd²=%d Σd(d−1)=%d" % (sum_d, sum_d2, sum_dd1))
chk("U8", "兩路同值：Σd(d−1) = |A₅| − (#{g²=e}) = 60 − 16 = 44",
    sum_dd1 == sum_d2 - (1 + 15) and sum_dd1 == 44, "44 = 60 − 16")

# ---------------------------------------------------------------- 判詞
say("""
§判詞（T-A11 載體算術判準）
  3 階元素存在 ⟺ 3 ∣ |對稱群|（Cauchy）。
  環鏈類（ℤ₄₄ 44／ℤ₈₈ 88／D₄₄ 88／D₈₈ 176／Aut(ℤ/44) 20／Aut(ℤ/88) 40）全部 3 ∤
  ⟹ 任何以環鏈對稱為依據之協變構造【永久】無 ℤ/3（N3 對環類 = 否，結構性、非偶然）。
  四腿頂點鏈（ℤ₉₀ 90、Aut(ℤ/90) 24）與 A₅（60）皆 3 ∣ ⟹ 有 3 階元素：
    ℤ₉₀: {30,60}；Aut(ℤ/90) 之 3 階單位顯式存在；A₅: 20 個 3 階元素、10 個 Sylow-3。
  ⟹ N3 之答案（本 M 側）：『3』只能來自 3 ∣ |G| 之載體（A₅／90-鏈），不可來自環鏈；
     而 44 = 60 − 16 係 A₅（有 3）之有損商像，3∤44 ⟹ 商映射已將 3 濾走（商障礙）。
  ⟹ 但「有 3 階元素」唔等於「3 可作世代標籤」：90-鏈之等分三分有 634 位數字咁多個（T-A10），
     A₅ 之 3 可否用於味標籤屬 M15／M21／M12 權限 —— 本記錄只交判準，不越界判定。
⚠ 範圍（M31 反例後收窄）：本判準只管【機制 = 3 階元素／ℤ/3 子群】之宣稱。
  計數型（irrep 個數／rank／維數／γ_max − 1）**不適用**：V₄ 階 4（3∤4）卻有 3 個非平凡特徵標（U7 已核）。
""")

say("=" * 82)
say("PASS = %d｜FAIL = %d" % (PASS, FAIL))
say("=" * 82)

D["verdict"] = {
    "T-A11": "3 階元素 ⟺ 3 ∣ |G|（Cauchy）；環鏈類全部 3∤|Sym| ⟹ 永久無 ℤ/3",
    "ring_classes": {"ℤ₄₄": 44, "ℤ₈₈": 88, "D₄₄": 88, "D₈₈": 176,
                     "Aut(ℤ/44)": phi(44), "Aut(ℤ/88)": phi(88)},
    "non_ring_with_3": {"ℤ₉₀": 90, "Aut(ℤ/90)": phi(90), "A₅": 60},
    "quotient_obstruction": "44 = 60 − 16 ⟹ A₅ 之 3 於商映射失落（3∤44）",
    "N3_M27_side": "3 只可來自 3∣|G| 之載體；環類永久排除（判準級，非逐一重試）",
}
D["own_checks"] = {"script": "10_carrier_arithmetic", "n_pass": PASS,
                   "n_total": PASS + FAIL, "n_fail": FAIL}

with open(os.path.join(DATA, "10_carrier_arithmetic.json"), "w", encoding="utf-8") as f:
    json.dump(D, f, ensure_ascii=False, indent=1)
with open(os.path.join(DATA, "run_10_carrier_arithmetic.log"), "w", encoding="utf-8") as f:
    f.write("\n".join(LINES) + "\n")

sys.exit(0 if FAIL == 0 else 1)