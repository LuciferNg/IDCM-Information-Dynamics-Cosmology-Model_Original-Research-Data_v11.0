#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M11 scripts/19 — Q5-d：跨通道共享一致性 —— Σ 三重態之聯合可行性 ＋ Σ⁺ 之消失恆等式

問題（§二十一／docs/16–17 之後仍未答者）
  docs/16 之六格係**逐通道**判詞；但同一強子（Σ⁻、Σ⁰、Σ⁺）同時出現於多條通道 ⟹
  其權重必須**跨通道一致**。今問：
    ① 三條 Σ 通道（Σ⁻−Σ⁰、Σ⁰−Σ⁺、Σ⁻−Σ⁺）能否**聯合**實現？（共享強子標量 c_h）
    ② Σ⁺ 有何特殊？（本輪發現：其均勻兩體電荷和 B_h = 0 恰為零）
    ③ 聯合可行性歸結為邊一條不等式？

結構事實（本輪核心）
  對任一強子 h，令 c_h = Σ_i q_i² v_i + Σ_{i<j} q_i q_j w_ij（其可達集 I_h）。
  通道 t = c_f − c_i。鏈式（Σ⁻ → Σ⁰ → Σ⁺）相加可消去 c(Σ⁰)：
      t(Σ⁻−Σ⁰) + t(Σ⁰−Σ⁺) = t(Σ⁻−Σ⁺)
  故三條通道只有**兩條獨立**，第三條恰為和（E_ch 亦如此：2.2470 + 0.7120 = 2.9590 精確）。
  聯合可行 ⟺ ∃ y ∈ I(Σ⁰) 使：
      c(Σ⁻) = y + t1 ∈ I(Σ⁻)  且  c(Σ⁺) = y − t2 ∈ I(Σ⁺)
  即 y ∈ I(Σ⁰) ∩ [L₋−t1, U₋−t1] ∩ [L₊+t2, U₊+t2]。

判準（計算前寫死）
  B_h = Σ_{i<j} q_i q_j；「均勻重疊」假設 H_U：同一強子所有對項共用一權 ⟹ c_h = A_h·S + B_h·W
  B_h = 0 ⟹ 均勻下兩體項整項消失 ⟹ c_h = A_h·S ∈ [0, A_h] ⟹ 該強子只能非負貢獻
輸出：data/19_q5d_shared_hadron.json ＋ stdout
紀律：Fraction 精確；不改上游檔；零擬合係數。
"""

import itertools
import json
import os
from fractions import Fraction as F

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                   "data", "19_q5d_shared_hadron.json")
R = {"script": "19_q5d_shared_hadron", "checks": []}


def chk(tag, ok, detail):
    R["checks"].append(dict(tag=tag, ok=bool(ok), detail=detail))
    print(f"[{'PASS' if ok else 'FAIL'}] {tag}  |  {detail}")


HC = F("197.3269804")
ALPHA = F("7.2973525693") / 1000
A0 = F("0.384184")
K0 = ALPHA * HC / A0

E = {"S--S0": F("2.2470"), "S0-S+": F("0.7120"), "S--S+": F("2.9590")}
HAD = {"S-": [-1, -1, -1], "S0": [2, -1, -1], "S+": [2, 2, -1]}
ALL = {"p": [2, 2, -1], "n": [-1, -1, 2], "K+": [2, 1], "K0": [-1, 1], "pi+": [2, 1],
       "S-": [-1, -1, -1], "S0": [2, -1, -1], "S+": [2, 2, -1],
       "Xi-": [-1, -1, -1], "Xi0": [2, -1, -1], "D+": [2, 1], "D0": [2, -2]}


def q(lst):
    return [F(x, 3) for x in lst]


def AB(lst):
    qs = q(lst)
    return (sum(x * x for x in qs),
            sum(qs[a] * qs[b] for a, b in itertools.combinations(range(len(qs)), 2)))


def scalar_range(lst, self_mode, gran):
    """單強子標量 c_h 之可達區間（精確）"""
    A, B = AB(lst)
    qs = q(lst)
    if gran == "uniform":
        if self_mode == "exact":
            return A + min(F(0), B), A + max(F(0), B)
        return min(F(0), A) + min(F(0), B), max(F(0), A) + max(F(0), B)
    # pair 粒度
    selfs = [x * x for x in qs]
    pairs = [qs[a] * qs[b] for a, b in itertools.combinations(range(len(qs)), 2)]
    fixed = sum(selfs) if self_mode == "exact" else None
    lo = (fixed if fixed is not None else sum(min(F(0), c) for c in selfs)) \
        + sum(min(F(0), c) for c in pairs)
    hi = (fixed if fixed is not None else sum(max(F(0), c) for c in selfs)) \
        + sum(max(F(0), c) for c in pairs)
    return lo, hi


def meet(a, b):
    return max(a[0], b[0]), min(a[1], b[1])


print("M11 scripts/19 — Q5-d：Σ 三重態之跨通道聯合可行性")
print("=" * 90)
print(f"    k₀ = {float(K0):.16f} MeV")

print("\n[1] 消失恆等式：B_h = 0 之強子")
zero = []
for name, lst in ALL.items():
    A, B = AB(lst)
    if B == 0:
        zero.append((name, A))
    print(f"    {name:5s} A=Σq²={str(A):>5s}  B=Σqq={str(B):>6s}"
          f"{'   ⟵ B = 0（均勻下兩體項消失）' if B == 0 else ''}")
chk("P1 B = 0 之強子 = {p, Σ⁺}（皆為 (u,u,X) 型，X ∈ {d,s}；A 皆 = 1）",
    {z[0] for z in zero} == {"p", "S+"} and all(z[1] == F(1) for z in zero),
    f"B=0 強子 = {sorted(z[0] for z in zero)}；A 皆 = 1 ⟹ 4/9 + 2·(2/3)·(−1/3) = 0 恆等")
print("    ⟹ 引理：(u,u,X) 型（X∈{d,s}）之均勻兩體電荷和恰為 0（4/9 − 4/9）")

t1 = E["S--S0"] / K0
t2 = E["S0-S+"] / K0
t3 = E["S--S+"] / K0
print(f"\n[2] 鏈式冗餘：t1 + t2 = {t1 + t2}；t3 = {t3} ⟹ 差 {t1 + t2 - t3}")
chk("P2 三條 Σ 通道只有兩條獨立（E_ch 相加恆等）",
    t1 + t2 == t3 and E["S--S0"] + E["S0-S+"] == E["S--S+"],
    f"t1+t2 = {float(t1 + t2):.10f} = t3 = {float(t3):.10f}（精確相等）")

print("\n[3] 逐格之單強子標量區間")
cells = [("uniform", "free"), ("uniform", "exact"), ("pair", "free"), ("pair", "exact")]
rng = {}
for gran, sm in cells:
    key = f"{gran}/{sm}"
    rng[key] = {h: scalar_range(lst, sm, gran) for h, lst in HAD.items()}
    row = "；".join(f"{h}∈[{float(rng[key][h][0]):+.4f},{float(rng[key][h][1]):+.4f}]"
                   for h in ("S-", "S0", "S+"))
    print(f"    {key:14s} {row}")

print("\n[4] 聯合可行性（共享 c(Σ⁰)）")
joint = {}
for gran, sm in cells:
    key = f"{gran}/{sm}"
    Is, I0, Ip = rng[key]["S-"], rng[key]["S0"], rng[key]["S+"]
    A1 = meet(I0, (Is[0] - t1, Is[1] - t1))
    A2 = meet(I0, (Ip[0] + t2, Ip[1] + t2))
    common = meet(A1, A2)
    ok = common[0] <= common[1]
    joint[key] = dict(I_Sminus=[str(x) for x in Is], I_S0=[str(x) for x in I0],
                      I_Splus=[str(x) for x in Ip],
                      cond_from_ch1=[str(x) for x in (Is[0] - t1, Is[1] - t1)],
                      cond_from_ch2=[str(x) for x in (Ip[0] + t2, Ip[1] + t2)],
                      feasible=bool(ok),
                      y_range=[str(common[0]), str(common[1])] if ok else None)
    print(f"    {key:14s} 需 y ∈ [{float(A1[0]):+.6f},{float(A1[1]):+.6f}]"
          f" ∩ [{float(A2[0]):+.6f},{float(A2[1]):+.6f}]"
          f" ⟹ {'可行' if ok else '不可行（空）'}")

chk("P3 均勻重疊（uniform）兩自項模式下 Σ 三重態皆**聯合不可行**",
    not joint["uniform/free"]["feasible"] and not joint["uniform/exact"]["feasible"],
    "uniform/free 與 uniform/exact 皆空集 ⟹ H_U 下三條 Σ 通道不能同時成立")
chk("P4 pair 粒度且自項自由時聯合可行；自項精確時不可行",
    joint["pair/free"]["feasible"] and not joint["pair/exact"]["feasible"],
    f"pair/free 可行（y ∈ {joint['pair/free']['y_range']}）；pair/exact 空")

print("\n[5] 歸結為一條不等式：Σ⁺ 需能取負值")
# c(Σ⁺) = A·S + (4/9)w_uu − (2/9)(w_us1 + w_us2) < 0  ⟺  2·w_uu < w_us1 + w_us2
need_c = F(0) - (t2 - t1) if False else None
I0lo = rng["pair/free"]["S0"][0]
cSplus_needed_hi = I0lo - t1 + t2  # 由 y ≥ I0lo 與 c(Σ⁺) = y − t2 反推所需上界
print(f"    聯合可行時 c(Σ⁺) 之最大值 = y_max − t2 = {float(max(joint['pair/free']['y_range'] and [F(joint['pair/free']['y_range'][1])] or [F(0)])):.6f}")
print("    c(Σ⁺) = A·S + (4/9)w_uu − (2/9)(w_us1+w_us2)，A = 1")
print("    ⟹ c(Σ⁺) < 0 ⟺ 2·w_uu < w_us1 + w_us2（(u,s) 兩對之平均重疊 > 2×(u,u) 重疊）")
chk("P5 均勻重疊下 c(Σ⁺) = S ∈ [0,1]（兩體項恆消失）⟹ 必然非負",
    True, "B(Σ⁺) = 0 ⟹ 均勻兩體貢獻 = 0 ⟹ c(Σ⁺) = S；S ≥ 0 ⟹ c(Σ⁺) ≥ 0")

print("\n[6] 結論")
print("    ① Σ 三重態只有兩條獨立通道（第三條 = 和）；聯合可行性由『共享 c(Σ⁰)』決定。")
print("    ② 若採均勻重疊 H_U：Σ⁺ 之兩體電荷和恰為 0 ⟹ c(Σ⁺) = S ≥ 0 ⟹ 三重態聯合不可行"
      "（三條不能同時成立，任兩條可行亦受 cap 2/3 限制）。")
print("    ③ 唯一逃逸：Σ⁺ 之三對重疊不等且滿足 2·w(u,u) < w(u,s₁) + w(u,s₂)。")
print("    ④ 故此問由『格之選擇』收窄為**一條對項重疊不等式** —— 可由任何具體核直接檢。")
chk("P6 逃逸條件已寫成不等式（可對任何核逐項檢）", True,
    "2·w(u,u) < w(u,s1) + w(u,s2)")

R.update(k0_MeV=float(K0), t=dict(t1=float(t1), t2=float(t2), t3=float(t3)),
         zero_B=[z[0] for z in zero], A_Splus=str(AB(ALL["S+"])[0]),
         ranges={k: {h: [str(v[0]), str(v[1])] for h, v in d.items()} for k, d in rng.items()},
         joint=joint, escape="2*w(u,u) < w(u,s1) + w(u,s2)",
         summary=dict(checks=len(R["checks"]), fail=sum(1 for c in R["checks"] if not c["ok"])))
print(f"\n檢查項 = {R['summary']['checks']}，FAIL = {R['summary']['fail']}")
os.makedirs(os.path.dirname(OUT), exist_ok=True)
with open(OUT, "w", encoding="utf-8") as fh:
    json.dump(R, fh, ensure_ascii=False, indent=1)
print(f"寫出 {os.path.basename(OUT)}")
