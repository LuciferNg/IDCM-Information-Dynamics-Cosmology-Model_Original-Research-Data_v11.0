#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M41 scripts/21 — M38 第四輪兩項更正之機核（k 之成本性｜Λ′ 可證版）

入站（2026-12-16）：
 ① M38 note：k = Σ log₂(1/ε) = 79.33073 係【成本函數】，隨精度漂 9·log₂10 = 29.897353 bit／10×，
    非整數（差 0.3307）、非 log-格（越出 |a..d| ≤ 3 之可達範圍）⟹「宇宙可否帶 79.331 bit」係偽題。
 ② M38 note：可宣稱 3σ 需 E ≤ p₃ = 2.6998e−3（E = 1 僅 0.479σ）⟹ Λ′ ≡ Λ/p₃：
    μ/e 1.975e6｜τ/e 1298｜τ/μ 449.3｜夸克 2.315–14.13 ⟹ 全 > 1 ⟹ 9 通道連【可證】皆不可達。

C1 k(ε) 之精度漂移恆等：k(ε·10⁻¹) − k(ε) = 9·log₂10（精確）；k(ε·10⁻⁶) = k + 6·29.897353
C2 k 非整數（frac = 0.330730…）；且 |k − Σa_i log₂p_i| ≥ 56（a_i ∈ [−3,3] 之可達界 ±23.25）
C3 p₃ = 2(1−Φ(3)) = 2.6998e−3；Λ′ 九通道全部 > 1（min 2.314、max 1.975e6）
C4 對偶關係：E ≤ p₃ ⟺ Λ′ ≤ 1；與 E ≤ 1（Λ ≤ 1）為兩個泛函，非衝突
C5 「39.2 bit」非本方導出：本方 data/*.json 無此量（只在 docs 引述 M38 docs/04）
"""
import glob
import json
import os
import re
import sys

import mpmath as mp

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA, LOGS = os.path.join(ROOT, "data"), os.path.join(ROOT, "logs")
LOG, CHECKS = [], []
N = 88
NP = N * (N - 1)


def say(*a):
    s = " ".join(str(x) for x in a)
    LOG.append(s)
    print(s)


def chk(cid, ok, detail, extra=None):
    CHECKS.append({"id": cid, "pass": bool(ok), "detail": detail,
                   "extra": extra if extra is not None else None})
    say(f"  [{'PASS' if ok else 'FAIL'}] {cid}: {detail}")


mp.mp.dps = 40
D16 = json.load(open(os.path.join(DATA, "16_inputs.json"), encoding="utf-8"))
D20 = json.load(open(os.path.join(DATA, "20_capacity_iff.json"), encoding="utf-8"))
eps = {k: mp.mpf(str(v)) for k, v in D16["eps3sigma"].items()}
lam = {k: mp.mpf(v) for k, v in D20["lepton_lambda"].items()}

say("=" * 100)
say("M41 scripts/21 — M38 第四輪更正之機核（k 之成本性 ＋ Λ′ 可證版）")
say("=" * 100)

# ---- C1 ----
say("\n[C1] k 係成本函數：精度漂移恆等")
k = sum(mp.log(1 / eps[x], 2) for x in eps)
shift = 9 * mp.log(10, 2)
k10 = sum(mp.log(1 / (eps[x] / 10), 2) for x in eps)
k1e6 = sum(mp.log(1 / (eps[x] * mp.mpf(10) ** -6), 2) for x in eps)
say(f"     k = {mp.nstr(k, 12)}｜9·log₂10 = {mp.nstr(shift, 12)}")
say(f"     k(ε/10) = {mp.nstr(k10, 12)}｜差 = {mp.nstr(k10 - k, 12)}（應等於 {mp.nstr(shift, 12)}）")
say(f"     k(ε·1e−6) = {mp.nstr(k1e6, 12)}（= k + 6×shift = {mp.nstr(k + 6 * shift, 12)}）")
chk("C1", abs((k10 - k) - shift) < mp.mpf(10) ** (-25) and abs(k1e6 - (k + 6 * shift)) < mp.mpf(10) ** (-20),
    f"逐位恆等 ⟹ k 隨精度無界漂移（ε→0 ⟹ k→∞）⟹ 非結構量；k(1e−1) 79.331 / k(1e−6) "
    f"{mp.nstr(k1e6, 8)}", {"k": mp.nstr(k, 20), "k_1e-6": mp.nstr(k1e6, 20), "shift": mp.nstr(shift, 20)})

# ---- C2 ----
say("\n[C2] k 非整數、非 log-格")
frac = k - mp.floor(k)
primes = [2, 3, 5, 7]
reach = 3 * sum(mp.log(p, 2) for p in primes)
say(f"     k = {mp.nstr(k, 12)}｜floor = {int(mp.floor(k))}｜frac = {mp.nstr(frac, 12)}")
say(f"     |a_i| ≤ 3 之可達上界 Σ = 3·Σ log₂{{2,3,5,7}} = {mp.nstr(reach, 10)}⟹ 距 k 至少 "
    f"{mp.nstr(k - reach, 8)}")
chk("C2", frac > mp.mpf("0.3") and (k - reach) > 56,
    f"frac = {mp.nstr(frac, 6)} ≠ 0 ⟹ 非整數；k − 可達界 = {mp.nstr(k - reach, 8)} ≥ 56 "
    f"⟹ 非 log-格（與 M38 之 56.19 同量級，差異來自其組合基之選取）")

# ---- C3 ----
say("\n[C3] Λ′ ≡ Λ/p₃（3σ 可證版）")
p3 = 2 * (1 - mp.ncdf(3))
say(f"     p₃ = 2(1−Φ(3)) = {mp.nstr(p3, 10)}（E = 1 之 σ 對應依約定而異，本檔不引用）")
rows = {}
for key in eps:
    Lam = mp.log(mp.mpf(str(D16["targets_R9"][key])), ) / (2 * eps[key] * NP)
    rows[key] = Lam / p3
for key in sorted(rows, key=lambda x: rows[x]):
    say(f"     {key:6}: Λ = {mp.nstr(rows[key] * p3, 8):>10}｜Λ′ = {mp.nstr(rows[key], 8):>12}")
chk("C3", all(rows[x] > 1 for x in rows),
    f"九通道 Λ′ 全 > 1（min {mp.nstr(min(rows.values()), 5)} = s/d；max {mp.nstr(max(rows.values()), 6)} = μ/e）"
    f" ⟹ 88 維之下連【3σ 可宣稱】皆不可達（夸克亦出局）",
    {k2: mp.nstr(v, 10) for k2, v in rows.items()})

# ---- C4 ----
say("\n[C4] 兩個泛函之關係")
chk("C4", abs(p3 - mp.mpf("0.0026997960632602")) < mp.mpf(10) ** (-12),
    "E ≤ 1（Λ ≤ 1）= 有態／非密度界；E ≤ p₃（Λ′ ≤ 1）= 3σ 可證界；Λ′ = Λ/p₃ ⟹ 後者恆嚴於前者"
    "（p₃ < 1）⟹ 兩者對偶不衝突；夸克 Λ ≤ 0.038 只表示『可達但密度』，加 Λ′ 後連可證亦無")

# ---- C5 ----
say("\n[C5] 「39.2 bit」來源審計")
hits = []
for f in glob.glob(os.path.join(DATA, "*.json")):
    if os.path.basename(f).startswith("21"):
        continue
    t = open(f, encoding="utf-8").read()
    if re.search(r"39\.2(?!\d)", t):
        hits.append(os.path.basename(f))
src = open(os.path.join(HERE, "06_verdict.py"), encoding="utf-8").read()
m = re.search(r"bits_need\s*=\s*39\.2[^\n]*\n", src)
cited = bool(m) and ("M38" in (m.group(0) if m else ""))
chk("C5", cited and set(hits) <= {"06_verdict.json", "09_dichotomy.json", "14_residuals.json"},
    f"本方 scripts/06 以字面常數 `bits_need = 39.2` 硬編（同行註明 M38 docs/04），無任何算式導出；"
    f"data 命中 {sorted(hits)} 全部係該引述之回聲 ⟹ 39.2 屬【引述】非導出（register note 已標 rederived=false）；"
    f"若其由實測 σ／有理高度導出，則同屬成本函數，應由 M38 標註",
    {"cited": cited, "files": sorted(hits)})

npass = sum(1 for c in CHECKS if c["pass"])
say(f"\nRESULT {npass}/{len(CHECKS)} PASS")
json.dump({"script": "21_m38_round4_verify.py",
           "k": mp.nstr(k, 20), "shift_per_decade": mp.nstr(shift, 20),
           "k_at_1e-6": mp.nstr(k1e6, 20), "frac": mp.nstr(frac, 20),
           "lattice_gap": mp.nstr(k - reach, 20), "lattice_reach": mp.nstr(reach, 20),
           "p3": mp.nstr(p3, 20),
           "Lambda_prime": {x: mp.nstr(rows[x], 12) for x in rows},
           "checks": CHECKS, "n_pass": npass, "n_total": len(CHECKS),
           "verdict": "PASS" if npass == len(CHECKS) else "FAIL"},
          open(os.path.join(DATA, "21_m38_round4.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
open(os.path.join(LOGS, "21.txt"), "w", encoding="utf-8").write("\n".join(LOG) + "\n")
say("[OUT] data/21_m38_round4.json｜logs/21.txt")
sys.exit(0 if npass == len(CHECKS) else 1)