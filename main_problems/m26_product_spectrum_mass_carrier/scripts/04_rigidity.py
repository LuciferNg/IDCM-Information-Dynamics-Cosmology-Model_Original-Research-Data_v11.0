#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
M26 scripts/04 — R4：結構剛性（改 N_ring／層數，負結果是否穩健）

變體：
  N_ring ∈ {88, 90, 176}（n = 1..N/2；88 = 正典、90 = M14 記法、176 = 88 模之雙鏈）
  K（層數）∈ {34, 21}（ℓ = 0..K−1；K 改 ⟹ 可用 Δℓ 範圍改）
每變體重跑：
  (a) 乘積譜跨度
  (b) S1–S8 之 max dev（律之生／死）
  (c) 類級 D 之可達比數（≤1%）
判準（docs/01 §六）：律要「生」須在 ≥2 個 (N_ring, K) 組合下仍生；
      只在 (88,34) 生 ⟹ 標「該 N 特定」，不得宣稱普適。

執行：/usr/bin/python3 scripts/04_rigidity.py
輸出：data/04_rigidity.json
"""
import hashlib
import json
import os
import sys

import mpmath as mp

mp.mp.dps = 50

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")

NDL = mp.mpf(583) / 2
PHI = (1 + mp.sqrt(5)) / 2
LOGPHI = mp.log(PHI)
L4 = 7

MASS = {"u": "0.00216", "d": "0.00467", "s": "0.0934", "c": "1.27", "b": "4.18",
        "t": "172.69", "e": "0.00051099895", "mu": "0.1056583755", "tau": "1.77686"}
RATIOS = [("t", "u"), ("tau", "e"), ("b", "u"), ("c", "u"),
          ("mu", "e"), ("b", "s"), ("tau", "mu"), ("t", "c")]
SECTORS = {"Up": ["u", "c", "t"], "Down": ["d", "s", "b"], "Lepton": ["e", "mu", "tau"]}
LED = {"Up": 0, "Down": 11, "Lepton": 33}
SECTOR_OF = {p: s for s, ps in SECTORS.items() for p in ps}
GEN_OF = {p: i + 1 for ps in SECTORS.values() for i, p in enumerate(ps)}
D_SET = [0, 7, -7, 11, -11, 14, -14, 22, -22, 33, -33]

sha = hashlib.sha256(open(os.path.abspath(__file__), "rb").read()).hexdigest()
print("=" * 92)
print("M26 scripts/04 — R4 結構剛性")
print(f"script sha256 = {sha}")
print("=" * 92)


def build(nring, kmax):
    ND = nring // 2
    g = {n: 4 * mp.sin(mp.pi * n / nring) ** 2 for n in range(1, ND + 1)}
    return ND, g


def law_assign(ndx):
    """ndx(p) -> (n, l)，n 夾在 1..ND、l 夾在 0..K−1（變體下之合法化）"""
    def clamp(x, lo, hi):
        return max(lo, min(hi, x))
    A = {
        "S1": lambda p: ({1: 1, 2: 22, 3: 44}[GEN_OF[p]], LED[SECTOR_OF[p]]),
        "S2": lambda p: (GEN_OF[p], LED[SECTOR_OF[p]]),
        "S3": lambda p: (1, max(LED[SECTOR_OF[p]] - L4 * (GEN_OF[p] - 1), 0)),
        "S4": lambda p: ({"Up": 44, "Down": 22, "Lepton": 1}[SECTOR_OF[p]],
                         {1: 0, 2: 11, 3: 33}[GEN_OF[p]]),
        "S5": lambda p: (44 - LED[SECTOR_OF[p]], LED[SECTOR_OF[p]]),
        "S6": lambda p: ({1: 1, 2: 22, 3: 43}[GEN_OF[p]], LED[SECTOR_OF[p]]),
        "S7": lambda p: ({1: 1, 2: 22, 3: 44}[GEN_OF[p]], 0),
        "S8": lambda p: (1, max(LED[SECTOR_OF[p]] - L4 * (GEN_OF[p] - 1), 0)),
    }
    out = {}
    for k, f in A.items():
        out[k] = {p: (clamp(f(p)[0], 1, ndx), clamp(f(p)[1], 0, KMAX - 1)) for p in MASS}
    return out


variants = [(88, 34), (88, 21), (90, 34), (176, 34)]
rows = {}
print(f"\n{'變體':>10} {'span_prod':>14} {'S1':>9} {'S2':>9} {'S3':>9} {'S4':>9}"
      f" {'S5':>9} {'S6':>9} {'S7':>9} {'S8':>9} {'類D≤1%':>7}")
for nring, KMAX in variants:
    ND, g = build(nring, KMAX)
    span_chain = g[ND] / g[1]
    span_prod = span_chain * PHI ** (KMAX - 1)
    assigns = law_assign(ND)
    devs = {}
    for lname, asg in assigns.items():
        ds = []
        for hi, lo in RATIOS:
            n1, l1 = asg[hi]
            n2, l2 = asg[lo]
            lr_pred = mp.log(g[n1]) - mp.log(g[n2]) + (l2 - l1) * LOGPHI
            ds.append(abs(mp.e ** lr_pred / (mp.mpf(MASS[hi]) / mp.mpf(MASS[lo])) - 1))
        devs[lname] = max(ds)
    # 類級 D（float 掃描，最後以 mpf 復核最佳值）
    npass = 0
    g_f = {n: float(g[n]) for n in g}
    LOGPHI_f = float(LOGPHI)
    for hi, lo in RATIOS:
        Rf = float(mp.mpf(MASS[hi]) / mp.mpf(MASS[lo]))
        best = None
        for dl in D_SET:
            for a in range(1, ND + 1):
                for b in range(1, ND + 1):
                    if g_f[a] < g_f[b]:      # 保留 a==b（L=0：同模跨層 φ^Δℓ）
                        continue
                    dev = abs(g_f[a] / g_f[b] * float(PHI) ** dl / Rf - 1)
                    if best is None or dev < best:
                        best = dev
        if best is not None and best <= 1e-2:
            npass += 1
    rows[f"{nring}/{KMAX}"] = {"span_prod": mp.nstr(span_prod, 12),
                               "law_maxdev": {k: float(v) for k, v in devs.items()},
                               "law_alive": [k for k, v in devs.items() if v <= mp.mpf("1e-2")],
                               "class_D_pass_1pct": npass}
    print(f"{str(nring)+'/'+str(KMAX):>10} {mp.nstr(span_prod,10):>14}"
          + "".join(f"{float(devs[k]):>9.2e}" for k in ["S1", "S2", "S3", "S4", "S5", "S6", "S7", "S8"])
          + f"{npass:>7}")

alive_any = sorted({k for r in rows.values() for k in r["law_alive"]})
print("\n" + "=" * 92)
print(f"跨變體仍生之律：{alive_any if alive_any else '（無）'}")
print("判（docs/01 §六）：")
if not alive_any:
    print("  🔴 全部律在全部變體下皆死 ⟹ 負結果穩健（結構剛性過：負判不依賴 88/34 特定值）")
else:
    print("  ⚠ 有律只在部分變體生 ⟹ 標「該 N 特定」，不得宣稱普適")
print("=" * 92)

os.makedirs(DATA, exist_ok=True)
with open(os.path.join(DATA, "04_rigidity.json"), "w", encoding="utf-8") as f:
    json.dump({"script": "04_rigidity.py", "sha256": sha, "variants": rows,
               "alive_any": alive_any}, f, ensure_ascii=False, indent=1, default=str)
print("[OUT] data/04_rigidity.json")
sys.exit(0)
