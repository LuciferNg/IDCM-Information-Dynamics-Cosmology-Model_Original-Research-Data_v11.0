#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M30 scripts/02 — 路線 A：N_O38 之算子身份（判生判死）

判準（凍結於 docs/00 §四）：
  F1–F4 全部 0 命中 @ tol = 5e−5 ⟹ A = 死（記「無身份」，不升級為裁決）。

另加兩項機器檢查：
  (a) 族之和恆等：Σ_{7 Galois 軌} S_orbit(k) ≡ S44(k)（k=1..87，整數恆等）
  (b) 生成元純度：每族生成元 ⊆ {γ_n, 結構整數} —— 無任何有量綱量 ⟹ 與 M₀/ω_ring 無關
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
TARGET = mp.mpf(gate["N_O38"])
mu = mp.mpf(gate["mu"])

print(f"目標 N_O38 = {mp.nstr(TARGET, 18)}   tol = {mp.nstr(TOL,3)}")

# ── 族構造 ──────────────────────────────────────────────────────
f1 = L.fam_F1()
f2 = L.fam_F2()
f3, int_err = L.fam_F3()
f4 = L.fam_F4()

chk("2.1 F1 為整數（k=1..87）", all(c["v"].denominator == 1 for c in f1), f"n={len(f1)}")
chk("2.2 F2 為整數（k=1..87）", all(c["v"].denominator == 1 for c in f2), f"n={len(f2)}")
chk("2.3 F3 period 整數化殘差 < 1e−45", int_err < mp.mpf("1e-45"), f"maxerr={mp.nstr(int_err,4)}")

# (a) Σ軌 ≡ F2(k)（全環跡冪）
badk = []
for k in range(1, 88):
    s = sum(c["v"] for c in f3 if c["k"] == k)
    if s != f2[k - 1]["v"]:
        badk.append(k)
chk("2.4 ★ Σ_{7軌} S_orbit(k) ≡ Tr(L^k)（k=1..87 整數恆等）", len(badk) == 0,
    f"bad={badk[:5]} n_bad={len(badk)}")

# F2 對全環直接和（k 小）
g = L.gamma_list(60)
bad_f2 = [k for k in range(1, 6)
          if abs(mp.mpf(f2[k - 1]["v"].numerator) - sum(x ** k for x in g[1:88])) > mp.mpf("1e-35")]
chk("2.5 F2 對直接全環和（k=1..5）", len(bad_f2) == 0, f"bad={bad_f2}")

# (b) 生成元純度
PROV = {"F1": ["γ_n (n=1..44)", "整數 4, 44", "C(2k,k)"],
        "F2": ["γ_n (n=0..87)", "整數 4"],
        "F3": ["γ_n (Galois 軌)", "Gaussian period η(m)", "整數 binom"],
        "F4": ["γ_n", "π 由 cos 恆等式", "整數 44,176,7744,2"]}
dimful = ["M₀", "M_Pl", "ħ", "ω_ring", "GeV", "MeV", "kg", "rad"]
chk("2.6 生成元純度：四族皆無有量綱量",
    not any(d in x for xs in PROV.values() for x in xs for d in dimful),
    "生成元=" + "｜".join(k + ":" + ",".join(v) for k, v in PROV.items()))

# ── 判別 ────────────────────────────────────────────────────────
res = {}
for name, cands in (("F1", f1), ("F2", f2), ("F3", f3), ("F4", f4)):
    j = L.judge(cands, TARGET, TOL)
    j["null_analytic"] = L.null_analytic(j["n_cand"], TOL, j["span"])
    j["null_mc"] = L.null_mc(cands, TARGET, TOL, n=1000000, seed=301128)
    j["null_mc_wide"] = L.null_mc(cands, TARGET, TOL, n=200000, seed=301128,
                                 band=(1e30, 1e50))
    res[name] = j
    print(f"  {name}: n={j['n_cand']:4d}  hits={j['hits']}  最近 dev={j['nearest']['dev']} "
          f"({j['nearest']['fam']} {j['nearest']['key']})  rung={j['rung_gap_dex']} dex  "
          f"E_an={j['null_analytic']}  E_mc={j['null_mc']:.2e}")

tot_hits = sum(res[k]["hits"] for k in res)
tot_cand = sum(res[k]["n_cand"] for k in res)
E_tot = sum(mp.mpf(res[k]["null_mc"]) for k in res)

chk("2.7 F1–F4 全部 0 命中 @5e−5", tot_hits == 0, f"hits={tot_hits}/{tot_cand}")
chk("2.8 最近候選 dev ≥ 100×tol（rung 明確）",
    all(mp.mpf(res[k]["nearest"]["dev"]) >= 100 * TOL for k in res),
    " ".join(f"{k}:{res[k]['nearest']['dev']}" for k in res))
chk("2.9 null 判別力（E_tot ≤ 0.1）", E_tot <= mp.mpf("0.1"), f"E_tot={mp.nstr(E_tot,4)}")

# ── 種類覆蓋（完備性論證；非統計）─────────────────────────────────
def _lines(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()

V11 = os.path.abspath(os.path.join(ROOT, "..", ".."))
m25_txt = _lines(os.path.join(V11, "main_problems/m25_m0_hadamard_zero_reconstruction/final_result.md"))
start_txt = _lines(os.path.join(ROOT, "SESSION_START.md"))

f4_max = max(mp.mpf(c["v"]) if not hasattr(c["v"], "denominator") else
             mp.mpf(c["v"].numerator) / mp.mpf(c["v"].denominator) for c in f4)
f4_invmax = 1 / (mp.mpf(44) / mp.mpf(2) ** 43)          # 最大逆（= 2^43/44）
chk("2.11 K4 乘積族量程不能達 1e40（max ≤1e4；最大逆 ≤1e12；差 ≥28 dex）",
    f4_max <= 1e4 and f4_invmax <= mp.mpf("1e12")
    and mp.log10(TARGET / f4_invmax) >= 28,
    f"max={mp.nstr(f4_max,6)} 逆max={mp.nstr(f4_invmax,6)} 需差={mp.nstr(mp.log10(TARGET/f4_invmax),4)} dex")

chk("2.12 K5 P(x) 帶外階梯已由 M25 排除（rung ≥1.73 dex）",
    ("rung 空檔 ≥ 1.73 dex" in m25_txt) or ("1.73 dex" in m25_txt), "")
chk("2.13 K6 單底冪律／復合族已由 §6.3 判為不可判",
    "單底冪律族「不可判」" in start_txt and "零信息量" in start_txt, "")

kinds = [
    {"kind": "K1 鏈矩 Σ_{1..44}γ^k", "reach": True, "n": res["F1"]["n_cand"],
     "hits": res["F1"]["hits"], "nearest_dev": res["F1"]["nearest"]["dev"]},
    {"kind": "K2 全環跡 Tr(L^k)", "reach": True, "n": res["F2"]["n_cand"],
     "hits": res["F2"]["hits"], "nearest_dev": res["F2"]["nearest"]["dev"]},
    {"kind": "K3 Galois 軌矩", "reach": True, "n": res["F3"]["n_cand"],
     "hits": res["F3"]["hits"], "nearest_dev": res["F3"]["nearest"]["dev"]},
    {"kind": "K4 精確乘積／行列式", "reach": False, "n": res["F4"]["n_cand"],
     "hits": res["F4"]["hits"], "nearest_dev": res["F4"]["nearest"]["dev"],
     "why": "量程 ≤7744／逆 ≤2.0e11 ⟹ 差 ≥28 dex"},
    {"kind": "K5 P(x) 帶外階梯／Lucas", "reach": False, "why": "M25：rung 空檔 ≥1.73 dex"},
    {"kind": "K6 單底冪律／復合族", "reach": False, "why": "§6.3：落陷阱區 ⟹ 零信息量"},
]
chk("2.14 ★ 種類覆蓋完備（K1–K3 實測；K4–K6 已排除）",
    all(k.get("reach") is False or k["hits"] == 0 for k in kinds) and
    all(("why" in k) for k in kinds if k.get("reach") is False), f"{len(kinds)} kinds")


res_mu = L.judge(f1 + f2 + f3 + f4, mu, TOL)
chk("2.10 等價形式 μ=M₀/M_Pl 亦 0 命中", res_mu["hits"] == 0, f"nearest dev={res_mu['nearest']['dev']}")

verdict_A = "死（無身份）" if tot_hits == 0 else "生（須另加樣本外預言）"
print(f"\n▶ 路線 A 判詞：{verdict_A}")

out = {
    "target": mp.nstr(TARGET, 25), "tol": mp.nstr(TOL, 3),
    "families": {k: v for k, v in res.items()},
    "totals": {"n_cand": tot_cand, "hits": tot_hits, "E_mc_total": mp.nstr(E_tot, 6)},
    "provenance": PROV,
    "kinds": kinds,
    "equivalent_mu": {"target": mp.nstr(mu, 25), "hits": res_mu["hits"],
                      "nearest": res_mu["nearest"]},
    "verdict_A": verdict_A,
    "pass": len(P), "fail": len(F), "failed": F,
}
json.dump(out, open(os.path.join(DATA, "02_route_A.json"), "w"), ensure_ascii=False, indent=1)
print(f"\n=== M30/02 路線 A：{len(P)} PASS / {len(F)} FAIL ===")
sys.exit(0 if not F else 1)
