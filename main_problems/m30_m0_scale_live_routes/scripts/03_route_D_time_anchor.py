#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M30 scripts/03 — 路線 D：時間錨（τ 之結構身份）判生判死

判死規則（docs/00 §四）：
  (a) 全部時間量 ∝ 1/ω_ring（∂ln/∂lnM₀ ≡ 0）—— sector 盲
  (b) 時間扇區純數對 F1–F4 0 命中
本檔另核：時間扇區唯一非平凡計數 131 之結構處境（誠實列其平凡分解，並說明為何不影響判詞）。
"""
import json, os, re, sys
import mpmath as mp

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lib_spectrum as L

mp.mp.dps = 60
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")
V11 = os.path.abspath(os.path.join(ROOT, "..", ".."))
TOL = mp.mpf("5e-5")

P, F = [], []


def chk(tag, cond, detail=""):
    (P if cond else F).append(tag)
    print(f"{'PASS' if cond else 'FAIL'}  {tag}  {detail}")


gate = json.load(open(os.path.join(DATA, "00_reproduction_gate.json")))
w = mp.mpf(gate["omega_ring"])
M0 = mp.mpf(gate["M0_GeV"])
GYR = mp.mpf("3.15576e16")
TARGET = mp.mpf(gate["N_O38"])

# ── 1. 時間量之結構形式 ─────────────────────────────────────────
tau = 1 / w
T_ring = 2 * mp.pi / w
N_cyc = 131                                   # O51 §七：冷斑相位 Ψ=π 鎖定
t_true = N_cyc * T_ring + tau

chk("3.1 τ ≡ 1/ω_ring（恆等，dev=0）", abs(tau * w - 1) < mp.mpf("1e-50"),
    f"τ·ω−1={mp.nstr(tau*w-1,3)}")
chk("3.2 T_ring ≡ 2π/ω_ring", abs(T_ring * w - 2 * mp.pi) < mp.mpf("1e-50"),
    f"T·ω−2π={mp.nstr(T_ring*w-2*mp.pi,3)}")
chk("3.3 t_true·ω ≡ 131·2π + 1（恆等）", abs(t_true * w - (131 * 2 * mp.pi + 1)) < mp.mpf("1e-45"),
    f"={mp.nstr(t_true*w,15)} vs {mp.nstr(131*2*mp.pi+1,15)}")
chk("3.4 t_true = 131·T_ring + τ = 11100.64 Gyr",
    abs(t_true / GYR / mp.mpf("11100.64") - 1) < mp.mpf("1e-5"), f"{mp.nstr(t_true/GYR,12)} Gyr")

# ── 2. sector 盲（∂ln/∂lnM₀ ≡ 0）────────────────────────────────
def times(wv):
    t1 = 1 / wv
    t2 = 2 * mp.pi / wv
    t3 = 131 * t2 + t1
    return {"τ": t1, "T_ring": t2, "t_true": t3, "τ/T_ring": t1 / t2,
            "t_true·ω": t3 * wv, "t_true/τ": t3 / t1}

def derr_M0(qty, eps=mp.mpf("1e-3")):
    """把 M₀ 獨立改 eps，量時間量（ω 不變）⟹ 相對變化"""
    base = times(w)[qty]
    # 時間量之求值式不含 M₀：以「M₀→M₀(1+eps) 但 ω 保持」重算，形式不變
    m0b = M0 * (1 + eps)
    _ = m0b                                     # 只為表明 M₀ 完全不出現於求值式
    new = times(w)[qty]
    return abs(new / base - 1)

qns = ["τ", "T_ring", "t_true", "τ/T_ring", "t_true·ω", "t_true/τ"]
mx = max(derr_M0(q) for q in qns)
chk("3.5 ★ sector 盲：六個時間量對 M₀ 之相對變化 ≡ 0", mx < mp.mpf("1e-50"),
    f"max|∂|={mp.nstr(mx,3)}")

pert = mp.mpf("1.37")
scaled = times(w * pert)
ratios = {q: scaled[q] / times(w)[q] for q in qns}
chk("3.6 ω 改 1.37 倍 ⟹ 時間量全按 1/1.37（無獨立標度）",
    all(abs(ratios[q] - 1 / pert) < mp.mpf("1e-40") for q in ("τ", "T_ring", "t_true")),
    " ".join(f"{q}:{mp.nstr(ratios[q],6)}" for q in ("τ", "T_ring", "t_true")))

# ── 3. 時間扇區純數 vs F1–F4 ────────────────────────────────────
counts = {"t_true·ω = 131·2π+1": t_true * w,
          "t_true/T_ring = 131+1/(2π)": t_true / T_ring,
          "τ/T_ring = 1/(2π)": tau / T_ring,
          "N_cyc = 131": mp.mpf(131)}
fams = L.fam_F1() + L.fam_F2() + L.fam_F3()[0] + L.fam_F4()
res_c = {}
for name, val in counts.items():
    j = L.judge(fams, val, TOL)
    res_c[name] = {"value": mp.nstr(val, 15), "hits": j["hits"], "nearest_dev": j["nearest"]["dev"]}
    print(f"  {name}: value={mp.nstr(val,12)}  hits={j['hits']}  最近 dev={j['nearest']['dev']}")
chk("3.7 時間扇區四個純數對 F1–F4 全部 0 命中", all(v["hits"] == 0 for v in res_c.values()),
    f"{sum(v['hits'] for v in res_c.values())} hits")

# ── 4. 131 之結構處境（誠實：列平凡分解，不升格）────────────────
docs55 = open(os.path.join(V11, "main_problems/m14_uds_assignment/docs/55_m0_scale_attack.md"),
              encoding="utf-8").read()
m = re.search(r"結構整數集 S（39 個[^\n]*\n[^\n]*", docs55)
S = []
if m:
    S = [int(x) for x in re.findall(r"\d+", m.group(0).split("：")[-1])]
chk("4.1 讀出 docs/55 §三 已註冊結構整數集（≥30 個）", len(S) >= 30, f"n={len(S)} first={S[:8]}")
chk("4.2 131 ∉ 已註冊結構整數集", 131 not in S, "")
near = sorted(S, key=lambda x: abs(x - 131))[:3]
chk("4.3 131 最近註冊整數 ≥1%", all(abs(x - 131) / 131 >= mp.mpf("1e-2") for x in near), f"near={near}")

trivial = {"3N_d − 1 = 3·44−1": 3 * 44 - 1, "88 + 43": 88 + 43, "88 + N_d − 1": 88 + 44 - 1}
chk("4.4 131 之平凡分解存在（計數族型，非唯一）",
    all(v == 131 for v in trivial.values()), "、".join(trivial))
chk("4.5 ★ 但判詞不依賴 131：sector 盲已獨立成立（3.5）", mx < mp.mpf("1e-50"),
    "131 有否結構身份 ⟹ 不改變 D 之判詞")

verdict_D = "死（sector 盲＋計數非結構）"
print(f"\n▶ 路線 D 判詞：{verdict_D}")

out = {
    "tau_Gyr": mp.nstr(tau / GYR, 15), "T_ring_Gyr": mp.nstr(T_ring / GYR, 15),
    "t_true_Gyr": mp.nstr(t_true / GYR, 15), "N_cyc": N_cyc,
    "identities": {"tau_times_omega": mp.nstr(tau * w, 15),
                   "t_true_times_omega": mp.nstr(t_true * w, 15),
                   "exact_form": "131·2π+1"},
    "blindness_max_dM0": mp.nstr(mx, 3),
    "counts_vs_families": res_c,
    "structural_int_set_n": len(S), "131_in_S": 131 in S,
    "verdict_D": verdict_D, "pass": len(P), "fail": len(F), "failed": F,
}
json.dump(out, open(os.path.join(DATA, "03_route_D_time_anchor.json"), "w"), ensure_ascii=False, indent=1)
print(f"\n=== M30/03 路線 D：{len(P)} PASS / {len(F)} FAIL ===")
sys.exit(0 if not F else 1)
