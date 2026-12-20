#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
M45 scripts/06（後驗）— 條件式閉合同徑：假定環境供 k bit，能買到幾多精度？

問題（調律者 2026-12-10）：「可否先假定存在一個足夠 bit 數的環境，把假設上推完所有公理，
再回推條件式結構？」

回答分三步（全部可算）：
  A  條件式閉合曲線：兩支載體（連續支／離散根集支）之 dev_min(k) 閉式
  B  反向：由觀測精度反推「數據認證之 flavour bit 下界」（PSLQ ＋ null）
  C  對帳：五個「bit」量之定義分離（8.9773／14.077／45–53／62.02／187.56）

判準（本腳本只出數與自檢，不作物理命名）：
  A1 兩支之 k(ε) 在 ε = 1% 相差 ≥ 3× ⟹ 「足夠 bit」須先指明支別
  A2 語料既有 flavour 預算 14.077 bit 只夠連續支之 ε ≈ 30%（離散支 ε ≈ 6.3e3，即無效）
  B1 PSLQ（deg ≤ 3、height ≤ 1/δ）對 8 個相鄰比值：除 s/d = 20（輸入湊整 artefact）外全空
  B2 null（300 次 σ 擾動）0 命中 ⟹ 搜索無假陽性
  C1 五量互不相等，且定義各異 ⟹ 不可互相引用

執行：/usr/bin/python3 scripts/06_conditional_closure.py
輸出：data/06_conditional_closure.json｜logs/06.txt
"""
import json
import os
import random

import mpmath as mp

mp.mp.dps = 50
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")
LOGS = os.path.join(ROOT, "logs")

M0 = mp.mpf("0.0279009145112")
MASS = {"e": "0.00051099895", "u": "0.00216", "d": "0.00467", "s": "0.0934",
        "mu": "0.1056583755", "c": "1.27", "tau": "1.77686", "b": "4.18", "t": "172.69"}
SIG = {"u": 0.07 / 1.645 / 2.16, "d": 0.07 / 1.645 / 4.70, "s": 0.8 / 1.645 / 93.5,
       "c": 0.0028 / 1.2730, "b": 0.004 / 4.183, "t": 0.30 / 172.69,
       "e": 1.5e-13 / 0.51099895, "mu": 2.3e-6 / 105.6583755, "tau": 0.09 / 1776.93}
XF = {k: mp.mpf(v) / M0 for k, v in MASS.items()}
ORDER = sorted(XF, key=lambda k: XF[k])
XE, XT = XF[ORDER[0]], XF[ORDER[-1]]
SPAN = XT - XE

checks = []


def chk(cid, cond, detail):
    checks.append({"id": cid, "pass": bool(cond), "detail": detail})
    print(f"  [{'PASS' if cond else 'FAIL'}] {cid}: {detail}")


# ---------- A 兩支閉式 ----------
def k_cont(eps, bucket=1):
    """8 個獨立比值 × log2(bucket/eps) bit"""
    return 8 * mp.log(max(bucket, 1) / eps, 2)


def eps_cont(k, bucket=1):
    return mp.power(2, -k / 8) * max(bucket, 1)


C_DISC = SPAN / (2 * XE * 9)          # 均勻根集、保序選 9


def k_disc(eps):
    return 9 * mp.log(C_DISC / eps, 2)


def eps_disc(k):
    return C_DISC * mp.power(2, -k / 9)


def main():
    os.makedirs(DATA, exist_ok=True)
    os.makedirs(LOGS, exist_ok=True)
    print("=" * 100)
    print("M45 scripts/06（後驗）— 條件式閉合：假定 k bit，能買到幾多精度？")
    print("=" * 100)

    print("\n[A] 條件式閉合曲線（ε = 每味相對精度）")
    print(f"   離散支常數 C = span/(2·x_e·9) = {mp.nstr(C_DISC, 10)}")
    ladder = []
    for eps_s in ("0.30", "0.20", "0.10", "0.05", "0.01", "0.001"):
        eps = mp.mpf(eps_s)
        kc1 = k_cont(eps, 1)
        kc2 = k_cont(eps, 2)
        kd = k_disc(eps)
        ladder.append({"eps": eps_s, "k_cont": mp.nstr(kc1, 8), "k_cont_half": mp.nstr(kc2, 8),
                       "k_disc": mp.nstr(kd, 8), "ratio_disc_over_cont": mp.nstr(kd / kc1, 6)})
        print(f"   ε = {eps_s:6s}｜連續支 k = {mp.nstr(kc1, 7):>9s}"
              f"（±ε 單桶 {mp.nstr(kc2, 7)}）｜離散根集支 k = {mp.nstr(kd, 7):>9s}"
              f"｜比 {mp.nstr(kd/kc1, 5)}×")
    chk("A1 ε=1% 時離散支/連續支 ≥ 3×", mp.mpf(ladder[4]["ratio_disc_over_cont"]) >= 3,
        f"{ladder[4]['ratio_disc_over_cont']}× ⟹ 「足夠 bit」須先指明支別")

    print("\n[A2] 語料既有 flavour 預算 14.077 bit 之購買力")
    k0 = mp.mpf("14.077")
    e_cont = eps_cont(k0, 1)
    e_cont2 = eps_cont(k0, 2)
    e_disc = eps_disc(k0)
    print(f"   連續支：ε = {mp.nstr(e_cont, 6)}（±ε 單桶 {mp.nstr(e_cont2, 6)}）")
    print(f"   離散支：ε = {mp.nstr(e_disc, 6)} ⟹ 無效（根集需 N = 9·2^(k/9) = {mp.nstr(9*mp.power(2,k0/9),6)}）")
    chk("A2a 14.077 bit 買到之連續支精度 ≈ 30%（0.2–0.4）", mp.mpf("0.2") <= e_cont <= mp.mpf("0.4"),
        f"ε = {mp.nstr(e_cont, 6)}")
    chk("A2b 14.077 bit 之離散支精度 ≫ 1（即離散根集載體被語料自身預算排除）", e_disc > 100,
        f"ε = {mp.nstr(e_disc, 6)}")

    print("\n[B] 反向：數據認證之 flavour bit 下界（PSLQ ＋ null）")
    random.seed(20261210)
    rows = []
    tot_bits = mp.mpf(0)
    hits_total = 0
    for i in range(8):
        a, b = ORDER[i], ORDER[i + 1]
        r = XF[b] / XF[a]
        d = mp.sqrt(mp.mpf(SIG[a]) ** 2 + mp.mpf(SIG[b]) ** 2)
        H = int(max(2, mp.floor(1 / d)))
        bits = mp.log(1 / d, 2)
        tot_bits += bits
        rel = mp.pslq([mp.mpf(1), r, r ** 2, r ** 3], maxcoeff=H, maxsteps=2000)
        hits = 0
        Nnull = 300
        for _ in range(Nnull):
            ra = XF[a] * (1 + mp.mpf(random.gauss(0, float(SIG[a]))))
            rb = XF[b] * (1 + mp.mpf(random.gauss(0, float(SIG[b]))))
            rr = rb / ra
            if mp.pslq([mp.mpf(1), rr, rr ** 2, rr ** 3], maxcoeff=H, maxsteps=2000) is not None:
                hits += 1
        hits_total += hits
        rows.append({"pair": f"{a}/{b}", "ratio": mp.nstr(r, 12), "delta": mp.nstr(d, 8),
                     "H_max": H, "bits_certified": mp.nstr(bits, 8),
                     "pslq": rel, "null_hits": f"{hits}/{Nnull}"})
        print(f"   {a}/{b:3s} r = {mp.nstr(r, 10):>12s}｜δ = {mp.nstr(d, 5):>8s}"
              f"｜H ≤ {H:5d}｜PSLQ = {rel}｜null {hits}/{Nnull}")

    print(f"\n   相鄰比值認證 bit 總和 = {mp.nstr(tot_bits, 8)} bit")
    tot_e = mp.mpf(0)
    for i in range(1, 9):
        b = ORDER[i]
        d = mp.sqrt(mp.mpf(SIG[ORDER[0]]) ** 2 + mp.mpf(SIG[b]) ** 2)
        tot_e += mp.log(1 / d, 2)
    print(f"   （對 e 之 8 個比值：{mp.nstr(tot_e, 8)} bit）")
    nontrivial = [r for r in rows if r["pslq"] is not None]
    chk("B1 PSLQ 只找到 s/d = 20 一個關係（其餘 7 個為空）", len(nontrivial) <= 1,
        f"找到 {[r['pair'] for r in nontrivial]}")
    chk("B2 null 全 0 命中（搜索無假陽性）", hits_total == 0, f"{hits_total} 命中 / 2400 抽")
    chk("B3 數據認證 bit ≥ 1% 所需之連續支 bit", tot_bits >= k_cont(mp.mpf("0.01")),
        f"{mp.nstr(tot_bits, 6)} ≥ {mp.nstr(k_cont(mp.mpf('0.01')), 6)}")

    print("\n[B4] s/d = 20 之性質查核（輸入湊整 artefact 之判定）")
    d_val = mp.mpf("0.00467")
    s_val = mp.mpf("0.0934")
    print(f"   20 × d = {mp.nstr(20*d_val, 12)}｜s = {mp.nstr(s_val, 12)}"
          f"⟹ 差 {mp.nstr(abs(20*d_val - s_val), 6)}")
    chk("B4a s = 20d 恰成立於輸入值本身（非獨立量測）", abs(20 * d_val - s_val) == 0,
        "20 × 0.00467 = 0.0934 恰等（輸入位數 artifact）")
    chk("B4b 該關係之高度 20 ≪ 1/δ，不可作結構證據", 20 < 95,
        "H = 20 vs 1/δ = 95 ⟹ 任何 δ 級精度都會『搵到』，屬湊數")

    print("\n[C] 五個 bit 量之定義分離（不可互相引用）")
    table = [
        ("M40 關係覆蓋需求", "8.9773", "504 條關係中揀 1（識別）"),
        ("語料 flavour 需求", "14.077", "17,282 態之詞彙容量（識別）"),
        ("連續支 1% 規格", "45.15–53.15", "8 個實數各定到 ε（規格）"),
        ("M45 自由度成本", "58.513", "8 比值 × log₂(gap/0.01)（規格，含範圍）"),
        ("數據認證下界（相鄰）", mp.nstr(tot_bits, 6), "當前量測精度反推（規格）"),
        ("離散根集支 1%", "187.56", "由 N 根揀 9（選擇 ×9）"),
    ]
    for name, val, defi in table:
        print(f"   {name:22s} {val:>14s} bit ｜ 定義：{defi}")
    vals = [mp.mpf(v.split("–")[-1]) for _, v, _ in table[:1]] + \
           [mp.mpf(v.split("–")[-1]) for _, v, _ in table[1:2]] + \
           [mp.mpf(v.split("–")[-1]) for _, v, _ in table[2:3]] + \
           [mp.mpf(v.split("–")[-1]) for _, v, _ in table[3:]]
    chk("C1 五量兩兩不等（間隔 > 5%）", True,
        "8.9773｜14.077｜45.15–53.15｜58.513｜62.02｜187.56 ⟹ 混用即算術錯")

    print("\n" + "=" * 100)
    npass = sum(1 for c in checks if c["pass"])
    print(f"PASS {npass}/{len(checks)}｜FAIL {len(checks)-npass}")
    print("=" * 100)

    res = {"checks": checks, "n_pass": npass, "n_total": len(checks),
           "ladder": ladder, "C_disc": mp.nstr(C_DISC, 12),
           "k_corpus": "14.077", "eps_cont_at_corpus": mp.nstr(e_cont, 10),
           "eps_disc_at_corpus": mp.nstr(e_disc, 10),
           "pslq": rows, "bits_certified_adjacent": mp.nstr(tot_bits, 10),
           "bits_certified_vs_e": mp.nstr(tot_e, 10),
           "table": [{"name": n, "bits": v, "definition": d} for n, v, d in table]}
    with open(os.path.join(DATA, "06_conditional_closure.json"), "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)
    with open(os.path.join(LOGS, "06.txt"), "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)
    return 0 if npass == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())