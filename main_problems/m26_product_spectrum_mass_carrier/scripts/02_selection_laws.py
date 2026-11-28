#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
M26 scripts/02 — R2：零參數選模律枚舉（S1–S8，定義見 docs/01 §三，凍結）

律 = 零參數映射 SM 標籤 → (n, ℓ) ∈ {1..44}×{0..33}
Λ_{n,ℓ} = γ_n · μ_ℓ，μ_ℓ = φ^(291.5−ℓ)
dev = |Λ_hi/Λ_lo ÷ R_obs − 1|

判準（docs/01 §三）：
  律死：max dev > 1%
  律生：max dev ≤ 1% ∧ 過 ε* 閘（P_null ≤ 1e−7）∧ MC null z ≥ 5
  1% 過但 ε* 唔過 ⟹ C（凑數級）

執行：/usr/bin/python3 scripts/02_selection_laws.py
輸出：data/02_selection_laws.json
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

NRING, ND, KLEVEL = 88, 44, 34
NDL = mp.mpf(583) / 2          # 291.5
L4 = 7                          # 階梯步（= B + L₂ = 4 + 3）

PHI = (1 + mp.sqrt(5)) / 2
LOGPHI = mp.log(PHI)

MASS = {"u": "0.00216", "d": "0.00467", "s": "0.0934", "c": "1.27", "b": "4.18",
        "t": "172.69", "e": "0.00051099895", "mu": "0.1056583755", "tau": "1.77686"}
RATIOS = [("t", "u"), ("tau", "e"), ("b", "u"), ("c", "u"),
          ("mu", "e"), ("b", "s"), ("tau", "mu"), ("t", "c")]
HELDOUT = {"b/s", "t/c"}

SECTORS = {"Up": ["u", "c", "t"], "Down": ["d", "s", "b"], "Lepton": ["e", "mu", "tau"]}
LED = {"Up": 0, "Down": 11, "Lepton": 33}      # P10 §3 釘層
SECTOR_OF = {p: s for s, ps in SECTORS.items() for p in ps}
GEN_OF = {p: i + 1 for ps in SECTORS.values() for i, p in enumerate(ps)}


def gamma(n):
    return 4 * mp.sin(mp.pi * n / NRING) ** 2


def logL(n, l):
    return mp.log(gamma(n)) + (NDL - l) * LOGPHI


# ---------------- 八條凍結律 ----------------
def S1(p):
    g = GEN_OF[p]
    return {1: 1, 2: 22, 3: 44}[g], LED[SECTOR_OF[p]]


def S2(p):
    return GEN_OF[p], LED[SECTOR_OF[p]]


def S3(p):
    g = GEN_OF[p]
    return 1, max(LED[SECTOR_OF[p]] - L4 * (g - 1), 0)


def S4(p):
    g = GEN_OF[p]
    n_by_sec = {"Up": 44, "Down": 22, "Lepton": 1}
    return n_by_sec[SECTOR_OF[p]], {1: 0, 2: 11, 3: 33}[g]


def S5(p):
    sec = SECTOR_OF[p]
    return ND - LED[sec], LED[sec]


def S6(p):
    g = GEN_OF[p]
    return {1: 1, 2: 22, 3: 43}[g], LED[SECTOR_OF[p]]


def S7(p):
    g = GEN_OF[p]
    return {1: 1, 2: 22, 3: 44}[g], 0


def S8(p):
    g = GEN_OF[p]
    return 1, max(LED[SECTOR_OF[p]] - L4 * (g - 1), 0)


LAWS = {
    "S1 扇區釘層＋極值模": (S1, "ℓ=ℓ_σ; n=(1,22,44)[g]"),
    "S2 扇區釘層＋低階梯模": (S2, "ℓ=ℓ_σ; n=g"),
    "S3 扇區釘層＋世代階梯層": (S3, "ℓ=ℓ_σ−7(g−1); n=1"),
    "S4 世代↔釘層（換讀法）": (S4, "ℓ=(0,11,33)[g]; n=(44,22,1)[sector]"),
    "S5 對角帶 n+ℓ=N_d": (S5, "ℓ=ℓ_σ; n=44−ℓ_σ（三代退化）"),
    "S6 Z₂ 自對偶配對": (S6, "ℓ=ℓ_σ; n=(1,22,43)[g]"),
    "S7 純鏈塌縮（基準）": (S7, "ℓ=0; n=(1,22,44)[g]"),
    "S8 樹因子獨佔": (S8, "n=1; ℓ=ℓ_σ−7(g−1)"),
}

sha = hashlib.sha256(open(os.path.abspath(__file__), "rb").read()).hexdigest()
print("=" * 96)
print("M26 scripts/02 — R2 零參數選模律（S1–S8）")
print(f"script sha256 = {sha}")
print("=" * 96)
print(f"\nℓ_σ（P10 §3 釘層）：Up→{LED['Up']}｜Down→{LED['Down']}｜Lepton→{LED['Lepton']}")
print(f"Λ_(n,ℓ) = γ_n·φ^(291.5−ℓ)｜判死門檻 max dev > 1%（凍結）")

names = [f"{hi}/{lo}" for hi, lo in RATIOS]
header = f"{'律':<26}" + "".join(f"{x:>11}" for x in names) + f"{'max dev':>11}{'≤1%':>6}{'≤1e−6':>8}"
print("\n" + header)
print("-" * len(header))

results = {}
for lname, (fn, desc) in LAWS.items():
    assign = {p: fn(p) for p in MASS}
    row = {}
    devs = []
    for hi, lo in RATIOS:
        d = abs(mp.e ** (logL(*assign[hi]) - logL(*assign[lo])) / (mp.mpf(MASS[hi]) / mp.mpf(MASS[lo])) - 1)
        row[f"{hi}/{lo}"] = float(d)
        devs.append(d)
    maxd = max(devs)
    n1 = sum(1 for d in devs if d <= mp.mpf("1e-2"))
    n6 = sum(1 for d in devs if d <= mp.mpf("1e-6"))
    row["assign"] = {p: list(assign[p]) for p in MASS}
    row["desc"] = desc
    row["max_dev"] = float(maxd)
    row["n_le_1pct"] = n1
    row["n_le_1e6"] = n6
    results[lname] = row
    print(f"{lname:<26}" + "".join(f"{float(d):>11.2e}" for d in devs)
          + f"{float(maxd):>11.2e}{n1:>6}{n6:>8}")

# ---------------- 檢視各律之指派（可審性） ----------------
print("\n[指派表]（(n, ℓ)）")
for lname, row in results.items():
    a = row["assign"]
    s = "  ".join(f"{p}=({a[p][0]},{a[p][1]})" for p in ["u", "d", "e", "c", "s", "mu", "t", "b", "tau"])
    print(f"  {lname:<26} {s}")

# ---------------- 判詞 ----------------
n_alive = sum(1 for r in results.values() if r["max_dev"] <= 1e-2)
print("\n" + "=" * 96)
print(f"律總數 {len(LAWS)}｜max dev ≤ 1% 者 = {n_alive}｜max dev ≤ 1e−6 者 = "
      f"{sum(1 for r in results.values() if r['max_dev'] <= 1e-6)}")
for lname, r in sorted(results.items(), key=lambda kv: kv[1]["max_dev"]):
    verdict = "生(1%)" if r["max_dev"] <= 1e-2 else "死"
    print(f"  {lname:<26} max dev = {r['max_dev']:.3e}  ⟹ {verdict}"
          f"（但 1% 之鑑別力見 scripts/01 null：P(hit)=1.0 ⟹ 一律 C）")
print("=" * 96)

os.makedirs(DATA, exist_ok=True)
with open(os.path.join(DATA, "02_selection_laws.json"), "w", encoding="utf-8") as f:
    json.dump({"script": "02_selection_laws.py", "sha256": sha,
               "LED": LED, "laws": results, "n_le_1pct": n_alive}, f,
              ensure_ascii=False, indent=1)
print("[OUT] data/02_selection_laws.json")
sys.exit(0)
