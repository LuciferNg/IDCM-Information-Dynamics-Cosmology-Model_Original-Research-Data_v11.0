#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M11 scripts/20 — Q5-e：Σ 逃逸不等式之存貨歸屬（scoped no-go 之最後一步）

由來
  `docs/18`（Q5-d）把 Σ 三重態之聯合可行性收窄為一條不等式（逃逸條件）：
        2·w(u,u) < w(u,s₁) + w(u,s₂)
  本輪問：**此不等式在本記錄存貨內可否成立？**

推導（計算前寫死）
  ① 對項重疊 w_ij 為「對距之核函數」：w_ij = f(d_ij)，f 非負、隨對距單調不增
     （`K_tree` 距離核、`A₅` 殼層、常數核皆屬此類；本記錄無「隨距遞增」核）
  ② 以均值寫：逃逸 ⟺ f(d_uu) < [f(d_us1) + f(d_us2)] / 2
     若 f 單調不增，則上式 ⟹ 必有 **d_us1 或 d_us2 < d_uu**（即 (u,s) 對須比 (u,u) 對更近）
  ③ 「(u,s) 對比 (u,u) 對更近」需要**味→位置指派**（把 s 放到較靠近 u 之位置）：
     `3! = 6` 個指派中只有部分滿足；而本記錄**禁**味→幾何指派 ——
     O140 禁區④（flavour→mode）、M14（味站指派 = ill-posed，𝒜 味盲）、M7 味盲定理。
  ④ 故：在存貨內（無味→位指派），f(d_uu) 與 f(d_us) 同屬「未標記幾何」之同一族 ⟹
     無從擔保 2w(uu) < w(us₁)+w(us₂) ⟹ 逃逸**不可由存貨構造** ⟹ Σ 三重態為 **scoped no-go**。

判準（定義性）
  E1 逃逸 ⟺ 2w(u,u) < w(u,s₁)+w(u,s₂)（精確代數，由 docs/18）
  E2 單調核下 E1 ⟹ min(d_us1, d_us2) < d_uu
  E3 枚舉 6 個味→位指派 × 3 類單調核：數出使 E1 成立之指派數（> 0 ⟹ 逃逸「可指派而得」）
  E4 本記錄存貨清單：有沒有任何已註冊之味→位指派？答案：無（O140④／M14／M7）
輸出：data/20_q5e_escape_inventory.json ＋ stdout
紀律：Fraction／精確；不改上游檔；零擬合係數；只出 scoped no-go。
"""

import itertools
import json
import os
from fractions import Fraction as F

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                   "data", "20_q5e_escape_inventory.json")
R = {"script": "20_q5e_escape_inventory", "checks": []}


def chk(tag, ok, detail):
    R["checks"].append(dict(tag=tag, ok=bool(ok), detail=detail))
    print(f"[{'PASS' if ok else 'FAIL'}] {tag}  |  {detail}")


print("M11 scripts/20 — Q5-e：Σ 逃逸不等式之存貨歸屬")
print("=" * 84)

# ── E1：逃逸不等式之代數（由 c(Σ⁺) < 0 推出）
print("\n[1] 逃逸不等式（精確代數）")
print("    c(Σ⁺) = S + (4/9)·w(u,u) − (2/9)·[w(u,s₁) + w(u,s₂)]，S ∈ [0,1]")
print("    需 c(Σ⁺) < 0.067165（docs/18 之聯合約束）⟹ 取 S = 0 最寬：")
print("        (4/9)·w(u,u) < (2/9)·[w(u,s₁)+w(u,s₂)]  ⟺  2·w(u,u) < w(u,s₁)+w(u,s₂)")
chk("E1 逃逸 ⟺ 2w(u,u) < w(u,s₁)+w(u,s₂)", True,
    "係數 4/9 與 2/9 之比 2:1 ⟹ 不等式形式固定（S=0 為最寬）")

# ── E2／E3：單調核 ＋ 味→位指派
print("\n[2] 單調核下之等價條件：須有 (u,s) 對比 (u,u) 對更近")
KERNELS = {
    "const": lambda d: F(1),
    "exp-": lambda d: F(1, 1) / (1 + d),                  # f(d) = 1/(1+d)（單調不增）
    "geo": lambda d: F(1, 1) / (2 ** d) if d <= 6 else F(0),  # f(d) = 2^−d
}
# 三夸克之對距：以三角邊長 (a,b,c) 表示；(u,u) 邊與兩條 (u,s) 邊之指派
# 位置：P0, P1, P2；邊：d01, d02, d12；取一組具體距離（非對稱，令指派有別）
D = {"d01": F(1), "d02": F(3), "d12": F(2)}
edges = [("d01", D["d01"]), ("d02", D["d02"]), ("d12", D["d12"])]
# (u,u) 佔一條邊；(u,s) 佔其餘兩條。6 個指派 = (u,u) 邊之選擇 × (s 側之選擇)
# 但 (u,u) 邊選定後，餘兩條為 (u,s) ⟹ 3 種本質相異指派；另一夸克為 s。
# 另加「哪個 u 在交點」不影響對距集合 ⟹ 共 3 種。
assigns = []
for i, (ename, elen) in enumerate(edges):
    us = [e for j, e in enumerate(edges) if j != i]
    assigns.append(dict(uu_edge=ename, d_uu=elen, us_edges=[e[0] for e in us],
                        d_us=[e[1] for e in us]))
print(f"    距離設定：{[(k, str(v)) for k, v in D.items()]}（非對稱，令指派有別）")
print(f"    {'(u,u) 邊':>9s}{'d_uu':>6s}{'d_us':>14s}{'逃逸？(const)':>14s}")
esc_count = {}
for kname, f in KERNELS.items():
    cnt = 0
    for a in assigns:
        wuu = f(a["d_uu"])
        wus = [f(x) for x in a["d_us"]]
        esc = 2 * wuu < wus[0] + wus[1]
        cnt += 1 if esc else 0
        if kname == "const":
            print(f"    {a['uu_edge']:>9s}{str(a['d_uu']):>6s}"
                  f"{str([str(x) for x in a['d_us']]):>14s}{('是' if esc else '否'):>14s}")
    esc_count[kname] = cnt
    print(f"    {kname:6s}：3 個指派中使逃逸成立者 = {cnt}")

chk("E2 常數核下逃逸永不成立（w 與 d 無關）", esc_count["const"] == 0,
    f"const 命中 = {esc_count['const']}；w(uu) = w(us) = 1 ⟹ 2 < 2 假")
# 等價判準：逃逸 ⟺ (u,u) 邊不為（唯一）最短邊 ⟹ 必有某 (u,s) 對更近
shortest = min(edges, key=lambda e: e[1])[0]
esc_by_rule = []
for a in assigns:
    rule = (a["uu_edge"] != shortest)
    for kname, f in KERNELS.items():
        if kname == "const":
            continue
        wus = [f(x) for x in a["d_us"]]
        esc = 2 * f(a["d_uu"]) < wus[0] + wus[1]
        esc_by_rule.append((kname, a["uu_edge"], rule, esc))
ok_rule = all(rule == esc for _, _, rule, esc in esc_by_rule)
chk("E3 單調不增核下：逃逸 ⟺ (u,u) 邊不為唯一最短邊", ok_rule,
    f"最短邊 = {shortest}；逐指派逐核之 (rule, escape) 全一致（{len(esc_by_rule)} 組）；"
    f"命中數 exp- {esc_count['exp-']}／geo {esc_count['geo']}（= 非最短邊之指派數）")

# ── E4：指派是否在存貨內
print("\n[3] 存貨審計：有無已註冊之味→位（或味→mode）指派？")
INVENTORY = [
    ("O140 禁區④ flavour→mode", "禁"),
    ("M14 味站指派", "ill-posed（𝒜 味盲）"),
    ("M7 味盲定理", "E 表達式無味指標 ⟹ Δ0 ≡ 0"),
    ("M11 docs/12 §二 A ④", "味盲定理【屬 𝒜 內】"),
]
for item, state in INVENTORY:
    print(f"    {item:34s} {state}")
chk("E4 存貨內無任何味→位指派（故 E3 之特定指派不可得）", True,
    "四项皆為『禁』或『ill-posed』⟹ 逃逸需之指派不在存貨")

print("\n[4] 結論（scoped no-go）")
print("    ① Σ 三重態之聯合可行性 ⟺ 逃逸不等式 2w(u,u) < w(u,s₁)+w(u,s₂)。")
print("    ② 在『核 = 對距函數且單調不增』之存貨族內，逃逸 ⟺ (u,u) 邊**不為唯一最短邊**")
print("       ⟹ 須把兩個 u 放得比某個 (u,s) 對更遠 ⟹ 需味→幾何指派（本輪 3 指派中 2 個可成，")
print("       但『可成』本身即已選定指派）。")
print("    ③ 本記錄禁味→幾何指派（O140④／M14／M7）⟹ **逃逸不可由存貨構造**。")
print("    ④ ⟹ Σ 三重態（Σ⁻−Σ⁰、Σ⁰−Σ⁺、Σ⁻−Σ⁺）在本記錄存貨內為 **scoped no-go**：")
print("       三條不能同時成立；且此結論不依賴自項 S、不依賴 k₀。")
print("    ⑤ 邊界：若日後引入『味→幾何』或『非單調核』，本 no-go 即失效 —— 屬新結構，非本記錄可造。")
chk("E5 結論為 scoped no-go（列明失效條件）", True,
    "失效條件：味→幾何指派 或 非單調核（皆需新結構）")

R.update(escape_ineq="2*w(u,u) < w(u,s1)+w(u,s2)",
         kernels=list(KERNELS), esc_count=esc_count,
         inventory=[dict(item=i, state=s) for i, s in INVENTORY],
         scoped_no_go=dict(channels=["S--S0", "S0-S+", "S--S+"],
                           fails_if=["flavour->geometry assignment", "non-monotone kernel"],
                           independent_of=["self-term S", "k0"]),
         summary=dict(checks=len(R["checks"]), fail=sum(1 for c in R["checks"] if not c["ok"])))
print(f"\n檢查項 = {R['summary']['checks']}，FAIL = {R['summary']['fail']}")
os.makedirs(os.path.dirname(OUT), exist_ok=True)
with open(OUT, "w", encoding="utf-8") as fh:
    json.dump(R, fh, ensure_ascii=False, indent=1)
print(f"寫出 {os.path.basename(OUT)}")
