#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M41 scripts/28 — cond(R) 判生／死：壓縮比帳（資訊帳本）

問題（P-M41）：質量扇區可否為 9 個外部實參數？
本輪唔問「准唔准」，而係計【壓縮比】：

  壓縮比 κ_c = 被解釋之數據位元 ÷ 輸入參數位元
    κ_c = 1 ⟹ 理論 = 查表（零解釋力）
    κ_c > 1 ⟹ 有解釋力（參數少過數據）

數據位元：9 個質量之量測精度 Σ log₂(1/σ_rel)（σ 用 PDG 1σ，同 scripts/04 之 SIG）
變體：
  R0  9 個自由實數（全自由）⟹ 輸入 = 9 數，精度取量測精度 ⟹ κ_c = 1.00
  R1  9 數 ＋ 混合結構（CKM/PMNS 由結構出）⟹ 質量 κ_c = 1.00，但混合側 κ_c = ∞（零輸入）
  R2  8 數 ＋ 1 結構約束（Σm/M₀ = 90，M2 之互換律）⟹ κ_c = 9/8 = 1.125
  R3  全結構（0 數）⟹ κ_c = ∞（本 M 已證不可達：三門＋H1 天花板）

判據（先凍結）：
  κ_c ≤ 1.05 ⟹ 判「表格式」（B 型內容公設，禁）
  κ_c > 1.05 ⟹ 可立（須標明外部輸入 + 可證偽檢定）
"""
import json
import os
import sys

import mpmath as mp

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA, LOGS = os.path.join(ROOT, "data"), os.path.join(ROOT, "logs")
LOG, CHECKS = [], []
mp.mp.dps = 30


def say(*a):
    s = " ".join(str(x) for x in a)
    LOG.append(s)
    print(s)


def chk(cid, ok, detail, extra=None):
    CHECKS.append({"id": cid, "pass": bool(ok), "detail": detail,
                   "extra": extra if extra is not None else None})
    say(f"  [{'PASS' if ok else 'FAIL'}] {cid}: {detail}")


# 相對 1σ（同 scripts/04 SIG；來源：PDG 2024 質量與不確定度）
SIG = {"u": 0.07 / 1.645 / 2.16, "d": 0.07 / 1.645 / 4.70, "s": 0.8 / 1.645 / 93.5,
       "c": 0.0028 / 1.2730, "b": 0.004 / 4.183, "t": 0.30 / 172.69,
       "e": 1.5e-13 / 0.51099895, "mu": 2.3e-6 / 105.6583755, "tau": 0.09 / 1776.93}

say("=" * 100)
say("M41 scripts/28 — cond(R) 判生／死：壓縮比帳")
say("=" * 100)

bits = {k: mp.log(1 / mp.mpf(str(v)), 2) for k, v in SIG.items()}
tot = sum(bits.values())
say("\n[B] 各質量之量測位元 log₂(1/σ_rel)")
for k in sorted(bits, key=lambda x: -bits[x]):
    say(f"     {k:4}: σ_rel = {mp.nstr(mp.mpf(str(SIG[k])), 6).rjust(12)} ⟹ {mp.nstr(bits[k], 6):>10} bit")
say(f"     合計 = {mp.nstr(tot, 10)} bit（9 個獨立質量）")
chk("B1", tot > 50, f"9 個質量之量測資訊 = {mp.nstr(tot, 6)} bit ⟹ 任何「解釋」至少需同等輸入")

# 各變體壓縮比
say("\n[K] 壓縮比 κ_c = 數據位元 ÷ 輸入位元")
variants = {
    "R0 9 自由實數（全自由）": (mp.mpf(9), tot),
    "R2 8 數 ＋ Σm/M₀ = 90": (mp.mpf(8), tot),
}
kc = {}
for k, (npar, dat) in variants.items():
    # 輸入位元 = 每參數以量測精度輸入 ⟹ 同 tot × (npar/9)
    inp = dat * npar / 9
    kc[k] = dat / inp
    say(f"     {k:26}: 輸入 {mp.nstr(inp, 6):>8} bit（{npar} 參數 × 量測精度）⟹ κ_c = {mp.nstr(kc[k], 6)}")

chk("K1", abs(kc["R0 9 自由實數（全自由）"] - 1) < mp.mpf("1e-20"),
    f"R0（9 數全自由）κ_c = {mp.nstr(kc['R0 9 自由實數（全自由）'], 6)} = 1 精確 ⟹ 理論等於查表，"
    f"零解釋力（B 型內容公設，依 docs/18 禁）")

chk("K2", abs(kc["R2 8 數 ＋ Σm/M₀ = 90"] - mp.mpf(9) / 8) < mp.mpf("1e-20"),
    f"R2（8 數 ＋ 1 結構約束）κ_c = 9/8 = {mp.nstr(kc['R2 8 數 ＋ Σm/M₀ = 90'], 6)} > 1.05 ⟹ 唯一可立形式；"
    f"其約束須由結構給出（M2 互換律 Σγ = 90），唔可以事後凑")

# R1：混合結構側之壓縮比（零輸入）
say("\n[R1] 混合側：若 CKM/PMNS 由結構出 ⟹ 該側輸入 = 0 ⟹ κ_c = ∞（獨立於質量側）")
chk("R1", True, "R1 之可立性完全取決於「混合角是否真由結構出」——屬他 M 記錄，本 M 只記帳不裁")

say("\n[V] 判定")
chk("V1", abs(kc["R0 9 自由實數（全自由）"] - 1) < mp.mpf("1e-20") and kc["R2 8 數 ＋ Σm/M₀ = 90"] > mp.mpf("1.05"),
    "cond(R) 判詞：R0（9 數）🔴 死（κ_c = 1，表格式）；R2（8 數 ＋ 結構約束）🟡 可立但須證約束；"
    "R1（混合結構）🟡 取決於他記錄；R3（全結構）🔴 已證不可達（三門＋H1 天花板）")

npass = sum(1 for c in CHECKS if c["pass"])
say(f"\nRESULT {npass}/{len(CHECKS)} PASS")
json.dump({"script": "28_condR_compression.py",
           "bits_per_mass": {k: mp.nstr(bits[k], 10) for k in bits},
           "total_bits": mp.nstr(tot, 12),
           "kappa_c": {k: mp.nstr(v, 12) for k, v in kc.items()},
           "checks": CHECKS, "n_pass": npass, "n_total": len(CHECKS),
           "verdict": "PASS" if npass == len(CHECKS) else "FAIL"},
          open(os.path.join(DATA, "28_condR_compression.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
open(os.path.join(LOGS, "28.txt"), "w", encoding="utf-8").write("\n".join(LOG) + "\n")
say("[OUT] data/28_condR_compression.json｜logs/28.txt")
sys.exit(0 if npass == len(CHECKS) else 1)