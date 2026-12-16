#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M41 scripts/26 — H1-0：多扇區耦合之天花板（k 之下界與自由度成本）

H1 設 𝒯_k = 𝒯_88 ⊗ 𝒮_k（扇區空間 k 維）。三種耦合模型：
  A 平凡扇區（純重數）：distinct = 44｜m = 2k ⟹ S = C(44,2)·(2k)² = 3,784 k²
  B 乘積耦合（𝒮_k 自帶譜 σ，k 個相異值）：distinct = 44k｜m = 4 ⟹ S = C(44k,2)·16
  C 直和（塊對角）：distinct = 44 + 44(k−1) 之聯集（取上界 44k）⟹ S 同 B 之量級
可證閘（C‴）：Λ′ = Λ ÷ p₃ ≤ 1，Λ = ln R ÷ (2ε S) ⟹ S ≥ ln R ÷ (2ε p₃)
命中閘：S ≥ ln R ÷ 2ε（遠弱於可證閘）

輸出：每模型每通道之 k_min；並算自由度成本 log₂ k_min（若 k 無結構 ⟹ 此即 dof）
判：若 k_min 大而 k 無結構強制 ⟹ H1 退化為「以自由整數換證據」⟹ 死於 dof 判據
"""
import json
import os
import sys

import mpmath as mp

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA, LOGS = os.path.join(ROOT, "data"), os.path.join(ROOT, "logs")
LOG, CHECKS = [], []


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
eps = mp.mpf(str(D16["eps3sigma"]["mu/e"]))
p3 = mp.mpf("0.0026997960632602")
R = {k: mp.mpf(str(v)) for k, v in D16["targets_R9"].items()}

say("=" * 100)
say("M41 scripts/26 — H1-0：多扇區耦合之天花板（k 下界 ／ dof 成本）")
say("=" * 100)

MODELS = {"A": lambda k: 3784 * k * k,
          "B": lambda k: 16 * (44 * k) * (44 * k - 1) / 2,
          "C": lambda k: 3784 * k}     # 直和（保守：僅 2 重數）

kmin = {}
say("\n[K] 各通道之 k_min（可證閘 Λ′ ≤ 1）")
for m, f in MODELS.items():
    for ch in ["tau/mu", "tau/e", "mu/e"]:
        Sreq = mp.log(R[ch]) / (2 * eps * p3)
        lo, hi = mp.mpf(1), mp.mpf(10) ** 6
        for _ in range(200):
            mid = (lo + hi) / 2
            if mp.mpf(f(mid)) >= Sreq:
                hi = mid
            else:
                lo = mid
        kmin[(m, ch)] = hi
        say(f"     模型{m} {ch:7}: S_req = {mp.nstr(Sreq, 6).rjust(12)} ⟹ k_min = {mp.nstr(hi, 6)}")

chk("K1", kmin[("A", "tau/mu")] > 40 and kmin[("A", "mu/e")] > 100,
    f"模型A：k_min(τ/μ) = {mp.nstr(kmin[('A','tau/mu')], 4)}｜k_min(τ/e) = {mp.nstr(kmin[('A','tau/e')], 4)}"
    f"｜k_min(μ/e) = {mp.nstr(kmin[('A','mu/e')], 4)} ⟹ 皆遠 > 1")

# dof 成本：若 k 係自由整數（無結構強制），需要之 bits
say("\n[D] 自由度成本（若 k 自由）")
bits = {ch: mp.log(kmin[("A", ch)], 2) for ch in ["tau/mu", "tau/e", "mu/e"]}
for ch in bits:
    say(f"     {ch:7}: log₂ k_min = {mp.nstr(bits[ch], 6)} bit")
chk("D1", min(bits.values()) > mp.mpf(5),
    f"最小者 τ/μ 之 log₂ k_min = {mp.nstr(bits['tau/mu'], 4)} bit ⟹ 若 k 無結構強制，"
    f"自由整數即 ≥ {mp.nstr(min(bits.values()), 3)} bit 之 dof ⟹ H1 退化為「以自由度換證據」")

# 有限結構之絕對上限（本 M 已證）：L ≥ ln R ÷ p₃
say("\n[L] 絕對上限（與 k 無關）")
Lreq = {ch: mp.log(R[ch]) / p3 for ch in ["tau/mu", "tau/e", "mu/e"]}
for ch in Lreq:
    say(f"     {ch:7}: L ≥ {mp.nstr(Lreq[ch], 6).rjust(10)} ⟹ span ≥ e^{mp.nstr(Lreq[ch], 6)}")
chk("L1", all(Lreq[ch] > 1000 for ch in Lreq),
    "可證要求 span ≥ e^{10³} 級（τ/μ 1,045｜τ/e 3,021｜μ/e 1,975）⟹ H1 之「增大 k」永遠到唔到；"
    "H1 唯一可接受形式 = 精確閉式（非窗命中）")

# 諷刺定理：Λ′ ≤ 1 ⟹ E ≥ ln R ÷ (p₃·L)
say("\n[E] 諷刺定理：達可證閘時的期望命中數")
E_vac = {}
for Lc, tag in [(mp.mpf("8.41169736408281"), "F1a"), (mp.mpf("10.20240810102684"), "F1b")]:
    for ch in ["tau/mu", "tau/e", "mu/e"]:
        E_vac[(tag, ch)] = mp.log(R[ch]) / (p3 * Lc)
        say(f"     L={tag} {ch:7}: E ≥ {mp.nstr(E_vac[(tag, ch)], 6)}")
chk("E1", all(v > 100 for v in E_vac.values()),
    f"Λ′ ≤ 1 ⟹ E ≥ ln R ÷ (p₃ L) = {mp.nstr(E_vac[('F1a','tau/mu')], 4)}（τ/μ, L=8.41）… "
    f"{mp.nstr(E_vac[('F1b','tau/e')], 4)}（τ/e, L=10.20）⟹ 達「可證」即等於每目標 10²–10³ 個命中 "
    f"⟹ 命中必然、無信息（可證性 ⟺ 不可證偽性）",
    {f"{t}|{c}": mp.nstr(E_vac[(t, c)], 8) for t, c in E_vac})

say("\n[V] 判定")
chk("V1", min(bits.values()) > 5 and all(Lreq[ch] > 1000 for ch in Lreq),
    "H1 之統計形式雙重死：(i) k 需 1,454–2,472（模型A）⟹ 若 k 自由則 dof ≥ 10.5 bit；(ii) 可證需 span e^{10³}；"
    "⟹ H1 只可作【精確閉式】路線：要求算子譜【精確】含目標比，而唔係窗內命中")

npass = sum(1 for c in CHECKS if c["pass"])
say(f"\nRESULT {npass}/{len(CHECKS)} PASS")
json.dump({"script": "26_h1_ceiling.py",
           "eps_3sigma": mp.nstr(eps, 12), "p3": mp.nstr(p3, 16),
           "k_min": {f"{m}|{ch}": mp.nstr(kmin[(m, ch)], 10) for m in MODELS for ch in
                     ["tau/mu", "tau/e", "mu/e"]},
           "dof_bits": {ch: mp.nstr(bits[ch], 10) for ch in bits},
           "E_at_gate": {f"{t}|{c}": mp.nstr(E_vac[(t, c)], 10) for t, c in E_vac},
           "L_required": {ch: mp.nstr(Lreq[ch], 10) for ch in Lreq},
           "checks": CHECKS, "n_pass": npass, "n_total": len(CHECKS),
           "verdict": "PASS" if npass == len(CHECKS) else "FAIL"},
          open(os.path.join(DATA, "26_h1_ceiling.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
open(os.path.join(LOGS, "26.txt"), "w", encoding="utf-8").write("\n".join(LOG) + "\n")
say("[OUT] data/26_h1_ceiling.json｜logs/26.txt")
sys.exit(0 if npass == len(CHECKS) else 1)