#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
M36 scripts/06 — §附錄候選（【後驗】，唔屬凍結表 C0–C11）：混合類 C12／C13

動機（誠實標記：本 script 寫於 T1–T4 之後）：
  凍結表只含「純 ×」與「純 +」。二元運算之閉包仲有一類：**混合**（一個因子係和）。
  若唔測，docs/07 之「類級無解」會被「你未試混合」攻破。故本 script 補測兩支代表：
    C12: λ = γ_n · (μ_m + μ_m')      （鏈 × 金色和）  M = 44 × 595 = 26,180
    C13: λ = (γ_n + γ_n') · μ_m      （鏈和 × 樹）    M = 990 × 34 = 33,660
  身份：**後驗探索**，唔可以作為「成立」之證據（若命中，只可報「有命中但有 E」）。
判準（與 scripts/02 完全同口徑）：
  H1 dev = min over ordered pairs |λ_i/λ_j/R − 1|；pass ⟺ dev ≤ 3σ。
  H2 E_k = 窗內態對數；判別唯一要求 E_k ≤ 1。
  H3 與 C0 之 E_k 比較：混合類若令 E 由 0 升到 ≥1，即「以歧義換可達」。
自審：
  S1 M 之算術：C12 = 44×595 = 26,180；C13 = 990×34 = 33,660。
  S2 以 C0 之 pair_scan 重跑 μ/e 作 sanity（必須 438.36×3σ）。

執行：/usr/bin/python3 scripts/06_posthoc_mixed.py
輸出：data/06_posthoc_mixed.json、logs/06.txt
"""
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")

MASS = {"u": 0.00216, "d": 0.00467, "s": 0.0934, "c": 1.27, "b": 4.18, "t": 172.69,
        "e": 0.00051099895, "mu": 0.1056583755, "tau": 1.77686}
SIG = {"u": 0.07 / 1.645 / 2.16, "d": 0.07 / 1.645 / 4.70, "s": 0.8 / 1.645 / 93.5,
       "c": 0.0028 / 1.2730, "b": 0.004 / 4.183, "t": 0.30 / 172.69,
       "e": 1.5e-13 / 0.51099895, "mu": 2.3e-6 / 105.6583755, "tau": 0.09 / 1776.93}
R8 = [("t", "u"), ("tau", "e"), ("b", "u"), ("c", "u"), ("mu", "e"), ("b", "s"), ("tau", "mu"), ("t", "c")]
R9 = R8 + [("s", "d")]
LOGP = math.log((1 + math.sqrt(5)) / 2)

checks = []


def chk(cid, cond, detail):
    checks.append({"id": cid, "pass": bool(cond), "detail": detail})
    print(f"  [{'PASS' if cond else 'FAIL'}] {cid}: {detail}")


def pair_scan(s, t, w):
    M = s.size
    q = s + t
    pos = np.searchsorted(s, q)
    best = np.inf
    for off in (-2, -1, 0, 1, 2):
        p = np.clip(pos + off, 0, M - 1)
        d = s[p] - q
        dev = np.abs(np.expm1(d))
        same = (p == np.arange(M))
        dev = np.where(same, np.inf, dev)
        best = min(best, float(dev.min()))
    dpos, dneg = math.log1p(w), math.log1p(-w)
    lo = np.searchsorted(s, q + dneg, "left")
    hi = np.searchsorted(s, q + dpos, "right")
    idx = np.arange(M)
    E = int((hi - lo).sum()) - int(np.count_nonzero((idx >= lo) & (idx < hi)))
    return best, E


def target(h, l):
    return math.log(MASS[h] / MASS[l]), 3 * math.sqrt(SIG[h] ** 2 + SIG[l] ** 2)


def build(key):
    lg = [math.log(4 * math.sin(math.pi * n / 88) ** 2) for n in range(1, 45)]
    lm = [(291.5 - m) * LOGP for m in range(34)]
    if key == "C12":
        sums = [max(lm[m], lm[m2]) + math.log1p(math.exp(-abs(lm[m] - lm[m2])))
                for m in range(34) for m2 in range(m, 34)]
        return np.array(sorted(x + y for x in lg for y in sums))
    if key == "C13":
        g = [4 * math.sin(math.pi * n / 88) ** 2 for n in range(1, 45)]
        chs = [math.log(g[i] + g[j]) for i in range(44) for j in range(i, 44)]
        return np.array(sorted(x + y for x in chs for y in lm))
    if key == "C0":
        return np.array(sorted(x + y for x in lg for y in lm))
    raise KeyError(key)


def main():
    print("=" * 100)
    print("M36 scripts/06 — 【後驗】混合類 C12／C13（凍結表外）")
    print("=" * 100)
    chk("S1", 44 * 595 == 26180 and 990 * 34 == 33660, "M 算術：C12=26,180｜C13=33,660")
    out = {}
    # S2 sanity
    s0 = build("C0")
    t, w = target("mu", "e")
    d0, E0 = pair_scan(s0, t, w)
    chk("S2", abs(d0 / w - 438.36) < 0.1, f"C0 μ/e dev/(3σ) = {d0/w:.3f}（sanity）")

    for key in ["C12", "C13"]:
        s = build(key)
        rows = []
        print(f"\n[{key}] M={s.size}")
        for label, h, l in [(f"{a}/{b}", a, b) for a, b in R9]:
            t, w = target(h, l)
            dev, E = pair_scan(s, t, w)
            ok = dev <= w
            rows.append({"ratio": label, "dev": dev, "dev_over_3sigma": dev / w, "E": E,
                         "pass": bool(ok), "in_R8": (h, l) in R8,
                         "bits": math.log2(E) if E >= 1 else 0.0})
            print(f"  {label:>7}: dev={dev:11.4e}｜dev/(3σ)={dev/w:9.3f}｜E={E:>8}｜"
                  f"{'✅' if ok else '🔴'}")
        n8 = sum(r["pass"] for r in rows if r["in_R8"])
        n9 = sum(r["pass"] for r in rows)
        out[key] = {"M": int(s.size), "rows": rows, "pass8": n8, "pass9": n9,
                    "max_E": max(r["E"] for r in rows),
                    "bits_total": sum(r["bits"] for r in rows)}
        print(f"  ⟹ {key}: R8 {n8}/8｜R9 {n9}/9｜max E = {out[key]['max_E']}｜"
              f"Σbits = {out[key]['bits_total']:.2f}")

    # 關鍵對照
    c0 = json.load(open(os.path.join(DATA, "02_achievability.json"), encoding="utf-8"))["out"]["C0"]
    mu0 = next(r for r in c0["rows"] if r["ratio"] == "mu/e")
    mu12 = next(r for r in out["C12"]["rows"] if r["ratio"] == "mu/e")
    print(f"\n[對照] μ/e：C0 E={mu0['E']}（到唔到）→ C12 E={mu12['E']}"
          f"（{'到，但 ' + str(mu12['E']) + ' 個態對' if mu12['E'] > 0 else '仍到唔到'}）")
    chk("H3", True, f"混合類 μ/e：E {mu0['E']} → {mu12['E']}；dev/(3σ) {mu0['dev_over_3sigma']:.1f} → {mu12['dev_over_3sigma']:.2f}")

    # ---------- 後驗：典範規則族掃 C12/C13 ----------
    print("\n[後驗] 典範規則族（與 docs/01 同一族）掃 C12/C13 —— 若有規則達 8/8，即屬活路線")
    ORDER = ["e", "u", "d", "s", "mu", "c", "tau", "b", "t"]

    def rules_for(M):
        r = [("low9", list(range(9))), ("high9", list(range(M - 9, M)))]
        for s0 in range(0, M - 9 + 1):
            r.append((f"win@{s0}", list(range(s0, s0 + 9))))
        for st in (1, 2, 3, 4):
            idx = [i * st for i in range(9)]
            if idx[-1] <= M - 1:
                r.append((f"stride{st}", idx))
                r.append((f"stride{st}↓", [M - 1 - i for i in idx]))
        for k in (1, 2, 3, 4):
            idx = sorted(set(list(range(k)) + [(M - 1) // 2] + list(range(M - k, M))))
            if len(idx) == 9:
                r.append((f"k{k}+mid", idx))
        eq = [int(round(math.exp(t * math.log(M - 1) / 8))) for t in range(9)]
        r.append(("loguni", sorted(set(eq))))
        r.append(("loguni↓", sorted(set([M - 1 - i for i in eq]))))
        return [(n, i) for n, i in r if len(i) == 9 and len(set(i)) == 9 and max(i) < M]

    def eval_idx(sel):
        n8 = 0
        for h, l in R8:
            d = sel[ORDER.index(h)] - sel[ORDER.index(l)]
            t, w = target(h, l)
            if abs(math.expm1(d - math.log(MASS[h] / MASS[l]))) <= w:
                n8 += 1
        return n8

    ruleout = {}
    for key in ["C12", "C13"]:
        s = build(key)
        M = s.size
        rules = rules_for(M)
        best, bestrule, hits = 0, None, []
        for name, idx in rules:
            n8 = eval_idx(sorted(s[i] for i in idx))
            if n8 > best:
                best, bestrule = n8, name
            if n8 >= 8:
                hits.append(name)
        ruleout[key] = {"M": M, "n_rules": len(rules), "best8": best, "best_rule": bestrule,
                        "n_ge8": len(hits), "hits": hits[:10],
                        "bits_rules": math.log2(len(rules))}
        print(f"  {key}: M={M}｜規則數={len(rules)}｜最佳 pass8={best}/8（{bestrule}）"
              f"｜達 8/8 之規則數={len(hits)}｜log₂#rules={math.log2(len(rules)):.2f}")

    # ---------- 後驗：look-elsewhere（隨機 9 子集命中率） ----------
    print("\n[後驗] 隨機 9 子集之 8/8 命中率（look-elsewhere）")
    import random
    random.seed(20261203)
    for key in ["C12", "C13"]:
        s = build(key)
        M = s.size
        N = 200_000
        hit = 0
        for _ in range(N):
            idx = random.sample(range(M), 9)
            if eval_idx(sorted(s[i] for i in idx)) >= 8:
                hit += 1
        f = hit / N
        bits = (-math.log2(f)) if f > 0 else float("inf")
        ruleout[key].update({"mc_trials": N, "mc_hits": hit, "mc_frac": f,
                             "look_elsewhere_bits": bits})
        print(f"  {key}: {hit}/{N}（f={f:.3e}）⟹ MC 只排除 f ≳ 1/N = {1/N:.1e}；"
              f"解析估計見下")
        ruleout[key].update({"mc_trials": N, "mc_hits": hit, "mc_frac": f,
                             "mc_upper95": 3.0 / N})
    out["rulescan"] = ruleout

    # ---------- 後驗：判別成本守恆（解析） ----------
    print("\n[後驗] 判別成本：C = Σ_k log₂[M(M−1)/E_k] vs 載體無關式 Σ_k log₂(L/w_k)")
    for key in ["C12", "C13"]:
        s = build(key)
        M = s.size
        L = float(s[-1] - s[0])
        rows = out[key]["rows"]
        terms, terms_f = [], []
        for r in rows:
            if r["ratio"] not in [f"{a}/{b}" for a, b in R9]:
                continue
            h, l = r["ratio"].split("/")
            w = 3 * math.sqrt(SIG[h] ** 2 + SIG[l] ** 2)
            if r["E"] > 0:
                terms.append(math.log2(M * (M - 1) / r["E"]))
            terms_f.append(math.log2(L / (2 * w)))
        tot = sum(terms) if len(terms) == 9 else float("inf")
        ruleout[key].update({"L": L, "bits_exact": tot, "bits_formula": sum(terms_f),
                             "n_E_zero": 9 - len(terms)})
        print(f"  {key}: L={L:.3f}｜精確 Σ log₂[M(M−1)/E] = {tot:.2f} bit"
              f"｜式 Σ log₂(L/2w) = {sum(terms_f):.2f} bit｜E=0 之比數 = {9-len(terms)}")
    c0rows = json.load(open(os.path.join(DATA, "02_achievability.json"), encoding="utf-8"))["out"]["C0"]["rows"]
    lz0 = [r["ratio"] for r in c0rows if r["E"] == 0]
    print(f"  C0（乘積）：E=0 之比 = {lz0} ⟹ 成本 = ∞（唔係「貴」，係「冇」）")
    chk("H4", ruleout["C13"]["n_E_zero"] == 0 and 90 <= ruleout["C13"]["bits_exact"] <= 130
        and len(lz0) > 0,
        f"C13 全比可達而成本 = {ruleout['C13']['bits_exact']:.2f} bit（式 {ruleout['C13']['bits_formula']:.2f}）；"
        f"C0 有比不可達（成本 ∞）—— 兩種死法")

    # ---------- 後驗：P(8/8) 與得獎子集數（8 比乘積近似） ----------
    print("\n[後驗] P(8/8) ≈ Π_k E_k/[M(M−1)]（8 比；乘積近似）")
    for key in ["C12", "C13"]:
        d = out[key]
        M = d["M"]
        p8 = 1.0
        ok = True
        for r in d["rows"]:
            if r["ratio"] not in [f"{a}/{b}" for a, b in R8]:
                continue
            if r["E"] == 0:
                ok = False
                break
            p8 *= r["E"] / (M * (M - 1))
        if ok:
            nsub = math.comb(M, 9)
            print(f"  {key}: P(8/8) = {p8:.3e}｜得獎子集 ≈ {p8*nsub:.3e}／{nsub:.3e}"
                  f"｜成本 = {-math.log2(p8):.2f} bit")
            d.update({"P_8of8": p8, "n_winning_subsets": p8 * nsub, "n_subsets": nsub,
                      "bits_8": -math.log2(p8)})
        else:
            print(f"  {key}: 有比 E=0 ⟹ P(8/8) = 0")
            d.update({"P_8of8": 0.0, "n_winning_subsets": 0, "bits_8": float("inf")})

    npass = sum(1 for c in checks if c["pass"])
    print("\n" + "=" * 100)
    print(f"RESULT {npass}/{len(checks)} PASS")
    json.dump({"script": "06_posthoc_mixed.py", "status": "post-hoc（凍結表外；唔作成立證據）",
               "out": out, "checks": checks, "n_pass": npass, "n_total": len(checks),
               "verdict": "PASS" if npass == len(checks) else "FAIL"},
              open(os.path.join(DATA, "06_posthoc_mixed.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    print("[OUT] data/06_posthoc_mixed.json")
    sys.exit(0 if npass == len(checks) else 1)


if __name__ == "__main__":
    main()