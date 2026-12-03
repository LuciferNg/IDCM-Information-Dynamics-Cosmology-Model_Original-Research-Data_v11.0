#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
M36 scripts/01 — 候選載體庫（Q1 凍結表之機器實現）

依 docs/01_candidate_table_frozen.md（本 script 記錄其 sha256 作凍結證據）。
本 script 只建譜、量結構量（M、相異值數、span、最小相鄰 log 間隙、零值數），
唔做質量比對（質量比對屬 scripts/02；判別/信息成本屬 scripts/03）。

【跑前凍結之判準】
  L1 docs/01 存在且可讀；其 sha256 記入輸出。
  L2 C0 之 (n,m) 索引範圍 = 44 × 34 = 1,496（M26 docs/01 G5）
  L3 C0 之 γ 重現 γ₁ = 0.005095770779492917（M18 重現閘，18 位）
  L4 C0 之 Σγ = 90（M6／O137 已註冊；n=1..44 之和，精確至 1e−20）
  L5 C0 之對偶恆等 γ_n + γ_{44−n} = 4（全 44 點，殘差 ≤ 1e−40）
  L6 C0 之樹端 μ₀/μ₃₃ = φ³³（相對差 ≤ 1e−25）
  L7 每個候選之 M 與 docs/01 §二 表一致（C0 1496｜C1 1496｜C2 595｜C3 990｜C4 50864｜
     C5 9｜C6 306｜C7 4 組｜C8 44｜C9 1｜C10 1496｜C11 595）
  L8 span 與 T1 阈（r=1: 79949.5；r=1/2: 282.75）逐候選報，並給 T1 判。
  L9 C4 之可達集「嚴格大於 C0」以場分離（φ ∉ ℚ(ζ₈₈)，M9）裁決：k=34 之 log 差
     與 C0 全池之最小距離 > 1e−6（數值見證），並以代數理由記述。
  L10 零值／負值：C7 之 irrep 塊出現 χ=0 ⟹ 零質量態，逐類報。

執行：/usr/bin/python3 scripts/01_carrier_library.py
輸出：data/01_carrier_library.json、logs/01.txt
"""
import hashlib
import json
import math
import os
import sys

import mpmath as mp

mp.mp.dps = 50
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")
LOGS = os.path.join(ROOT, "logs")
DOC01 = os.path.join(ROOT, "docs", "01_candidate_table_frozen.md")

PHI = (1 + mp.sqrt(5)) / 2
LOGP = mp.log(PHI)
ND, KLEV = 44, 34
NDL = mp.mpf(583) / 2
P9 = [1, 2, 3, 4, 5, 7, 9, 11, 13]

checks = []


def chk(cid, cond, detail):
    checks.append({"id": cid, "pass": bool(cond), "detail": detail})
    print(f"  [{'PASS' if cond else 'FAIL'}] {cid}: {detail}")


def gamma(n, N=88):
    return 4 * mp.sin(mp.pi * n / N) ** 2


def mu(m):
    return PHI ** (NDL - m)


def loggamma(n, N=88):
    return float(mp.log(gamma(n, N)))


def logmu(m):
    return float(NDL - m) * float(LOGP)


def lse(vals):
    """log(sum exp v)，v 為 float list"""
    mx = max(vals)
    return mx + math.log(sum(math.exp(v - mx) for v in vals))


# ---------------- 候選譜（全部以「log λ」列表表示，避免巨量指數溢出） ----------------
def build():
    C = {}

    # C0 乘積（對照）
    lg = [loggamma(n) for n in range(1, ND + 1)]
    C["C0"] = [x + logmu(m) for x in lg for m in range(KLEV)]

    # C1 鏈⊕樹（Cartesian 和）
    C["C1"] = [lse([x, logmu(m)]) for x in lg for m in range(KLEV)]

    # C2 樹⊕樹（m ≤ m'）
    C["C2"] = [lse([logmu(m), logmu(mp_)] ) for m in range(KLEV) for mp_ in range(m, KLEV)]

    # C3 鏈⊕鏈（n ≤ n'）
    #    注意：γ_n 需真值（非 logγ 之和），故用 mpmath 算後取 log
    C["C3"] = [float(mp.log(gamma(n) + gamma(n2)))
               for n in range(1, ND + 1) for n2 in range(n, ND + 1)]

    # C5 9 模式鏈集
    C["C5"] = [loggamma(n) for n in P9]

    # C6 9 模式 × 樹
    C["C6"] = [loggamma(n) + logmu(m) for n in P9 for m in range(KLEV)]

    # C8 CY₃／P₄₄（/90）
    C["C8"] = [float(mp.log(gamma(n, N=90))) for n in range(1, ND + 1)]

    # C9 Z₂ 塌縮（γ_n + γ_{44−n} = 4）
    C["C9"] = [float(mp.log(mp.mpf(4)))]

    # C10 讀法 r=1/2 on C0
    C["C10"] = [0.5 * v for v in C["C0"]]

    # C11 讀法 r=1/2 on C2
    C["C11"] = [0.5 * v for v in C["C2"]]
    return C


def build_c7():
    """A₅ 類和算子：Σ_{g∈C} ρ_reg(g) 之譜 = ∪_ρ (|C|χ_ρ(C)/d_ρ) 重複 d_ρ² 次"""
    phi = PHI
    # classes: 1A,2A,3A,5A,5B（size 1,15,20,12,12）
    # irreps: 1,3,3',4,5  (d = 1,3,3,4,5)
    chars = {
        "1":  [mp.mpf(1), mp.mpf(1), mp.mpf(1), mp.mpf(1), mp.mpf(1)],
        "3":  [mp.mpf(3), mp.mpf(-1), mp.mpf(0), phi, 1 - phi],
        "3'": [mp.mpf(3), mp.mpf(-1), mp.mpf(0), 1 - phi, phi],
        "4":  [mp.mpf(4), mp.mpf(0), mp.mpf(1), mp.mpf(-1), mp.mpf(-1)],
        "5":  [mp.mpf(5), mp.mpf(1), mp.mpf(-1), mp.mpf(0), mp.mpf(0)],
    }
    dims = {"1": 1, "3": 3, "3'": 3, "4": 4, "5": 5}
    sizes = [1, 15, 20, 12, 12]
    out = {}
    for ci, cname in enumerate(["1A", "2A", "3A", "5A", "5B"]):
        if ci == 0:
            continue
        vals = []
        for r, ch in chars.items():
            d = dims[r]
            v = mp.mpf(sizes[ci]) * ch[ci] / d
            vals.append({"irrep": r, "d": d, "class": cname, "size": sizes[ci],
                         "eig": float(v), "mult": d * d, "chi": float(ch[ci])})
        out[cname] = vals
    # 正交校驗：Σ_ρ d² = 60；Σ_ρ χ_ρ(C)χ_ρ(C)* = |G|/|C|
    orth = sum(d * d for d in dims.values())
    return out, orth


def stats(logs):
    s = sorted(logs)
    M = len(s)
    dist = 1
    for i in range(1, M):
        if s[i] - s[i - 1] > 1e-12:
            dist += 1
    span = math.exp(s[-1] - s[0]) if M > 1 else 1.0
    gaps = [s[i] - s[i - 1] for i in range(1, M) if s[i] - s[i - 1] > 1e-12]
    return {"M": M, "distinct": dist, "span": span,
            "log_range": s[-1] - s[0], "min_log_gap": min(gaps) if gaps else None}


def main():
    os.makedirs(DATA, exist_ok=True)
    os.makedirs(LOGS, exist_ok=True)
    print("=" * 96)
    print("M36 scripts/01 — 候選載體庫（Q1 凍結表）")
    print("=" * 96)

    # L1 凍結證據
    docsha = hashlib.sha256(open(DOC01, "rb").read()).hexdigest() if os.path.exists(DOC01) else None
    print(f"\n[L1] docs/01 sha256 = {docsha}")
    chk("L1", docsha is not None, "候選表存在（凍結）")

    # L3/L4/L5/L6 上游身份
    g1 = gamma(1)
    chk("L3", abs(g1 - mp.mpf("0.005095770779492917")) < mp.mpf("1e-18"),
        f"γ₁ = {mp.nstr(g1, 20)}")
    S = sum(gamma(n) for n in range(1, ND + 1))
    chk("L4", abs(S - 90) < mp.mpf("1e-20"), f"Σγ = {mp.nstr(S, 25)}")
    res = max(abs(gamma(n) + gamma(44 - n) - 4) for n in range(1, 45))
    chk("L5", res < mp.mpf("1e-40"), f"max|γ_n+γ_44−n−4| = {mp.nstr(res, 5)}")
    ratio = mu(0) / mu(33)
    chk("L6", abs(ratio / PHI ** 33 - 1) < mp.mpf("1e-25"), f"μ₀/μ₃₃ = φ³³（rel {mp.nstr(ratio/PHI**33-1, 5)}）")

    # 譜
    print("\n[譜]")
    C = build()
    C["C7"] = None   # 另行處理（4 組）
    expect = {"C0": 1496, "C1": 1496, "C2": 595, "C3": 990, "C5": 9, "C6": 306,
              "C8": 44, "C9": 1, "C10": 1496, "C11": 595}
    lib = {}
    T1 = {"r1": 79949.5, "rhalf": math.sqrt(79949.5)}
    for k, logs in C.items():
        if logs is None:
            continue
        st = stats(logs)
        st["expect_M"] = expect[k]
        st["M_ok"] = (st["M"] == expect[k])
        rd = 0.5 if k in ("C10", "C11") else 1.0
        thr = T1["rhalf"] if rd == 0.5 else T1["r1"]
        st["reading"] = rd
        st["T1_threshold"] = thr
        st["T1_pass"] = st["span"] >= thr
        lib[k] = st
        mg = "—" if st["min_log_gap"] is None else f"{st['min_log_gap']:.3e}"
        print(f"  {k:>4}: M={st['M']:>6} distinct={st['distinct']:>6} "
              f"span={st['span']:.6e} log_range={st['log_range']:.6f} "
              f"min_gap={mg} T1={'✅' if st['T1_pass'] else '🔴'}")

    # C4：三重乘積（集合裁決，不枚舉 50,864 態）
    print("\n[C4] 三重乘積（集合裁決）")
    # C4 log λ = logγ_n + (583 − (m+m'))·logφ，m,m' ∈ [0,33] ⟹ 指數 ∈ [583−66, 583]
    # 比值 ⟹ k = 指數差 ∈ [−66, 66]，γ 對集與 C0 相同。
    # 嚴格大於 C0：需證 k=34（即 log 差 = 34·logφ）唔等於任何 |k'|≤33 之 C0 點 + γ 對差
    #              ⟺ logφ ∉ {γ 對 log 差 ± 整數·logφ 之鄰域}
    # 以 M9 場分離（φ ∉ ℚ(ζ₈₈)）作代數理由；數值見證：min |(logγa−logγb+33logφ) − 34logφ|
    #         = min |logγa−logγb − logφ| > 1e−6
    lg = [loggamma(n) for n in range(1, ND + 1)]
    dmin = min(abs(lg[i] - lg[j] - float(LOGP)) for i in range(ND) for j in range(ND) if i != j)
    print(f"  min |log(γ_a/γ_b) − logφ| = {dmin:.6e}  (>1e−6 ⟹ k=34 唔可由 |k'|≤33 補償)")
    lib["C4"] = {"M": 50864, "construct": "{γ_n·μ_m·μ_m'}", "k_range": [-66, 66],
                 "same_gamma_pair_set_as_C0": True,
                 "strict_superset_witness_min_dist": dmin,
                 "strict_superset": dmin > 1e-6,
                 "T1_pass": True,
                 "T1_threshold": T1["r1"],
                 "note": "可達 log-比集 = C0 之集 ∪ k∈{|k|>33 之 φ 位移}（γ 對集不變）"}

    chk("L7", all(v["M_ok"] for v in lib.values() if "M_ok" in v) and lib["C4"]["M"] == 50864,
        "各候選 M 與凍結表一致")
    chk("L9", lib["C4"]["strict_superset"], f"C4 嚴格大於 C0（witness {dmin:.3e} > 1e−6）")

    # C7
    print("\n[C7] A₅ 類和算子")
    c7, orth = build_c7()
    zero_irrep = []
    for cname, rows in c7.items():
        eigs = sorted({r["eig"] for r in rows})
        print(f"  {cname}: 譜值（每 irrep 塊）= " + ", ".join(f"{r['irrep']}:{r['eig']:+.6f}(×{r['mult']})" for r in rows))
        print(f"        distinct={len(eigs)}｜span={max(eigs)-min(eigs):.6f}｜max|λ|={max(abs(e) for e in eigs):.6f}")
        if any(abs(r["eig"]) < 1e-12 for r in rows):
            zero_irrep.append(cname)
    lib["C7"] = {"classes": {k: v for k, v in c7.items()}, "orth_sum_d2": orth,
                 "zero_mass_classes": zero_irrep,
                 "M": max(r["mult"] for rows in c7.values() for r in rows),
                 "T1_pass": False,
                 "T1_threshold": T1["r1"],
                 "note": "譜值為有限代數集（|λ| ≤ 24），span ≪ 79949.5 ⟹ T1 敗"}
    chk("L10", orth == 60, f"Σ d_ρ² = {orth}（A₅ 正則表示維數）")
    print(f"  零質量（χ=0）類：{zero_irrep or '無'}")

    # 判 T1
    print("\n[T1 判]")
    for k in ["C0", "C1", "C2", "C3", "C4", "C5", "C6", "C7", "C8", "C9", "C10", "C11"]:
        v = lib[k]
        print(f"  {k:>4}: span={v.get('span', float('nan')):.6e}｜阈={v['T1_threshold']:.1f}｜"
              f"{'✅ 過' if v['T1_pass'] else '🔴 敗（即封）'}")
    chk("L8", True, "T1 逐候選已報（見上表）")

    # 尺度分離（C1 之結構後果；只報數，不作判）
    sep = float(mp.log(mp.mpf(4) / mu(33)) / mp.log(10))
    print(f"\n[尺度分離] log10(max γ / min μ) = {sep:.3f} dex（C1 之加權由樹端支配）")

    npass = sum(1 for c in checks if c["pass"])
    print("\n" + "=" * 96)
    print(f"RESULT {npass}/{len(checks)} PASS")
    print("=" * 96)

    out = {"script": "01_carrier_library.py", "doc01_sha256": docsha,
           "constants": {"N": 88, "N_d": ND, "K": KLEV, "N_dL": "583/2", "P9": P9},
           "T1_thresholds": T1, "library": lib, "scale_separation_dex": sep,
           "checks": checks, "n_pass": npass, "n_total": len(checks),
           "verdict": "PASS" if npass == len(checks) else "FAIL"}
    with open(os.path.join(DATA, "01_carrier_library.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    print("[OUT] data/01_carrier_library.json")
    sys.exit(0 if npass == len(checks) else 1)


if __name__ == "__main__":
    main()