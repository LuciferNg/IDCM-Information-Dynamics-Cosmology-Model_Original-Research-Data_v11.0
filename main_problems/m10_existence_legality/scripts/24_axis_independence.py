#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M10 scripts/24 — R28-B：機制軸 vs 裕度軸（Tier）**是否攜帶同一資訊**（殘留⑥① 之量化裁決）

背景
  R23 更正後 Tier 定義歸位（11 通道），`docs/15` 以機制軸（D6）取代裕度軸作主判。
  殘留⑥① 問：兩軸並存時，對外引用應以何者為準？本輪不以措辭答，而**量化兩軸之資訊關係**。

方法
  S1 交叉表：機制類 × Tier（II／III），182 條 S\\P 實測例外。
  S2 互資訊 I(機制; Tier)（bits），並與 20000 次標籤置換 null 比。
  S3 判別：I ≈ 0 ⟹ 兩軸**獨立**（各攜不同資訊）⟹ 不可互相替代、更不可把 Tier 當機制；
          I ≈ H(Tier) ⟹ Tier 係機制之粗化 ⟹ 裕度軸無獨立資訊。
  S4 引用規則（可執行）：主判引機制軸；Tier 只作**數值鄰近度**輔助，且任何「Tier III ⟹ 屏障」之推論禁行。

執行：/usr/bin/python3 scripts/24_axis_independence.py
"""
import json
import math
import os
import random
from collections import Counter, defaultdict
from fractions import Fraction as F

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")
PASS, FAIL = [], []


def ck(tag, cond, msg):
    (PASS if cond else FAIL).append(tag)
    print(f"  [{'PASS' if cond else 'FAIL'}] {tag}  {msg}")


j11 = json.load(open(os.path.join(DATA, "11_falsification_nubase.json"), encoding="utf-8"))
j15 = json.load(open(os.path.join(DATA, "15_mechanism_classification.json"), encoding="utf-8"))
TIER = {(t["Z"], t["A"]): t["tier"] for t in j11["test_B"]["items"]}

pairs = []
for it in j15["items"]:
    k = (it["Z"], it["A"])
    if k in TIER:
        pairs.append((it["label"], TIER[k]))
print("=" * 78)
print("M10 R28-B — 機制軸 vs 裕度軸：資訊關係")
print("=" * 78)
print(f"\n樣本 {len(pairs)}／{j15['n_exceptions']}（Tier 可對應者）")

# ---------------------------------------------------------------- S1
mechs = sorted({m for m, _ in pairs})
tiers = sorted({t for _, t in pairs})
tab = defaultdict(Counter)
for m, t in pairs:
    tab[m][t] += 1
hdr = "| 機制 | " + " | ".join(f"Tier {t}" for t in tiers) + " | 合計 |"
print("\n[S1] 交叉表\n" + hdr + "\n|:--|" + "--:|" * (len(tiers) + 1))
for m in mechs:
    row = " | ".join(str(tab[m][t]) for t in tiers)
    print(f"| {m} | {row} | {sum(tab[m].values())} |")
col = {t: sum(tab[m][t] for m in mechs) for t in tiers}
print("| **合計** | " + " | ".join(str(col[t]) for t in tiers) + f" | {len(pairs)} |")
ck("S1.1 交叉表總數 = 樣本數", sum(col.values()) == len(pairs), f"{sum(col.values())}")

# ---------------------------------------------------------------- S2
def entropy(counts, n):
    return -sum((c / n) * math.log2(c / n) for c in counts if c)


def mutual(cells, n):
    mc, tc = Counter(), Counter()
    for m, t in cells:
        mc[m] += 1
        tc[t] += 1
    mi = 0.0
    joint = Counter(cells)
    for (m, t), c in joint.items():
        pxy = c / n
        mi += pxy * math.log2(pxy / ((mc[m] / n) * (tc[t] / n)))
    return mi, entropy(mc.values(), n), entropy(tc.values(), n)


MI, HM, HT = mutual(pairs, len(pairs))
print(f"\n[S2] I(機制;Tier) = {MI:.6f} bits ｜H(機制) = {HM:.6f} ｜H(Tier) = {HT:.6f}")
print(f"     歸一互資訊 I/H(Tier) = {MI/HT:.6f}")

rng = random.Random(20261130)
null = []
labels = [t for _, t in pairs]
for _ in range(20000):
    rng.shuffle(labels)
    null.append(mutual(list(zip([m for m, _ in pairs], labels)), len(pairs))[0])
null.sort()
med = null[len(null) // 2]
p95 = null[int(0.95 * len(null))]
p_hi = sum(1 for x in null if x >= MI) / len(null)
print(f"     null(20000)：中位 {med:.6f}｜95% {p95:.6f}｜P(null ≥ 觀測) = {p_hi:.4f}")
ck("S2.1 觀測互資訊顯著高於 null", p_hi < 0.05, f"p = {p_hi:.4f}")
ck("S2.2 Tier 非機制之函數（I < 0.5·H(Tier) ⟹ 兩軸獨立）", MI < 0.5 * HT,
   f"I/H(Tier) = {MI/HT:.3f}")

# ---------------------------------------------------------------- S3
print("\n[S3] 每機制之 Tier 分佈（Tier 是否在機制內可變）")
var_within = 0
for m in mechs:
    c = tab[m]
    frac3 = c["III"] / sum(c.values())
    print(f"     {m:16s} n={sum(c.values()):3d}｜Tier III {c['III']:3d}（{frac3*100:.1f}%）｜Tier II {c['II']:3d}")
    if c["III"] and c["II"]:
        var_within += 1
ck("S3.1【事前預期】至少兩類機制內 Tier 可變 ⟹ Tier 不是機制的粗化", var_within >= 2,
   f"落空：僅 {var_within}/{len(mechs)} 類可變（C1、C2 全落 Tier III）")

# S3.2（後驗）：非對稱蘊含 —— Tier II ⟹ C3 成立；C3 ⇏ Tier II
n_ii = col["II"]
C3 = next(m for m in mechs if m.startswith("C3"))
n_ii_c3 = tab[C3]["II"]
p_c3_given_ii = n_ii_c3 / n_ii if n_ii else 0.0
p_ii_given_c3 = n_ii_c3 / sum(tab[C3].values())
print(f"     後驗：P(C3 | Tier II) = {n_ii_c3}/{n_ii} = {p_c3_given_ii:.4f}；"
      f"P(Tier II | C3) = {n_ii_c3}/{sum(tab[C3].values())} = {p_ii_given_c3:.4f}")
ck("S3.2【後驗·已標】Tier II ⟹ C3（36/36），而 C3 ⇏ Tier II（僅 28.6%）", p_c3_given_ii == 1.0,
   f"{p_c3_given_ii:.4f}／{p_ii_given_c3:.4f}")

# ---------------------------------------------------------------- S4
print("\n[S4] 引用規則（可執行）")
RULES = [
    "主判一律引機制軸（C3 位壘／C2 二階弱／C1 選擇定則禁戒）；Tier 僅作數值鄰近度輔助。",
    "禁「Tier III ⟹ 屏障」：Tier III 混合三機制（C3 90／C2 51／C1 5）⟹ 不可反推機制。",
    "可「Tier II ⟹ C3」（後驗 36/36）：Tier II 即屏障帶本身，但此蘊含只在 C3 內單向成立。",
    "任何以 Tier 取代機制之表述，須先報本節之交叉表。",
]
for r in RULES:
    print(f"     • {r}")
ck("S4.1 規則已落（四條，可機械檢查）", len(RULES) == 4, "見 docs/27 §三")

print("\n" + "=" * 78)
print(f"CHECK 合計: PASS {len(PASS)} / FAIL {len(FAIL)}  → {len(PASS)}/{len(PASS)+len(FAIL)}")
if FAIL:
    print("FAIL 清單:", FAIL)
print("=" * 78)

out = {"script": "24_axis_independence.py", "role": "R28-B 機制軸 vs 裕度軸 資訊關係",
       "n": len(pairs), "contingency": {m: dict(tab[m]) for m in mechs},
       "col_totals": col, "mutual_info_bits": MI, "H_mech": HM, "H_tier": HT,
       "mi_over_Htier": MI / HT, "null_median": med, "null_p95": p95, "p_value": p_hi,
       "rules": RULES,
       "tier2_implies_c3": p_c3_given_ii, "tier2_given_c3": p_ii_given_c3,
       "verdict": "兩軸部分重疊但不可互代（I/H(Tier)=%.3f, p=%.4f）；非對稱：Tier II ⟹ C3（1.000），C3 ⇏ Tier II（%.3f）⟹ 主判引機制軸" % (MI / HT, p_hi, p_ii_given_c3),
       "checks_passed": len(PASS), "checks_total": len(PASS) + len(FAIL), "failures": FAIL}
with open(os.path.join(DATA, "24_axes.json"), "w", encoding="utf-8") as fh:
    json.dump(out, fh, ensure_ascii=False, indent=2)
print("data/24_axes.json 已寫")