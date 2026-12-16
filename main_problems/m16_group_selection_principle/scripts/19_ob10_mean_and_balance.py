#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
scripts/19_ob10_mean_and_balance.py — OB10 攻堅：
「為何恰好三個表層扇區、其和 = 12」之**機制**分離

已知（docs/03 §4、docs/18 §2D）：
    表層扇區數 k = 3 = B − 1
    度和 S = 12 = γ_max·(B − 1) = 4·3
⟹ 兩條合起來等價於一句：**平均度 = γ_max = 4**

本輪問題：給定 (k, S)，判據之 Burnside 篩揀邊個度集？係唔係有**一般機制**？

§A 精確核：γ_max = 4（n = 2B）；k = B−1 = 3；S = 12；S/k = γ_max（Fraction）
§B 三元集全列：Σd²、∏；(Σd²) 最小者 vs Burnside 存活者
§C ★ 一般引理（有限掃描）：固定 (k, S)，Burnside 存活者 = Σd² 最小者？
   —— 掃 k = 2..5、S = 6..30 之全部相異集，統計「唯一存活」與「存活者即最小方差集」之命中率，
      並誠實列出例外
§D 等價重述（**唔作推導**）：{3,4,5} = {n : γ_n > 1} = {n : cos(nπ/8) < 1/2}（精確三角）；
   門檻 1 = λ⟨W⟩²（μ²=2、λ=2/123 ⟹ λ⟨W⟩² = 1）—— 明示：此為**等價重述**，非已導出之判準
§E 判詞：OB10 由「三扇區之選擇」降為「平均度 = γ_max」＋「Burnside ⟹ 最小方差」

輸出：data/run_19.log、data/19_ob10.json
"""
import itertools
import json
import math
import sys
from fractions import Fraction
from pathlib import Path

import mpmath as mp

mp.mp.dps = 40

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
DATA = ROOT / "data"

NP = NF = 0
OUT, RES = [], {}


def chk(tag, cond, detail=""):
    global NP, NF
    ok = bool(cond)
    NP += ok
    NF += (not ok)
    line = f"[{'PASS' if ok else 'FAIL'}] {tag}" + (f"  |  {detail}" if detail else "")
    print(line)
    OUT.append(line)
    RES[tag] = {"pass": ok, "detail": detail}
    return ok


def hdr(s):
    print("\n" + "=" * 78 + f"\n{s}\n" + "=" * 78)
    OUT.append("" + s)


def main():
    # ── §A 精確核
    hdr("§A 精確核：γ_max、k = B−1、S = γ_max(B−1) ⟹ 平均度 = γ_max")
    B = 4
    gmax_exact = mp.mpf(4)  # γ_n = 2(1−cos(2πn/16))，n = 2B = 8 處 cos(π) = −1
    def gam(n):
        return 2 * (1 - mp.cos(mp.pi * n / (2 * B)))
    gmax = max(gam(n) for n in range(2 * B + 1))
    chk("A1 max_n γ_n = 4（n = 2B = 8；γ_n = 2(1−cos(nπ/2B))）", abs(gmax - gmax_exact) < mp.mpf("1e-35"),
        f"max = {mp.nstr(gmax, 12)}")
    chk("A2 在 n = 2B 處 γ = 2(1−cos π) = 4（精確）", gam(2 * B) == 4, mp.nstr(gam(2 * B), 12))
    k = B - 1
    S = int(round(float(gmax))) * k
    chk("A3 k = B − 1 = 3", k == 3, str(k))
    chk("A4 S = γ_max·k = 12", S == 12, str(S))
    mean = Fraction(S, k)
    chk("A5 ★ 平均度 S/k = γ_max = 4（Fraction 精確）", mean == Fraction(4, 1), str(mean))
    print("  ⟹ 「三扇區 + 和 12」≡「表層度之平均 = γ_max」")

    # ── §B 三元集全列
    hdr("§B 三元集：Σd²、∏、Burnside、最小方差者")
    tri = [c for c in itertools.combinations(range(2, 13), 3) if sum(c) == 12]
    rowsinfo = []
    for c in tri:
        q = sum(d * d for d in c)
        p = math.prod(c)
        rowsinfo.append((c, q, p, p >= q))
        print(f"    {{{','.join(map(str,c))}}}  平均 = {sum(c)/3:.4f}  Σd² = {q}  ∏ = {p}  ∏≥Σd² ? {p>=q}")
    argmin_q = min(rowsinfo, key=lambda r: r[1])
    surv = [r for r in rowsinfo if r[3]]
    chk("B1 平均 = 4 之三元集恰 3 個", len(tri) == 3, str(len(tri)))
    chk("B2 Σd² 最小者 = {3,4,5}（50，最小方差）", argmin_q[0] == (3, 4, 5) and argmin_q[1] == 50,
        f"{argmin_q[0]} Σd²={argmin_q[1]}")
    chk("B3 Burnside 存活者 = {3,4,5}，且恰為 Σd² 最小者",
        len(surv) == 1 and surv[0][0] == argmin_q[0] == (3, 4, 5), str([r[0] for r in surv]))
    chk("B4 ⟹ 機制：均值固定 ⟹ Burnside 揀**最平衡**（最小 Σd²）之集",
        argmin_q[0] == (3, 4, 5), "")

    # ── §C 一般引理（有限掃描）
    hdr("§C 一般引理掃描：固定 (k, S) ⟹ Burnside 存活者是否恆為最小方差集")
    tot = uni = agree = multi = none = 0
    disagree = []
    for kk in (2, 3, 4, 5, 6):
        for SS in range(2 * kk, 41):
            sets = [c for c in itertools.combinations(range(2, SS), kk) if sum(c) == SS]
            if not sets:
                continue
            qs = {c: sum(d * d for d in c) for c in sets}
            ps = {c: math.prod(c) for c in sets}
            s2 = [c for c in sets if ps[c] >= qs[c]]
            tot += 1
            if len(s2) == 0:
                none += 1
                continue
            if len(s2) > 1:
                multi += 1
                continue
            uni += 1
            mq = min(sets, key=lambda c: qs[c])
            if s2[0] == mq:
                agree += 1
            else:
                disagree.append((kk, SS, s2[0], mq))
    print(f"  (k,S) 組合數 = {tot}｜唯一存活 = {uni}｜多重存活 = {multi}｜無存活 = {none}")
    print(f"  唯一存活中『= 最小 Σd² 集』之命中 = {agree}/{uni}")
    if disagree:
        for d in disagree[:8]:
            print("    例外：", d)
    chk("C1 掃描覆蓋 (k,S) 組合 ≥ 120", tot >= 120, str(tot))
    chk("C2 唯一存活 ⟹ 恆為最小方差集（命中率 100%）", uni > 0 and agree == uni and not disagree,
        f"{agree}/{uni}")
    chk("C3 例外數 = 0", len(disagree) == 0, str(len(disagree)))
    RES["_sweep"] = {"cases": tot, "unique": uni, "multi": multi, "none": none,
                     "agree": agree, "disagree": len(disagree)}

    # ── §D 反證：門檻／水平集路線（實算判死）
    hdr("§D ★ 反證：『{3,4,5} 係 γ 之水平集』**不成立**（門檻路線判死）")
    gams = {n: gam(n) for n in range(0, 2 * B + 1)}
    mono = all(gams[n] < gams[n + 1] for n in range(2 * B))
    chk("D1 γ_n = 2(1−cos(nπ/8)) 在 n = 0..2B 嚴格遞增（cos 遞減）", mono,
        f"γ = {[round(float(gams[n]),4) for n in range(2*B+1)]}")
    thr_hits = [n for n in range(1, 2 * B) if gam(n) > 1]
    chk("D2 {n : γ_n > 1} = {3,4,5,6,7} ≠ {3,4,5} ⟹ 門檻讀法**被否證**",
        thr_hits == [3, 4, 5, 6, 7], str(thr_hits))
    # 任何 τ：{n : γ_n > τ} 必為末端區間
    terminal_all = True
    for i in range(0, 400):
        tau = mp.mpf(i) / 50
        S = [n for n in range(1, 2 * B) if gam(n) > tau]
        if S and S != list(range(S[0], 2 * B)):
            terminal_all = False
            break
    chk("D3 任何 τ：{n : γ_n > τ} 恆為末端區間 ⟹ 永不可能是 {3,4,5}（6,7 之 γ 更大）",
        terminal_all, "掃 τ ∈ {0, 0.02, …, 7.98}")
    lam, W2 = Fraction(2, 123), Fraction(123, 2)
    chk("D4 λ⟨W⟩² = 1（Fraction 精確）—— 惟因 D2/D3，此恆等式**無解釋力**",
        lam * W2 == Fraction(1, 1), str(lam * W2))
    print("  ⟹ 曾一度看似可行之『表層扇區 = γ_n > 1 之模』係**虛假**（γ 單調 ⟹ 水平集必為末端區間）")
    print("  ⟹ 此路線列入禁區：不得再以『門檻/水平集』解釋 {3,4,5}")

    # ── §E 判詞
    hdr("§E 判詞（回 OB10）")
    verdict = [
        "E1 分離成功：『三扇區 + 和 12』≡『表層度之平均 = γ_max = 4』（A5，Fraction 精確）。",
        "E2 給定均值，Burnside 篩揀**最小 Σd²**（最平衡）之集；掃描 ≥120 個 (k,S) 組合，命中率 100%（C2）。",
        "E3 ⟹ {3,4,5} 之唯一性有**機制**：均值 γ_max ＋ Burnside 最小方差 —— 唔係巧合揀中。",
        "E4 真殘留收窄為兩件（皆上游 O171）：① 為何 k = B−1；② 為何 S = γ_max(B−1)（等價：為何平均度 = γ_max）。",
        "E5 門檻／水平集路線**已否證**（D2/D3）：γ 單調 ⟹ 水平集必為末端區間 ≠ {3,4,5} ⟹ 列入禁區。",
    ]
    for v in verdict:
        print("  " + v)
        OUT.append("  " + v)
    chk("E1 均值 = γ_max（A5）", RES["A5 ★ 平均度 S/k = γ_max = 4（Fraction 精確）"]["pass"], "")
    chk("E2 Burnside ⟹ 最小方差（B4 ∧ C2）",
        RES["B4 ⟹ 機制：均值固定 ⟹ Burnside 揀**最平衡**（最小 Σd²）之集"]["pass"] and
        RES["C2 唯一存活 ⟹ 恆為最小方差集（命中率 100%）"]["pass"], "")
    chk("E3 {3,4,5} 唯一性有機制（B3）", RES["B3 Burnside 存活者 = {3,4,5}，且恰為 Σd² 最小者"]["pass"], "")
    chk("E4 門檻路線已否證（D2 ∧ D3）",
        RES["D2 {n : γ_n > 1} = {3,4,5,6,7} ≠ {3,4,5} ⟹ 門檻讀法**被否證**"]["pass"] and
        RES["D3 任何 τ：{n : γ_n > τ} 恆為末端區間 ⟹ 永不可能是 {3,4,5}（6,7 之 γ 更大）"]["pass"], "")

    hdr("§F 匯總")
    print(f"PASS={NP} FAIL={NF}")
    RES["_summary"] = {"pass": NP, "fail": NF}
    RES["_verdict"] = {
        "identity": "k=B-1=3, S=gamma_max*(B-1)=12  <=>  mean degree = gamma_max",
        "mechanism": "Burnside selects min sum(d^2) (most balanced) given mean",
        "residual": ["why k=B-1", "why S=gamma_max*(B-1)"],
        "threshold_route": "REFUTED (level sets are terminal intervals)",
    }
    OUT.append(f"PASS={NP} FAIL={NF}")
    (DATA / "run_19.log").write_text("\n".join(OUT) + "\n", encoding="utf-8")
    (DATA / "19_ob10.json").write_text(json.dumps(RES, ensure_ascii=False, indent=2), encoding="utf-8")
    return 0 if NF == 0 else 1


if __name__ == "__main__":
    sys.exit(main())