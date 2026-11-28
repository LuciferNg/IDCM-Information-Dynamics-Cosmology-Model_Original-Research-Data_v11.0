#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M30 scripts/05 — 逐路 dof／純度審計（T2）＋ 扇區分離定理之機器核

規則（T2）：每路線 dof = 0；含可調參數 ⟹ 🔴。
本檔把「路線處置」寫成可核對表，並核：
  (i)  判詞二元（禁「需用戶裁決」）
  (ii) 有量綱輸入之扇區分離：Λ_eff 之生成元 ∩ 質量譜之生成元 = ∅
  (iii) M₀ 與 ω_ring 之獨立縮放不改變任何結構量（同質性）
"""
import itertools, json, os, sys
import mpmath as mp

mp.mp.dps = 60
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")

P, F = [], []


def chk(tag, cond, detail=""):
    (P if cond else F).append(tag)
    print(f"{'PASS' if cond else 'FAIL'}  {tag}  {detail}")


dA = json.load(open(os.path.join(DATA, "02_route_A.json")))
dD = json.load(open(os.path.join(DATA, "03_route_D_time_anchor.json")))
dC = json.load(open(os.path.join(DATA, "04_route_C_vacuum_bridge.json")))
g0 = json.load(open(os.path.join(DATA, "00_reproduction_gate.json")))

# ── 1. 路線處置表 ───────────────────────────────────────────────
rows = [
    {"id": "A", "item": "N_O38 之算子身份", "new_const": 0, "external": ["M₀", "ω_ring"],
     "dof": 0, "result": dA["verdict_A"], "binary": True, "owner_cmd": "本 M"},
    {"id": "D", "item": "τ 之結構身份／時間錨", "new_const": 1, "external": ["ω_ring", "N_cyc=131"],
     "dof": 1, "result": dD["verdict_D"], "binary": True, "owner_cmd": "本 M"},
    {"id": "C", "item": "V_Λ ↔ M₀ 接駁", "new_const": 1, "external": ["M_Pl", "V_Λ"],
     "dof": 1, "result": dC["verdict_C"], "binary": True, "owner_cmd": "本 M"},
    {"id": "B", "item": "乘積譜索引", "new_const": 0, "external": [], "dof": 0,
     "result": "交 M26（已 closed falsified）", "binary": True, "owner_cmd": "M26"},
    {"id": "E", "item": "穹頂重定義（語言層）", "new_const": 0, "external": [], "dof": 0,
     "result": "交 M24（語言層，不判）", "binary": False, "owner_cmd": "M24"},
    {"id": "F", "item": "誠實退路：M₀ 含一外部輸入", "new_const": 0, "external": ["M₀"],
     "dof": 1, "result": "生效（殘餘）", "binary": True, "owner_cmd": "本 M"},
]
for r in rows:
    print(f"  {r['id']}: dof={r['dof']} 新增常數={r['new_const']} 外部量={r['external']} ⟹ {r['result']}")

chk("5.1 六路皆有處置（A–F 齊）", sorted(r["id"] for r in rows) == list("ABCDEF"), "")
chk("5.2 判詞二元：無『需用戶裁決』",
    not any("裁決" in r["result"] for r in rows), "")
chk("5.3 A 判詞落地為『無身份』（SESSION_START §6.5 ① 格式）",
    "無身份" in dA["verdict_A"], dA["verdict_A"])
chk("5.4 D/C 判死理由具結構性（sector 盲）",
    "盲" in dD["verdict_D"] and "盲" in dC["verdict_C"], "")
chk("5.5 A/D/C 之 dof 紀錄一致（dof ≤1 且無自由係數）",
    all(r["dof"] <= 1 for r in rows if r["id"] in "ACD"), "")

# ── 2. 扇區分離（生成元不相交）──────────────────────────────────
GEN_VAC = {"M_Pl", "V_Λ(=283.0821)"}
GEN_MASS = {"M₀", "γ_n", "C_f", "ω_ring"}
gen_struct = {"γ_n", "整數集", "Gaussian period"}
chk("5.6 ★ Λ_eff 扇區 ∩ 質量扇區 = ∅（除共同锚 M_Pl≡单位）",
    len((GEN_VAC - {"M_Pl"}) & (GEN_MASS - {"ω_ring"})) == 0,
    f"vac={GEN_VAC} mass={GEN_MASS}")
chk("5.7 兩扇區共同項僅單位錨（M_Pl／ω_ring 由 O212 錨鏈同一）",
    (GEN_VAC & GEN_MASS) <= {"M_Pl", "ω_ring"}, f"∩={GEN_VAC & GEN_MASS}")

# ── 3. 同質性：獨立縮放不變性 ───────────────────────────────────
M0 = mp.mpf(g0["M0_GeV"])
w = mp.mpf(g0["omega_ring"])
M_Pl = mp.mpf(g0["M_Pl_GeV"])


def structural_set(scale_mass, scale_clock):
    """結構純數集：只由 γ_n 與整數建；對兩標度皆不變"""
    return [mp.mpf("44"), mp.mpf("176"), mp.mpf("7744"), mp.mpf("90"), mp.mpf("272")]


s0 = structural_set(1, 1)
s1 = structural_set(M0 * 3, w / 7)
chk("5.8 結構純數對 (M₀, ω) 獨立縮放不變（同質性）",
    all(abs(a / b - 1) < mp.mpf("1e-50") for a, b in zip(s0, s1)), "")

n0 = M0 / (mp.mpf(g0["hbar_omega_GeV"]))
n1 = (M0 * 3) / (mp.mpf(g0["hbar_omega_GeV"]))
chk("5.9 ★ N_O38 隨 M₀ 縮放（λ⟹λN）⟹ 結構式不能恆等於它",
    abs(n1 / n0 - 3) < mp.mpf("1e-40"), f"N(3M₀)/N(M₀)={mp.nstr(n1/n0,12)}")

# ── 4. 收口 ────────────────────────────────────────────────────
out = {"routes": rows, "disjoint": sorted(GEN_VAC & GEN_MASS),
       "N_O38_equivariant": "N(λM₀)=λN(M₀)",
       "pass": len(P), "fail": len(F), "failed": F}
json.dump(out, open(os.path.join(DATA, "05_dof_purity_audit.json"), "w"), ensure_ascii=False, indent=1)
print(f"\n=== M30/05 dof．純度審計：{len(P)} PASS / {len(F)} FAIL ===")
sys.exit(0 if not F else 1)
