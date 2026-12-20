#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M11 scripts/16 — Q5：C9 可行性判準之分解自由重寫（H2 分解接口攻堅）

問題（R2-Q5；見 01_problem_record §五 項 5、§九 Q5、docs/01 §七 C）：
  C9 之「8 條中 5 條不可行」建於 M4 docs/26 之 H2 分解：
        em_ch = k₀ [ ΔΣq² · S + ΔΣ_{i<j} q_i q_j · P ]，  S, P ∈ (0,1]
  即一體項與兩體項**各用單一**歸一化重疊。docs/01 §七 C 明載：若放棄分解（改逐對權重），
  則不再有單一 P，C9 判詞須重判 ⟹ Q5 = 寫分解自由判準並逐通道重判。

判準（先於計算寫死；全部為定義，非事後調參）
  ── 舊（H2 箱）──
     可行 ⟺ t ≡ E_ch/k₀ ∈ {A·S + B·P : S,P ∈ [0,1]}（線性 ⟹ 四角取端）
     符號類（舊）⟺ 箱與 t 反號 ⟹ 任何 k>0 不可救
  ── 新（一般正核，decomposition-free）──
     em_ch = k₀ [ Σ_i Δq_i² · v_i + Σ_{i<j} Δ(q_i q_j) · w_{ij} ]，逐項權 ∈ [0,1]
     （同一對之重疊不必相同；H2 只是「所有 v 相同、所有 w 相同」之特例 ⟹ 新箱 ⊇ 舊箱）
     可行集 = box 之線性像 = 區間 [L,U]，L = Σ min(0,係數)、U = Σ max(0,係數)
     分級：
       R1 嚴格 no-go・符號  ⟺ t ∉ [L,U] 且 (t>0 且 U≤0) 或 (t<0 且 L≥0)
       R2 嚴格 no-go・幅度  ⟺ t ∉ [L,U] 但同號 ⟹ 需 k 移出/移入某界（k_min 精確解）
       E1 分解依賴          ⟺ 舊不可行、新區間含 t ⟹ 降級為「未被此儀器排除」
       P  可行（兩判準皆可行）
  誠實界：放寬箱只可**證偽** no-go；「新區間含 t」≠ 存在正核實現它（僅未被排除）。

輸入（上游，非本記錄結論）：PDG2024 質量（本腳本自帶表）、M4 docs/18 八通道 E_ch、
  M5 docs/13 重校 a₀ = 0.384184 fm（v2 正典）。不讀 data/01（避免自我確認）。
輸出：data/16_q5_general_kernel.json ＋ stdout（數字一律引自 log）
紀律：Fraction 精確（電荷以 e/3）；浮點僅顯示與 k 比值；零擬合係數；不改上游檔。
"""

import itertools
import json
import os
from fractions import Fraction as F

OUT_JSON = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                        "data", "16_q5_general_kernel.json")
R = {"script": "16_q5_general_kernel", "checks": []}


def chk(tag, ok, detail):
    R["checks"].append(dict(tag=tag, ok=bool(ok), detail=detail))
    print(f"[{'PASS' if ok else 'FAIL'}] {tag}  |  {detail}")


HC_MEV_FM = F("197.3269804")
ALPHA = F("7.2973525693") / 1000
A0_FM = F("0.384184")
K0 = ALPHA * HC_MEV_FM / A0_FM

# M4 docs/18：E_ch（MeV），Δm = m(final) − m(initial)，取向照 docs/18 通道命名
E_CH = {
    "n-p": "-1.2667", "K+-K0": "-1.3740", "pi+-pi0": "2.0336", "S--S0": "2.2470",
    "S0-S+": "0.7120", "S--S+": "2.9590", "Xi--Xi0": "4.2900", "D+-D0": "2.2600",
}

# 夸克內容（電荷 e/3：u/c=+2, d/s=−1, ū=−2, d̄=+1, s̄=+1）；final/initial 取向照 docs/18
SPEC = {
    "n-p":     ([+2, +2, -1], [-1, -1, +2]),        # final p (u,u,d) − initial n (d,d,u)? 見下
    "K+-K0":   ([+2, +1], [-1, +1]),                # K⁺(u,s̄) − K⁰(d,s̄)
    "S--S0":   ([-1, -1, -1], [+2, -1, -1]),        # Σ⁻ − Σ⁰
    "S0-S+":   ([+2, -1, -1], [+2, +2, -1]),        # Σ⁰ − Σ⁺
    "S--S+":   ([-1, -1, -1], [+2, +2, -1]),        # Σ⁻ − Σ⁺
    "Xi--Xi0": ([-1, -1, -1], [+2, -1, -1]),        # Ξ⁻ − Ξ⁰
    "D+-D0":   ([+2, +1], [+2, -2]),                # D⁺(c d̄) − D⁰(c ū)
}
# ★ n-p 取向（docs/01 CHANNELS 為 final = (d,d,u) = 中子、initial = (u,u,d) = 質子，
#   即 Δm = m_n − m_p = +1.2933 MeV）⟹ 覆寫以對齊：
SPEC["n-p"] = ([-1, -1, +2], [+2, +2, -1])

# π⁺ − π⁰：π⁰ = (|uū> − |dd̄>)/√2 ⟹ 期望值 = 兩分量平均（交叉項 0）；
# 故係數 = π⁺ 各項 (權 +1)，減去 uū 與 dd̄ 各項（權 −1/2 各）
PI = dict(final=[+2, +1], pi0=[([-2, +2], F(1, 2)), ([+1, -1], F(1, 2))])


def qs(lst):
    return [F(q, 3) for q in lst]


def coeffs(qf, qi, wf=F(1), wi=F(1)):
    """回傳係數列表（自項 q²、對項 q_i q_j），final 帶 +wf、initial 帶 −wi"""
    out = []
    for q in qs(qf):
        out.append(+wf * q * q)
    for a, b in itertools.combinations(range(len(qf)), 2):
        out.append(+wf * qs(qf)[a] * qs(qf)[b])
    for q in qs(qi):
        out.append(-wi * q * q)
    for a, b in itertools.combinations(range(len(qi)), 2):
        out.append(-wi * qs(qi)[a] * qs(qi)[b])
    return out


def agg(qf, qi):
    """H2 聚合：A = ΔΣq²，B = ΔΣ_{i<j}q_iq_j"""
    A = sum(q * q for q in qs(qf)) - sum(q * q for q in qs(qi))
    B = sum(qs(qf)[a] * qs(qf)[b] for a, b in itertools.combinations(range(len(qf)), 2)) \
        - sum(qs(qi)[a] * qs(qi)[b] for a, b in itertools.combinations(range(len(qi)), 2))
    return A, B


def box(coeff_list):
    """一般正核箱：逐項權 ∈ [0,1] ⟹ 區間端點"""
    return (sum(min(F(0), c) for c in coeff_list),
            sum(max(F(0), c) for c in coeff_list))


def h2box(A, B):
    cs = [A * F(s) + B * F(p) for s in (0, 1) for p in (0, 1)]
    return min(cs), max(cs)


def k_min_req(E, lo, hi):
    """t(k)=E/k 單調 ⟹ 可行 k 集合為單一區間；回傳 (k_min, k_max) 或 (None,None)。
       以精確 Fraction 求端點，逐段取樣判可行性。"""
    bps = sorted({x for x in (E / lo, E / hi) if x > 0})
    edges = [F(0)] + [b for b in bps if b > 0] + [None]
    feas = []
    for i in range(len(edges) - 1):
        a, b = edges[i], edges[i + 1]
        mid = a * 2 if b is None else (a + b) / 2
        if mid == 0:
            continue
        t = E / mid
        if lo <= t <= hi:
            feas.append((a, b))
    if not feas:
        return (None, None)
    return (feas[0][0], feas[-1][1])


order = ["n-p", "K+-K0", "pi+-pi0", "S--S0", "S0-S+", "S--S+", "Xi--Xi0", "D+-D0"]

print("M11 scripts/16 — Q5：C9 判準之分解自由重寫")
print("=" * 84)
print(f"    k₀ = α·ħc/a₀ = {float(K0):.16f} MeV（a₀ = {A0_FM} fm）")

print("\n[1] 舊判準（H2 分解）重現 —— 須與 data/01 之 C9 同集合")
print(f"    {'channel':10s}{'A':>8s}{'B':>8s}{'t=E/k₀':>11s}{'H2 箱':>22s}{'舊判':>10s}")
old = {}
for name in order:
    E = F(E_CH[name]); t = E / K0
    if name == "pi+-pi0":
        A1, B1 = agg(PI["final"], [])
        A0a, B0a = agg(PI["pi0"][0][0], [])
        A0b, B0b = agg(PI["pi0"][1][0], [])
        # Δ = π⁺ − (分量A + 分量B)/2（自項與對項皆同處理；π⁺ 無 initial ⟹ agg(x,[])）
        A = A1 - (A0a + A0b) / 2
        B = B1 - (B0a + B0b) / 2
    else:
        A, B = agg(*SPEC[name])
    lo, hi = h2box(A, B)
    ok = lo <= t <= hi
    sign = (t > 0 and hi <= 0) or (t < 0 and lo >= 0)
    old[name] = dict(A=str(A), B=str(B), t=float(t), box=[float(lo), float(hi)],
                     feasible=ok, sign_blocked=sign)
    print(f"    {name:10s}{str(A):>8s}{str(B):>8s}{float(t):>+11.6f}"
          f"{('[' + format(float(lo), '+.4f') + ',' + format(float(hi), '+.4f') + ']'):>22s}"
          f"{('可行' if ok else ('符號類' if sign else '幅度類')):>10s}")

inf_old = [n for n in order if not old[n]["feasible"]]
sign_old = [n for n in order if old[n]["sign_blocked"]]
chk("P1 舊判 5/8 不可行且 2 條符號類", len(inf_old) == 5 and len(sign_old) == 2,
    f"不可行 = {inf_old}；符號類 = {sign_old}（與 data/01 C9 同）")

print("\n[2] 新判準（一般正核，逐項權 [0,1]）")
print(f"    {'channel':10s}{'係數項數':>9s}{'區間 [L,U]':>24s}{'t':>11s}{'分級':>5s}  備註")
new = {}
for name in order:
    E = F(E_CH[name]); t = E / K0
    if name == "pi+-pi0":
        cf = coeffs(PI["final"], [])
        for comp, w in PI["pi0"]:
            cf += coeffs([], comp, wf=F(0), wi=w)     # 只取 −w·(該分量各項)
        lo, hi = box(cf)
    else:
        cf = coeffs(*SPEC[name])
        lo, hi = box(cf)
    gen_ok = lo <= t <= hi
    kmin, kmax = k_min_req(E, lo, hi)
    if not gen_ok:
        if (t > 0 and hi <= 0) or (t < 0 and lo >= 0):
            grade, note = "R1", "符號封鎖（k 無關）"
        else:
            grade = "R2"
            note = ("需 k ≥ " + f"{float(kmin):.6g} MeV（{float(kmin / K0):.4g}×k₀）") if kmin else "無正 k 可解"
    elif not old[name]["feasible"]:
        grade, note = "E1", "分解依賴 ⟹ 降級為『未被排除』"
    else:
        grade, note = "P", "兩判準皆可行"
    new[name] = dict(t=float(t), lo=str(lo), hi=str(hi), lo_f=float(lo), hi_f=float(hi),
                     n_coeff=len(cf), gen_feasible=gen_ok, grade=grade, note=note,
                     k_min=float(kmin) if kmin else None,
                     k_min_over_k0=float(kmin / K0) if kmin else None)
    print(f"    {name:10s}{len(cf):>9d}"
          f"{('[' + format(float(lo), '+.4f') + ',' + format(float(hi), '+.4f') + ']'):>24s}"
          f"{float(t):>+11.6f}{grade:>5s}  {note}")

inf_new = [n for n in order if not new[n]["gen_feasible"]]
flip = [n for n in order if old[n]["feasible"] != new[n]["gen_feasible"]]
chk("P2 新箱 ⊇ 舊箱（no-go 集合單調收縮）", set(inf_new) <= set(inf_old),
    f"新 no-go = {inf_new}；舊 no-go = {inf_old}")
chk("P3 分解依賴判詞 = 舊 no-go − 新 no-go", sorted(flip) == sorted(set(inf_old) - set(inf_new)),
    f"降級 {len(flip)} 條 = {flip}")

print("\n[3] 分級")
grades = {g: [n for n in order if new[n]["grade"] == g] for g in ("R1", "R2", "E1", "P")}
for g in ("R1", "R2", "E1", "P"):
    print(f"    {g}: {len(grades[g])} 條  {grades[g]}")
chk("P4 R1∪R2 = 新 no-go 集合", sorted(grades["R1"] + grades["R2"]) == sorted(inf_new),
    f"嚴格 no-go = R1 {grades['R1']} ＋ R2 {grades['R2']}")

print("\n[4] 距門檻之不變性（k 需變動幾 %）")
margins = []
for n in inf_new:
    km = new[n]["k_min_over_k0"]
    margins.append((n, (km - 1) * 100 if km else None))
    if km is None:
        print(f"    {n:10s} 無正 k 可解（任何 k>0 皆不可行）")
    else:
        print(f"    {n:10s} 需 k_min = {new[n]['k_min']:.6f} MeV = {km:.6f}×k₀"
              f"（距現值 {((km - 1) * 100):+.4f}%）")
chk("P5 嚴格 no-go 皆俱正 k_min 且 > k₀（不退化）",
    all(m is not None and m > 0 for _, m in margins),
    "；".join(f"{n} {m:+.3f}%" for n, m in margins))

print("\n[5] Q5 結論")
print(f"    舊（H2 分解）：不可行 {len(inf_old)}/8 = {inf_old}")
print(f"    新（一般正核）：不可行 {len(inf_new)}/8 = {inf_new} ⟹ 嚴格 no-go（核無關）")
print(f"    分解依賴（降級）：{flip}")
print(f"    舊符號類 {sign_old} 中，新判仍符號類者：{grades['R1']}")

R.update(k0_MeV=float(K0), a0_fm=float(A0_FM), alpha_inv=float(1 / ALPHA),
         channels={n: dict(old[n], **new[n]) for n in order},
         h2_infeasible=inf_old, general_infeasible=inf_new,
         decomposition_dependent=flip,
         grades=grades, sign_blocked_old=sign_old, sign_blocked_general=grades["R1"],
         summary=dict(checks=len(R["checks"]), fail=sum(1 for c in R["checks"] if not c["ok"])))
print(f"\n檢查項 = {R['summary']['checks']}，FAIL = {R['summary']['fail']}")
os.makedirs(os.path.dirname(OUT_JSON), exist_ok=True)
with open(OUT_JSON, "w", encoding="utf-8") as fh:
    json.dump(R, fh, ensure_ascii=False, indent=1)
print(f"寫出 {os.path.basename(OUT_JSON)}")
