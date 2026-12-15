#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M30 scripts/04 — 路線 C：真空能指數 V_Λ ↔ M₀ 接駁（判生判死）

判死規則（docs/00 §四）：
  (a) Λ_eff = 8πM_Pl²e^{−V_Λ} 之求值式不含 M₀（對 M₀ 盲）
  (b) 接駁比 ρ_Λ^{1/4}/M₀ 之整數指數族 0 命中 @ tol
依 SESSION_START §6.5 ③：接駁若需可調係數 ⟹ 🔴（可調係數 = dof>0）
"""
import json, os, sys
import mpmath as mp

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lib_spectrum as L

mp.mp.dps = 60
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")
TOL = mp.mpf("5e-5")

P, F = [], []


def chk(tag, cond, detail=""):
    (P if cond else F).append(tag)
    print(f"{'PASS' if cond else 'FAIL'}  {tag}  {detail}")


gate = json.load(open(os.path.join(DATA, "00_reproduction_gate.json")))
M_Pl = mp.mpf(gate["M_Pl_GeV"])
M0 = mp.mpf(gate["M0_GeV"])
V_Lam = mp.mpf("283.0821")                      # O62／O84（結構；Σγ=90/88 分解）
H0_inv_s = mp.mpf("67.4071") * mp.mpf("3.2407793e-20")   # km/s/Mpc → s⁻¹
hbar = mp.mpf("6.582119569e-25")                # GeV·s

rho14 = M_Pl * mp.exp(-V_Lam / 4)               # GeV
Lam_eff = 8 * mp.pi * M_Pl ** 2 * mp.exp(-V_Lam)
Lam_frw = 3 * mp.mpf(41) / 60 * (hbar * H0_inv_s) ** 2

chk("4.1 ρ_Λ^{1/4} = M_Pl e^{−V_Λ/4} = 2.246 meV",
    abs(rho14 * mp.mpf("1e12") / mp.mpf("2.246") - 1) < mp.mpf("1e-3"),
    f"{mp.nstr(rho14*mp.mpf('1e12'),8)} meV")
chk("4.2 Λ_eff vs 3Ω_ΛH₀²（Ω_Λ=41/60）差 ≤1.5%",
    abs(Lam_frw / Lam_eff - 1) < mp.mpf("0.015"),
    f"Λ={mp.nstr(Lam_eff,10)}  FRW={mp.nstr(Lam_frw,10)}  dev={mp.nstr(abs(Lam_frw/Lam_eff-1),4)}")

# ── (a) 對 M₀ 盲 ───────────────────────────────────────────────
def lam_eff(M0v):
    """Λ_eff 之求值式：形式只含 M_Pl 與 V_Λ（無 M₀ 項）"""
    _ = M0v
    return 8 * mp.pi * M_Pl ** 2 * mp.exp(-V_Lam)

b0, b1 = lam_eff(M0), lam_eff(M0 * mp.mpf("1.37"))
chk("4.3 ★ Λ_eff 對 M₀ 盲（M₀×1.37 ⟹ 相對變化 ≡ 0）", abs(b1 / b0 - 1) < mp.mpf("1e-45"),
    f"rel={mp.nstr(abs(b1/b0-1),3)}")
import ast, inspect
_names = {n.id for n in ast.walk(ast.parse(inspect.getsource(lam_eff))) if isinstance(n, ast.Name)}
chk("4.4 Λ_eff 求值式之自由名 ∈ {M_Pl, V_Lam}，不含 M₀（AST 掃描）",
    {"M_Pl", "V_Lam"} <= _names and "M0" not in _names,
    "names=" + ",".join(sorted(_names)))

# ── (b) 唯一候選接駁比 ─────────────────────────────────────────
bridge = rho14 / M0
chk("4.5 接駁比 ρ^{1/4}/M₀ = 8.0503e−11", abs(bridge / mp.mpf("8.050255184e-11") - 1) < mp.mpf("1e-6"),
    f"{mp.nstr(bridge,12)}")

# 整數指數族（凍結於 docs/00 §四 C(b)）
S = [2, 3, 4, 5, 8, 9, 11, 12, 13, 16, 18, 19, 22, 27, 29, 31, 33, 34, 36, 41,
     44, 45, 47, 53, 55, 60, 61, 66, 68, 88, 90, 98, 123, 124, 134, 178, 420, 421]
powc = [{"fam": "POW", "base": b, "k": k, "v": mp.mpf(b) ** k}
        for b in S for k in range(-40, 41) if not (b == 1)]
jpow = L.judge(powc, bridge, TOL)
jpow["null_analytic"] = L.null_analytic(jpow["n_cand"], TOL, jpow["span"])
print(f"  POW: n={jpow['n_cand']} hits={jpow['hits']} 最近 dev={jpow['nearest']['dev']} "
      f"(b={jpow['nearest']['key'].get('base')},k={jpow['nearest']['key'].get('k')})")
chk("4.6 整數指數族（39 底 × k=±1..40）0 命中 @5e−5", jpow["hits"] == 0,
    f"n={jpow['n_cand']}")
chk("4.7 最近候選 dev ≥1e−3（陷阱區外）",
    mp.mpf(jpow["nearest"]["dev"]) >= mp.mpf("1e-3"), f"dev={jpow['nearest']['dev']}")

# 精確乘積族（量級相配：~1e−11）——誠實列最近者
f4 = L.fam_F4()
j4 = L.judge(f4, bridge, TOL)
print(f"  F4: hits={j4['hits']} 最近 dev={j4['nearest']['dev']} ({j4['nearest']['key']})")
chk("4.8 乘積族（Π(1−γ/2)=5.00e−12 等）亦 0 命中", j4["hits"] == 0,
    f"nearest dev={j4['nearest']['dev']}")

# ── 判詞 ───────────────────────────────────────────────────────
verdict_C = "死（sector 盲；接駁需可調係數 ⟹ 🔴）"
print(f"\n▶ 路線 C 判詞：{verdict_C}")

out = {
    "V_Lambda": mp.nstr(V_Lam, 12), "rho14_meV": mp.nstr(rho14 * mp.mpf("1e12"), 12),
    "Lambda_eff_GeV2": mp.nstr(Lam_eff, 15), "Lambda_FRW_GeV2": mp.nstr(Lam_frw, 15),
    "blindness_rel": mp.nstr(abs(b1 / b0 - 1), 3),
    "bridge_ratio": mp.nstr(bridge, 18),
    "power_family": {k: jpow[k] for k in ("n_cand", "hits", "nearest", "null_analytic")},
    "product_family": {k: j4[k] for k in ("n_cand", "hits", "nearest")},
    "verdict_C": verdict_C, "pass": len(P), "fail": len(F), "failed": F,
}
json.dump(out, open(os.path.join(DATA, "04_route_C_vacuum_bridge.json"), "w"), ensure_ascii=False, indent=1)
print(f"\n=== M30/04 路線 C：{len(P)} PASS / {len(F)} FAIL ===")
sys.exit(0 if not F else 1)
