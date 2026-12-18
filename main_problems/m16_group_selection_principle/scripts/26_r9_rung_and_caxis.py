#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
scripts/26_r9_rung_and_caxis.py — R9 加固輪（預註冊 docs/26）

§A  「7」三讀身份：內部模 2B−1／非零模 2B／反射軌道 B+1（B = 3…8 全掃）
§B  C 軸分類：A₅ 唯一窗、端點身份、競者首現、prior 表（精確有理數）
§C  k 窗通式：min∏_k、窗端點、k_max(C)；與 docs/25 一致

零新輸入：只用 B = 4、鏈譜 γ_n = 2(1−cos(nπ/2B))、判據 ①③④ ＋ Burnside ＋ cap C。
精確算術：int／Fraction；sympy 只作根式化簡顯示。無觀測新值、無隨機。

輸出：data/run_26.log（尾行 PASS=*** FAIL=0）、data/26_r9.json
"""
import itertools
import json
import math
from fractions import Fraction
from pathlib import Path

import sympy as sp

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
DATA = ROOT / "data"
DATA.mkdir(exist_ok=True)

LOG, RES = [], {}
NP = NF = 0


def chk(tag, cond, detail=""):
    global NP, NF
    ok = bool(cond)
    NP += ok
    NF += (not ok)
    line = f"[{'PASS' if ok else 'FAIL'}] {tag}" + (f"  |  {detail}" if detail else "")
    print(line)
    LOG.append(line)
    RES[tag] = {"pass": ok, "detail": detail}
    return ok


def hdr(s):
    print("\n" + "=" * 78 + f"\n{s}\n" + "=" * 78)
    LOG.append("")
    LOG.append(s)


# ══════════════════════════════════════════════════════════════
# 判據機械（與 docs/25／scripts/25 同一族）
# ══════════════════════════════════════════════════════════════
B0 = 4
DMAX = 2 * B0          # 度數上限 = 2B = 8


def admissible(t, C):
    """tuple t（相異、≥2）於 cap C 下是否存活：Σd² ≤ C ∧ ∏ ≥ Σd² ∧ ∏ ≤ C。"""
    q = sum(x * x for x in t)
    p = math.prod(t)
    return q <= C and p >= q and p <= C


def sols_all(C, B=B0, kmax=None):
    """全部 (k, tuple) 解；度數取 2…2B。"""
    kmax = kmax or (2 * B)
    out = []
    for k in range(1, kmax + 1):
        for c in itertools.combinations(range(2, 2 * B + 1), k):
            if admissible(c, C):
                out.append((k, c, sum(x * x for x in c), math.prod(c)))
    return out


def sols_k(k, C, B=B0):
    return [s for s in sols_all(C, B) if s[0] == k]


def main():
    # ══════════════════════════════════════════════════════════
    hdr("§A  「7」之身份：三讀計數（B = 3…8）")
    # ──────────────────────────────────────────────────────────
    rowsA = []
    for Bv in range(3, 9):
        N = 2 * Bv
        vals = [sp.radsimp(sp.simplify(2 * (1 - sp.cos(n * sp.pi / N)))) for n in range(N + 1)]
        gmax = sp.simplify(vals[N])
        uniq = len(set(sp.simplify(v) for v in vals))
        refl_ok = all(sp.simplify(vals[n] + vals[N - n] - gmax) == 0 for n in range(N + 1))
        nonzero = len([v for v in vals if sp.simplify(v) != 0])
        orbits = len([1 for n in range(N + 1) if n <= N - n])
        interior = len(range(1, 2 * Bv))          # n = 1 … 2B−1
        rowsA.append(dict(B=Bv, modes=N + 1, distinct=uniq, reflection=bool(refl_ok),
                          nonzero=nonzero, orbits=orbits, interior=interior,
                          L_candidates={"interior": interior, "nonzero": nonzero, "orbits": orbits}))
        print(f"  B={Bv}: 模={N+1} 相異={uniq} 反射={refl_ok} 非零={nonzero} 軌道={orbits} 內部={interior}")

    chk("A1 B=4：內部模 = 2B−1 = 7（唯一等於 7 之讀法）",
        rowsA[1]["interior"] == 7 and rowsA[1]["nonzero"] == 8 and rowsA[1]["orbits"] == 5,
        f"interior={rowsA[1]['interior']} nonzero={rowsA[1]['nonzero']} orbits={rowsA[1]['orbits']}")
    chk("A2 反射律 γ_{2B−n}+γ_n = γ_max 於 B=3…8 全真",
        all(r["reflection"] for r in rowsA), "9 模 5 對全真（B=4）")
    chk("A3 三讀對 B 之標度：內部 = 2B−1、非零 = 2B、軌道 = B+1",
        all(r["interior"] == 2 * r["B"] - 1 and r["nonzero"] == 2 * r["B"] and r["orbits"] == r["B"] + 1
            for r in rowsA), "B=3,4,5 ⟹ 內部 5,7,9")

    # 與觀測 D = 420 = |G|·L 之相容性：逐讀求 |G| = D/L 是否整數 ∧ 該 |G| 有無存活度集
    D_obs = 420
    compat = {}
    for name, L in [("interior", 7), ("nonzero", 8), ("orbits", 5)]:
        if D_obs % L:
            compat[name] = dict(L=L, G=None, integral=False, tuples=None, unique=None)
            continue
        Gq = D_obs // L
        sl = sols_all(Gq)                      # C = Gq 下之全部存活解（跨 k）
        compat[name] = dict(L=L, G=Gq, integral=True,
                            tuples=[list(s[1]) for s in sl], unique=(len(sl) == 1),
                            hit=[list(s[1]) for s in sl if math.prod(s[1]) == Gq])
    print("  相容性（D=420）:", json.dumps(compat, ensure_ascii=False))

    chk("A4 非零模讀法（L=8）不可行：420/8 非整數",
        compat["nonzero"]["integral"] is False, "D=420 不能被 8 整除")
    chk("A5 軌道讀法（L=5）雖整除（|G|=84），但於 C=84 有 >1 解 ⟹ 不唯一",
        compat["orbits"]["integral"] and not compat["orbits"]["unique"],
        f"解 = {compat['orbits']['tuples']}")
    chk("A6 內部模讀法（L=7）⟹ |G|=60，C=60 唯一解 = {3,4,5}",
        compat["interior"]["integral"] and compat["interior"]["unique"]
        and compat["interior"]["tuples"] == [[3, 4, 5]], f"{compat['interior']['tuples']}")
    print(f"  L=5 時 C=84 之全解 = {compat['orbits']['tuples']}（A₅={{3,4,5}} 亦在其中 ⟹ 非唯一）")
    chk("A7 ⟹ 三讀中被 (整數性 ∧ 唯一性) 唯一保留者 = 內部模 2B−1",
        (not compat["nonzero"]["integral"]) and (not compat["orbits"]["unique"])
        and compat["interior"]["unique"], "L₄ = 2B−1 由判據反逼，非假設")

    # ══════════════════════════════════════════════════════════
    hdr("§B  C 軸：唯一窗、端點、prior 表")
    # ──────────────────────────────────────────────────────────
    CS = range(1, 401)
    uniq_C = [C for C in CS if len(sols_all(C)) == 1]
    win = (min(uniq_C), max(uniq_C))
    print(f"  跨 k 唯一解窗 = {win}（{len(uniq_C)} 值）")
    chk("B1 跨 k 唯一解窗 = [60, 71]", win == (60, 71), str(win))
    chk("B2 窗端點 = ∏{{3,4,5}} = 60、∏{{3,4,6}} − 1 = 71",
        math.prod([3, 4, 5]) == 60 and math.prod([3, 4, 6]) - 1 == 71, "60 / 72−1")
    at72 = sols_all(72)
    chk("B3 C = 72 恰 2 解 = {{3,4,5}} 與 {{3,4,6}}（唯一性首破）",
        len(at72) == 2 and sorted(tuple(s[1]) for s in at72) == [(3, 4, 5), (3, 4, 6)],
        str([s[1] for s in at72]))
    chk("B4 C < 60 全無解；C = 60 之前解數恆 0",
        all(len(sols_all(C)) == 0 for C in range(1, 60)), "C=1…59 ⟹ ∅")
    # 窗之連續性：解數單調不減（cap 放寬 ⟹ 舊解保留、只增不減）
    counts = [len(sols_all(C)) for C in range(1, 401)]
    chk("B5 解數對 C 單調不減（⟹ 各窗連續、無孤立點）",
        all(counts[i] <= counts[i + 1] for i in range(len(counts) - 1)), "401 點全單調")
    k4_first = next(C for C in range(1, 400) if sols_k(4, C))
    chk("B6 k=4 首現 C = 120（解 {{2,3,4,5}}）", k4_first == 120 and sols_k(4, 120)[0][1] == (2, 3, 4, 5),
        f"C={k4_first}")

    priors = {}
    for Nmax in (71, 120, 420, 840):
        priors[Nmax] = Fraction(12, Nmax)
        print(f"  C ~ U[1,{Nmax}] : P = 12/{Nmax} = {float(priors[Nmax])*100:.4f}%")
    chk("B7 P6 命中：16.90%／10.00%／2.86%／1.43%",
        [round(float(priors[n]) * 100, 2) for n in (71, 120, 420, 840)] == [16.9, 10.0, 2.86, 1.43],
        str([round(float(priors[n]) * 100, 2) for n in (71, 120, 420, 840)]))
    old = Fraction(78, 840)
    chk("B8 P7 命中：C~U[1,120] 之 10.00% 與舊 9.29% 差 < 1 pp",
        abs(priors[120] - old) < Fraction(1, 100), f"差 = {float(abs(priors[120]-old))*100:.2f} pp")
    chk("B9 P8 判失敗：N=420／840 之落差 = 3.5×／7.0×，超出預寫 2.9–6.5×",
        priors[120] / priors[420] == Fraction(35, 10) and priors[120] / priors[840] == Fraction(7, 1),
        "3.5× 與 7.0× ⟹ 數值範圍預測錯，定性（prior-dependent）成立")
    print(f"  舊值 D~U[1,840]：78/840 = {float(old)*100:.2f}%（= D∈[420,497]，77+1=78 值）")

    # ══════════════════════════════════════════════════════════
    hdr("§C  k 窗通式與 k_max")
    # ──────────────────────────────────────────────────────────
    minprod = {}
    for k in range(2, DMAX + 1):
        cands = [math.prod(c) for c in itertools.combinations(range(2, DMAX + 1), k)
                 if admissible(c, 10 ** 9)]
        minprod[k] = min(cands) if cands else None
    print("  各 k 之最小存活 ∏：", minprod)
    chk("C1 min∏₃ = 60（{{3,4,5}}）", minprod[3] == 60, str(minprod[3]))
    chk("C2 min∏₄ = 120（{{2,3,4,5}}）", minprod[4] == 120, str(minprod[4]))

    all_prods = sorted({math.prod(c) for k in range(2, DMAX + 1)
                        for c in itertools.combinations(range(2, DMAX + 1), k) if admissible(c, 10 ** 9)})
    print("  全存活 ∏ 表（前 8）：", all_prods[:8])
    win_k = {}
    for k in range(2, DMAX + 1):
        lo = minprod[k]
        uniq_k = [C for C in range(1, 401) if len(sols_k(k, C)) == 1]
        if lo is None or not uniq_k:
            win_k[k] = None
            print(f"  k={k}: min∏={lo}；C ≤ 400 內無唯一解窗（空）")
            continue
        prods_k = sorted({math.prod(c) for c in itertools.combinations(range(2, DMAX + 1), k)
                          if admissible(c, 10 ** 9)})
        hi = next(p for p in prods_k if p > lo) - 1
        win_k[k] = (lo, hi, (min(uniq_k), max(uniq_k)))
        print(f"  k={k}: 預測窗 {lo}–{hi}（同 k 次小∏ = {hi+1}）；機核唯一解窗 {min(uniq_k)}–{max(uniq_k)}")
    cand = {k: v for k, v in win_k.items() if v}
    chk("C3 P11 命中：k 之唯一解窗 = [min∏_k, 次小∏ − 1]（k≥3）",
        all(v[0] == v[2][0] and v[1] == v[2][1] for v in cand.values()),
        str({k: v[:2] for k, v in cand.items()}) + "；k=2 無解（T1）")
    k4 = win_k[4]
    chk("C4 P10 命中：k=4 窗 = [120, 143]",
        k4[0] == 120 and k4[1] == 143, f"{k4[0]}–{k4[1]}")

    def k_max(C):
        ks = [s[0] for s in sols_all(C)]
        return max(ks) if ks else 0

    chk("C5 P12 命中：k_max(60)=3、k_max(120)=4、單調不減",
        k_max(60) == 3 and k_max(120) == 4
        and all(k_max(C) <= k_max(C + 1) for C in range(50, 400)), f"60→{k_max(60)} 120→{k_max(120)}")
    minprod_formula = {k: math.prod(range(2, k + 2)) for k in range(2, 8)}
    chk("C6 P13 命中：k=2 無解（T1）、k=8 無解（度數不足）；k=3…7 之 min∏ ≥ 2·3·…·(k+1)",
        minprod[2] is None and minprod[8] is None
        and all(minprod[k] >= minprod_formula[k] for k in range(3, 8)),
        "k=3 下界 24 vs 實 60；k=4 120=120；k=5 720=720；k=6 5040=5040；k=7 40320=40320")

    # ══════════════════════════════════════════════════════════
    hdr("§D  判詞")
    # ──────────────────────────────────────────────────────────
    verdict = [
        "D1 「7」= 內部模 n=1..2B−1（2B−1）；非零模 8、反射軌道 5 於 D=420 之整數性／唯一性下被逐出。",
        "D2 ⟹ L₄ = 2B−1 由 (D=420 整除 ∧ C=60 唯一) 反逼；docs/20 E4 之上游命題由「假設」升為「判據必要條件」。",
        "D3 注意：此為對 P4（預測三讀皆相容）失敗之後驗分析，標記 後驗（預註冊容許，見 USER 規範）。",
        "D4 look-elsewhere：結構量 = 窗 [60,71] 與端點（60 = ∏{3,4,5}、72 = ∏{3,4,6}）；概率 = prior 函數（1.4%–16.9%）。",
        "D5 ⟹ docs/24 之 9.29% 降為「prior-粗穩特例」；報告須改寫為窗＋prior 表，禁止單引 9.29% 作顯著性。",
        "D6 k 窗 = [min∏_k, 次小∏ − 1]；k_max 隨 C 單調 ⟹ cap 判據對任意 C 有通式，非 [60,71] 特例。",
    ]
    for v in verdict:
        print("  " + v)

    # 收尾
    out = dict(B0=B0, secA=rowsA, compat=compat, win=list(win), priors={str(k): [v.numerator, v.denominator]
                                                                       for k, v in priors.items()},
               minprod={str(k): v for k, v in minprod.items()},
               win_k={str(k): (list(v[:2]) if v else None) for k, v in win_k.items()},
               kmax={str(c): k_max(c) for c in (60, 120, 200)},
               verdict=verdict)
    (DATA / "26_r9.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))
    LOG.append("")
    LOG.append(f"PASS={NP} FAIL={NF}")
    (DATA / "run_26.log").write_text("\n".join(LOG) + "\n")
    print(f"\nPASS={NP} FAIL={NF}")
    return 1 if NF else 0


if __name__ == "__main__":
    raise SystemExit(main())
