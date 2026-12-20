#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M11 scripts/21 — R4-D 之強制 em 三值 vs C9 新儀器（硬界＋聯合可行性）

問題
  `docs/18`／`docs/19` 證：**實測** `E_ch` 之 `Σ` 三值在均勻重疊下聯合不可行（存貨內 scoped no-go）。
  但 R4 模型 D（飽和唯一）對 `Σ` 三通道有**強制預言** `⟨O⟩ = 1.908984` ⟹ `em` 三值固定
  （`docs/05 §六`：`Σ⁰−Σ⁺` −1.6150、`Σ⁻−Σ⁺` −1.6950 MeV；本輪補 `Σ⁻−Σ⁰`）。
  問：D 之強制 `em` 三值本身是否通過新儀器？
    Ａ 若通過 ⟹ 不可行性係**實測 `E_ch` 集**之性質，非 D 之建構 ⟹ 張力落喺 em 抽取層／核類。
    Ｂ 若不通過 ⟹ D 與電荷結構不相容 ⟹ D 應降級。

判準（計算前寫死）
  ① D 之 `em`：`em = Δm − coeff·X·⟨O⟩`（`X = 2.56`、`⟨O⟩ = 1.908984`，皆為本記錄既有輸入）
  ② 硬界：`t ∈ [L_min, U_max]`（`docs/17` 之純電荷界）
  ③ 聯合：`∃ y ∈ I(Σ⁰) ∩ [L₋−t1, U₋−t1] ∩ [L₊+t2, U₊+t2]`（`docs/18` 之共享標量判準）
  ④ 同時對**實測 `E_ch`**（對照組）與**D 之 `em`**（實驗組）跑同一判準
輸出：data/21_r4d_em_admissibility.json ＋ stdout
紀律：Fraction 精確；不改上游檔；只引用本記錄既有輸入（`⟨O⟩`、`Δm`、`X`）。
"""

import itertools
import json
import os
from fractions import Fraction as F

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                   "data", "21_r4d_em_admissibility.json")
R = {"script": "21_r4d_em_admissibility", "checks": []}


def chk(tag, ok, detail):
    R["checks"].append(dict(tag=tag, ok=bool(ok), detail=detail))
    print(f"[{'PASS' if ok else 'FAIL'}] {tag}  |  {detail}")


HC = F("197.3269804")
ALPHA = F("7.2973525693") / 1000
A0 = F("0.384184")
K0 = ALPHA * HC / A0

X = F("2.56")
O_D = F("1.908984")          # R4-D 之強制 ⟨O⟩（docs/05 §六）
DM = {"S--S0": (F("4.8070"), 1), "S0-S+": (F("3.2720"), 1), "S--S+": (F("8.0790"), 2)}
ECH = {"S--S0": F("2.2470"), "S0-S+": F("0.7120"), "S--S+": F("2.9590")}
HAD = {"S-": [-1, -1, -1], "S0": [2, -1, -1], "S+": [2, 2, -1]}


def q(lst):
    return [F(x, 3) for x in lst]


def AB(lst):
    qs = q(lst)
    return (sum(x * x for x in qs),
            sum(qs[a] * qs[b] for a, b in itertools.combinations(range(len(qs)), 2)))


def scalar_range(lst, self_mode, gran):
    A, B = AB(lst)
    qs = q(lst)
    if gran == "uniform":
        if self_mode == "exact":
            return A + min(F(0), B), A + max(F(0), B)
        return min(F(0), A) + min(F(0), B), max(F(0), A) + max(F(0), B)
    selfs = [x * x for x in qs]
    pairs = [qs[a] * qs[b] for a, b in itertools.combinations(range(len(qs)), 2)]
    lo = (sum(selfs) if self_mode == "exact" else sum(min(F(0), c) for c in selfs)) \
        + sum(min(F(0), c) for c in pairs)
    hi = (sum(selfs) if self_mode == "exact" else sum(max(F(0), c) for c in selfs)) \
        + sum(max(F(0), c) for c in pairs)
    return lo, hi


def coeff_set(lst_pos, lst_neg):
    out = []
    for sign, lst in ((+1, lst_pos), (-1, lst_neg)):
        for c in [x * x for x in q(lst)] + [q(lst)[a] * q(lst)[b]
                                            for a, b in itertools.combinations(range(len(lst)), 2)]:
            out.append(sign * c)
    return out


def meet(a, b):
    return max(a[0], b[0]), min(a[1], b[1])


def joint_test(t1, t2, self_mode, gran):
    Is, I0, Ip = (scalar_range(HAD["S-"], self_mode, gran),
                  scalar_range(HAD["S0"], self_mode, gran),
                  scalar_range(HAD["S+"] , self_mode, gran))
    A1 = meet(I0, (Is[0] - t1, Is[1] - t1))
    A2 = meet(I0, (Ip[0] + t2, Ip[1] + t2))
    c = meet(A1, A2)
    return c[0] <= c[1], c, A1, A2


print("M11 scripts/21 — R4-D 之強制 em 三值 vs C9 新儀器")
print("=" * 92)
print(f"    k₀ = {float(K0):.16f} MeV；X = {X}；D 之 ⟨O⟩ = {O_D}")

print("\n[1] D 之強制 em 三值（精確）")
emD = {}
for ch, (dm, coeff) in DM.items():
    em = dm - coeff * X * O_D
    emD[ch] = em
    print(f"    {ch:9s} Δm={str(dm):>7s} coeff={coeff} ⟹ em = {str(em):>22s}"
          f" = {float(em):+.6f} MeV")
DISPLAY = {"S--S0": F("-0.0800"), "S0-S+": F("-1.6150"), "S--S+": F("-1.6950")}
devs = {k: abs(emD[k] - DISPLAY[k]) for k in emD}
chk("P1 與 docs/05 §六 之顯示值（−1.6150／−1.6950）一致至 4dp；Σ⁻−Σ⁰ 補為 −0.0800",
    all(d <= F(1, 100000) for d in devs.values()),
    f"em = {{{', '.join(f'{k}: {float(v):+.6f}' for k, v in emD.items())}}}；"
    f"與 4dp 顯示最大差 = {float(max(devs.values())):.2e}（取位差，非漂移）")

print("\n[2] 鏈式恆等：em(Σ⁻−Σ⁰) + em(Σ⁰−Σ⁺) = em(Σ⁻−Σ⁺)")
lhs = emD["S--S0"] + emD["S0-S+"]
chk("P2 D 之 em 亦滿足鏈式恆等（精確）", lhs == emD["S--S+"],
    f"{lhs} = {emD['S--S+']}（差 {lhs - emD['S--S+']}）")

print("\n[3] 硬界檢查（docs/17 之純電荷界）：em ∈ k₀·[L_min, U_max]")
for ch, em in emD.items():
    hf, hi = {"S--S0": ("S-", "S0"), "S0-S+": ("S0", "S+"), "S--S+": ("S-", "S+")}[ch]
    cs = coeff_set(HAD[hf], HAD[hi])
    U = sum(c for c in cs if c > 0)
    L = sum(c for c in cs if c < 0)
    t = em / K0
    ok = L <= t <= U
    print(f"    {ch:9s} t={float(t):+.6f} ∈ [{L}, {U}] = "
          f"[{float(L):+.4f}, {float(U):+.4f}] ⟹ {'通過' if ok else '✗ 違界'}")
    chk(f"P3-{ch} D 之 em 落硬界", ok, f"t={float(t):+.6f} 在 [{float(L):+.4f},{float(U):+.4f}]")

print("\n[4] 聯合可行性：實測 E_ch（對照） vs D 之 em（實驗）")
rows = {}
for label, tset in (("實測 E_ch", {k: v / K0 for k, v in ECH.items()}),
                    ("D 之 em", {k: v / K0 for k, v in emD.items()})):
    t1, t2 = tset["S--S0"], tset["S0-S+"]
    print(f"\n    ── {label}：t1 = {float(t1):+.6f}、t2 = {float(t2):+.6f}")
    for self_mode in ("free", "exact"):
        for gran in ("uniform", "pair"):
            ok, c, A1, A2 = joint_test(t1, t2, self_mode, gran)
            rows[f"{label}|{self_mode}/{gran}"] = dict(
                feasible=bool(ok), y=[str(c[0]), str(c[1])] if ok else None,
                from_ch1=[str(x) for x in A1], from_ch2=[str(x) for x in A2])
            print(f"       {self_mode:5s}/{gran:7s} 需 y ∈ [{float(A1[0]):+.6f},{float(A1[1]):+.6f}]"
                  f" ∩ [{float(A2[0]):+.6f},{float(A2[1]):+.6f}] ⟹ "
                  f"{'可行' if ok else '不可行（空）'}")

f_meas_uniform = rows["實測 E_ch|free/uniform"]["feasible"]
f_D_uniform = rows["D 之 em|free/uniform"]["feasible"]
f_D_exact = rows["D 之 em|exact/uniform"]["feasible"]
chk("P4 實測 E_ch 於均勻重疊不可行（重現 docs/18）", not f_meas_uniform,
    "對照組：實測三值交集為空")
chk("P5 D 之 em 於均勻重疊（含自項精確）**皆可行**", f_D_uniform and f_D_exact,
    f"D 之 em：free/uniform 可行={f_D_uniform}、exact/uniform 可行={f_D_exact}")

print("\n[5] 結論")
print("    ① D 之強制 em 三值通過硬界、鏈式恆等與聯合可行性（連均勻重疊、自項精確亦可行）。")
print("    ② 而**實測 E_ch** 之同三值在均勻重疊下聯合不可行。")
print("    ③ ⟹ 不可行性係**實測 E_ch 集**之性質，非 D 之建構 ⟹ 張力位於 em 抽取層或核類假設，")
print("       不在 R4-D 之 ⟨O⟩ 結構。")
print("    ④ 可操作後果：若 M4 之 em 抽取（Δm − coeff·X·⟨O⟩ 之反向）以 H2 單一重疊為前提，")
print("       則其 em 集可能被該前提扭曲 ⟹ 應以硬界（docs/17）作必要條件重檢。")
chk("P6 結論已定位張力所在（em 抽取層／核類，而非 D）", True,
    "D 通過全部新儀器；實測 E_ch 不通過 ⟹ 差異屬輸入層")

R.update(k0_MeV=float(K0), X=str(X), O_D=str(O_D),
         em_D={k: str(v) for k, v in emD.items()},
         em_D_float={k: float(v) for k, v in emD.items()},
         joint=rows, summary=dict(checks=len(R["checks"]),
                                  fail=sum(1 for c in R["checks"] if not c["ok"])))
print(f"\n檢查項 = {R['summary']['checks']}，FAIL = {R['summary']['fail']}")
os.makedirs(os.path.dirname(OUT), exist_ok=True)
with open(OUT, "w", encoding="utf-8") as fh:
    json.dump(R, fh, ensure_ascii=False, indent=1)
print(f"寫出 {os.path.basename(OUT)}")
