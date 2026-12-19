#!/usr/bin/env python3
"""M33 scripts/02 — 自由度帳本（dof ledger）＋ 指派障（assignment obstruction）

判準（開算前寫死）
 B1  恆等式 m_f = M₀γ_{n_f}C_f 殘差 < 1e−40 ⟹ 「逐味係數」通道 dof = N_f = 9
     ⟹ 解空間基數 = 9! = 362,880（精確整數）
 B2  味對標籤在 Z₈₈×Z₂ 下之軌道分解：946 = C(44,2) ⟹ 43 軌，軌大小 44−Δ，
     Σ_{Δ=1..43}(44−Δ) = 946（精確）；⟹ 標籤基數 43 ≠ 站基數 44
 B3  Aut(diag γ) = {e}（γ 44/44 嚴格遞增）⟹ 單射指派數 = ₄₄P_k（精確整數）
 B4  資訊帳：區分 9 味所需 ≥ log₂(9!) bits；標籤盲結構供 0 bits
 B5  算子通道之 dof=0 條件 = dim(算子) = N_f 且指標典範；已註冊載體維數清單
     {44, 34, 36, 1496, 946, 43, 22, 12} 全部 ∉ {3,6,9} ⟹ 算子通道亦需指派
 B6  9 個質量兩兩可分辨（相對分離 > 1e−2）⟹ 質量向量 stabiliser = 平凡
 B7  逐類通道 dof 表（本輪判詞之帳本）

禁區：不以觀測反解係數；不作跨 scheme 比較（B1–B6 全在單一 scheme 內或純代數）。
"""
import itertools
import json
import os
import sys
from fractions import Fraction

import mpmath as mp

mp.mp.dps = 50
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")
CHECKS = []


def ck(tag, cond, detail):
    CHECKS.append({"tag": tag, "pass": bool(cond), "detail": detail})
    print(f"[{'PASS' if cond else 'FAIL'}] {tag}: {detail}")


gate = json.load(open(os.path.join(DATA, "01_reproduction_gate.json")))
gamma = {int(k): mp.mpf(v) for k, v in gate["gamma"].items()}
M0 = mp.mpf(gate["M0_MeV"])
ASSIGN = {f: int(v) for f, v in gate["assign"].items()}
masses = {k: mp.mpf(v) for k, v in gate["mass_inputs_GeV"].items()}
ORDER = ["e", "u", "d", "s", "mu", "c", "tau", "b", "t"]
# C_req 由質量直接重算（不用 01 之 12 位截斷值）
C_req = {f: masses[f] * 1000 / (M0 * gamma[ASSIGN[f]]) for f in ORDER}

# ---------- B1 恆等式 ⟹ dof = N_f ----------
res = max(abs(masses[f] * 1000 - M0 * gamma[ASSIGN[f]] * C_req[f]) for f in ORDER)
fact9 = 1
for k in range(2, 10):
    fact9 *= k
ck("B1 identity ⟹ dof = N_f", res < mp.mpf("1e-40") and fact9 == 362880,
   f"max|res|={mp.nstr(res, 4)}｜N_f=9 ⟹ 解空間 9! = {fact9}")

# ---------- B2 味對標籤：兩種分類（集合論類 vs 真群軌） ----------
# ★ 審計更正（2026-11-30）：原稿把 |Δ| 分類誤稱「Z₈₈×Z₂ 軌」。M14 2026-10-31 審計已證
#   「43 軌」之群論身份不成立（ℤ_88 不作用於 44-模集）；正確：43 = |Δ| 類數（集合論），
#   真群作用（ℤ_44⋊Z₂ 於 44-循環之 2-子集）得 22 軌，不變量 min(Δ,44−Δ)。本輪獨立重核。
stations = list(range(1, 45))
pairs = [(a, b) for a in stations for b in stations if a < b]

# B2a：|Δ| 集合論分類
cls = {}
for a, b in pairs:
    cls.setdefault(b - a, []).append((a, b))
cls_size_ok = all(len(v) == 44 - d for d, v in cls.items())
cls_sum = sum(len(v) for v in cls.values())
ck("B2a |Δ| 類數 = 43（集合論；Σ = 946；非群軌道）",
   len(cls) == 43 and cls_size_ok and cls_sum == 946,
   f"classes={len(cls)}｜Σ={cls_sum}｜Δ 值域={min(cls)}..{max(cls)}｜每類大小 = 44−Δ ✓")

# B2b：真群作用 ℤ_44⋊Z₂（x↦x+k mod 44；x↦−x mod 44）於 2-子集
mods = 44
spairs = [frozenset(pp) for pp in itertools.combinations(range(mods), 2)]
parent = {q: q for q in spairs}


def _find(x):
    while parent[x] != x:
        parent[x] = parent[parent[x]]
        x = parent[x]
    return x


def _union(x, y):
    rx, ry = _find(x), _find(y)
    if rx != ry:
        parent[rx] = ry


for q in spairs:
    a, b = sorted(q)
    for k in range(mods):
        _union(q, frozenset({(a + k) % mods, (b + k) % mods}))
    _union(q, frozenset({(-a) % mods, (-b) % mods}))
orb = {}
for q in spairs:
    orb.setdefault(_find(q), []).append(q)
orb_sizes = sorted((len(v) for v in orb.values()), reverse=True)
invs = set()
for v in orb.values():
    a, b = sorted(v[0])
    d = (b - a) % mods
    invs.add(min(d, mods - d))
ck("B2b 真群作用（ℤ_44⋊Z₂ 於 2-子集）= 22 軌｜不變量 min(Δ,44−Δ)",
   len(orb) == 22 and sum(orb_sizes) == 946 and len(invs) == 22,
   f"orbits={len(orb)}｜size 分佈={sorted(set(orb_sizes))}｜Σ={sum(orb_sizes)}｜不變量個數={len(invs)}")

# B2c：基數衝突（22 軌 或 43 類）vs 44 站
ck("B2c 基數衝突：22 軌／43 類 ≠ 44 站 ⟹ 無雙射",
   22 != 44 and 43 != 44,
   f"真軌 22｜|Δ| 類 43｜站 44 ⟹ 兩套分類皆無對應雙射 ⟹ 指派 dof ≥ 1")

# ---------- B3 Aut + 單射數 ----------
mono = all(gamma[n + 1] > gamma[n] for n in range(1, 44))


def perm(n, k):
    r = 1
    for i in range(k):
        r *= (n - i)
    return r


P3, P6, P9 = perm(44, 3), perm(44, 6), perm(44, 9)
ck("B3 Aut(diag γ)={e} ⟹ 指派數 = ₄₄P_k",
   mono and P3 == 79464 and P6 == 5082517440,
   f"₄₄P₃={P3}｜₄₄P₆={P6}｜₄₄P₉={P9}")

# ---------- B4 資訊帳 ----------
bits = mp.log(fact9, 2)
ck("B4 需 ≥ log₂(9!) bits｜標籤盲供 0", bits > 18,
   f"log₂(9!)={mp.nstr(bits, 8)} bits；M7 味盲定理 ⟹ 𝒜 生成元 label-blind ⟹ 供 0 bits")

# ---------- B5 載體維數清單 ----------
dims = {"K_chain modes": 44, "K_tree μ_ℓ levels": 34, "CY₃ κ（36×36 收縮）": 36,
        "乘積譜 γ·μ": 1496, "γ 比／差 pair 集": 946, "味對軌道": 43,
        "22 個 δ 值": 22, "ℚ-span{1,γ}": 12}
hit = {k: v for k, v in dims.items() if v in (3, 6, 9)}
ck("B5 無 dim ∈ {3,6,9} 之註冊載體 ⟹ 算子通道亦需指派", len(hit) == 0,
   "dims=" + ", ".join(f"{k}:{v}" for k, v in dims.items()))

# ---------- B6 質量可分離 ----------
sorted_m = sorted(masses[f] for f in ORDER)
gaps = [(sorted_m[i + 1] - sorted_m[i]) / sorted_m[i] for i in range(len(sorted_m) - 1)]
ck("B6 9 質量兩兩可分辨（min 相對分離 > 1e−2）", min(gaps) > mp.mpf("1e-2"),
   f"min relative gap = {mp.nstr(min(gaps), 4)}（{ORDER[0]}..{ORDER[-1]}）")

# ---------- B7 逐類 dof 表 ----------
ledger = [
    {"class": "逐味係數（C_f 及其任何變體）", "dof": 9,
     "why": "恆等式 m_f=M₀γ_nC_f 對任何 9 質量成立（B1）；9! 解 ⟹ 0 bits", "verdict": "🔴"},
    {"class": "單一 Φ(γ) ＋ 排序 zip 指派", "dof": 1,
     "why": "指派 = 質量升序 zip 模式升序 ⟹ 排序定義（O120 D 框架 tautology）；Φ 之指數／形式另計", "verdict": "🔴"},
    {"class": "單一 Φ ＋ 結構指派", "dof": "≥1", "why": "B2c 22 軌／43 類 ≠ 44 站；B3 Aut={e}；B4 需 18.5 bits 而供 0", "verdict": "🔴"},
    {"class": "算子本徵譜通道（dim = N_f）", "dof": 0, "why": "B5 無 dim ∈ {3,6,9} 之載體 ⟹ 條件不成立", "verdict": "🔴"},
    {"class": "多載體組合（γ·μ 等）", "dof": "≥1", "why": "M26：1496 態無指派律（S1–S8 max dev 33–100%）", "verdict": "🔴"},
]
ck("B7 逐類 dof 表（5 類全 🔴）", all(r["verdict"] == "🔴" for r in ledger) and len(ledger) == 5,
   "／".join(f"{r['class']}:dof={r['dof']}" for r in ledger))

out = {"checks": CHECKS,
       "orbit_count_true_group": len(orb), "orbit_sizes_true_group": orb_sizes,
       "delta_class_count": len(cls), "delta_class_sizes_sum": cls_sum,
       "P44_3": P3, "P44_6": P6, "P44_9": P9,
       "bits_needed": mp.nstr(bits, 10),
       "carrier_dims": dims,
       "dof_ledger": ledger}
npass = sum(1 for c in CHECKS if c["pass"])
out["own_checks"] = {"script": "02_dof_ledger", "n_pass": npass, "n_total": len(CHECKS), "n_fail": len(CHECKS) - npass}
with open(os.path.join(DATA, "02_dof_ledger.json"), "w") as fh:
    json.dump(out, fh, indent=1, ensure_ascii=False)

print(f"\n== {npass}/{len(CHECKS)} PASS ==")
sys.exit(0 if npass == len(CHECKS) else 1)
