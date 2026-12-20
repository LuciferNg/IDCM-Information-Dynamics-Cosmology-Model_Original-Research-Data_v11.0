#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M11 scripts/18 — Q5-b：no-go 門檻之結構公式（Ξ 為何貼線、K 為何剛性）

問題（§二十 新開 Q5-b）
  `docs/16` 六格顯示：Ξ⁻−Ξ⁰ 六格皆 no-go，但門檻跨 1.030119×k₀ 至 3.433729×k₀（3.3 倍）；
  K⁺−K⁰ 則在 `S≡1` 時「無正 k 可解」（剛性）。問：兩者之門檻由**邊個結構量**決定？

本輪主張（計算前寫死）
  通道之可達極值 U（正側）、L（負側）皆為**純電荷係數和**（分母 9），與權重假設無關之部分
  只係「邊啲係數可用」。故：
    ① 任意正核（權 ∈[0,1]）之**無條件界** = U_max = Σ 所有正係數（C3 之端點）⟹ 與格無關之硬界
    ② no-go 距離 = E_ch / U_max（t>0）或 E_ch / |L_min|（t<0），係有理數
    ③ 跨格門檻之比 = （該格可用正係數和）/（硬界）⟹ 純代數比值（Ξ 為 10/3）
  並抽出一條「雙重態引理」：(X,s,s) 家族之 ΔA 與 ΔB 恆為 −1/3 與 +2/3（比值 −1/2 精確），
  因為只換一個夸克 ⟹ 係數由電荷算術釘死，無物理自由度。

判準（定義性）
  A_h = Σ_i q_i²、B_h = Σ_{i<j} q_i q_j；通道係數集 C = {+A_f 各項, +B_f 各項, −A_i 各項, −B_i 各項}
  U_max = Σ_{c∈C, c>0} c；L_min = Σ_{c∈C, c<0} c；t = E_ch/k₀
  硬 no-go ⟺ t > U_max（正）或 t < L_min（負）；k_min = E/U_max（或 E/L_min），E>0
輸出：data/18_q5b_threshold_structure.json ＋ stdout
紀律：Fraction 精確；不改上游檔；零擬合係數。
"""

import itertools
import json
import os
from fractions import Fraction as F

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                   "data", "18_q5b_threshold_structure.json")
R = {"script": "18_q5b_threshold_structure", "checks": []}


def chk(tag, ok, detail):
    R["checks"].append(dict(tag=tag, ok=bool(ok), detail=detail))
    print(f"[{'PASS' if ok else 'FAIL'}] {tag}  |  {detail}")


HC = F("197.3269804")
ALPHA = F("7.2973525693") / 1000
A0 = F("0.384184")
K0 = ALPHA * HC / A0

E_CH = {"n-p": "-1.2667", "K+-K0": "-1.3740", "pi+-pi0": "2.0336", "S--S0": "2.2470",
        "S0-S+": "0.7120", "S--S+": "2.9590", "Xi--Xi0": "4.2900", "D+-D0": "2.2600"}
H = {"p": [2, 2, -1], "n": [-1, -1, 2], "K+": [2, 1], "K0": [-1, 1],
     "pi+": [2, 1], "S-": [-1, -1, -1], "S0": [2, -1, -1], "S+": [2, 2, -1],
     "Xi-": [-1, -1, -1], "Xi0": [2, -1, -1], "D+": [2, 1], "D0": [2, -2]}
CH = [("n-p", "n", "p"), ("K+-K0", "K+", "K0"), ("S--S0", "S-", "S0"),
      ("S0-S+", "S0", "S+"), ("S--S+", "S-", "S+"), ("Xi--Xi0", "Xi-", "Xi0"),
      ("D+-D0", "D+", "D0")]
ORDER = ["n-p", "K+-K0", "pi+-pi0", "S--S0", "S0-S+", "S--S+", "Xi--Xi0", "D+-D0"]
PI0 = ([-2, 2], [1, -1])


def q(lst):
    return [F(x, 3) for x in lst]


def AB(lst):
    qs = q(lst)
    return (sum(x * x for x in qs),
            sum(qs[a] * qs[b] for a, b in itertools.combinations(range(len(qs)), 2)))


def coeff_set(name):
    """通道之逐項係數集（+final、−initial；π⁰ 兩分量各 1/2）"""
    if name == "pi+-pi0":
        out = []
        for c in [x * x for x in q(H["pi+"])] + [q(H["pi+"])[a] * q(H["pi+"])[b]
                                                 for a, b in itertools.combinations(range(2), 2)]:
            out.append(c)
        for comp in PI0:
            w = F(1, 2)
            for c in [x * x for x in q(comp)] + [q(comp)[a] * q(comp)[b]
                                                 for a, b in itertools.combinations(range(2), 2)]:
                out.append(-w * c)
        return out
    hf, hi = [c for c in CH if c[0] == name][0][1:]
    out = []
    for c in [x * x for x in q(H[hf])] + [q(H[hf])[a] * q(H[hf])[b]
                                          for a, b in itertools.combinations(range(len(H[hf])), 2)]:
        out.append(c)
    for c in [x * x for x in q(H[hi])] + [q(H[hi])[a] * q(H[hi])[b]
                                          for a, b in itertools.combinations(range(len(H[hi])), 2)]:
        out.append(-c)
    return out


print("M11 scripts/18 — Q5-b：no-go 門檻之結構公式")
print("=" * 88)
print(f"    k₀ = {float(K0):.16f} MeV（a₀ = {A0} fm）")

print("\n[1] 聚合係數與比值（純代數）")
print(f"    {'channel':10s}{'ΔA':>8s}{'ΔB':>8s}{'ΔA/ΔB':>9s}{'t=E/k₀':>12s}{'型':>10s}")
agg = {}
for name in ORDER:
    E = F(E_CH[name]); t = E / K0
    if name == "pi+-pi0":
        A = AB(H["pi+"])[0] - (AB(PI0[0])[0] + AB(PI0[1])[0]) / 2
        B = AB(H["pi+"])[1] - (AB(PI0[0])[1] + AB(PI0[1])[1]) / 2
    else:
        hf, hi = [c for c in CH if c[0] == name][0][1:]
        A = AB(H[hf])[0] - AB(H[hi])[0]
        B = AB(H[hf])[1] - AB(H[hi])[1]
    ratio = A / B if B != 0 else None
    agg[name] = dict(dA=str(A), dB=str(B), ratio=str(ratio) if ratio is not None else None, t=float(t))
    print(f"    {name:10s}{str(A):>8s}{str(B):>8s}"
          f"{(str(ratio) if ratio is not None else '—'):>9s}{float(t):>+12.6f}")

# 雙重態引理：(X,s,s) 家族（Ξ⁻−Ξ⁰、Σ⁻−Σ⁰）ΔA = −1/3、ΔB = +2/3
ss = [(n, F(agg[n]["dA"]), F(agg[n]["dB"])) for n in ("Xi--Xi0", "S--S0")]
chk("P1 (X,s,s) 家族之 (ΔA,ΔB) = (−1/3, +2/3) 恆等",
    all(a == F(-1, 3) and b == F(2, 3) for _, a, b in ss),
    "；".join(f"{n}: ({a}, {b})" for n, a, b in ss) + " ⟹ ΔA/ΔB = −1/2 精確")

print("\n[2] 各格可用極值與 k_min（精確）")
CELL_TABLE = {
    "C1 free/global": dict(self_mode="free", gran="global"),
    "C2 free/hadron": dict(self_mode="free", gran="hadron"),
    "C3 free/pair": dict(self_mode="free", gran="pair"),
    "C4 exact/global": dict(self_mode="exact", gran="global"),
    "C5 exact/hadron": dict(self_mode="exact", gran="hadron"),
    "C6 exact/pair": dict(self_mode="exact", gran="pair"),
}


def bounds(name, cell):
    """回傳 (L,U) 精確"""
    if name == "pi+-pi0":
        pairs = [(H["pi+"], None, F(1)), (PI0[0], None, F(-1, 2)), (PI0[1], None, F(-1, 2))]
        specs = [(H["pi+"], +1), (PI0[0], F(-1, 2)), (PI0[1], F(-1, 2))]
    else:
        hf, hi = [c for c in CH if c[0] == name][0][1:]
        specs = [(H[hf], +1), (H[hi], -1)]
    self_mode, gran = cell["self_mode"], cell["gran"]
    fixed = F(0)
    groups = []
    for lst, sign in specs:
        A, B = AB(lst)
        if self_mode == "exact":
            fixed += sign * A
        elif gran == "pair":
            for x in q(lst):
                groups.append([sign * x * x])
        elif gran == "hadron":
            groups.append([sign * A])
        else:
            groups.append([sign * A])
        if gran == "pair":
            for a, b in itertools.combinations(range(len(lst)), 2):
                groups.append([sign * q(lst)[a] * q(lst)[b]])
        elif gran == "hadron":
            groups.append([sign * B])
        else:
            groups.append([sign * B])
    if gran == "global":
        L = fixed + sum(min(F(0), sum(g)) for g in groups)
        U = fixed + sum(max(F(0), sum(g)) for g in groups)
    else:
        L = fixed + sum(min(F(0), sum(g)) for g in groups)
        U = fixed + sum(max(F(0), sum(g)) for g in groups)
    return L, U


print(f"    {'channel':10s}" + "".join(f"{k.split()[0]:>10s}" for k in CELL_TABLE) + "   硬界 k_min")
rows = {}
for name in ORDER:
    E = F(E_CH[name]); t = E / K0
    cs = coeff_set(name)
    Umax = sum(c for c in cs if c > 0)
    Lmin = sum(c for c in cs if c < 0)
    ks = []
    for key, cell in CELL_TABLE.items():
        L, U = bounds(name, cell)
        ks.append(f"{float(E / U if E > 0 else E / L):.4f}")
        rows.setdefault(key, {})[name] = dict(L=str(L), U=str(U))
    hard = (E / Umax) if t > 0 else (E / Lmin)
    rows["hard"] = rows.get("hard", {})
    rows["hard"][name] = dict(U_max=str(Umax), L_min=str(Lmin), t=float(t),
                             k_hard=float(hard), k_hard_ratio=float(hard / K0))
    print(f"    {name:10s}" + "".join(f"{v:>10s}" for v in ks)
          + f"   {float(hard):.6f} MeV")

print("\n[3] 無條件硬界（任何正核、權 ∈[0,1]）：t ≤ U_max")
hard_rows = []
for name in ORDER:
    E = F(E_CH[name]); t = E / K0
    h = rows["hard"][name]
    Umax = F(h["U_max"]); Lmin = F(h["L_min"])
    ok_side = (t <= Umax) if t > 0 else (t >= Lmin)
    hard_rows.append(dict(channel=name, t=float(t), U_max=str(Umax), L_min=str(Lmin),
                          k_hard=float(F(E) / (Umax if t > 0 else Lmin)),
                          k_hard_ratio=float((F(E) / (Umax if t > 0 else Lmin)) / K0),
                          satisfied=bool(ok_side)))
    print(f"    {name:10s} t={float(t):+.6f}  U_max={str(Umax):>6s}  |L_min|={str(abs(Lmin)):>6s}"
          f"  k_min={float(F(E) / (Umax if t > 0 else Lmin)):.6f} MeV"
          f" = {float((F(E) / (Umax if t > 0 else Lmin)) / K0):.6f}×k₀"
          f"  {'可行' if ok_side else '硬 no-go'}")
hard_nogo = [r["channel"] for r in hard_rows if not r["satisfied"]]
chk("P2 硬 no-go 集合 = {K⁺−K⁰, Ξ⁻−Ξ⁰}（= docs/16 核心）",
    hard_nogo == ["K+-K0", "Xi--Xi0"], f"硬 no-go = {hard_nogo}")

print("\n[4] 跨格門檻之比（Ξ：10/3 之代數來源）")
xi = rows["hard"]["Xi--Xi0"]
Umax_xi = F(xi["U_max"])
U_C5 = F(rows["C5 exact/hadron"]["Xi--Xi0"]["U"])
U_C3 = F(rows["C3 free/pair"]["Xi--Xi0"]["U"])
print(f"    Ξ 之 U(C3 最寬) = {U_C3}；U(C5 自項精確) = {U_C5}；U_max = {Umax_xi}")
print(f"    比 U(C3)/U(C5) = {U_C3 / U_C5}（精確）⟹ 門檻比 3.433729/1.030119 之理論值")
kk = rows["hard"]["Xi--Xi0"]
print(f"    Ξ 之 k_hard = {kk['k_hard']:.6f} MeV = {kk['k_hard_ratio']:.6f}×k₀"
      f"（距現值 {(kk['k_hard_ratio'] - 1) * 100:+.4f}%）")
chk("P3 U(C3)/U(C5) = 10/3 精確", U_C3 / U_C5 == F(10, 3), f"{U_C3}/{U_C5} = {U_C3 / U_C5}")

print("\n[5] 剛性 vs 脆弱：K 之結構來源")
k = rows["hard"]["K+-K0"]
print(f"    K 之 L_min = {k['L_min']}；t = {k['t']:.6f}；k_hard = {k['k_hard']:.6f} MeV"
      f" = {k['k_hard_ratio']:.6f}×k₀")
print(f"    K 之 ΔA = {agg['K+-K0']['dA']}、ΔB = {agg['K+-K0']['dB']} ⟹ 自項與對項同號 ⟹ "
      f"S≡1 時負側不可達 ⟹ 無正 k 可解")
chk("P4 K 之 ΔA 與 ΔB 同號（自項精確則負側封鎖）",
    F(agg["K+-K0"]["dA"]) * F(agg["K+-K0"]["dB"]) > 0,
    f"ΔA·ΔB = {F(agg['K+-K0']['dA']) * F(agg['K+-K0']['dB'])} > 0")

print("\n[6] 結論")
print("    ① 任一條 no-go 之距離皆 = E_ch / (可用正係數和)，係純電荷有理量（分母 9）。")
print(f"    ② 硬 no-go（任何正核）只有 2 條：K 需 k ≥ {k['k_hard_ratio']:.6f}×k₀、"
      f"Ξ 需 k ≥ {kk['k_hard_ratio']:.6f}×k₀。")
print(f"    ③ Ξ 之所以『貼線』：t = {kk['t']:.6f} 僅超 U_max = {Umax_xi} 之 "
      f"{(kk['t'] / float(Umax_xi) - 1) * 100:+.4f}%；而跨格 3.3 倍 = 10/3 精確。")
print("    ④ K 之所以『剛性』：ΔA 與 ΔB 同號（皆 +1/3）⟹ 自項精確時負側完全不可達。")
xi_margin = F(E_CH["Xi--Xi0"]) / K0 / Umax_xi - 1
chk("P5 Ξ 貼線量 = t/U_max − 1（純有理，精確分數）", xi_margin > 0,
    f"t/U_max − 1 = {xi_margin} = {float(xi_margin) * 100:+.6f}%")

R.update(k0_MeV=float(K0), agg=agg, cells=list(CELL_TABLE), rows=rows,
         hard=hard_rows, hard_nogo=hard_nogo,
         xi={**xi, "U_C3": str(U_C3), "U_C5": str(U_C5), "ratio_U": str(U_C3 / U_C5)},
         summary=dict(checks=len(R["checks"]), fail=sum(1 for c in R["checks"] if not c["ok"])))
print(f"\n檢查項 = {R['summary']['checks']}，FAIL = {R['summary']['fail']}")
os.makedirs(os.path.dirname(OUT), exist_ok=True)
with open(OUT, "w", encoding="utf-8") as fh:
    json.dump(R, fh, ensure_ascii=False, indent=1)
print(f"寫出 {os.path.basename(OUT)}")
