#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M30/28 — 入向 handoff 裁定（2026-12-15 兩條：M55 ZZ4／M59 ZK1 回執）
檔案位置：main_problems/m30_m0_scale_live_routes/scripts/28_inbound_handoff_adjudication.py

本支做三件事（全部機核，零手填數字）：
  (1) 解析 register.jsonl，列出入向 →M30 之全部記錄，並斷言「2026-12-15 之後抵達者」已逐條載入 docs/22
  (2) 以本記錄權威錨（M_Pl = 1.22089012821e19 GeV、M₀ = 0.027900915 GeV）重算
      μ ≡ M₀/M_Pl、M₀/M_Pl(red) = √(8π)·μ、M_Pl/M₀ = 1/μ、N_O38 之一致性
      ⟹ 判 M55 之 (a)：本記錄「有量綱輸入 = 2」是否恰為此一項
  (3) 以 M59 之 sup = 784.9647（對方結果）核 dex 算術：log10 gap 與容量差
      ⟹ 判 M55 之 (b)：defect-anchor 身份是否須「新算子類」觸發器
"""
import json, os, re, sys
from mpmath import mp, mpf, log10, sqrt, pi

mp.dps = 40
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")
REG = "/home/wsl/Projects/IDCM-Original/problem_register/register.jsonl"

P, F = [], []


def chk(name, ok, detail=""):
    (P if ok else F).append(name)
    print(f"{'PASS' if ok else 'FAIL'}  {name}  {detail}")


def rel(a, b):
    a, b = mpf(a), mpf(b)
    return abs(a - b) / abs(b) if b != 0 else abs(a)


# ── 權威錨（與 scripts/00 同源）──────────────────────────────
M_Pl = mpf("1.22089012821e19")     # GeV（非約化）
M0 = mpf("0.027900915")            # GeV
N_O38 = mpf("1.8018823340071709954e40")   # data/21

T = M_Pl / M0                       # = M_Pl/M₀
mu = M0 / M_Pl                      # = M₀/M_Pl
M_Pl_red = M_Pl / sqrt(8 * pi)
ratio_red = M0 / M_Pl_red           # M₀/M_Pl(約化)
gap_dex = log10(T)
SUP = mpf("784.9647")               # M59 之 sup（對方結果，未獨立重核）
sup_dex = log10(SUP)
short_dex = gap_dex - sup_dex

# ── A1 register 解析 ─────────────────────────────────────────
recs, bad = [], 0
with open(REG, encoding="utf-8") as fh:
    for ln in fh:
        ln = ln.strip()
        if not ln:
            continue
        try:
            recs.append(json.loads(ln))
        except Exception:
            bad += 1
inn = [r for r in recs if r.get("target_pid") == "M30"]
chk("A1 register 可解析（壞行 0）∧ 入向 ≥ 20", bad == 0 and len(inn) >= 20,
    f"events={len(recs)} bad={bad} 入向={len(inn)}")

# ── A2 新入向已逐條載入 docs/22（12-15 前）或 docs/23（12-16 起）──
doc22 = open(os.path.join(ROOT, "docs", "22_handoff_adjudication_1215.md"), encoding="utf-8").read()
doc23 = open(os.path.join(ROOT, "docs", "23_receipts_2026_12_20.md"), encoding="utf-8").read()
doc24 = open(os.path.join(ROOT, "docs", "24_inbound_2026_12_21.md"), encoding="utf-8").read()
DOC_CORPUS = (doc22, doc23, doc24)
new = [r for r in inn if r["ts"] >= "2026-12-15"]
miss = [(r["pid"], r["ts"][:19]) for r in new
        if not any(r["ts"][:16].replace("T", " ") in _c for _c in DOC_CORPUS)]
chk("A2 2026-12-15 後之入向全部有檔（docs/22／23／24，逐條 ts 對位）", not miss,
    f"新入向={len(new)} 缺={miss}")

# ── A3 μ ≡ M₀/M_Pl（零參數，非第三輸入）────────────────────
chk("A3 μ ≡ M₀/M_Pl（相對 1e−30）∧ 與 data/19 之 μ 一致（相對 1e−9）",
    rel(mu, mpf("2.2852928658622821612e-21")) < mpf("1e-9") and rel(mu, M0 / M_Pl) < mpf("1e-30"),
    f"μ={mp.nstr(mu,22)} T={mp.nstr(T,18)}")

# ── A4 √(8π) 橋：M₀/M_Pl(約化) 與 M55 之 1.145677e−20 ──────
chk("A4 M₀/M_Pl(約化) = √(8π)·μ ∧ 對 M55 之 1.145677e−20 相對 < 1e−5",
    rel(ratio_red / mu, sqrt(8 * pi)) < mpf("1e-25") and rel(ratio_red, mpf("1.145677e-20")) < mpf("1e-5"),
    f"M₀/M_Pl(red)={mp.nstr(ratio_red,12)} √(8π)={mp.nstr(sqrt(8*pi),12)}")

# ── A5 M_Pl/M₀ = 1/μ 與 M55 之 4.375805e20 ─────────────────
chk("A5 M_Pl/M₀ = 1/μ ∧ 對 M55 之 4.375805e20 相對 < 1e−5",
    rel(1 / mu, T) < mpf("1e-30") and rel(T, mpf("4.375805e20")) < mpf("1e-5"),
    f"M_Pl/M₀={mp.nstr(T,18)}")

# ── A6 容量差（M59 sup 為對方結果）──────────────────────────
chk("A6 dex 算術：log10(M_Pl/M₀) − log10(784.9647) > 0 ⟹ 同類加密不足",
    short_dex > 0 and rel(sup_dex, mpf("2.8948501")) < mpf("1e-6"),
    f"gap={mp.nstr(gap_dex,8)} sup={mp.nstr(sup_dex,8)} 差={mp.nstr(short_dex,8)} dex")

# ── A7 ħω_ring 與 N_O38 自洽 ───────────────────────────────
hw = M0 / N_O38
chk("A7 ħω_ring = M₀/N_O38 可解 ∧ N_O38·T = M_Pl/ħω_ring（代數恆等，相對 1e−9）",
    hw > 0 and rel(N_O38 * T, M_Pl / hw) < mpf("1e-9"),
    f"ħω_ring={mp.nstr(hw,12)} GeV")

out = {
    "register_events": len(recs), "parse_bad": bad, "inbound": len(inn),
    "inbound_new_1215": [(r["pid"], r["ts"]) for r in new if r["ts"][:10] == "2026-12-15"],   # 僅 12-15 當日（docs/22）
    "inbound_new_all": [(r["pid"], r["ts"]) for r in new],                                      # 含 12-16→（docs/23）
    "M_Pl_GeV": mp.nstr(M_Pl, 12), "M0_GeV": mp.nstr(M0, 12),
    "mu": mp.nstr(mu, 22), "T_over_mu": mp.nstr(T, 18),
    "M0_over_MPl_red": mp.nstr(ratio_red, 12), "sqrt_8pi": mp.nstr(sqrt(8 * pi), 12),
    "hbar_omega_ring_GeV": mp.nstr(hw, 12), "N_O38": mp.nstr(N_O38, 22),
    "gap_dex": mp.nstr(gap_dex, 8), "M59_sup": "784.9647", "M59_sup_dex": mp.nstr(sup_dex, 8),
    "shortfall_dex": mp.nstr(short_dex, 8),
    "verdict_a": "是 —— 有量綱輸入 = 2 即此一項之兩端（M_Pl≡ω_ring 扇區1；M₀ 扇區2）；μ = M₀/M_Pl 為其比值，非第三輸入",
    "verdict_b": "是 —— 須新算子類方可能重開（N5 gate）；同類算子容量差 17.75 dex ⟹ 加密路線不可達",
    "M59_status": "ZK1 6-6 復現 ＝ 對方結果（未獨立重核）；重開條件①維持關閉 ＝ 與本記錄一致",
    "pass": len(P), "fail": len(F), "failed": F,
}
json.dump(out, open(os.path.join(DATA, "28_inbound_handoff_adjudication.json"), "w"),
          ensure_ascii=False, indent=1)
print(f"\n=== M30/28 入向裁定：{len(P)} PASS / {len(F)} FAIL ===")
sys.exit(0 if not F else 1)
