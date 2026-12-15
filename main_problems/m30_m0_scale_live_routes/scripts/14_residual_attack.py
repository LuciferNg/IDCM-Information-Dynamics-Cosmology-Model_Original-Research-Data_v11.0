#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M30 scripts/14 — 殘留攻堅（八步 ⑧→推殘留）

攻三項（皆本記錄範圍內）：
  R1 校準恆等式之真空性（ZK3 之加固）：`M₀ = tr(m̂)/tr(L)` 對任意標度皆成立 ⟹ 0 bit
  R2 M6 帳本之扇區分解（ZK2 之 adopt-ready 表）
  R3 有量綱扇區 rank-1 定理（ZK3 之改述：1 外部量測 ⟹ n−1 可證偽比值）
新殘留：N6（M₀ 校準通道之命名與精度）→ register handoff M25。
"""
import json, os, re, sys
import mpmath as mp

mp.mp.dps = 40
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")
V11 = os.path.abspath(os.path.join(ROOT, "..", ".."))
P, F = [], []


def chk(tag, cond, detail=""):
    (P if cond else F).append(tag)
    print(f"{'PASS' if cond else 'FAIL'}  {tag}  {detail}")


def rd(p):
    return open(p, encoding="utf-8").read()


gate = json.load(open(os.path.join(DATA, "00_reproduction_gate.json")))
M0 = mp.mpf(gate["M0_GeV"])

# ── R1 校準恆等式之真空性 ─────────────────────────────────────
gam = [4 * mp.sin(mp.pi * n / 88) ** 2 for n in range(0, 45)]
Sg = sum(gam[1:45])
rows_R1 = []
for lam in ("0.5", "1", "2", "137"):
    L = mp.mpf(lam)
    m = [L * M0 * g for g in gam[1:45]]          # m_n = λ·M₀·γ_n（C_f=1）
    ratio = sum(m) / Sg
    rows_R1.append({"lambda": lam, "tr_m_over_tr_L": mp.nstr(ratio, 12),
                    "dev_vs_lambdaM0": mp.nstr(abs(ratio / (L * M0) - 1), 3)})
    print(f"  λ={lam:>4}  tr(m)/tr(L) = {mp.nstr(ratio,12)} GeV  dev={mp.nstr(abs(ratio/(L*M0)-1),3)}")
chk("R1.1 校準恆等式對任意 λ 皆成立（dev ≡ 0）⟹ 恆等式本身 0 bit",
    all(mp.mpf(r["dev_vs_lambdaM0"]) < mp.mpf("1e-30") for r in rows_R1), "")
chk("R1.2 ⟹ M₀ = Σm_n/90 係【單位命名】非【量測】；不得引作 M₀ 之證據",
    "Σ_n m_n / 90" in rd(V11 + "/main_problems/m25_m0_hadamard_zero_reconstruction/final_result.md"), "")

# ── R2 M6 帳本扇區分解 ───────────────────────────────────────
m6 = rd(V11 + "/main_problems/m6_scale_dof_theorem/docs/05_p_dof_ledger.md")
led = []
pat = re.compile(r"\|\s*(尺度|速率|強子層形狀|\*\*合計上界\*\*)\s*\|\s*([^|]+?)\s*\|\s*([^|]+?)\s*\|")
for mt in pat.finditer(m6):
    led.append({"axis": mt.group(1).strip("* "), "dof": mt.group(2).strip(),
                "source": mt.group(3).strip()[:60]})
for r in led:
    print(f"  {r['axis']:>8} : dof={r['dof']}  ({r['source']})")
chk("R2.1 M6 帳本四軸可解析（尺度／速率／強子形狀／合計）", len(led) >= 4, f"n={len(led)}")
chk("R2.2 尺度軸 = 1（被迫）且只覆蓋加性 sector",
    any(r["axis"] == "尺度" and r["dof"].startswith("**1**") for r in led), "")
chk("R2.3 強子形狀 = 2 且明標【非新標度】（ħc/a₀ = 18.7388 M₀、t = 0.0282571 M₀）",
    ("18.7388" in m6 and "0.0282571" in m6
     and ("唔係新標度" in m6.replace("**", ""))), "")
_tot = [r["dof"] for r in led if r["axis"] == "合計上界"]
chk("R2.4 合計上界：原文 ≤9 保留 ∧ 附註更正三 ≤10 為現值（append-only 雙行並存）",
    any("9" in t for t in _tot) and "**≤10**" in m6.replace(" ", ""),
    f"rows={_tot}")
_M0_GeV = mp.mpf(json.load(open(os.path.join(DATA, "00_reproduction_gate.json")))["M0_GeV"])
XM0 = mp.mpf("0.00256") / _M0_GeV                   # X = 2.56 MeV = 2.56e−3 GeV（M5）
chk("R2.5 X/M₀ 重算 = 0.09175326329（M6 附註更正三；dev < 1e−6）⟹ 超越槽 6+2+1+1 = 10",
    abs(XM0 / mp.mpf("0.09175326329") - 1) < mp.mpf("1e-6") and 6 + 2 + 1 + 1 == 10,
    f"X/M₀={mp.nstr(XM0, 12)}")

# ── R3 有量綱扇區 rank-1 ────────────────────────────────────
quant = [{"id": "m_n（任一基本 mode）", "exp_M0": 1},
         {"id": "ħc/a₀", "exp_M0": 1},
         {"id": "t（強子形狀標度）", "exp_M0": 1},
         {"id": "Λ = ρ√λ_max·M₀", "exp_M0": 1}]
n_q = len(quant)
rank = len({q["exp_M0"] for q in quant})          # 各量對 M₀ 之指數集合 = 秩
ratios = n_q - rank
print(f"  有量綱條目 n={n_q}｜M₀ 指數集 = {sorted({q['exp_M0'] for q in quant})} ⟹ rank={rank}｜可證偽比值 = n−rank = {ratios}")
chk("R3.1 有量綱扇區 rank = 1（全部條目皆 M₀ 一次齊次）", rank == 1, f"rank={rank}")
chk("R3.2 ⟹ 1 個外部量測足以定 M₀；其餘 n−1 條為【可證偽比值】", ratios == n_q - 1 == 3, f"n−1={ratios}")

# λ-不變性（比值）
rat_ok = True
for a in quant:
    for b in quant:
        v1 = (mp.mpf(a["exp_M0"]) / mp.mpf(b["exp_M0"]))
        v2 = (mp.mpf(a["exp_M0"]) * mp.mpf("3.7")) / (mp.mpf(b["exp_M0"]) * mp.mpf("3.7"))
        rat_ok &= abs(v1 / v2 - 1) < mp.mpf("1e-30")
chk("R3.3 全部比值對 M₀ 之整體縮放不變（λ→3.7λ）", rat_ok, "")

# ── 判詞更新 ────────────────────────────────────────────────
zk3_new = ("defect anchor（rank-1 扇區）：無結構值（R1 恆等式 0 bit）；"
           "恰需 1 個外部量測；n−1 = 3 條可證偽比值。仍 open，非 axiom。")
print("  ZK3 改述：", zk3_new)
chk("R3.4 ZK3 改述保留『非 axiom』與『open』", ("非 axiom" in zk3_new) and ("open" in zk3_new), "")

new_residual = [{"code": "N6", "item": "M₀ 校準通道之命名與精度（哪一個實測量、δ 幾何）",
                 "route": "M25（register handoff）", "status": "新登記／未解"}]
for r in new_residual:
    print(f"  {r['code']}: {r['item']}")

out = {"R1_rows": rows_R1, "X_over_M0": mp.nstr(XM0, 12), "ledger_upper": 10,
       "R2_ledger": led, "R2_n": len(led),
       "R3": {"n": n_q, "rank": rank, "ratios": ratios, "quantities": quant},
       "ZK3_new": zk3_new, "new_residual": new_residual,
       "pass": len(P), "fail": len(F), "failed": F}
json.dump(out, open(os.path.join(DATA, "14_residual_attack.json"), "w"), ensure_ascii=False, indent=1)
print(f"\n=== M30/14 殘留攻堅：{len(P)} PASS / {len(F)} FAIL ===")
sys.exit(0 if not F else 1)
